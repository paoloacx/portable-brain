/* Zero-dependency standard ZIP packager (Store method 0, UTF-8 filenames, IEEE CRC-32).
 * Runs 100% locally in the browser; opens natively on macOS, Windows, iOS and Android. */

const CRC_TABLE = new Uint32Array(256);
for (let i = 0; i < 256; i++) {
  let c = i;
  for (let k = 0; k < 8; k++) c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
  CRC_TABLE[i] = c >>> 0;
}

function crc32(bytes) {
  let c = 0xffffffff;
  for (let i = 0; i < bytes.length; i++) c = CRC_TABLE[(c ^ bytes[i]) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

function dosDateTime(date) {
  const year = Math.max(1980, date.getFullYear());
  const dosTime = ((date.getHours() & 0x1f) << 11) | ((date.getMinutes() & 0x3f) << 5) | ((date.getSeconds() >> 1) & 0x1f);
  const dosDate = (((year - 1980) & 0x7f) << 9) | (((date.getMonth() + 1) & 0x0f) << 5) | (date.getDate() & 0x1f);
  return {dosTime, dosDate};
}

export function createZipBytes(entries, now = new Date()) {
  const enc = new TextEncoder();
  const {dosTime, dosDate} = dosDateTime(now);
  const localParts = [];
  const centralParts = [];
  let offset = 0;

  for (const entry of entries) {
    const nameBytes = enc.encode(entry.name);
    const data = entry.content instanceof Uint8Array ? entry.content : enc.encode(String(entry.content));
    const crc = crc32(data);

    const local = new Uint8Array(30 + nameBytes.length);
    const lv = new DataView(local.buffer);
    lv.setUint32(0, 0x04034b50, true);
    lv.setUint16(4, 20, true);
    lv.setUint16(6, 0x0800, true); // UTF-8 filename flag
    lv.setUint16(8, 0, true); // Store (uncompressed)
    lv.setUint16(10, dosTime, true);
    lv.setUint16(12, dosDate, true);
    lv.setUint32(14, crc, true);
    lv.setUint32(18, data.length, true);
    lv.setUint32(22, data.length, true);
    lv.setUint16(26, nameBytes.length, true);
    lv.setUint16(28, 0, true);
    local.set(nameBytes, 30);

    const central = new Uint8Array(46 + nameBytes.length);
    const cv = new DataView(central.buffer);
    cv.setUint32(0, 0x02014b50, true);
    cv.setUint16(4, 20, true);
    cv.setUint16(6, 20, true);
    cv.setUint16(8, 0x0800, true);
    cv.setUint16(10, 0, true);
    cv.setUint16(12, dosTime, true);
    cv.setUint16(14, dosDate, true);
    cv.setUint32(16, crc, true);
    cv.setUint32(20, data.length, true);
    cv.setUint32(24, data.length, true);
    cv.setUint16(28, nameBytes.length, true);
    cv.setUint16(30, 0, true);
    cv.setUint16(32, 0, true);
    cv.setUint16(34, 0, true);
    cv.setUint16(36, 0, true);
    cv.setUint32(38, 0, true);
    cv.setUint32(42, offset, true);
    central.set(nameBytes, 46);

    localParts.push(local, data);
    centralParts.push(central);
    offset += local.length + data.length;
  }

  const centralSize = centralParts.reduce((s, p) => s + p.length, 0);
  const eocd = new Uint8Array(22);
  const ev = new DataView(eocd.buffer);
  ev.setUint32(0, 0x06054b50, true);
  ev.setUint16(4, 0, true);
  ev.setUint16(6, 0, true);
  ev.setUint16(8, entries.length, true);
  ev.setUint16(10, entries.length, true);
  ev.setUint32(12, centralSize, true);
  ev.setUint32(16, offset, true);
  ev.setUint16(20, 0, true);

  const total = offset + centralSize + eocd.length;
  const out = new Uint8Array(total);
  let pos = 0;
  for (const part of [...localParts, ...centralParts, eocd]) {
    out.set(part, pos);
    pos += part.length;
  }
  return out;
}

export function buildReadableSummary(pkg, lang = 'es') {
  const en = lang === 'en';
  const lines = [
    en ? '# My Portable Brain — Readable Summary' : '# Mi Cerebro Portable — Resumen legible',
    '',
    (en ? '- **Package ID:** ' : '- **Identificador:** ') + (pkg.package_id || '—'),
    (en ? '- **Date:** ' : '- **Fecha:** ') + (pkg.exported_at || '—'),
    (en ? '- **Declared source:** ' : '- **Origen declarado:** ') + (pkg.source?.label || '—'),
    '',
    en
      ? '> This file is a human-readable copy of your Portable Brain JSON. Nothing is activated automatically.'
      : '> Este archivo es una copia legible para personas de tu paquete Portable Brain. Nada se activa automáticamente.',
    ''
  ];

  const addContext = (title, items) => {
    lines.push('## ' + title + ' (' + (items?.length || 0) + ')', '');
    if (!items || !items.length) {
      lines.push(en ? '_None included._' : '_Ninguno incluido._', '');
      return;
    }
    for (const item of items) {
      const date = item.recorded_at ? ' · ' + item.recorded_at.slice(0, 10) : '';
      lines.push(`- **[${item.id}]** (${item.privacy}${date}): ${item.text}`);
    }
    lines.push('');
  };

  addContext(en ? 'Memories' : 'Recuerdos', pkg.memories);
  addContext(en ? 'Personal instructions' : 'Instrucciones personales', pkg.instructions);

  lines.push('## ' + (en ? 'Tasks and routines' : 'Tareas y rutinas') + ' (' + (pkg.works?.length || 0) + ')', '');
  if (!pkg.works || !pkg.works.length) {
    lines.push(en ? '_None included._' : '_Ninguna incluida._', '');
  } else {
    for (const w of pkg.works) {
      const st = w.source_snapshot?.status || 'unknown';
      lines.push(`### ${w.title} (\`${w.id}\`)`);
      lines.push((en ? '- **Declared state:** ' : '- **Estado declarado:** ') + st);
      if (w.action?.description) lines.push((en ? '- **What it does:** ' : '- **Qué hace:** ') + w.action.description);
      if (w.trigger?.kind === 'time') {
        lines.push((en ? '- **Schedule:** ' : '- **Horario:** ') + w.trigger.dtstart + ' (' + w.trigger.timezone + (w.trigger.rrule ? ', ' + w.trigger.rrule : '') + ')');
      } else if (w.trigger?.kind === 'event') {
        lines.push((en ? '- **Condition:** ' : '- **Condición:** ') + w.trigger.condition);
      } else if (w.trigger?.kind === 'unknown') {
        lines.push((en ? '- **Trigger:** unknown — ' : '- **Disparador:** desconocido — ') + w.trigger.reason);
      }
      lines.push('');
    }
  }

  if (pkg.omissions?.length) {
    lines.push('## ' + (en ? 'Declared limits and omissions' : 'Límites y omisiones declaradas'), '');
    for (const o of pkg.omissions) lines.push('- ' + o);
    lines.push('');
  }
  return lines.join('\n');
}

export function buildBrainBundle(pkg, {lang = 'es', jsonText, receiverGuide = ''} = {}) {
  const en = lang === 'en';
  const date = new Date().toISOString().slice(0, 10);
  const folder = (en ? 'my-portable-brain-' : 'mi-cerebro-portable-') + date;
  const rawJson = jsonText || (JSON.stringify(pkg, null, 2) + '\n');
  const readme = en
    ? [
        'MY PORTABLE BRAIN — ORGANIZED COPY',
        '==================================',
        '',
        'What is inside this folder:',
        '1. portable-brain.json  -> The exact structured file to attach to any AI assistant or open at https://portablebrain.mirloapps.es/copy-en.html',
        '2. readable-summary.md  -> Your memories, instructions and tasks in plain text you can read in any editor forever.',
        '3. guide-for-new-ai.txt -> Instructions for a receiving AI assistant (read-only; nothing is activated automatically).',
        '',
        'Recommended way to keep it tidy:',
        '- Unzip this folder inside ONE private place you always remember (for example: Documents/PortableBrain, iCloud Drive, or Google Drive).',
        '- Keep it private. Never upload it to a public link.',
        '- Whenever you get a newer copy later, you can compare both at https://portablebrain.mirloapps.es/diff-en.html',
        ''
      ].join('\n')
    : [
        'MI CEREBRO PORTABLE — COPIA ORGANIZADA',
        '======================================',
        '',
        'Qué contiene esta carpeta:',
        '1. cerebro-portable.json -> El archivo estructurado exacto para adjuntar a cualquier asistente de IA o abrir en https://portablebrain.mirloapps.es/copy.html',
        '2. resumen-legible.md    -> Tus recuerdos, instrucciones y tareas en texto claro para leerlos con cualquier editor siempre que quieras.',
        '3. guia-para-otra-ia.txt -> Instrucciones para un asistente receptor (solo lectura; nada se activa automáticamente).',
        '',
        'Cómo guardarlo de forma ordenada:',
        '- Descomprime esta carpeta dentro de UN único lugar privado que siempre recuerdes (por ejemplo: Documentos/PortableBrain, iCloud Drive o Google Drive).',
        '- Mantenlo privado. Nunca lo compartas con un enlace público.',
        '- Cuando tengas una copia más reciente, puedes comparar ambas en https://portablebrain.mirloapps.es/diff.html',
        ''
      ].join('\n');

  const entries = [
    {name: folder + '/' + (en ? 'README-FIRST.txt' : 'LEEME-PRIMERO.txt'), content: readme},
    {name: folder + '/' + (en ? 'portable-brain.json' : 'cerebro-portable.json'), content: rawJson},
    {name: folder + '/' + (en ? 'readable-summary.md' : 'resumen-legible.md'), content: buildReadableSummary(pkg, lang)}
  ];
  const guide = receiverGuide || pkg.extensions?.['portable-brain.handoff.v1']?.for_receiving_assistant || '';
  if (guide) {
    entries.push({name: folder + '/' + (en ? 'guide-for-new-ai.txt' : 'guia-para-otra-ia.txt'), content: guide + '\n'});
  }
  const bytes = createZipBytes(entries);
  return {
    filename: folder + '.zip',
    bytes,
    blob: new Blob([bytes], {type: 'application/zip'})
  };
}
