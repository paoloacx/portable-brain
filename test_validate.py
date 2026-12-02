"""Offline tests with fictional inputs only. Run: python -m unittest -v."""
import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from validate import Invalid, check, load, preview_blocks, structure

ROOT = Path(__file__).parent


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.schema = json.loads((ROOT / 'portable-brain.schema.json').read_text())
        self.package = json.loads((ROOT / 'examples/paquete-demo.json').read_text())

    def result(self):
        return check(self.package, self.schema)

    def invalid(self):
        with self.assertRaises(Invalid):
            self.result()

    def test_no_network(self):
        with patch("socket.socket", side_effect=AssertionError("network forbidden")):
            self.result()

    def test_valid_demo(self):
        result = self.result()
        self.assertEqual(result['works'], 9)
        self.assertEqual(result['selected_work_ids'], [])
        self.assertTrue(result['warnings'])

    def test_no_mutation(self):
        original = copy.deepcopy(self.package)
        self.result()
        self.assertEqual(original, self.package)

    def test_unknown_version(self):
        self.package['format_version'] = '9.0'
        self.invalid()

    def test_unknown_field(self):
        self.package['surprise'] = 'x'
        self.invalid()

    def test_extensions_preserved(self):
        self.package['extensions']['demo.future'] = {'x': 1}
        before = copy.deepcopy(self.package['extensions'])
        self.result()
        self.assertEqual(self.package['extensions'], before)

    def test_required(self):
        del self.package['works'][0]['requirements']
        self.invalid()

    def test_duplicate_ids(self):
        self.package['works'][1]['id'] = self.package['works'][0]['id']
        self.invalid()

    def test_missing_dependency(self):
        self.package['works'][0]['depends_on'] = ['absent']
        self.invalid()

    def test_cycle(self):
        self.package['works'][0]['depends_on'] = ['work-2']
        self.package['works'][1]['depends_on'] = ['work-1']
        self.invalid()

    def test_bad_block(self):
        self.package['works'][0]['block_ids'] = ['absent']
        self.invalid()

    def test_date_no_offset(self):
        self.package['exported_at'] = '2026-11-12T09:00:00'
        self.invalid()

    def test_unknown_zone(self):
        self.package['works'][0]['trigger']['timezone'] = 'MadeUp/Zone'
        self.invalid()

    def test_impossible_date(self):
        self.package['works'][0]['trigger']['dtstart'] = '2026-02-30T09:00:00'
        self.invalid()

    def test_dst_gap(self):
        self.package['works'][0]['trigger'] = {'kind': 'time', 'dtstart': '2026-03-29T02:30:00', 'timezone': 'Europe/Madrid'}
        self.invalid()

    def test_dst_fold(self):
        self.package['works'][0]['trigger'] = {'kind': 'time', 'dtstart': '2026-10-25T02:30:00', 'timezone': 'Europe/Madrid'}
        self.invalid()

    def test_unsupported_recurrence(self):
        self.package['works'][0]['trigger']['rrule'] = 'FREQ=MONTHLY'
        self.invalid()

    def test_weekday_mismatch(self):
        self.package['works'][0]['trigger']['rrule'] = 'FREQ=WEEKLY;BYDAY=TU'
        self.invalid()

    def test_selection_all_exclusions(self):
        self.package['activation_request'].update(mode='all', exclude_work_ids=['work-1'])
        self.assertEqual(len(self.result()['selected_work_ids']), 8)

    def test_selection_individual(self):
        self.package['activation_request'].update(mode='individual', work_ids=['work-1'])
        self.assertEqual(self.result()['selected_work_ids'], ['work-1'])

    def test_selection_blocks_dedup(self):
        self.package['works'][0]['block_ids'].append('block-personal')
        self.package['activation_request'].update(mode='blocks', block_ids=['block-team', 'block-personal'])
        result = self.result()['selected_work_ids']
        self.assertEqual(len(result), 4)
        self.assertEqual(len(result), len(set(result)))

    def test_preview_blocks_exact_work_ids(self):
        result = preview_blocks(self.package, self.schema, ['block-team', 'block-personal'])
        self.assertEqual(result['selected_work_ids'], ['work-1', 'work-6', 'work-7', 'work-8'])

    def test_preview_blocks_no_mutation(self):
        before = copy.deepcopy(self.package)
        preview_blocks(self.package, self.schema, ['block-team'])
        self.assertEqual(self.package, before)

    def test_preview_blocks_order_independent(self):
        first = preview_blocks(self.package, self.schema, ['block-team', 'block-personal'])
        second = preview_blocks(self.package, self.schema, ['block-personal', 'block-team'])
        self.assertEqual(first, second)

    def test_preview_unknown_block_rejected(self):
        with self.assertRaises(Invalid):
            preview_blocks(self.package, self.schema, ['absent'])

    def test_preview_duplicate_blocks_rejected(self):
        with self.assertRaises(Invalid):
            preview_blocks(self.package, self.schema, ['block-team', 'block-team'])

    def test_cli_blocks_preview(self):
        result = subprocess.run([sys.executable, str(ROOT / 'validate.py'), str(ROOT / 'examples/paquete-demo.json'), '--json', '--select-blocks', 'block-team', 'block-personal'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['selected_work_ids'], ['work-1', 'work-6', 'work-7', 'work-8'])

    def test_cli_preview_does_not_hide_invalid_original(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bad.json'
            self.package['activation_request']['mode'] = 'unknown'
            path.write_text(json.dumps(self.package))
            result = subprocess.run([sys.executable, str(ROOT / 'validate.py'), str(path), '--json', '--select-blocks', 'block-team'], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)

    def test_unknown_selected(self):
        self.package['activation_request'].update(mode='individual', work_ids=['absent'])
        self.invalid()

    def test_selection_mode_mismatch(self):
        self.package['activation_request'].update(mode='all', work_ids=['work-1'])
        self.invalid()

    def test_dependency_not_automatically_selected(self):
        self.package['activation_request'].update(mode='individual', work_ids=['work-2'])
        result = self.result()
        self.assertEqual(result['selected_work_ids'], ['work-2'])
        self.assertTrue(any('dependencias no seleccionadas' in w for w in result['warnings']))

    def test_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'duplicate.json'
            path.write_text('{"x":1,"x":2}')
            with self.assertRaises(Invalid):
                load(path)

    @unittest.skipUnless(hasattr(os, 'mkfifo'), 'FIFO sólo en sistemas POSIX')
    def test_fifo_rejected_without_reading(self):
        with tempfile.TemporaryDirectory() as tmp:
            fifo = Path(tmp) / 'pendiente.json'
            os.mkfifo(fifo)
            # Comprobar con stat() y leer después dejaba el proceso esperando
            # para siempre a un escritor que nunca llega.
            with self.assertRaises(Invalid) as raised:
                load(fifo)
            self.assertIn('archivo regular', str(raised.exception))

    @unittest.skipUnless(hasattr(os, 'mkfifo'), 'FIFO sólo en sistemas POSIX')
    def test_cli_fifo_does_not_hang(self):
        with tempfile.TemporaryDirectory() as tmp:
            fifo = Path(tmp) / 'pendiente.json'
            os.mkfifo(fifo)
            result = subprocess.run([sys.executable, str(ROOT / 'validate.py'), str(fifo)],
                                    capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 1)
            self.assertIn('archivo regular', result.stderr)

    def test_directory_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(Invalid) as raised:
                load(Path(tmp))
            self.assertIn('archivo regular', str(raised.exception))

    @unittest.skipUnless(os.path.exists('/dev/zero'), '/dev/zero no disponible')
    def test_character_device_rejected(self):
        with self.assertRaises(Invalid) as raised:
            load(Path('/dev/zero'))
        self.assertIn('archivo regular', str(raised.exception))

    def test_cli_valid_exit(self):
        result = subprocess.run([sys.executable, str(ROOT / 'validate.py'), str(ROOT / 'examples/paquete-demo.json'), '--json'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['works'], 9)

    def test_cli_invalid_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bad.json'
            path.write_text('{}')
            result = subprocess.run([sys.executable, str(ROOT / 'validate.py'), str(path), '--json'], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout)['status'], 'invalid')

    def test_integer_number_and_boolean_accepted(self):
        # Sin estos tipos, cualquier esquema que los use rechazaba paquetes válidos.
        spec = {'type': 'object', 'properties': {'count': {'type': 'integer'},
                                                 'rate': {'type': 'number'},
                                                 'enabled': {'type': 'boolean'}}}
        structure({'count': 2, 'rate': 1.5, 'enabled': False}, spec, spec)
        structure({'count': 2, 'rate': 2, 'enabled': True}, spec, spec)

    def test_integer_rejects_boolean_and_text(self):
        spec = {'type': 'integer'}
        for value in (True, '2', 2.5, None):
            with self.assertRaises(Invalid):
                structure(value, spec, spec)

    def test_boolean_rejects_numbers(self):
        spec = {'type': 'boolean'}
        for value in (1, 0, 'true'):
            with self.assertRaises(Invalid):
                structure(value, spec, spec)

    def test_unsupported_conditional_rule_is_invalid_not_key_error(self):
        # Otra forma de allOf no debe reventar con KeyError: es un esquema no soportado.
        spec = {'type': 'object', 'properties': {'mode': {'type': 'string'}},
                'allOf': [{'if': {'required': ['mode']}, 'then': {'required': ['mode']}}]}
        with self.assertRaises(Invalid) as raised:
            structure({'mode': 'none'}, spec, spec)
        self.assertIn('regla condicional no soportada', str(raised.exception))

    def test_supported_conditional_rule_still_applies(self):
        spec = {'type': 'object', 'properties': {'mode': {'type': 'string'},
                                                 'work_ids': {'type': 'array'}},
                'allOf': [{'if': {'properties': {'mode': {'const': 'none'}}},
                           'then': {'type': 'object', 'properties': {
                               'work_ids': {'type': 'array', 'maxItems': 0}}}}]}
        structure({'mode': 'none', 'work_ids': []}, spec, spec)
        with self.assertRaises(Invalid):
            structure({'mode': 'none', 'work_ids': ['work-1']}, spec, spec)


class FuzzTests(unittest.TestCase):
    """Un paquete manipulado debe rechazarse con Invalid, nunca romper el comprobador.

    Un KeyError, TypeError o AttributeError aquí significa que un archivo tocado a mano
    deja el comprobador sin mensaje útil: exactamente lo que un producto público no
    puede permitirse cuando el archivo viene de otro asistente.
    """

    VALUES = [None, True, False, 0, -1, 1.5, '', ' ', 'x' * 200, [], {}, ['x'], {'a': 1}]

    def setUp(self):
        self.schema = json.loads((ROOT / 'portable-brain.schema.json').read_text())
        self.package = json.loads((ROOT / 'examples/paquete-demo.json').read_text())

    def paths(self, node, prefix=()):
        """Todas las rutas internas del JSON, para mutar cualquiera de ellas."""
        found = [prefix]
        if isinstance(node, dict):
            for key, value in node.items():
                found += self.paths(value, prefix + (key,))
        elif isinstance(node, list):
            for index, value in enumerate(node):
                found += self.paths(value, prefix + (index,))
        return found

    def place(self, package, path, value):
        if not path:
            return value
        target = package
        for step in path[:-1]:
            target = target[step]
        if isinstance(target, list):
            target[path[-1]] = value if path[-1] < len(target) else value
        else:
            target[path[-1]] = value
        return package

    def mutate(self, package, rng):
        if not isinstance(package, dict):
            # Una mutación anterior sustituyó la raíz entera: no hay nada más que tocar.
            return package, 'raíz no es un objeto'
        paths = self.paths(package)
        path = rng.choice(paths)
        kind = rng.randrange(3)
        if kind == 0 and path:
            container = package
            for step in path[:-1]:
                container = container[step]
            if isinstance(container, list):
                del container[path[-1]]
            else:
                container.pop(path[-1], None)
            return package, f'borrar {path}'
        if kind == 1:
            return self.place(package, path, rng.choice(self.VALUES)), f'valor raro en {path}'
        collection = rng.choice(['memories', 'instructions', 'blocks', 'works'])
        items = package.get(collection)
        if isinstance(items, list) and items:
            items.append(copy.deepcopy(rng.choice(items)))
            return package, f'duplicar un elemento de {collection}'
        return self.place(package, path, 'x'), f'valor raro en {path}'

    def test_mutations_raise_only_invalid(self):
        import random
        rng = random.Random(20261201)
        for index in range(600):
            package = copy.deepcopy(self.package)
            # Dos mutaciones seguidas: un campo raro junto a otro suele ser lo que rompe.
            package, what = self.mutate(package, rng)
            package, second = self.mutate(package, rng)
            what = f'{what} + {second}'
            try:
                check(package, self.schema)
            except Invalid:
                continue
            except Exception as error:  # el objeto de la prueba: cualquier otra excepción
                self.fail(f'mutación {index} ({what}) lanzó {type(error).__name__}: {error}')

    def test_random_bytes_raise_invalid(self):
        import random
        rng = random.Random(3)
        for index in range(60):
            blob = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 64)))
            with tempfile.NamedTemporaryFile('wb', suffix='.json', delete=False) as handle:
                handle.write(blob)
                name = handle.name
            try:
                load(Path(name))
            except Invalid:
                pass
            except Exception as error:
                self.fail(f'bytes {index} lanzaron {type(error).__name__}: {error}')
            finally:
                os.unlink(name)


if __name__ == '__main__':
    unittest.main()
