import { CARDS_PER_PACK } from '../config.js';
import { getCardImageUrl } from '../services/card-catalog.js';

function attachInteractions(button, { table, reducedMotion, bringToFront, reveal }) {
  let drag = null;
  let dx = 0;
  let dy = 0;
  let suppressClick = false;

  function resetTilt() {
    button.style.setProperty('--rx', '0deg');
    button.style.setProperty('--ry', '0deg');
  }

  button.addEventListener('dragstart', event => event.preventDefault());
  button.addEventListener('pointerdown', event => {
    // Keep touch scrolling available; mouse and pen can arrange the cards.
    if (event.button !== 0 || event.pointerType === 'touch') return;
    suppressClick = false;
    drag = { x: event.clientX, y: event.clientY, dx, dy, moved: false };
    bringToFront(button);
  });

  button.addEventListener('pointermove', event => {
    if (drag) {
      const moveX = event.clientX - drag.x;
      const moveY = event.clientY - drag.y;
      if (!drag.moved && Math.hypot(moveX, moveY) < 6) return;
      drag.moved = true;
      button.setPointerCapture(event.pointerId);
      button.classList.add('dragging');
      resetTilt();

      const maxX = Math.max(0, table.clientWidth - button.offsetWidth);
      const maxY = Math.max(0, table.clientHeight - button.offsetHeight);
      dx = Math.max(-button.offsetLeft, Math.min(maxX - button.offsetLeft, drag.dx + moveX));
      dy = Math.max(-button.offsetTop, Math.min(maxY - button.offsetTop, drag.dy + moveY));
      button.style.setProperty('--dx', `${dx}px`);
      button.style.setProperty('--dy', `${dy}px`);
      return;
    }

    if (reducedMotion.matches || event.pointerType === 'touch') return;
    const rect = button.getBoundingClientRect();
    const px = (event.clientX - rect.left) / rect.width - 0.5;
    const py = (event.clientY - rect.top) / rect.height - 0.5;
    button.style.setProperty('--rx', `${-py * 16}deg`);
    button.style.setProperty('--ry', `${px * 20}deg`);
    button.style.setProperty('--shine', `${(px + 0.5) * 100}%`);
  });

  function endDrag(event) {
    if (!drag) return;
    suppressClick = drag.moved;
    drag = null;
    button.classList.remove('dragging');
    if (button.hasPointerCapture(event.pointerId)) {
      button.releasePointerCapture(event.pointerId);
    }
  }

  button.addEventListener('pointerup', endDrag);
  button.addEventListener('pointercancel', endDrag);
  button.addEventListener('lostpointercapture', endDrag);
  button.addEventListener('pointerleave', () => {
    if (drag && !drag.moved) drag = null;
    resetTilt();
  });
  button.addEventListener('click', event => {
    if (suppressClick && event.detail !== 0) {
      suppressClick = false;
      return;
    }
    suppressClick = false;
    bringToFront(button);
    reveal();
  });
}

export function createCard(card, index, options) {
  const button = document.createElement('button');
  const content = options.template.content.cloneNode(true);
  button.type = 'button';
  button.className = 'card';
  button.dataset.rarity = card.rarety;
  button.style.setProperty('--index', index);
  button.style.setProperty('--left', `${index * 20 + 1}%`);
  button.style.setProperty('--top', `${[55, 25, 10, 25, 55][index]}px`);
  button.style.setProperty('--angle', `${[-9, -4, 0, 4, 9][index]}deg`);
  button.style.setProperty('--mobile-left', `${index === 4 ? 29 : index % 2 === 0 ? 4 : 54}%`);
  button.style.setProperty('--mobile-top', `${Math.floor(index / 2) * 33 + 2}%`);
  button.setAttribute('aria-label', `Révéler la carte ${index + 1} sur ${CARDS_PER_PACK}`);

  const image = content.querySelector('img');
  image.src = getCardImageUrl(card.filename);
  image.alt = `${card.title} — ${card.rarety} — ${card.id}`;
  button.append(content);

  function reveal() {
    if (button.classList.contains('revealed')) return;
    button.classList.add('revealed');
    button.setAttribute('aria-label', `${card.title} — ${card.rarety}, ${card.year}`);
    button.querySelector('.card-front').removeAttribute('aria-hidden');
    options.onReveal(card);
  }

  attachInteractions(button, { ...options, reveal });
  button.addEventListener('animationend', event => {
    if (event.animationName === 'deal') button.style.animation = 'none';
  });

  return { element: button, reveal };
}
