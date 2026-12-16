# riflesso_immagini.py: 1.27.0 (l'utente 12-13/12, engrammi/PIANO-1.27-IMMAGINI.md fase 2): le immagini verso il server dell'agente
import base64
import hashlib
import io
import json
import os
import re
import threading
from pathlib import Path

import numpy as np
from PIL import Image

import riflesso_comune as C

TMP = Path("/dev/shm/agente-img")                                     # = LUX_IMG_TMP della unit del server (D5)
ARCHIVIO = Path("/data/memoria-episodica-affettiva/engrammi/lux-immagini")     # = LUX_IMG_ARCHIVIO (D6)
MARCA = "\x1eimg:"   # riga del ricordo-immagine nella risposta del Lux: MARCA + impronta dei pixel (D9)
_ALLEGATO = re.compile(r"\s*\[Image attached(?: at)?: [^\]]*\](\s*\[screenshot\])?")
_fatte = {}   # impronta del data URL arrivato -> impronta della PNG a 16 bit (i byte stanno in TMP)
_viste = {}   # impronta dei pixel di un ricordo-immagine -> data URL PNG (parti, a ogni turno)
# ponytail: _fatte ~130 byte per immagine vista, _viste ~0,5 MB per ricordo-immagine consegnato: si svuotano al riavvio


def cornice(w, h):
    """D12: lati dentro 1024x768 (orizzontale), 768x1024 (verticale), 768x768 (quadrata); mai ingrandita"""
    W, H = (1024, 768) if w > h else (768, 1024) if h > w else (768, 768)
    s = min(1.0, W / w, H / h)
    return max(1, round(w * s)), max(1, round(h * s))


def a16(im):
    """D3: 16 bit (5-6-5), ogni canale riportato a 8 bit ripetendo i bit alti (idempotente)"""
    a = np.asarray(im.convert("RGB")).astype(np.uint16)
    r = (a[..., 0] >> 3) << 3 | a[..., 0] >> 5
    g = (a[..., 1] >> 2) << 2 | a[..., 1] >> 6
    b = (a[..., 2] >> 3) << 3 | a[..., 2] >> 5
    return Image.fromarray(np.stack([r, g, b], -1).astype(np.uint8))


def _png(im):
    b = io.BytesIO()
    im.save(b, "PNG", compress_level=6)
    return b.getvalue()


def _data_url(dati):
    return "data:image/png;base64," + base64.b64encode(dati).decode()


def prepara(url):
    """data URL di un'immagine -> (data URL PNG a 16 bit nella cornice, impronta dei byte); la PNG va nell'area
    temporanea, dove il server scrive i vettori con la stessa impronta. Un URL non data: (None)"""
    if not url.startswith("data:image/"):
        return url, None
    k = hashlib.sha256(url.encode()).hexdigest()
    f = TMP / f"{_fatte.get(k, '-')}.png"
    if not f.exists():   # mai vista, o tolta dalla pulizia dell'area temporanea (fase 3): si rifa'
        im = Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[1])))
        im.draft("RGB", cornice(*im.size))   # i JPEG enormi si riducono gia' in lettura
        im = im.convert("RGB")
        if (n := cornice(*im.size)) != im.size:
            im = im.resize(n, Image.LANCZOS)
        dati = _png(a16(im))
        sha = hashlib.sha256(dati).hexdigest()
        TMP.mkdir(exist_ok=True)
        t = TMP / f"{sha}.png.{os.getpid()}.{threading.get_ident()}"   # mai un file a meta' visto da un altro
        t.write_bytes(dati)
        os.replace(t, TMP / f"{sha}.png")
        _fatte[hashlib.sha256(_data_url(dati).encode()).hexdigest()] = sha   # gia' pronta = se stessa
        _fatte[k] = sha
        return _data_url(dati), sha
    return _data_url(f.read_bytes()), _fatte[k]


def testo(content):
    """il testo di un messaggio (stringa o parti), senza l'allegato che Hermes scrive per le immagini"""
    if isinstance(content, list):
        content = "\n".join(p.get("text", "") for p in content if isinstance(p, dict) and p.get("type") == "text")
    return _ALLEGATO.sub("", content or "").strip()


def testo_chiave(content):
    """testo per l'impronta della conversazione: un messaggio fatto solo di immagine ("[utente]") prende anche l'URL
    della prima immagine, se no tutte le sessioni che cominciano con una foto sarebbero la stessa"""
    t = testo(content)
    if isinstance(content, list) and not C._HANDLE.sub(r"\2", t).strip():
        t += next(((p.get("image_url") or {}).get("url", "") for p in content
                   if isinstance(p, dict) and p.get("type") == "image_url" and isinstance(p.get("image_url"), dict)), "")
    return t


