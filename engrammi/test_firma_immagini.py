#!/usr/bin/env python3
"""1.27.0 fase 3: le immagini del turno in firma_subito. Firma e Lux finti (niente server). Uso: cd engrammi &&
/data/jspace/venv/bin/python test_firma_immagini.py"""
import hashlib, io, os, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(tempfile.mkdtemp(prefix="fimg-"))
os.environ.update(MEM_SAM=str(D), LUX_IMG_TMP=str(D / "tmp"), LUX_IMG_ARCHIVIO=str(D / "arch"),
                  MARKER_NOTTE=str(D / "marker"))
(D / "tmp").mkdir()
import firma_subito as FS  # noqa: E402

FS._st.update(s={"soglia": 1.0, "assi": ["joy"]})
z = {"alta": 3.0, "bassa": 0.2}
chiamate = []


def firma_finta(contesto, testo, png=None):
    assert png is None and testo, "l'utente 13/12 notte: la foto si firma col ragionamento o col testo, mai la png"
    if testo == "RIFIUTATO":
        raise ValueError("lettore: HTTP 400")
    v = z["img"] if testo == "RAG" else (z["alta"] if "importante" in testo else z["bassa"])
    return {"joy": v}, v, "joy"


def lux_finto(rotta, corpo, attesa=30):
    chiamate.append((rotta, corpo))
    if "RIFIUTA" in str(corpo.get("testo")):   # revisione 13/12: il Lux rifiuta la risposta
        raise __import__("urllib.error").error.HTTPError("x", 400, "no", {}, io.BytesIO(b"no"))
    if rotta == "/sovrapposizione":   # cattura del behavioral tagging: niente in comune
        return {"n": 0, "presi": 0}
    return {"nid": 100 + len(chiamate)}


FS.firma, FS._lux = firma_finta, lux_finto


def png(seme):
    b = io.BytesIO()
    Image.fromarray(np.random.default_rng(seme).integers(0, 255, (40, 60, 3), np.uint8)).save(b, "PNG")
    b.seek(0)
    sha = hashlib.sha256(b.getvalue()).hexdigest()
    (D / "tmp" / f"{sha}.png").write_bytes(b.getvalue())
    (D / "tmp" / f"{sha}.emb").write_bytes(b"LUXE")
    return sha, hashlib.sha256(np.asarray(Image.open(b).convert("RGB")).tobytes()).hexdigest()


reg = {}
utente = {"ts": 1000.0, "autore": "@utente:localhost", "testo": "guarda questa foto del mio cane", "flusso": "chat"}
FS.elabora(utente, reg)
# 1. immagine sopra soglia, risposta e messaggio sotto: tutti e due trascinati, immagine legata, file nell'archivio
z["img"] = 2.0
sha, px = png(1)
agente = {"ts": 1001.0, "autore": "@agente:localhost", "testo": "Che bel golden, sembra felicissimo sul prato!",
       "flusso": "chat", "immagini": [sha], "messaggio": 1000.0, "mittente": "@utente:localhost", "ragionamento": "RAG"}
