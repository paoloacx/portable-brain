#!/usr/bin/env python3
"""Portable brain draft checker. Offline, read-only, Python 3.9+.

Implements the keywords used by the bundled schema, not general JSON Schema.
Checks semantic references, cycles, time zones and a deliberately small RRULE subset.
Never activates work, opens resources, sends data or writes the input.
"""
import argparse
import copy
import datetime as dt
import json
import os
import re
import stat
import sys
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

LIMIT = 5_000_000


class Invalid(ValueError):
    pass


def require(ok, path, message):
    if not ok:
        raise Invalid(f'{path}: {message}')


def instant(value):
    parsed = dt.datetime.fromisoformat(value.replace('Z', '+00:00'))
    if parsed.tzinfo is None:
        raise ValueError('offset required')
    return parsed


def structure(value, spec, root, path='$'):
    if '$ref' in spec:
        return structure(value, root['$defs'][spec['$ref'].rsplit('/', 1)[1]], root, path)
    if 'oneOf' in spec:
        matches = 0
        for branch in spec['oneOf']:
            try:
                structure(value, branch, root, path)
                matches += 1
            except Invalid:
                pass
        require(matches == 1, path, 'disparador inválido o ambiguo')
        return
    types = spec.get('type', [])
    types = [types] if isinstance(types, str) else types
    # bool es subclase de int: se separa para que 'integer' y 'number' no lo acepten.
    checks = {'object': isinstance(value, dict), 'array': isinstance(value, list),
              'string': isinstance(value, str), 'null': value is None,
              'boolean': isinstance(value, bool),
              'integer': isinstance(value, int) and not isinstance(value, bool),
              'number': isinstance(value, (int, float)) and not isinstance(value, bool)}
    if types:
        require(any(checks.get(t, False) for t in types), path, 'tipo incorrecto')
    if 'const' in spec:
        require(value == spec['const'], path, 'valor o versión no compatible')
    if 'enum' in spec:
        require(value in spec['enum'], path, 'valor no admitido')
    if isinstance(value, dict):
        for key in spec.get('required', []):
            require(key in value, path, f'falta {key}')
        props = spec.get('properties', {})
        if spec.get('additionalProperties') is False:
            require(not (set(value) - set(props)), path, 'campos desconocidos fuera de extensions')
        for key, item in value.items():
            if key in props:
                structure(item, props[key], root, f'{path}.{key}')
        for rule in spec.get('allOf', []):
            # Este comprobador sólo entiende reglas condicionales if.properties.mode.const;
            # cualquier otra forma es un error del esquema, no un KeyError accidental.
            condition = rule.get('if') if isinstance(rule, dict) else None
            properties = condition.get('properties') if isinstance(condition, dict) else None
            branch = properties.get('mode') if isinstance(properties, dict) else None
            require(isinstance(branch, dict) and 'const' in branch and isinstance(rule.get('then'), dict),
                    path, 'regla condicional no soportada')
            if value.get('mode') == branch['const']:
                structure(value, rule['then'], root, path)
    if isinstance(value, list):
        require(len(value) >= spec.get('minItems', 0), path, 'selección vacía')
        require(len(value) <= spec.get('maxItems', len(value)), path, 'lista debe estar vacía en este modo')
        if spec.get('uniqueItems'):
            require(len({json.dumps(x, sort_keys=True) for x in value}) == len(value), path, 'elementos duplicados')
        for i, item in enumerate(value):
            if 'items' in spec:
                structure(item, spec['items'], root, f'{path}[{i}]')
    if isinstance(value, str):
        require(len(value) >= spec.get('minLength', 0), path, 'texto vacío')
        if 'pattern' in spec:
            require(re.search(spec['pattern'], value) is not None, path, 'formato incorrecto')
        if spec.get('format') == 'date-time':
            try:
                instant(value)
            except ValueError:
                raise Invalid(f'{path}: fecha inválida o sin offset') from None


def fold_candidates(wall, zone):
    """Instantes UTC que corresponden a una hora local concreta.

    Hay dos en el cambio de otoño y ninguno en el de primavera; quien pregunta decide
    si eso es un error o una decisión pendiente. Vive aquí y no en `simulate.py` para
    que el comprobador y la simulación no puedan discrepar.
    """
    candidates = set()
    for fold in (0, 1):
        aware = wall.replace(tzinfo=zone, fold=fold)
        utc = aware.astimezone(dt.timezone.utc)
        if utc.astimezone(zone).replace(tzinfo=None) == wall:
            candidates.add(utc)
    return sorted(candidates)