def impronte(content):
    """1.27.0 (l'utente 13/12, D16): impronte dei pixel RGB (SHA-256, come luxifer e il Lux) delle immagini di un
    messaggio; quelle non leggibili si saltano"""
    out = []
    for p in content if isinstance(content, list) else ():
        u = p.get("image_url") if isinstance(p, dict) and p.get("type") == "image_url" else None
        u = u.get("url", "") if isinstance(u, dict) else u
        if isinstance(u, str) and u.startswith("data:image/"):
            try:
                im = Image.open(io.BytesIO(base64.b64decode(u.split(",", 1)[1]))).convert("RGB")
            except Exception:
                continue
            out.append(hashlib.sha256(np.asarray(im).tobytes()).hexdigest())
    return out


# 15/12 (l'utente, PIANO-VISION-SOLO-IMMAGINE D1-D4): il testo fisso di Hermes accanto all'immagine di vision_analyze; nei
# turni dopo Hermes la rimanda come stringa col segnaposto "[screenshot]", e resta solo quello
VISTA_HERMES = "Image loaded into your context"


def normalizza(body, ricordo=lambda m, msgs: False):
    """richiesta della chat -> (richiesta con le immagini preparate, impronte delle immagini del turno: dall'ultimo
    messaggio user in poi, risultati degli strumenti compresi, tranne i ricordi: ricordo(m, msgs) -> True)"""
    d = json.loads(body)
    msgs = d.get("messages") or []
    ultimo = max((i for i, m in enumerate(msgs) if m.get("role") == "user"), default=0)
    turno, cambiata = [], False
    for i, m in enumerate(msgs):
        c = m.get("content")
        if m.get("role") == "tool" and isinstance(c, str) and c.startswith(VISTA_HERMES):   # D4: nei turni dopo
            m["content"], cambiata = "[screenshot]", True
        if m.get("role") == "tool" and isinstance(c, list) and any(isinstance(p, dict) and p.get("type") == "image_url"
                                                                    for p in c):   # D1: all'agente solo l'immagine
            solo = [p for p in c if not (isinstance(p, dict) and p.get("type") == "text"
                                         and str(p.get("text", "")).startswith(VISTA_HERMES))]
            if len(solo) != len(c):
                m["content"], cambiata = solo, True
        for p in m.get("content") if isinstance(m.get("content"), list) else ():
            if isinstance(p, dict) and p.get("type") == "image_url":
                iu = p.get("image_url")
                vecchio = iu.get("url", "") if isinstance(iu, dict) else str(iu or "")
                try:   # una sola immagine illeggibile resta com'e', le altre si preparano lo stesso
                    nuovo, sha = prepara(vecchio)
                except Exception as e:
                    C._diario({"immagini": f"non preparata: {e}"})
                    nuovo, sha = vecchio, None
                if nuovo != vecchio:
                    p["image_url"], cambiata = {**(iu if isinstance(iu, dict) else {}), "url": nuovo}, True
                if sha and i >= ultimo and not ricordo(m, msgs):   # un ricordo-immagine non e' un'immagine nuova
                    turno.append(sha)
    return (json.dumps(d).encode() if cambiata else body), turno


def parti(risposta):
    """risposta del Lux -> stringa se non ci sono immagini, se no parti (testo, immagine dall'archivio, ...); un
    ricordo-immagine senza file nell'archivio si tace (nessun testo nuovo per il modello)"""
    if MARCA not in risposta:
        return risposta
    out, buf = [], ""
    for riga in risposta.split("\n"):
        if not riga.startswith(MARCA):
            buf += riga + "\n"
            continue
        px = riga[len(MARCA):]
        f = ARCHIVIO / f"{px}.webp"
        if px not in _viste:
            try:
                _viste[px] = _data_url(_png(Image.open(f)))
            except Exception:
                continue   # file assente o rovinato: si tace (niente diario: _rimetti la ripassa a ogni turno)
        if buf:
            out.append({"type": "text", "text": buf})
            buf = ""
        out.append({"type": "image_url", "image_url": {"url": _viste[px]}})
    if buf.rstrip("\n"):
        out.append({"type": "text", "text": buf.rstrip("\n")})
    if not any(x["type"] == "image_url" for x in out):   # nessuna immagine trovata: testo senza le righe-immagine
        return "".join(x["text"] for x in out)
    return out
