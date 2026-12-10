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

const aiTips = lang === 'en' ? {
  general: 'Tip: Paste the message in a chat where your assistant knows you best. If it cannot attach a downloadable file, ask it to show the text block so you can save it as a .json file.',
  chatgpt: 'Tip for ChatGPT: Open a new chat (with Memory enabled in your account) and paste the message. If it gives you a download link, save it; if not, copy the JSON block it outputs.',
  claude: 'Tip for Claude: Paste the message in a conversation or inside your main Project. When handing a copy to Claude later, you can attach the .json file or upload the readable summary from your .zip bundle to a Project.',
  gemini: 'Tip for Gemini: Paste the message in your usual Gemini chat. If Gemini replies with a code block instead of a file, copy that block and save it (or paste it into the next assistant).',
  perplexity: 'Tip for Perplexity: Perplexity remembers profile details and Threads rather than a single memory file. Ask it to summarize what it can see in your profile/thread; it will list what is outside its reach.'
} : {
  general: 'Consejo: pega el mensaje en un chat donde tu IA te conozca bien. Si no puede darte un archivo descargable, pídele el bloque de texto para guardarlo como archivo .json.',
  chatgpt: 'Consejo para ChatGPT: abre un chat nuevo (con la memoria activada en tu cuenta) y pega el mensaje. Si te da un enlace de descarga, guárdalo; si no, copia el bloque JSON que te devuelva.',
  claude: 'Consejo para Claude: pega el mensaje en una conversación o en tu Proyecto principal. Al llevarle una copia después, puedes adjuntar el archivo .json o subir el resumen legible de tu paquete .zip a un Proyecto.',
  gemini: 'Consejo para Gemini: pega el mensaje en tu chat habitual de Gemini. Si responde con un bloque de texto en vez de un archivo descargable, cópialo y guárdalo (o pégalo directamente en tu nueva IA).',
  perplexity: 'Consejo para Perplexity: Perplexity guarda datos de perfil e hilos más que una memoria única. Te devolverá lo que pueda leer en tu perfil o hilo actual e indicará qué queda fuera de su alcance.'
};

const buttons = [...document.querySelectorAll('.goal-btn')];
const aiButtons = [...document.querySelectorAll('.ai-pill')];
const aiTipEl = document.getElementById('ai-tip');
const titleEl = document.getElementById('step2-title');
const descEl = document.getElementById('step2-desc');
const copyBtn = document.getElementById('easy-copy');
const nextLink = document.getElementById('easy-next');
const statusEl = document.getElementById('easy-status');
const textEl = document.getElementById('easy-prompt');
const manualEl = document.getElementById('easy-manual');

let current = 'move';

function renderAi(ai) {
  aiButtons.forEach(btn => btn.setAttribute('aria-pressed', String(btn.dataset.ai === ai)));
  if (aiTipEl) aiTipEl.textContent = aiTips[ai] || aiTips.general;
}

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
aiButtons.forEach(btn => btn.addEventListener('click', () => renderAi(btn.dataset.ai)));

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
renderAi('general');