def local_time(trigger, path):
    try:
        wall = dt.datetime.fromisoformat(trigger['dtstart'])
        require(wall.tzinfo is None, path, 'dtstart debe ser hora local sin offset')
        zone = ZoneInfo(trigger['timezone'])
    except (ValueError, ZoneInfoNotFoundError):
        raise Invalid(f'{path}: fecha o zona inválida, o faltan datos horarios del sistema') from None
    require(len(fold_candidates(wall, zone)) == 1, path, 'hora inexistente o ambigua por cambio estacional')
    rule = trigger.get('rrule')
    if rule:
        # This draft supports a small subset, not arbitrary RFC 5545 recurrence.
        valid = re.fullmatch(r'FREQ=(DAILY|WEEKLY)(;BYDAY=(MO|TU|WE|TH|FR|SA|SU)(,(MO|TU|WE|TH|FR|SA|SU))*)?', rule)
        require(valid is not None, path, 'RRULE fuera del subconjunto comprobable DAILY/WEEKLY y BYDAY')
        parts = dict(p.split('=', 1) for p in rule.split(';'))
        if 'BYDAY' in parts:
            days = parts['BYDAY'].split(',')
            require(len(days) == len(set(days)), path, 'BYDAY duplicado')
            require(parts['FREQ'] == 'WEEKLY', path, 'BYDAY solo admitido con WEEKLY en este comprobador')
            require(['MO', 'TU', 'WE', 'TH', 'FR', 'SA', 'SU'][wall.weekday()] in days,
                    path, 'DTSTART no coincide con BYDAY')


def check(package, schema):
    structure(package, schema, schema)
    warnings = []
    if package['source']['coverage'] != 'complete':
        warnings.append('Cobertura del origen parcial o desconocida; revisar omisiones.')
    collections = ['instructions', 'memories', 'blocks', 'works']
    all_ids = [x['id'] for key in collections for x in package[key]]
    require(len(all_ids) == len(set(all_ids)), '$', 'IDs duplicados en el paquete')
    blocks = {x['id'] for x in package['blocks']}
    works = {x['id']: x for x in package['works']}
    for key, work in works.items():
        path = f'$.works.{key}'
        require(set(work['block_ids']) <= blocks, path, 'referencia de bloque inexistente')
        require(set(work['depends_on']) <= works.keys(), path, 'dependencia inexistente')
        trigger = work['trigger']
        if trigger['kind'] == 'time':
            local_time(trigger, path + '.trigger')
        elif trigger['kind'] == 'event':
            warnings.append(f'{key}: condición de evento en texto, requiere adaptador y revisión; no ejecutable universalmente.')
        if work['missed_run_policy'] == 'undecided':
            warnings.append(f'{key}: política de ejecuciones perdidas pendiente.')
        if work['source_snapshot']['status'] == 'in_progress':
            warnings.append(f'{key}: ejecución en curso en instantánea; verificar antes de repetir o cortar.')
    visiting, visited = set(), set()

    def visit(key):
        require(key not in visiting, '$.works', 'ciclo de dependencias')
        if key in visited:
            return
        visiting.add(key)
        for dep in works[key]['depends_on']:
            visit(dep)
        visiting.remove(key)
        visited.add(key)

    for key in works:
        visit(key)
    selection = package['activation_request']
    require(set(selection['work_ids']) <= works.keys(), '$.activation_request', 'trabajo seleccionado inexistente')
    require(set(selection['exclude_work_ids']) <= works.keys(), '$.activation_request', 'exclusión inexistente')
    require(set(selection['block_ids']) <= blocks, '$.activation_request', 'bloque seleccionado inexistente')
    mode = selection['mode']
    selected = set(works) if mode == 'all' else set(selection['work_ids']) if mode == 'individual' else {
        key for key, work in works.items() if set(work['block_ids']) & set(selection['block_ids'])
    } if mode == 'blocks' else set()
    selected -= set(selection['exclude_work_ids'])
    for key in sorted(selected):
        work = works[key]
        missing = [d for d in work['depends_on'] if d not in selected and works[d]['source_snapshot']['status'] != 'completed']
        if missing:
            warnings.append(f'{key}: dependencias no seleccionadas/no completadas: {", ".join(missing)}. No activarlas automáticamente.')
        if work['source_snapshot']['status'] in ('completed', 'cancelled'):
            warnings.append(f'{key}: origen completado/cancelado; verificar y no reactivar automáticamente.')
    if selected:
        warnings.append('Selección calculada, no autorizada ni activada. Verificar permisos, fuentes, canales y corte en destino.')
    return {'status': 'valid_with_warnings' if warnings else 'valid', 'format_version': package['format_version'],
            'works': len(works), 'selected_work_ids': sorted(selected), 'warnings': warnings,
            'notice': 'Comprobación local del borrador; no prueba compatibilidad ni activa trabajos.'}


