import {DEMO} from './copy-data.js';

const en = document.documentElement.lang === 'en';
const $ = id => document.getElementById(id);
const MAX_BYTES = 5 * 1024 * 1024;
const CATEGORIES = [
  ['memories', en ? 'Memory' : 'Recuerdo'],
  ['instructions', en ? 'Instruction' : 'Instrucción'],
  ['works', en ? 'Task / routine' : 'Tarea / rutina']
];

let oldPkg = null;
let newPkg = null;

function itemText(cat, item) {
  return cat === 'works'
    ? (item.title + (item.action?.description ? '\n' + item.action.description : ''))
    : (item.text || '');
}

function itemState(cat, item) {
  return cat === 'works' ? (item.source_snapshot?.status || 'unknown') : '';
}

function validateBasic(data) {
  if (!data || typeof data !== 'object' || Array.isArray(data)) throw new Error(en ? 'Invalid JSON object.' : 'El archivo no es un objeto JSON válido.');
  for (const [k] of CATEGORIES) {
    if (!Array.isArray(data[k])) throw new Error(en ? `Missing "${k}" list in Portable Brain file.` : `Falta la lista "${k}" en el archivo Portable Brain.`);
  }
  return data;
}

export function comparePackages(prev, next) {
  const added = [];
  const removed = [];
  const changed = [];
  let unchanged = 0;

  for (const [cat, catLabel] of CATEGORIES) {
    const prevMap = new Map((prev[cat] || []).map(x => [x.id, x]));
    const nextMap = new Map((next[cat] || []).map(x => [x.id, x]));

    for (const [id, item] of nextMap) {
      if (!prevMap.has(id)) {
        added.push({id, cat, catLabel, item, text: itemText(cat, item)});
      } else {
        const before = prevMap.get(id);
        const beforeText = itemText(cat, before);
        const afterText = itemText(cat, item);
        const notes = [];
        if (beforeText !== afterText) notes.push(en ? 'Text changed' : 'Texto modificado');
        if (before.privacy !== item.privacy) notes.push((en ? 'Privacy: ' : 'Privacidad: ') + before.privacy + ' → ' + item.privacy);
        if (cat === 'works' && itemState(cat, before) !== itemState(cat, item)) {
          notes.push((en ? 'State: ' : 'Estado: ') + itemState(cat, before) + ' → ' + itemState(cat, item));
        }
        if (notes.length) {
          changed.push({id, cat, catLabel, beforeText, afterText, notes});
        } else {
          unchanged++;
        }
      }
    }

    for (const [id, item] of prevMap) {
      if (!nextMap.has(id)) {
        removed.push({id, cat, catLabel, item, text: itemText(cat, item)});
      }
    }
  }
  return {added, changed, removed, unchanged};
}

function setStatus(msg, isError = false) {
  const el = $('diff-status');
  el.textContent = msg;
  el.classList.toggle('error', isError);
}

function makeEl(parent, tag, text, cls) {
  const el = document.createElement(tag);
  if (text !== undefined) el.textContent = text;
  if (cls) el.className = cls;
  parent.append(el);
  return el;
}

function renderDiff() {
  const root = $('diff-result');
  if (!oldPkg || !newPkg) {
    root.hidden = true;
    return;
  }
  const diff = comparePackages(oldPkg, newPkg);
  root.hidden = false;
  $('stat-added').textContent = '+' + diff.added.length;
  $('stat-changed').textContent = '~' + diff.changed.length;
  $('stat-removed').textContent = '−' + diff.removed.length;
  $('stat-same').textContent = String(diff.unchanged);

  const list = $('diff-list');
  list.replaceChildren();

  if (!diff.added.length && !diff.changed.length && !diff.removed.length) {
    makeEl(list, 'p', en ? 'Both copies have identical memories, instructions and tasks.' : 'Ambas copias tienen exactamente los mismos recuerdos, instrucciones y tareas.');
    return;
  }

  for (const item of diff.added) {
    const card = makeEl(list, 'article', undefined, 'diff-item added');
    const head = makeEl(card, 'div', undefined, 'diff-item-head');
    makeEl(head, 'span', en ? 'Added' : 'Nuevo', 'diff-badge');
    makeEl(head, 'span', item.catLabel, 'diff-badge');
    makeEl(head, 'span', item.id, 'diff-id');
    const box = makeEl(card, 'div', undefined, 'diff-box');
    makeEl(box, 'p', item.text);
  }

  for (const item of diff.changed) {
    const card = makeEl(list, 'article', undefined, 'diff-item changed');
    const head = makeEl(card, 'div', undefined, 'diff-item-head');
    makeEl(head, 'span', en ? 'Changed' : 'Modificado', 'diff-badge');
    makeEl(head, 'span', item.catLabel, 'diff-badge');
    makeEl(head, 'span', item.id, 'diff-id');
    const ul = makeEl(card, 'ul', undefined, 'diff-changes-list');
    for (const n of item.notes) makeEl(ul, 'li', n);
    const cols = makeEl(card, 'div', undefined, 'diff-cols');
    const b1 = makeEl(cols, 'div', undefined, 'diff-box');
    makeEl(b1, 'small', en ? 'Before' : 'Antes');
    makeEl(b1, 'p', item.beforeText);
    const b2 = makeEl(cols, 'div', undefined, 'diff-box');
    makeEl(b2, 'small', en ? 'After' : 'Después');
    makeEl(b2, 'p', item.afterText);
  }

  for (const item of diff.removed) {
    const card = makeEl(list, 'article', undefined, 'diff-item removed');
    const head = makeEl(card, 'div', undefined, 'diff-item-head');
    makeEl(head, 'span', en ? 'Removed' : 'Eliminado', 'diff-badge');
    makeEl(head, 'span', item.catLabel, 'diff-badge');
    makeEl(head, 'span', item.id, 'diff-id');
    const box = makeEl(card, 'div', undefined, 'diff-box');
    makeEl(box, 'p', item.text);
  }
}

