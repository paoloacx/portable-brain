#!/usr/bin/env python3
"""Comprobar que el esquema de la web no pierde ninguna restricción del esquema raíz.

Hay dos contratos, no uno:

- `portable-brain.schema.json` (raíz, `0.1.0-draft`): lo que comprueba el núcleo
  Python/Qt y `validate.py`, con un subconjunto pequeño de JSON Schema.
- `web/site/portable-brain.schema.json` (web, `0.1.3-draft`): el contrato que se
  publica y se valida en el navegador; añade el registro de auditoría de lectura
  (`portable-brain.read-audit.v1`) y descripciones en inglés.

El núcleo es más antiguo a propósito, así que no se puede generar uno del otro sin
cambiar contratos. Lo que sí se puede exigir es que la web nunca sea **más
estrecha** que el raíz: un paquete válido para el núcleo debe seguir siendo válido
para la web. La web puede ser más ancha (fechas nulas, tipos de acción nuevos,
disparador `unknown`), y esas ampliaciones se listan al final como información.

Uso: python3 web/check-schemas.py [--json]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORE = ROOT / 'portable-brain.schema.json'
WEB = ROOT / 'web/site/portable-brain.schema.json'

# Valores que definen el contrato y deben coincidir exactamente.
EQUAL_KEYS = ('const', 'pattern', 'format', 'minLength', 'maxLength', 'minItems', 'maxItems',
              'minimum', 'maximum', 'exclusiveMinimum', 'exclusiveMaximum', 'uniqueItems')
# La versión del contrato cambia a propósito entre los dos borradores.
IGNORED_CONST_PATHS = ('.format_version',)


def as_set(value):
    if value is None:
        return set()
    return {value} if isinstance(value, str) else set(value)


def discriminator(branches):
    """Emparejar ramas por su valor discriminante (`kind` o `mode`), no por posición."""
    keyed = {}
    for branch in branches:
        properties = branch.get('properties', {}) if isinstance(branch, dict) else {}
        for name in ('kind', 'mode', 'disposition'):
            value = properties.get(name, {}).get('const')
            if isinstance(value, str):
                keyed[value] = branch
                break
        else:
            keyed['required:' + ','.join(sorted(branch.get('required', [])))] = branch
    return keyed


def compare(core, web, path, problems, widenings):
    if not isinstance(core, dict):
        return
    if not isinstance(web, dict):
        problems.append(f'{path}: el raíz describe un objeto y la web no')
        return

    for key in EQUAL_KEYS:
        if key not in core:
            continue
        if key == 'const' and path.endswith(IGNORED_CONST_PATHS):
            continue
        if key not in web:
            problems.append(f'{path}: la web perdió «{key}»')
        elif web[key] != core[key]:
            problems.append(f'{path}: «{key}» es {json.dumps(core[key], ensure_ascii=False)} en el raíz '
                            f'y {json.dumps(web[key], ensure_ascii=False)} en la web')

    if 'type' in web:
        missing = as_set(core.get('type')) - as_set(web['type'])
        if missing:
            problems.append(f'{path}: la web ya no admite el tipo {sorted(missing)}')
        elif as_set(web['type']) != as_set(core.get('type')):
            widenings.append(f'{path}: tipos {sorted(as_set(web["type"]))} (el raíz: {sorted(as_set(core.get("type")))})')

    if 'enum' in web:
        missing = set(core.get('enum', [])) - set(web['enum'])
        if missing:
            problems.append(f'{path}: la web ya no admite los valores {sorted(missing)}')
        elif set(web['enum']) != set(core.get('enum', [])):
            widenings.append(f'{path}: valores nuevos {sorted(set(web["enum"]) - set(core.get("enum", [])))}')

    if 'required' in web:
        missing = set(core.get('required', [])) - set(web['required'])
        if missing:
            problems.append(f'{path}: la web dejó de exigir {sorted(missing)}')
        elif set(web['required']) != set(core.get('required', [])):
            widenings.append(f'{path}: exige además {sorted(set(web["required"]) - set(core.get("required", [])))}')

    if 'additionalProperties' in core:
        core_extra, web_extra = core['additionalProperties'], web.get('additionalProperties')
        if core_extra is False and web_extra is not False:
            problems.append(f'{path}: el raíz prohíbe campos desconocidos y la web no')
        elif core_extra is True and web_extra is False:
            problems.append(f'{path}: la web prohíbe campos que el raíz admite')

    for name, node in (core.get('properties') or {}).items():
        if name not in (web.get('properties') or {}):
            problems.append(f'{path}.{name}: la propiedad existe en el raíz y no en la web')
            continue
        compare(node, web['properties'][name], f'{path}.{name}', problems, widenings)
    for name in sorted(set((web.get('properties') or {})) - set(core.get('properties') or {})):
        widenings.append(f'{path}.{name}: propiedad nueva de la web')

    for section in ('items', 'then', 'else', 'if'):
        if section in core and section in web:
            compare(core[section], web[section], f'{path}.{section}', problems, widenings)

    for section in ('oneOf', 'anyOf'):
        if section not in core:
            continue
        if section not in web:
            problems.append(f'{path}: la web perdió «{section}»')
            continue
        core_branches, web_branches = discriminator(core[section]), discriminator(web[section])
        for name, branch in core_branches.items():
            if name not in web_branches:
                problems.append(f'{path}.{section}[{name}]: la rama existe en el raíz y no en la web')
            else:
                compare(branch, web_branches[name], f'{path}.{section}[{name}]', problems, widenings)
        for name in sorted(set(web_branches) - set(core_branches)):
            widenings.append(f'{path}.{section}: rama nueva «{name}»')

    if 'allOf' in core:
        core_rules, web_rules = discriminator(core['allOf']), discriminator(web.get('allOf', []))
        for name, rule in core_rules.items():
            if name not in web_rules:
                problems.append(f'{path}.allOf[{name}]: la regla existe en el raíz y no en la web')
            else:
                compare(rule, web_rules[name], f'{path}.allOf[{name}]', problems, widenings)

    for name, node in (core.get('$defs') or {}).items():
        if name not in (web.get('$defs') or {}):
            problems.append(f'$defs.{name}: la web perdió esta definición')
            continue
        compare(node, web['$defs'][name], f'$defs.{name}', problems, widenings)
    for name in sorted(set((web.get('$defs') or {})) - set(core.get('$defs') or {})):
        widenings.append(f'$defs.{name}: definición nueva de la web')


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    core = json.loads(CORE.read_text(encoding='utf-8'))
    web = json.loads(WEB.read_text(encoding='utf-8'))
    problems, widenings = [], []
    compare(core, web, '$', problems, widenings)

    if '--json' in argv:
        print(json.dumps({'ok': not problems, 'problems': problems,
                          'allowed_widenings': widenings}, ensure_ascii=False, indent=2))
    elif problems:
        for problem in problems:
            print('DRIFT:', problem, file=sys.stderr)
        print(f'{len(problems)} diferencias: un paquete válido para el núcleo puede fallar en la web.',
              file=sys.stderr)
    else:
        print(f'Esquemas coherentes: ninguna de las restricciones del raíz se pierde en la web '
              f'({len(widenings)} ampliaciones deliberadas).')
        for widening in widenings:
            print('  amplía:', widening)
    return 1 if problems else 0


if __name__ == '__main__':
    raise SystemExit(main())
