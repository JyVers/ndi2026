import { createCard } from './card.js';
import { CARDS_PER_PACK } from '../config.js';

export function createBooster({
  main, section, title, hint, pack, table, revealButton, replayButton,
  template, reducedMotion, setStatus, onReplay,
}) {
  let selectedCards = [];
  let cardComponents = [];
  let revealed = 0;
  let topCard = 20;
  let openingTimer;

  function onReveal(card) {
    revealed++;
    setStatus(`${revealed}/${CARDS_PER_PACK} cartes révélées — ${card.title} (${card.rarety})`);
    if (revealed === CARDS_PER_PACK) {
      revealButton.hidden = true;
      replayButton.hidden = false;
    }
  }

  function showCards() {
    pack.hidden = true;
    hint.textContent = 'CLIQUEZ POUR RÉVÉLER · GLISSEZ POUR DÉPLACER · SURVOLEZ POUR EXPLORER';
    main.classList.add('show-cards');
    cardComponents = selectedCards.map((card, index) => createCard(card, index, {
      table,
      template,
      reducedMotion,
      onReveal,
      bringToFront(button) {
        button.style.zIndex = ++topCard;
      },
    }));
    table.replaceChildren(...cardComponents.map(card => card.element));
    table.hidden = false;
    revealButton.hidden = false;
    setStatus(`Pack ouvert ! ${CARDS_PER_PACK} cartes à découvrir.`);
    cardComponents[0].element.focus();
  }

  function show(year, cards) {
    window.clearTimeout(openingTimer);
    selectedCards = cards;
    cardComponents = [];
    revealed = 0;
    topCard = 20;
    title.textContent = `PACK TEMPOREL • ${year}`;
    hint.textContent = `OUVREZ LE PACK POUR DÉCOUVRIR VOS ${CARDS_PER_PACK} CARTES.`;
    pack.hidden = false;
    pack.disabled = false;
    pack.classList.remove('opening');
    table.replaceChildren();
    table.hidden = true;
    revealButton.hidden = true;
    replayButton.hidden = true;
    section.hidden = false;
    setStatus(`Année ${year} sélectionnée. Votre pack de ${CARDS_PER_PACK} cartes est prêt !`);
    pack.focus();
  }

  pack.addEventListener('click', () => {
    pack.disabled = true;
    pack.classList.add('opening');
    setStatus('Ouverture du pack…');
    openingTimer = window.setTimeout(showCards, reducedMotion.matches ? 0 : 750);
  });

  revealButton.addEventListener('click', () => {
    cardComponents.find(card => !card.element.classList.contains('revealed'))?.element.click();
  });

  replayButton.addEventListener('click', () => {
    window.clearTimeout(openingTimer);
    section.hidden = true;
    main.classList.remove('show-cards');
    table.replaceChildren();
    cardComponents = [];
    selectedCards = [];
    onReplay();
  });

  return { show };
}
