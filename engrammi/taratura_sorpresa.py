#!/usr/bin/env python3
"""1.28.0 (PIANO-1.28-RESCORLA-WAGNER, D7 dell'utente 16/12): taratura notturna della soglia del riconsolidamento.
Il riflesso rigenera RIGENERAZIONI volte l'ultima risposta dell'agente della chat (POST :8091/taratura); ogni risposta si
firma come la risposta vera (stesso contesto: registro delle 24 ore prima del messaggio dell'utente); le firme vanno al
servizio del Lux (POST :8132/taratura), che tiene le distanze e ricalcola la soglia. Lo lancia notte-memoria.sh PRIMA
della dormita (dopo, lo slot non ha piu' la chat). Gira nel venv di jspace, come firma-subito.
Uscita: una riga json (esito) su stdout; codice 0 anche senza turno da rigenerare."""
import json
import sys
import urllib.error
import urllib.request

import firma_subito as FS
import prepara_messaggi as T

RIGENERAZIONI = 8   # D7 (16/12): 8 per notte, 28 coppie
RIFLESSO, LUX = "http://127.0.0.1:8091", "http://127.0.0.1:8132"


def _post(url, corpo, attesa):
    """POST json -> json; gli errori HTTP salgono"""
    r = urllib.request.Request(url, json.dumps(corpo).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=attesa) as f:
        return json.load(f)


def main():
    """rigenera, firma, manda al Lux -> esito (dict)"""
    try:
        r = _post(RIFLESSO + "/taratura", {"n": RIGENERAZIONI}, 1500)
    except urllib.error.HTTPError as e:
        return {"taratura": "saltata", "motivo": {404: "nessun turno della chat", 409: "slot occupato"}.get(e.code, f"HTTP {e.code}")}
    except OSError as e:   # riflesso spento o tempo scaduto (revisione del codice 16/12)
        return {"taratura": "saltata", "motivo": f"riflesso: {e}"}
    reg = FS.registro()
    contesto = T.contesto_di([x["testo"] for x in FS._vivi(reg, r["arrivo"] + 1)])
    firme = []
    for x in r["risposte"]:
        testo = (T.pulisci(x["testo"]) or "").strip()
        if testo:
            try:
                firme.append(FS.firma(contesto, testo)[0])
            except (ValueError, FS.Aspetta):   # il lettore rifiuta questo testo o e' occupato: questa si salta
                pass
    if len(firme) < 2:
        return {"taratura": "saltata", "motivo": f"{len(firme)} firme su {len(r['risposte'])} risposte"}
    return {"rigenerate": len(r["risposte"]), "firmate": len(firme), **_post(LUX + "/taratura", {"firme": firme}, 120)}


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False))
    sys.exit(0)