def preview_blocks(package, schema, block_ids):
    """Calculate work IDs for the union of blocks; never modify the package."""
    preview = copy.deepcopy(package)
    preview["activation_request"] = {"mode": "blocks", "work_ids": [],
                                     "block_ids": list(block_ids), "exclude_work_ids": []}
    return check(preview, schema)


def no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Invalid(f'JSON: clave duplicada {key}')
        result[key] = value
    return result


def load(path):
    """Leer un JSON local sin bloquearse ni crecer sin límite.

    El tipo se comprueba en el descriptor ya abierto, no sólo en el nombre:
    un FIFO, un dispositivo o un directorio se rechazan sin leerlos. La lectura
    se corta en el límite aunque el archivo crezca entre la comprobación y la
    lectura, y también se rechazan las claves duplicadas y NaN/Infinity.
    """
    flags = os.O_RDONLY | getattr(os, 'O_NONBLOCK', 0)
    try:
        fd = os.open(str(path), flags)
    except OSError as error:
        raise Invalid(f'{path}: no se puede abrir el archivo ({error.strerror or error})') from None
    try:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode), str(path), 'se requiere un archivo regular')
        require(info.st_size <= LIMIT, str(path), 'archivo supera límite local de 5 MB')
        chunks, total = [], 0
        while total <= LIMIT:
            chunk = os.read(fd, min(65_536, LIMIT + 1 - total))
            if not chunk:
                break
            chunks.append(chunk)
            total += len(chunk)
        require(total <= LIMIT, str(path), 'archivo supera límite local de 5 MB')
    finally:
        os.close(fd)
    try:
        text = b''.join(chunks).decode('utf-8')
    except UnicodeDecodeError as error:
        raise Invalid(f'{path}: no es UTF-8 válido ({error.reason})') from None
    try:
        return json.loads(text, object_pairs_hook=no_duplicates,
                          parse_constant=lambda x: (_ for _ in ()).throw(Invalid(f'JSON: {x} no admitido')))
    except json.JSONDecodeError as error:
        # El mensaje de la biblioteca viene en inglés; aquí se explica en el idioma del proyecto.
        raise Invalid(f'{path}: JSON mal formado en la línea {error.lineno}, columna {error.colno} ({error.msg})') from None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('--json', action='store_true', help='informe JSON sin contenido privado del paquete')
    parser.add_argument('--select-blocks', nargs='+', metavar='BLOCK_ID',
                        help='vista previa de la unión de bloques, sin modificar ni activar el paquete')
    args = parser.parse_args(argv)
    try:
        schema = load(Path(__file__).with_name('portable-brain.schema.json'))
        package = load(args.package)
        # Validate the original too; preview must not hide malformed requests.
        result = check(package, schema)
        if args.select_blocks is not None:
            result = preview_blocks(package, schema, args.select_blocks)
    except (Invalid, ValueError, OSError, RecursionError) as error:
        if args.json:
            print(json.dumps({'status': 'invalid', 'error': str(error)}, ensure_ascii=False))
        else:
            print(f'ERROR: {error}', file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f'Paquete válido en estructura y controles del borrador: {result["works"]} trabajos.')
        print('IDs de trabajos seleccionados:', ', '.join(result['selected_work_ids']) or '(ninguno)')
        for warning in result['warnings']:
            print('AVISO:', warning)
        print(result['notice'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
