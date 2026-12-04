import { createWheel } from './components/wheel.js';
import { createBooster } from './components/booster.js';
import { createCardCatalog } from './services/card-catalog.js';
import { initChat } from './components/chat.js';

initChat();

const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const roulette = document.getElementById('roulette');
const spinButton = document.getElementById('spin');
const result = document.getElementById('result');
const status = document.getElementById('status');
const catalog = createCardCatalog();
const wheel = createWheel(document.getElementById('wheel'), reducedMotion);

function setStatus(message) {
  status.textContent = message;
}

const booster = createBooster({
  main: document.querySelector('main'),
  section: document.getElementById('booster'),
  title: document.getElementById('booster-title'),
  hint: document.getElementById('pack-hint'),
  pack: document.getElementById('pack'),
  table: document.getElementById('cards'),
  revealButton: document.getElementById('reveal'),
  replayButton: document.getElementById('again'),
  template: document.getElementById('card-template'),
  reducedMotion,
  setStatus,
  onReplay() {
    roulette.hidden = false;
    setStatus('');
    spinButton.disabled = false;
    spinButton.focus();
  },
});

spinButton.addEventListener('click', async () => {
  spinButton.disabled = true;
  setStatus('Chargement des cartes…');
  try {
    await catalog.load();
  } catch {
    setStatus('Impossible de charger les cartes. Veuillez réessayer depuis un serveur web.');
    spinButton.disabled = false;
    return;
  }

  result.textContent = '····';
  setStatus('Destination temporelle en cours…');
  const year = await wheel.spin();
  result.textContent = year;
  roulette.hidden = true;
  booster.show(year, catalog.getCardsForYear(year));

  // Preserve the public event for integrations without coupling components to it.
  document.dispatchEvent(new CustomEvent('epoch:yearSelected', { detail: { year } }));
});
