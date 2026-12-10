import {ownBrainPrompt} from './own-brain.js';

const lang = document.documentElement.lang === 'en' ? 'en' : 'es';
const guideUrl = new URL('/export-guide.txt', location.origin).href;

const movePrompt = lang === 'en'
  ? 'Prepare a private copy of all my exportable information that you may legitimately access: memories, personal instructions, tasks and routines. Respect my exclusions and your platform limits; state the sources covered and what is missing. Return a private downloadable JSON file here, with handling instructions for me in English. Keep my original data unchanged in its original language. Do not import, activate anything or turn off the source. Before substantial work, give me an honest initial duration range; report real stage progress and any revised estimate or blocker during creation. Read these instructions: ' + guideUrl
  : 'Prepare a private copy of all my exportable information that you may legitimately access: memories, personal instructions, tasks and routines. Respect my exclusions and your platform limits; state the sources covered and what is missing. Return a private downloadable JSON file here, with handling instructions for me in Spanish. Keep my original data unchanged in its original language. Do not import, activate anything or turn off the source. Before substantial work, give me an honest initial duration range; report real stage progress and any revised estimate or blocker during creation. Read these instructions: ' + guideUrl;

const copy = lang === 'en' ? {
  save: {
    title: 'Copy this message and paste it into your current AI',
    desc: 'It asks your assistant to check what it remembers about you and suggest a safe, private place to save an organized copy (like a folder on your computer or Google Drive). It will ask you before saving anything.',
    prompt: () => ownBrainPrompt('en', 'undecided'),
    nextHref: '/own-brain-en.html',
    nextLabel: 'Customize storage options →'
  },
  move: {
    title: 'Copy this message and paste it into the AI you are leaving',
    desc: 'It asks your current assistant to prepare a single private file with your memories, preferences and tasks. Nothing is deleted or turned off. Then you can review that file here before giving it to your new AI.',
    prompt: () => movePrompt,
    nextHref: '/copy-en.html',
    nextLabel: 'I already have my file: open it →'
  },
  read: {
    title: 'Explore what your AI knows about you',
    desc: 'If you already have a Portable Brain file, you can open it right here in your browser — completely offline and private — or try our fictional example first to see how it works.',
    prompt: () => movePrompt,
    nextHref: '/consult-en.html',
    nextLabel: 'Open the explorer (includes example) →'
  },
  copied: 'Copied! Now paste it into your AI chat and send it. Nothing was sent from this page.',
  fallback: 'Automatic copy was not available. Select and copy the text below.'
} : {
  save: {
    title: 'Copia este mensaje y pégalo en tu IA actual',
    desc: 'Le pide a tu asistente que revise qué recuerda sobre ti y te proponga un lugar privado donde guardar una copia ordenada (por ejemplo en tu ordenador o Google Drive). Siempre te preguntará antes de guardar nada.',
    prompt: () => ownBrainPrompt('es', 'undecided'),
    nextHref: '/own-brain.html',
    nextLabel: 'Elegir dónde guardarlo en detalle →'
  },
  move: {
    title: 'Copia este mensaje y pégalo en la IA de la que te vas',
    desc: 'Le pide a tu asistente actual que prepare un archivo privado con tus recuerdos, preferencias y tareas. No borra ni apaga nada. Después podrás revisar ese archivo aquí antes de pasárselo a tu nueva IA.',
    prompt: () => movePrompt,
    nextHref: '/copy.html',
    nextLabel: 'Ya tengo mi archivo: abrirlo aquí →'
  },
  read: {
    title: 'Explora qué sabe tu IA sobre ti',
    desc: 'Si ya tienes un archivo de Portable Brain, puedes abrirlo aquí mismo en tu navegador — de forma 100 % privada — o probar primero con un ejemplo ficticio para ver cómo funciona.',
    prompt: () => movePrompt,
    nextHref: '/consult.html',
    nextLabel: 'Abrir el explorador (incluye ejemplo) →'
  },
  copied: '¡Copiado! Ahora pégalo en el chat de tu IA y envíalo. Esta página no ha enviado nada.',
  fallback: 'No se pudo copiar automáticamente. Selecciona y copia el texto de abajo.'
};

const buttons = [...document.querySelectorAll('.goal-btn')];
const titleEl = document.getElementById('step2-title');
const descEl = document.getElementById('step2-desc');
const copyBtn = document.getElementById('easy-copy');
const nextLink = document.getElementById('easy-next');
const statusEl = document.getElementById('easy-status');
const textEl = document.getElementById('easy-prompt');
const manualEl = document.getElementById('easy-manual');

let current = 'move';

function render(mode) {
  current = mode;
  const item = copy[mode];
  buttons.forEach(btn => btn.setAttribute('aria-pressed', String(btn.dataset.goal === mode)));
  titleEl.textContent = item.title;
  descEl.textContent = item.desc;
  textEl.value = item.prompt();
  nextLink.href = item.nextHref;
  nextLink.textContent = item.nextLabel;
  statusEl.textContent = '';
  copyBtn.hidden = mode === 'read';
}

buttons.forEach(btn => btn.addEventListener('click', () => render(btn.dataset.goal)));

copyBtn.addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(textEl.value);
    statusEl.textContent = copy.copied;
  } catch {
    manualEl.open = true;
    textEl.focus();
    textEl.select();
    statusEl.textContent = copy.fallback;
  }
});

render('move');
