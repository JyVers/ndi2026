"""Persistance JSON minimale, thread-safe.

Sobriété (GreenSkill) : les écritures disque sont regroupées. Une mutation
marque la base « sale » ; un thread l'écrit au plus une fois toutes les
5 secondes, au lieu d'écrire le fichier à chaque visite.
"""
import json
import os
import threading
import time

from . import config

_lock = threading.RLock()
_dirty = False
_db = {
    "stats": {"jours": {}, "clients": {"web": 0, "terminal": 0}, "recentes": []},
    "coeurs": {},
    "quiz": {},
    "demandes": {},
}


def load():
    global _db
    if os.path.exists(config.DATA_FILE):
        with open(config.DATA_FILE, encoding="utf-8") as f:
            data = json.load(f)
        for k, v in _db.items():
            data.setdefault(k, v)
        _db = data


def _write():
    os.makedirs(os.path.dirname(config.DATA_FILE), exist_ok=True)
    tmp = config.DATA_FILE + ".tmp"
    with _lock:
        payload = json.dumps(_db, ensure_ascii=False, separators=(",", ":"))
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(payload)
    os.replace(tmp, config.DATA_FILE)


def flush():
    global _dirty
    if _dirty:
        _dirty = False
        _write()


def _flusher():
    while True:
        time.sleep(5)
        flush()


def start_background_flush():
    threading.Thread(target=_flusher, daemon=True).start()


class transaction:
    """with transaction() as db: ... -> verrouille et marque la base modifiée."""

    def __enter__(self):
        _lock.acquire()
        return _db

    def __exit__(self, *exc):
        global _dirty
        _dirty = True
        _lock.release()


def read():
    """Accès en lecture (sous verrou court) : renvoie la base elle-même."""
    with _lock:
        return _db
