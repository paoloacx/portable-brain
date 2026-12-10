/* Local heuristic scanner for accidental secrets/PII and 1-click JSON repair prompt builder.
 * Never transmits data and never echoes matched secret values back into the DOM. */

const DNI_LETTERS = 'TRWAGMYFPDXBNJZSQVHLCKE';

function hasValidSpanishDni(text) {
  const matches = text.matchAll(/\b([XYZ]?)(\d{7,8})[-\s]?([A-Z])\b/g);
  for (const m of matches) {
    const prefix = m[1] === 'X' ? '0' : m[1] === 'Y' ? '1' : m[1] === 'Z' ? '2' : '';
    const digits = prefix + m[2];
    if (digits.length !== 8) continue;
    const expected = DNI_LETTERS[Number(digits) % 23];
    if (expected === m[3]) return true;
  }
  return false;
}

const RULES = [
  {kind: 'key', re: /\b(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{30,}|AKIA[0-9A-Z]{16}|xox[baprs]-[0-9A-Za-z-]{15,})\b/},
  {kind: 'key', re: /-----BEGIN [A-Z ]*PRIVATE KEY-----/},
  {kind: 'password', re: /(?:contraseñ?a|password|passcode|clave\s+privada|api[_\s-]?key|secret[_\s-]?key|bearer)\s*[:=]\s*\S{4,}/i},
  {kind: 'iban', re: /\b[A-Z]{2}\d{2}[\s-]?(?:\d{4}[\s-]?){3,5}\d{0,4}\b/},
  {kind: 'card', re: /\b(?:4\d{3}|5[1-5]\d{2}|3[47]\d{2}|6(?:011|5\d{2}))[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{3,4}\b/}
];

export function detectSensitiveKinds(text) {
  if (!text || typeof text !== 'string') return [];
  const found = new Set();
  for (const rule of RULES) {
    if (rule.re.test(text)) found.add(rule.kind);
  }
  if (hasValidSpanishDni(text)) found.add('id_doc');
  return [...found];
}

export function scanSensitiveItems(pkg) {
  const hits = [];
  for (const category of ['memories', 'instructions', 'works']) {
    for (const item of pkg?.[category] || []) {
      const sample = category === 'works'
        ? [item.title, item.action?.description, ...(item.constraints || [])].filter(Boolean).join('\n')
        : item.text;
      const kinds = detectSensitiveKinds(sample);
      if (kinds.length) hits.push({id: item.id, category, kinds});
    }
  }
  return hits;
}

export function kindLabel(kind, lang = 'es') {
  const es = {key: 'posible clave o token', password: 'posible contraseña', iban: 'posible IBAN', card: 'posible tarjeta', id_doc: 'posible DNI/NIE'};
  const en = {key: 'possible API key/token', password: 'possible password', iban: 'possible IBAN', card: 'possible payment card', id_doc: 'possible ID number'};
  return (lang === 'en' ? en : es)[kind] || kind;
}

export function buildRepairPrompt(errorMessage, lang = 'es') {
  const replyLang = lang === 'en' ? 'English' : 'Spanish';
  return [
    'Please repair the Portable Brain JSON file you just prepared so it validates cleanly against version 0.1.3-draft.',
    '',
    'VALIDATION ERROR REPORTED BY THE LOCAL READER:',
    String(errorMessage || 'Invalid JSON structure'),
    '',
    'RULES FOR THE REPAIR:',
    '- Read the schema: https://portablebrain.mirloapps.es/portable-brain.schema.json',
    '- Reference example: https://portablebrain.mirloapps.es/example.json',
    '- Keep my original memories, instructions, wording, language and task states unchanged.',
    '- Never invent dates (use null for unknown recorded_at/observed_at) or triggers (use {"kind":"unknown","reason":"..."}).',
    '- Keep activation_request as {"mode":"none","work_ids":[],"block_ids":[],"exclude_work_ids":[]}.',
    '- Return a single valid UTF-8 JSON file (no markdown wrappers inside the file) and explain briefly in ' + replyLang + ' what you fixed.'
  ].join('\n');
}
