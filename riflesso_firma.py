# riflesso_firma.py: parte di riflesso.py, spostata con manutenzione/sposta_riflesso.py (PIANO-DIVISIONE-RIFLESSO.md).
import json
import os
import time
import riflesso_comune as C
import riflesso_immagini as IM


# B6 (31/10, engrammi/PIANO-FIRMA-ENGRAMMI.md): i messaggi del turno chiuso vanno a firma-subito, il ricordo
# nasce subito e non piu' nella notturna
CODA_FIRMA = os.environ.get("CODA_FIRMA", "/data/workspace/memoria/coda-firma.jsonl")


def _accoda_forzato(testo, siti=(), stato=None):
    fd = os.open(CODA_FIRMA, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:   # una sola write: righe intere anche con la chat che accoda
        os.write(fd, (json.dumps({"ts": time.time(), "autore": "@agente:localhost", "testo": testo,
                                  "forzato": True, **({"siti": list(siti)} if siti else {}),
                                  **({"stato": stato} if stato else {})},   # alux, D6 (15/11): il suo stato adesso
                                 ensure_ascii=False) + "\n").encode())
    finally:
        os.close(fd)


def _accoda_firma(flusso, ultimo, arrivo, esito, siti=(), immagini=()):
    """B6: solo le risposte finali. Chat: il messaggio dell'utente com'era prima delle aggiunte del riflesso (ora, coda)
    e la risposta dell'agente; un ultimo user senza "[handle] " e' Hermes (background review, memory flush): niente.
    Pensatoio: la risposta dell'agente. Una sola write in append: righe intere anche con la notturna che accoda.
    1.27.0 (l'utente 12-13/12, D10): le immagini del turno vanno sulla riga dell'agente (la sua risposta e' la descrizione); il
    messaggio dell'utente fatto solo di immagine non ha riga, la risposta si"""
    if not esito or esito.get("finish") != "stop" or esito.get("tool_calls"):
        return
    risposta = C._senza_imitati(esito.get("testo") or "").strip()
    righe, da = [], {}
    if flusso == "chat":
        m = C._HANDLE.match(ultimo.strip()) if isinstance(ultimo, str) else None
        testo = IM.testo(m.group(2)) if m else ""   # 14/12: il segnaposto di Hermes per le immagini non si firma
        if not m or not (testo or immagini):
            return
        da = {"messaggio": arrivo, "mittente": f"@{m.group(1)}:localhost"}   # 1.27.0: per legare l'immagine al messaggio (D10)
        if testo:
            righe.append({"ts": arrivo, "autore": f"@{m.group(1)}:localhost", "testo": testo, "flusso": flusso})
    elif flusso != "pensatoio":
        return
    if risposta and not risposta.startswith("[OUT-OF-BAND]"):   # orchestrazione, non esperienza (estrai-matrix)
        righe.append({"ts": time.time(), "autore": "@agente:localhost", "testo": risposta, "flusso": flusso,
                      **({"siti": list(siti)} if siti else {}),   # 1.24.0: i siti delle pagine lette nel turno
                      **({"immagini": list(immagini), **da} if immagini else {}),
                      # l'utente 13/12 notte (PIANO-1.27-FOTO-RAGIONAMENTO): la foto si colora col ragionamento del turno
                      **({"ragionamento": rag} if immagini and (rag := (esito.get("ragionamento") or "").strip()) else {})})
    if righe:
        fd = os.open(CODA_FIRMA, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
        try:
            os.write(fd, "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in righe).encode())
        finally:
            os.close(fd)
