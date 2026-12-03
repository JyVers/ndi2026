// Musée 2046 — JS client. Aucun stockage local, aucun appel à un tiers.
(function () {
  "use strict";

  // Copier un lien
  document.addEventListener("click", function (ev) {
    var b = ev.target.closest("[data-copy]");
    if (!b) return;
    var text = b.getAttribute("data-copy");
    var done = function () {
      var old = b.textContent;
      b.textContent = "Copié !";
      setTimeout(function () { b.textContent = old; }, 1500);
    };
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, function () {});
  });

  // Partage Mastodon : on ouvre l'instance choisie par la personne.
  document.querySelectorAll("[data-share-mastodon]").forEach(function (f) {
    f.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var inst = (f.instance.value || "mastodon.social").trim()
        .replace(/^https?:\/\//, "").replace(/\/.*$/, "");
      if (!/^[a-z0-9.-]+\.[a-z]{2,}$/i.test(inst)) { f.instance.focus(); return; }
      window.open("https://" + inst + "/share?text=" + encodeURIComponent(f.dataset.text),
        "_blank", "noopener,noreferrer");
    });
  });

  // Suivi de demande en temps réel. Sobriété : interrogation toutes les 5 s,
  // uniquement quand l'onglet est visible, arrêt quand le statut est final.
  var el = document.getElementById("statut-libelle");
  if (el && el.dataset.poll) {
    var FINAL = { refusee: 1, fermee: 1 };
    var timer = null;
    var current = el.dataset.statut;
    var tick = function () {
      if (document.hidden) return;
      fetch(el.dataset.poll, { cache: "no-store" }).then(function (r) {
        return r.ok ? r.json() : null;
      }).then(function (d) {
        if (!d) return;
        if (d.statut !== current) {
          document.getElementById("statut-annonce").textContent =
            "Nouveau statut : " + d.libelle + ". La page va se recharger.";
          setTimeout(function () { location.reload(); }, 1500);
          clearInterval(timer);
        }
      }).catch(function () {});
    };
    if (!FINAL[current]) timer = setInterval(tick, 5000);
  }

  // Le jeu n'est chargé que sur la page qui le contient.
  if (document.getElementById("stage")) {
    var s = document.createElement("script");
    s.src = "/static/game.js";
    s.defer = true;
    document.body.appendChild(s);
  }
})();
