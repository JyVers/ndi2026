// Pingu et les souvenirs du futur — un jeu de plateforme dont le décor est
// fait d'éléments HTML : <hr> (sol), <h3>, <p>, <li> (escalier), <button>
// (ressort), <summary> (bloc à cogner), <blockquote> (passerelle),
// <form> (porte temporelle) et <a> (sortie).
(function () {
  "use strict";
  var stage = document.getElementById("stage");
  if (!stage) return;
  var pingu = document.getElementById("pingu");
  var statusEl = document.getElementById("jeu-statut");
  var startBtn = document.getElementById("jeu-start");
  var passerelle = document.getElementById("passerelle");
  var archive = document.getElementById("archive");
  var porte = document.getElementById("porte");
  var porteInput = document.getElementById("porte-code");
  var sortie = stage.querySelector("[data-exit]");
  var ressort = stage.querySelector("[data-spring]");

  var W = 34, H = 40, STAGE_W = 900, STAGE_H = 460;
  var SPEED = 3.6, GRAVITY = 0.55, JUMP = -11.2, SPRING = -18.5, MAX_FALL = 12;
  var LIFE = 75000; // un souvenir s'efface en 75 s
  var NEEDED = 3;

  var keys = {};
  var st, solids = [], souvenirs = [], running = false, visible = true, raf = 0, last = 0;
  var fadeClock = 0;

  pingu.style.left = "0";
  pingu.style.top = "0";

  function say(msg) {
    if (statusEl.textContent !== msg) statusEl.textContent = msg;
  }

  function relRect(el) {
    var r = el.getBoundingClientRect(), s = stage.getBoundingClientRect();
    return { x: r.left - s.left, y: r.top - s.top, w: r.width, h: r.height };
  }

  // Sobriété : les rectangles sont calculés une fois, puis seulement quand le
  // décor change (porte ouverte, passerelle, archive), jamais à chaque image.
  function computeSolids() {
    solids = [];
    stage.querySelectorAll("[data-solid]").forEach(function (el) {
      if (el.hidden || el.closest("[hidden]")) return;
      var r = relRect(el);
      if (r.w && r.h) { r.el = el; solids.push(r); }
    });
    if (!porte.classList.contains("ouverte")) {
      var g = relRect(porte); g.el = porte; solids.push(g);
    }
    souvenirs.forEach(function (s) {
      var r = relRect(s.el);
      s.r = r.w ? r : null;
    });
  }

  function overlap(a, b) {
    return a.x < b.x + b.w && a.x + W > b.x && a.y < b.y + b.h && a.y + H > b.y;
  }

  function reset() {
    passerelle.hidden = true;
    archive.open = false;
    porte.classList.remove("ouverte");
    porteInput.value = "";
    ressort.classList.remove("presse");
    souvenirs = [];
    stage.querySelectorAll("[data-souvenir]").forEach(function (el) {
      el.classList.remove("sauve", "perdu");
      el.style.opacity = "1";
      souvenirs.push({ el: el, titre: el.dataset.titre, state: "vivant", r: null });
    });
    st = { x: 20, y: 400, vx: 0, vy: 0, ground: false, saved: [], elapsed: 0, exitMsg: false, won: false };
    computeSolids();
    draw();
  }

  function draw() {
    pingu.style.transform = "translate(" + st.x.toFixed(1) + "px," + st.y.toFixed(1) + "px)";
  }

  function deployPasserelle() {
    if (!passerelle.hidden) return;
    passerelle.hidden = false;
    computeSolids();
    say("Le bouton a déployé la passerelle <blockquote> de 2042 !");
  }

  function step(now) {
    raf = 0;
    if (!running || !visible) return;
    var dt = Math.min(32, now - (last || now)) / 16.667;
    last = now;
    st.elapsed += dt * 16.667;

    // Déplacement horizontal
    var dir = (keys.right ? 1 : 0) - (keys.left ? 1 : 0);
    st.vx = dir * SPEED;
    if (dir) pingu.classList.toggle("gauche", dir < 0);
    st.x += st.vx * dt;
    st.x = Math.max(0, Math.min(STAGE_W - W, st.x));
    for (var i = 0; i < solids.length; i++) {
      var s = solids[i];
      if (overlap(st, s)) {
        if (st.vx > 0) st.x = s.x - W; else if (st.vx < 0) st.x = s.x + s.w;
      }
    }

    // Saut et gravité
    if (keys.jump && st.ground) { st.vy = JUMP; st.ground = false; }
    st.vy = Math.min(MAX_FALL, st.vy + GRAVITY * dt);
    st.y += st.vy * dt;
    st.ground = false;
    for (var j = 0; j < solids.length; j++) {
      var p = solids[j];
      if (!overlap(st, p)) continue;
      if (st.vy > 0) {
        st.y = p.y - H; st.vy = 0; st.ground = true;
        if (p.el === ressort) {
          st.vy = SPRING; st.ground = false;
          ressort.classList.add("presse");
          setTimeout(function () { ressort.classList.remove("presse"); }, 180);
          deployPasserelle();
        }
      } else if (st.vy < 0) {
        st.y = p.y + p.h; st.vy = 0;
        if (p.el.tagName === "SUMMARY") {
          archive.open = !archive.open;
          computeSolids();
          say(archive.open ? "Coup de tête ! L'archive <details> s'ouvre : un souvenir de 2033 apparaît."
                           : "L'archive se referme.");
        }
      }
    }
    if (st.y > STAGE_H) { st.x = 20; st.y = 400; st.vy = 0; say("Pingu est tombé dans le vide temporel… retour au Hall 2006."); }

    // Souvenirs : ramassage et effacement progressif
    var tFade = st.elapsed - fadeClock > 250;
    if (tFade) fadeClock = st.elapsed;
    var alive = 0;
    souvenirs.forEach(function (sv) {
      if (sv.state !== "vivant") return;
      var left = 1 - st.elapsed / LIFE;
      if (left <= 0) {
        sv.state = "perdu"; sv.el.classList.add("perdu");
        say("Le souvenir « " + sv.titre + " » s'est effacé…");
        return;
      }
      alive++;
      if (tFade) sv.el.style.opacity = (0.25 + 0.75 * left).toFixed(2);
      if (sv.r && overlap(st, sv.r)) {
        sv.state = "sauve"; sv.el.classList.add("sauve"); alive--;
        st.saved.push(sv.titre);
        say("Souvenir sauvé : « " + sv.titre + " » (" + st.saved.length + "/" + souvenirs.length + ")");
      }
    });

    // Sortie
    var ex = relRect(sortie);
    if (overlap(st, ex)) {
      if (st.saved.length >= NEEDED) return win();
      if (!st.exitMsg) { st.exitMsg = true; say("Il faut sauver au moins " + NEEDED + " souvenirs avant de sortir !"); }
    } else st.exitMsg = false;

    if (!alive && st.saved.length < NEEDED) return lose();

    draw();
    raf = requestAnimationFrame(step);
  }

  function win() {
    running = false; st.won = true; draw();
    startBtn.textContent = "Rejouer";
    say("Bravo ! Pingu a ramené " + st.saved.length + " souvenir(s) en 2046 : " + st.saved.join(", ") +
        ". Retrouvez-les dans les salles du musée.");
  }

  function lose() {
    running = false; st.won = true; draw();
    startBtn.textContent = "Recommencer";
    say("Trop tard : les souvenirs se sont effacés. Mais ils sont tous exposés dans les salles !");
  }

  function start() {
    reset();
    running = true; last = 0;
    startBtn.textContent = "Recommencer";
    say("C'est parti ! Sauvez au moins " + NEEDED + " souvenirs, puis trouvez le code de la porte.");
    stage.focus({ preventScroll: true });
    if (!raf) raf = requestAnimationFrame(step);
  }

  function resume() {
    if (running && visible && !raf) { last = 0; raf = requestAnimationFrame(step); }
  }

  // Clavier
  var MAP = { ArrowLeft: "left", KeyA: "left", KeyQ: "left", ArrowRight: "right", KeyD: "right",
              ArrowUp: "jump", Space: "jump", KeyW: "jump", KeyZ: "jump" };
  function typing(t) { return t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA"); }
  document.addEventListener("keydown", function (ev) {
    if (!running || typing(ev.target)) return;
    if (ev.code === "Escape") { running = false; say("Pause. Appuyez sur « Recommencer » ou cliquez sur la zone pour reprendre."); return; }
    var k = MAP[ev.code];
    if (k && (document.activeElement === stage || stage.contains(document.activeElement))) {
      keys[k] = true; ev.preventDefault();
    }
  });
  document.addEventListener("keyup", function (ev) { var k = MAP[ev.code]; if (k) keys[k] = false; });
  stage.addEventListener("click", function (ev) {
    if (ev.target === stage && st && !running && !st.won && st.elapsed) { running = true; stage.focus(); resume(); say("Reprise !"); }
  });

  // Boutons tactiles (ce sont aussi des éléments HTML de gameplay)
  document.querySelectorAll(".jeu-commandes [data-key]").forEach(function (b) {
    var k = b.dataset.key;
    var on = function (e) { e.preventDefault(); keys[k] = true; };
    var off = function () { keys[k] = false; stage.focus({ preventScroll: true }); };
    b.addEventListener("pointerdown", on);
    b.addEventListener("pointerup", off);
    b.addEventListener("pointerleave", off);
    b.addEventListener("click", function () { if (k === "jump") { keys.jump = true; setTimeout(off, 120); } });
  });

  startBtn.addEventListener("click", start);

  // Le <button> ressort marche aussi quand on clique dessus
  ressort.addEventListener("click", deployPasserelle);

  // Le <form> porte : il faut le remplir pour l'ouvrir
  porte.addEventListener("submit", function (ev) {
    ev.preventDefault();
    if (porteInput.value.trim() === "2046") {
      porte.classList.add("ouverte");
      computeSolids();
      say("La porte temporelle <form> s'ouvre ! Direction la sortie 2046.");
      stage.focus({ preventScroll: true });
    } else {
      say("Code incorrect. Indice : l'année où se trouve le musée.");
    }
  });
  porte.addEventListener("transitionend", computeSolids);
  archive.addEventListener("toggle", computeSolids);

  // Sobriété : pause quand l'onglet est caché ou le jeu hors de l'écran
  document.addEventListener("visibilitychange", function () { visible = !document.hidden; resume(); });
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (en) { visible = en[0].isIntersecting && !document.hidden; resume(); })
      .observe(stage);
  }
  window.addEventListener("resize", function () { if (st) computeSolids(); });

  reset();
})();
