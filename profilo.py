"""Profilo del modello in servizio (PIANO-AGENTE-QWEN4.md, fase 0, l'utente 10/12): il modello si legge da /props
(model_path), il profilo e' il file di profili/ col "lettore" uguale, stringa esatta. Nessun profilo o server spento =
Mancante: chi lo usa si ferma o aspetta, mai i file di un altro modello in silenzio. Percorsi relativi = dal repo."""
import json
import os
import urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))
CARTELLA = os.path.join(QUI, "profili")
CHIAVI = ("nome", "lettore", "larghezza", "stato", "via_strato", "traduzione", "stats_firma", "steering_out", "dosi", "diadi_griglia")
PERCORSI = ("traduzione", "stats_firma", "steering_out", "dosi")   # relativi al repo, o assoluti
_cache = {}


class Mancante(Exception):
    pass


def tutti():
    return sorted(f[:-5] for f in os.listdir(CARTELLA) if f.endswith(".json"))


def carica(nome):
    p = json.load(open(os.path.join(CARTELLA, nome + ".json")))
    return {k: os.path.join(QUI, v) if k in PERCORSI else v for k, v in p.items()}


def attivo(url):
    if url not in _cache:
        try:
            with urllib.request.urlopen(url + "/props", timeout=10) as f:
                mod = json.load(f).get("model_path")
        except Exception as e:
            raise Mancante(f"server {url} non risponde ({e})")
        trovati = [p for p in map(carica, tutti()) if p["lettore"] == mod]
        if not trovati:
            raise Mancante(f"nessun profilo in {CARTELLA} per il modello {mod}")
        _cache[url] = trovati[0]
    return _cache[url]
