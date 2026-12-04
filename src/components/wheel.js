import { FIRST_YEAR, YEAR_COUNT } from '../config.js';

const TAU = Math.PI * 2;
const STEP = TAU / YEAR_COUNT;

export function createWheel(canvas, reducedMotion) {
  const context = canvas.getContext('2d');
  let angle = 0;
  let spinning = false;

  function draw() {
    const x = context;
    x.clearRect(0, 0, 480, 480);
    x.save();
    x.translate(240, 240);
    x.fillStyle = '#0c1e19';
    x.beginPath();
    x.arc(0, 0, 221, 0, TAU);
    x.fill();
    x.strokeStyle = '#83be65';
    x.lineWidth = 2;
    x.stroke();

    for (let index = 0; index < YEAR_COUNT; index++) {
      const start = angle + index * STEP - Math.PI / 2 - STEP / 2;
      x.beginPath();
      x.moveTo(0, 0);
      x.arc(0, 0, 209, start, start + STEP);
      x.closePath();
      x.fillStyle = index % 2 ? '#203c31' : '#142a23';
      x.fill();
      x.strokeStyle = '#507c43';
      x.lineWidth = 1;
      x.stroke();
      x.save();
      x.rotate(start + STEP / 2);
      x.fillStyle = '#d9f4b0';
      x.font = 'bold 14px monospace';
      x.textAlign = 'right';
      x.textBaseline = 'middle';
      x.fillText(FIRST_YEAR + index, 195, 0);
      x.restore();
    }

    for (let index = 0; index < YEAR_COUNT; index++) {
      const tick = angle + index * STEP;
      x.fillStyle = '#83be65';
      x.fillRect(
        Math.round(Math.cos(tick) * 215) - 2,
        Math.round(Math.sin(tick) * 215) - 2,
        4,
        4,
      );
    }

    x.beginPath();
    x.arc(0, 0, 66, 0, TAU);
    x.fillStyle = '#0d241c';
    x.fill();
    x.strokeStyle = '#83be65';
    x.lineWidth = 3;
    x.stroke();
    x.fillStyle = '#d9f4b0';
    x.fillRect(-21, -32, 42, 5);
    x.fillRect(-21, 27, 42, 5);
    for (let index = 0; index < 8; index++) {
      x.fillRect(-20 + index * 2, -25 + index * 3, 3, 3);
      x.fillRect(17 - index * 2, -25 + index * 3, 3, 3);
      x.fillRect(-6 - index * 2, 3 + index * 3, 3, 3);
      x.fillRect(3 + index * 2, 3 + index * 3, 3, 3);
    }
    x.fillRect(-4, -3, 8, 7);
    x.fillRect(-10, 19, 20, 5);
    x.restore();

    x.fillStyle = '#d9f4b0';
    x.beginPath();
    x.moveTo(225, 5);
    x.lineTo(255, 5);
    x.lineTo(240, 32);
    x.closePath();
    x.fill();
  }

  function spin() {
    if (spinning) throw new Error('The wheel is already spinning');
    spinning = true;
    const pick = Math.floor(Math.random() * YEAR_COUNT);
    const start = angle;
    const target = -pick * STEP;
    const delta = ((target - start) % TAU + TAU) % TAU + TAU * 6;
    const startedAt = performance.now();
    const duration = reducedMotion.matches ? 1 : 4600;

    return new Promise(resolve => {
      function frame(now) {
        const progress = Math.min(1, (now - startedAt) / duration);
        angle = start + delta * (1 - Math.pow(1 - progress, 4));
        draw();
        if (progress < 1) {
          requestAnimationFrame(frame);
        } else {
          angle = target;
          draw();
          spinning = false;
          resolve(FIRST_YEAR + pick);
        }
      }
      requestAnimationFrame(frame);
    });
  }

  draw();
  return { spin };
}
