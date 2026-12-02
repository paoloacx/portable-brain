#!/usr/bin/env python3
"""Local recoverable preservation of a package, never provider import/activation."""
import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

from import_review import review
from validate import Invalid, check, no_duplicates, require

# Campos del informe de revisión que derivan del contenido conservado o de la
# política fija de preservación. Los avisos y los textos son informativos: una
# versión nueva del comprobador puede añadirlos sin invalidar almacenes sanos.
REVIEW_DERIVED = ('report_version', 'kind', 'package_id', 'format_version', 'canonical_sha256',
                  'target_review_profile', 'network_used', 'active_count', 'selection_confirmed',
                  'context_imported_in_provider', 'selected_work_ids')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sync_dir(path):
    """Sincronizar la entrada de directorio, no sólo el contenido de los archivos.

    Sin este fsync del directorio, el contenido queda escrito pero el nombre del
    registro puede perderse en un corte de energía.
    """
    if os.name != 'posix':
        return
    fd = os.open(str(path), os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def parse(data):
    require(len(data) <= 5_000_000, 'package', 'archivo supera 5 MB')
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        raise Invalid('package: no es UTF-8 válido') from None
    try:
        return json.loads(text, object_pairs_hook=no_duplicates,
                          parse_constant=lambda x: (_ for _ in ()).throw(Invalid('JSON no estándar')))
    except json.JSONDecodeError as error:
        raise Invalid(f'package: JSON mal formado en la línea {error.lineno}, columna {error.colno}') from None


def plain(path, directory=False):
    require(not path.is_symlink(), str(path), 'enlace simbólico no admitido')
    require(path.is_dir() if directory else path.is_file(), str(path), 'tipo de archivo incorrecto o ausente')


def read_plain(path):
    plain(path)
    require(path.stat().st_size <= 5_000_000, str(path), 'archivo supera 5 MB')
    return path.read_bytes()


def verify(folder, schema):
    folder = Path(folder)
    plain(folder, directory=True)
    if os.name == 'posix':
        # Mismo control que exige preserve: un almacén abierto al grupo u otros
        # no se da por bueno sólo porque los bytes coincidan.
        require(folder.stat().st_mode & 0o077 == 0, str(folder), 'almacén debe ser privado (sin permisos de grupo/otros)')
    require(set(p.name for p in folder.iterdir()) == {'package.json', 'receipt.json'}, 'store', 'contenido inesperado o incompleto')
    raw = read_plain(folder / 'package.json')
    package = parse(raw)
    check(package, schema)
    receipt = parse(read_plain(folder / 'receipt.json'))
    expected_review = review(package, schema)
    require(isinstance(receipt, dict) and set(receipt) == {'receipt_version','kind','stored_at','package_id','raw_sha256','canonical_sha256','bytes','review'}, 'receipt', 'estructura desconocida')
    require(receipt['receipt_version'] == '0.1.0-draft' and receipt['kind'] == 'local_preservation_only', 'receipt', 'versión o tipo no admitido')
    require(receipt['package_id'] == package['package_id'], 'receipt', 'identidad no coincide')
    require(receipt['raw_sha256'] == digest(raw) and folder.name == digest(raw), 'receipt', 'huella o carpeta no coincide')
    require(receipt['bytes'] == len(raw), 'receipt', 'tamaño no coincide')
    require(receipt['canonical_sha256'] == expected_review['canonical_sha256'], 'receipt', 'huella canónica no coincide')
    # Se compara lo que deriva del contenido; avisos y textos del informe quedan
    # como informativos para no invalidar almacenes sanos al añadir un aviso nuevo.
    require(isinstance(receipt['review'], dict), 'receipt', 'revisión ausente o incompatible')
    for field in REVIEW_DERIVED:
        require(receipt['review'].get(field) == expected_review.get(field), 'receipt', 'revisión alterada o incompatible')
    require(isinstance(receipt['stored_at'], str), 'receipt', 'fecha ausente')
    recorded = dt.datetime.fromisoformat(receipt['stored_at'].replace('Z','+00:00'))
    require(recorded.tzinfo is not None, 'receipt', 'fecha sin zona')
    return receipt


def sync_write(path, data):
    with path.open('xb') as f:
        os.chmod(path, 0o600)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def preserve(source, root, schema, *, expected_raw=None):
    source, root = Path(source), Path(root)
    # Read once: receipt and saved bytes describe the same snapshot.
    raw = read_plain(source)
    require(expected_raw is None or raw == expected_raw, 'source', 'archivo cambió desde la revisión; volver a abrir antes de conservar')
    package = parse(raw)
    report = review(package, schema)
    require(not root.is_symlink(), str(root), 'almacén no puede ser un enlace')
    created = not root.exists()
    root.mkdir(mode=0o700, parents=False, exist_ok=True)
    plain(root, directory=True)
    if created:
        # La entrada del almacén en su carpeta padre también debe llegar al disco.
        sync_dir(root.parent)
    if os.name == 'posix':
        require(root.stat().st_mode & 0o077 == 0, str(root), 'almacén existente debe ser privado (sin permisos de grupo/otros)')
    require(source.resolve().parent != root.resolve(), str(source), 'selecciona un origen fuera del almacén')
    lock = root / '.preserve.lock'
    try:
        fd = os.open(str(lock), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        raise Invalid('Almacén ocupado o cierre interrumpido. Revisar bloqueo antes de reintentar; no se fuerza ni borra.') from None
    stage = None
    try:
        os.close(fd)
        key = digest(raw)
        final = root / key
        # Verify every committed record before deciding identity/repetition.
        for child in root.iterdir():
            if child.name == '.preserve.lock' or child.name.startswith('.pending-'):
                continue
            old = verify(child, schema)
            if old['package_id'] == package['package_id'] and old['canonical_sha256'] != report['canonical_sha256']:
                raise Invalid('package_id ya existe con valores distintos. No se sobrescribe: revisar el origen y crear otra identidad de exportación.')
        if final.exists() or final.is_symlink():
            receipt = verify(final, schema)
            return {'status': 'already_preserved', 'folder': str(final), 'receipt': receipt}
        receipt = {'receipt_version': '0.1.0-draft', 'kind': 'local_preservation_only',
                   'stored_at': dt.datetime.now(dt.timezone.utc).isoformat(),
                   'package_id': package['package_id'], 'raw_sha256': key,
                   'canonical_sha256': report['canonical_sha256'], 'bytes': len(raw), 'review': report}
        stage = Path(tempfile.mkdtemp(prefix='.pending-', dir=str(root)))
        sync_write(stage / 'package.json', raw)
        sync_write(stage / 'receipt.json', json.dumps(receipt, ensure_ascii=False, indent=2).encode('utf-8'))
        # Verify before commit using identical contents with the final name requirement deferred.
        require((stage/'package.json').read_bytes() == raw, 'copy', 'copia no coincide')
        require(parse((stage/'receipt.json').read_bytes()) == receipt, 'copy', 'recibo no coincide')
        os.rename(stage, final)
        stage = None
        # Los archivos ya estaban sincronizados; falta la entrada de directorio
        # que hace visible el registro dentro del almacén.
        sync_dir(root)
        verify(final, schema)
        return {'status': 'preserved', 'folder': str(final), 'receipt': receipt}
    finally:
        if stage is not None:
            shutil.rmtree(stage)
        lock.unlink()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    save = sub.add_parser('preserve'); save.add_argument('package', type=Path); save.add_argument('--store', type=Path, required=True)
    check_parser = sub.add_parser('verify'); check_parser.add_argument('folder', type=Path)
    args = parser.parse_args(argv)
    try:
        schema = parse(read_plain(Path(__file__).with_name('portable-brain.schema.json')))
        result = preserve(args.package, args.store, schema) if args.command == 'preserve' else {'status':'verified','receipt':verify(args.folder,schema)}
    except (Invalid, ValueError, OSError, RecursionError, TypeError) as error:
        print(json.dumps({'status':'error','error':str(error)}, ensure_ascii=False)); return 1
    print(json.dumps(result, ensure_ascii=False, indent=2)); return 0


if __name__ == '__main__':
    sys.exit(main())