async function readFileInput(file, target) {
  if (!file) return;
  try {
    if (file.size > MAX_BYTES) throw new Error(en ? 'File exceeds 5 MB.' : 'El archivo supera 5 MB.');
    const parsed = validateBasic(JSON.parse(await file.text()));
    if (target === 'old') {
      oldPkg = parsed;
      $('old-meta').textContent = file.name + ' · ' + (parsed.package_id || '');
    } else {
      newPkg = parsed;
      $('new-meta').textContent = file.name + ' · ' + (parsed.package_id || '');
    }
    setStatus(oldPkg && newPkg
      ? (en ? 'Comparison ready locally. Nothing was uploaded.' : 'Comparación lista en tu navegador. Nada se ha enviado.')
      : (en ? 'Now choose the second copy to compare.' : 'Ahora elige la segunda copia para comparar.'));
    renderDiff();
  } catch (err) {
    setStatus(err instanceof SyntaxError ? (en ? 'Invalid JSON file.' : 'El archivo no es JSON válido.') : err.message, true);
  }
}

if (typeof document !== 'undefined' && $('choose-old')) {
  $('choose-old').addEventListener('click', () => $('old-file').click());
  $('choose-new').addEventListener('click', () => $('new-file').click());
  $('old-file').addEventListener('change', e => readFileInput(e.target.files[0], 'old'));
  $('new-file').addEventListener('change', e => readFileInput(e.target.files[0], 'new'));

  $('diff-demo').addEventListener('click', () => {
    const prev = JSON.parse(JSON.stringify(DEMO));
    const next = JSON.parse(JSON.stringify(DEMO));
    next.package_id = 'context-demo-fictional-002';
    next.memories[0].text = en
      ? 'My fictional project Huerto Demo moved from ideas to prototype testing.'
      : 'Mi proyecto ficticio Huerto Demo pasó de fase de ideas a pruebas de prototipo.';
    next.memories.push({
      id: 'fictional-new-preference',
      text: en ? 'Prefer short weekly summaries on Fridays.' : 'Prefiero resúmenes semanales breves los viernes.',
      source_ref: 'fictional-profile',
      recorded_at: null,
      privacy: 'private'
    });
    next.instructions = next.instructions.slice(0, 1);
    next.works[0].source_snapshot.status = 'completed';
    oldPkg = prev;
    newPkg = next;
    $('old-meta').textContent = (en ? 'Fictional older copy' : 'Copia anterior ficticia') + ' · ' + prev.package_id;
    $('new-meta').textContent = (en ? 'Fictional newer copy' : 'Copia nueva ficticia') + ' · ' + next.package_id;
    setStatus(en ? 'Showing fictional comparison locally.' : 'Mostrando comparación ficticia en tu navegador.');
    renderDiff();
  });

  $('diff-clear').addEventListener('click', () => {
    oldPkg = null;
    newPkg = null;
    $('old-file').value = '';
    $('new-file').value = '';
    $('old-meta').textContent = '';
    $('new-meta').textContent = '';
    $('diff-list').replaceChildren();
    $('diff-result').hidden = true;
    setStatus('');
  });
}