FS.elabora(agente, reg)
FS.immagini(agente, reg)
agg = [c for r, c in chiamate if r == "/aggiungi"]
assert [c["fonte"] for c in agg] == ["trascinato", "trascinato", "@utente:localhost"], agg
img = agg[-1]
assert img["testo"] == "\x1eimg:" + px and len(img["legati"]) == 2 and img["classe"] == "vissuto", img
assert (D / "arch" / f"{px}.webp").exists() and (D / "arch" / f"{px}.emb").exists()
assert not (D / "tmp" / f"{sha}.png").exists() and not (D / "tmp" / f"{sha}.emb").exists()
w = np.asarray(Image.open(D / "arch" / f"{px}.webp").convert("RGB"))
assert hashlib.sha256(w.tobytes()).hexdigest() == px, "WebP non senza perdita"
# 2. rifatto (crash dopo il registro): niente di nuovo
n = len(chiamate)
FS.immagini(agente, reg)
assert len(chiamate) == n
# 3. immagine sotto soglia: niente ricordo, file tolti (D5), voce "immagine scartata"
z["img"] = 0.3
sha2, _ = png(2)
sam2 = dict(agente, ts=1002.0, immagini=[sha2])
FS.immagini(sam2, reg)
assert len(chiamate) == n and not (D / "tmp" / f"{sha2}.png").exists()
assert any(v.get("esito") == "immagine scartata" for v in reg.values())
# 4. immagine con risposta gia' ricordo: legata senza trascinare
z["img"] = 2.0
sha3, _ = png(3)
sam3 = dict(agente, ts=1003.0, testo="Questa e' una cosa importante da ricordare sul cane.", immagini=[sha3], messaggio=None)
FS.elabora(sam3, reg)
FS.immagini(sam3, reg)
agg = [c for r, c in chiamate[n:] if r == "/aggiungi"]
assert [c["fonte"] for c in agg] == ["@agente:localhost", "@utente:localhost"] and len(agg[-1]["legati"]) == 1, agg
# 5. immagine illeggibile: voce "errore", nessuna eccezione (la coda non si ferma)
sha5 = "c5" * 32
(D / "tmp" / f"{sha5}.png").write_bytes(b"non e' una png")
FS.immagini(dict(agente, ts=1005.0, immagini=[sha5]), reg)
assert any(v.get("esito") == "errore" and v["testo"].endswith(sha5) for v in reg.values())
# 6. revisione 13/12 (D13): nessun ricordo da legare (risposta rifiutata, nessun messaggio) = immagine scartata
n = len(chiamate)
sha6, _ = png(6)
sam6 = dict(agente, ts=1006.0, testo="Cosa importante ma RIFIUTA dal Lux, per prova.", immagini=[sha6], messaggio=None)
FS.elabora(sam6, reg)
FS.immagini(sam6, reg)
assert not [c for r, c in chiamate[n:] if r == "/aggiungi" and str(c["testo"]).startswith("\x1eimg:")]
assert not (D / "tmp" / f"{sha6}.png").exists()
# l'utente 13/12 notte: senza ragionamento la foto prende la firma della risposta
k = len(chiamate)
shb5, _ = png(15)
sab5 = {k_: v for k_, v in agente.items() if k_ != "ragionamento"} | {"ts": 1105.0, "testo": "Una cosa importante, la tengo.", "immagini": [shb5]}
FS.immagini(sab5, reg)
assert any(v.get("esito") == "immagine" and v["salienza"] == z["alta"] for v in reg.values() if v["ts"] == 1105.001), "testo"
# ragionamento rifiutato dal lettore: ripiega sulla risposta
shb6, _ = png(16)
FS.immagini(dict(sab5, ts=1106.0, immagini=[shb6], ragionamento="RIFIUTATO"), reg)
assert any(v.get("esito") == "immagine" and v["salienza"] == z["alta"] for v in reg.values() if v["ts"] == 1106.001)
# risposta che pulisci scarta (artefatto) e niente ragionamento: immagine scartata, la coda non si ferma
shb7, _ = png(17)
FS.immagini(dict(sab5, ts=1107.0, immagini=[shb7], testo="```\ncodice\n```"), reg)
assert any(v.get("esito") == "immagine scartata" and v.get("errore") == "nessun testo da firmare" for v in reg.values()
           if v["ts"] == 1107.001) and not (D / "tmp" / f"{shb7}.png").exists()
# ragionamento di soli spazi: la risposta; ragionamento e risposta rifiutati: voce "errore", la coda non si ferma
shb8, _ = png(18)
FS.immagini(dict(sab5, ts=1108.0, immagini=[shb8], ragionamento="   "), reg)
assert any(v.get("esito") == "immagine" and v["salienza"] == z["alta"] for v in reg.values() if v["ts"] == 1108.001)
shb9, _ = png(19)
FS.immagini(dict(sab5, ts=1109.0, immagini=[shb9], ragionamento="RIFIUTATO", testo="RIFIUTATO"), reg)
assert any(v.get("esito") == "errore" for v in reg.values() if v["ts"] == 1109.001)
print("test_firma_immagini: verde")
