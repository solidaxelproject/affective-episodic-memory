"""09/11: l'emozione dominante di un ricordo ha sempre un vettore di steering. 09/11 sera: la piu' forte;
se non ha vettore, la vicina nello stesso petalo che lo ha (la media), altrimenti la piu' forte fra quelle con vettore.
Uso: /data/jspace/venv/bin/python test_dominante.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # la cartella di memoria.py
import memoria  # noqa: E402

IT = {e["it"]: e["en"] for e in memoria.EMOZIONI}

# le 15 senza vettore (DOSI-EMOZIONI.md: inaccessibili, esclusa, mai provate) restano fuori
for it in ["ribrezzo", "furia", "accettazione", "apprensione", "distrazione", "malinconia", "noia", "fastidio",
           "aggressività", "indignazione", "trionfo", "morbosità", "purificazione", "sgomento", "gelosia"]:
    assert IT[it] not in memoria.CON_VETTORE, it
assert len(memoria.CON_VETTORE) == 36, len(memoria.CON_VETTORE)
for it in ["gioia", "terrore", "stupore", "vigilanza", "nostalgia", "ansia", "cordoglio", "interesse"]:
    assert IT[it] in memoria.CON_VETTORE, it

# la distrazione e' la piu' forte ma non ha vettore: vince la sorpresa, la media del suo petalo (prima: l'interesse)
f = {"distraction": 2.1, "interest": 1.4, "joy": 0.3, "acceptance": 1.9}
assert memoria.dominante(f) == "surprise"
assert memoria.dominante({"joy": 0.5, "fear": 1.0}) == "fear"
# l'esempio dell'utente: malinconia 3.0 e gioia 2.5 -> tristezza (non la gioia)
assert memoria.dominante({"pensiveness": 3.0, "joy": 2.5, "sadness": 1.0}) == "sadness"
# le 8 della ruota senza vettore -> la media del petalo, che ha il vettore
for lieve, media in [("accettazione", "fiducia"), ("apprensione", "paura"), ("distrazione", "sorpresa"),
                     ("malinconia", "tristezza"), ("noia", "disgusto"), ("ribrezzo", "disgusto"),
                     ("fastidio", "rabbia"), ("furia", "rabbia")]:
    assert memoria.dominante({IT[lieve]: 2.0, "joy": 1.0}) == IT[media], lieve
    assert IT[media] in memoria.CON_VETTORE
# un'emozione con vettore piu' forte vince sempre su se stessa
assert memoria.dominante({"terror": 2.0, "fear": 1.0}) == "terror"
assert memoria.dominante({"love": 2.0, "joy": 1.9}) == "love"
# senza petalo e senza vettore (indignazione): la piu' forte fra quelle con vettore
assert memoria.dominante({"outrage": 3.0, "joy": 1.0, "fear": 2.0}) == "fear"
# ogni dominante ha il vettore, anche con firme di soli assi senza vettore
assert memoria.dominante({"boredom": 0.2, "annoyance": 0.9}) == "anger"

print("test_dominante: TUTTO VERDE")

# 16/12 (l'utente, PIANO-DOMINANTE-VALENZA): prima il segno, poi l'emozione
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lux_base as B  # noqa: E402
assert set(memoria.POSITIVE) == set(B.POSITIVE) and set(memoria.NEUTRE) == set(B.NEUTRE)   # D1: una divisione sola
assert {"surprise", "amazement"} <= memoria.NEUTRE   # D1 (16/12)
assert abs(memoria.E_MAX[14] - 1.703) < 0.002 and abs(memoria.E_MAX[22] - 1.910) < 0.002
# tranquillo: terrore 1,32 e gioia 1,21 (il caso vero del 15/12) -> gioia
assert memoria.asse_dominante({"terror": 1.32, "joy": 1.21, "rage": 1.10, "vigilance": 0.2}) == "joy"
assert memoria.dominante({"terror": 1.32, "joy": 1.21, "rage": 1.10}) == "joy"
# negativa forte (oltre ALTA) con positiva vicina -> resta negativa
assert memoria.asse_dominante({"rage": 2.9, "delight": 2.8}) == "rage"
# malinconia sopra serenita' a bassa intensita' -> serenita'
assert memoria.dominante({"pensiveness": 1.86, "serenity": 1.80}) == "serenity"
# negativa netta a bassa intensita' resta negativa
assert memoria.dominante({"sadness": 1.8, "joy": 0.9}) == "sadness"
# la neutra piu' alta resta candidata nel segno vincente
assert memoria.asse_dominante({"vigilance": 1.9, "joy": 1.5, "fear": 1.6}) == "vigilance"
# BASSA e ALTA = soglia e soglia + forte_delta delle statistiche in servizio (Qwen4)
import json  # noqa: E402
import subprocess  # noqa: E402
s = json.loads(subprocess.run(["/data/jspace/venv/bin/python", "-c", "import torch, json; s = torch.load("
                              "'/data/memoria-episodica-affettiva/stats-firma-se-qwen4.pt', weights_only=False); "
                              "print(json.dumps([s['soglia'], s['forte_delta']]))"],
                             capture_output=True, text=True, check=True).stdout)   # il venv del Lux non ha torch
assert abs(memoria.BASSA - s[0]) < 0.001 and abs(memoria.ALTA - s[0] - s[1]) < 0.001
print("dominante a due tempi: ok")
