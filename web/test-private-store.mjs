// Ubicación y recuperación del almacén privado: qué rutas se rechazan y qué
// estados a medias no deben romper una escritura nueva. Datos ficticios.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {PrivateStore} from './private-store.mjs';

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pb-store-check-'));
const created = [];
let passed = 0;
const ok = (condition, message) => { assert.ok(condition, message); passed += 1; };

function rejects (root, message) {
  try {
    new PrivateStore(root);
  } catch {
    passed += 1;
    return;
  }
  throw new Error('Aceptado un almacén que debía rechazarse: ' + message);
}

function fresh (name) {
  const dir = path.join(tmp, name);
  fs.mkdirSync(dir, {mode: 0o700});
  created.push(dir);
  return dir;
}

try {
  const home = os.homedir();
  rejects(path.parse(home).root, 'la raíz del sistema de archivos');
  rejects(home, 'el directorio personal');
  rejects(path.dirname(home), 'un directorio padre del personal');
  rejects(path.resolve(os.tmpdir()), 'el directorio temporal compartido');

  const store = new PrivateStore(fresh('ok'));
  const mode = fs.statSync(store.root).mode & 0o777;
  ok(mode === 0o700, `el almacén debe quedar 0700 y quedó 0${mode.toString(8)}`);

  const first = store.put('item-1', 'package', {kind: 'fictional', value: 1});
  ok(first.created === true, 'la primera escritura debe crear el registro');
  const again = store.put('item-1', 'package', {kind: 'fictional', value: 1});
  ok(again.created === false, 'repetir el mismo contenido no debe reescribir');
  ok(JSON.stringify(store.read('item-1', 'package')) === JSON.stringify({kind: 'fictional', value: 1}),
     'lo guardado debe leerse igual');

  let refused = false;
  try {
    store.put('item-1', 'package', {kind: 'fictional', value: 2});
  } catch {
    refused = true;
  }
  ok(refused, 'un ID existente no puede cambiar de contenido');

  // Un pendiente huérfano (un solo enlace) no se toca ni impide escribir.
  const orphan = path.join(store.root, `.pending-${'0'.repeat(8)}-0000-4000-8000-${'0'.repeat(12)}`);
  fs.writeFileSync(orphan, 'restos de una escritura interrumpida', {mode: 0o600});
  const restarted = new PrivateStore(store.root);
  ok(fs.existsSync(orphan), 'un pendiente sin enlace no debe borrarse');
  ok(restarted.put('item-2', 'package', {kind: 'fictional', value: 3}).created === true,
     'un pendiente huérfano no debe impedir una escritura nueva');

  const loose = fresh('loose');
  fs.chmodSync(loose, 0o755);
  rejects(loose, 'un almacén con permisos de grupo u otros');

  console.log(JSON.stringify({
    passed,
    scope: 'ubicación del almacén privado, permisos 0700, escritura idempotente y pendientes huérfanos; ficticio',
    activation: 'none'
  }));
} finally {
  fs.rmSync(tmp, {recursive: true, force: true});
}
