# Emozioni dei ricordi dell'agente: ordine dei 51 assi, emozioni con vettore di steering, dominante.
# Lux 1.20.0 (l'utente 22/10 + 11/11, PIANO-1.20-MEMORIADB-SUPERFLUO.md): il grafo di memoria.db (nodi, archi hebbiani,
# vettori.pt, add_node, recall, consolida_notte) e' in archivio-20261111/memoria.py; i ricordi stanno nel Lux.
import json
import os

# B7 (01/11, P3 di PIANO-FIRMA-ENGRAMMI.md): un solo ordine dei 51 assi, quello di emozioni.json
EMOZIONI = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "emozioni.json")))
# 09/11: la dominante di un ricordo e' la piu' forte fra le emozioni che hanno un vettore di steering
# (engrammi/DOSI-EMOZIONI.md: 16 della ruota con la loro fascia + 20 diadi pure; fuori le inaccessibili, la morbosita'
# esclusa e quelle mai provate)
CON_VETTORE = {e["en"] for e in EMOZIONI if e["it"] in {
    "gioia", "fiducia", "paura", "sorpresa", "tristezza", "disgusto", "rabbia", "attesa", "serenità", "estasi",
    "ammirazione", "terrore", "stupore", "cordoglio", "vigilanza", "interesse",
    "amore", "sottomissione", "soggezione", "disapprovazione", "rimorso", "disprezzo", "ottimismo", "colpa",
    "curiosità", "disperazione", "invidia", "cinismo", "orgoglio", "speranza", "diletto", "nostalgia", "vergogna",
    "pessimismo", "dominanza", "ansia"}}


# 09/11 sera: ogni ricordo si firma con un'emozione che si puo' steerare; le 8 della ruota senza vettore vanno
# alla vicina nello stesso petalo che lo ha (la media del petalo)
PETALO = {e["en"]: m["en"] for e in EMOZIONI for m in EMOZIONI if (e["it"], m["it"]) in {
    ("accettazione", "fiducia"), ("apprensione", "paura"), ("distrazione", "sorpresa"), ("malinconia", "tristezza"),
    ("noia", "disgusto"), ("ribrezzo", "disgusto"), ("fastidio", "rabbia"), ("furia", "rabbia")}}


# 16/12 (l'utente, PIANO-DOMINANTE-VALENZA): prima il segno (core affect, Russell 2003), poi l'emozione.
# D1: i gruppi del Lux (= lux_base.POSITIVE e NEUTRE, divisione del 16/10, sui 44 assi della firma); negativi = il resto
POSITIVE = {"ecstasy", "joy", "serenity", "delight", "triumph", "pride", "admiration", "trust", "acceptance", "love",
            "sentimentality", "optimism", "interest", "curiosity", "hope", "purification"}
NEUTRE = {"submission", "morbidness", "dominance", "cynicism", "distraction", "vigilance", "anticipation", "surprise",
          "amazement"}   # D1 (16/12): sorpresa e stupore neutri
# D2: massimo atteso di k normali indipendenti, il caso da battere (14 positivi e 22 negativi sui 44 assi)
E_MAX = {14: 1.7034, 22: 1.9097}
# D3 (negativity bias, Norris e colleghi 2010): sotto BASSA ai negativi si toglie il caso dei 22, da ALTA in su solo
# quello dei 14 = soglia e soglia + FORTE_DELTA di stats-firma-se-qwen4.pt
BASSA, ALTA = 1.918, 2.736


def asse_dominante(firma):
    """l'asse che riassume la firma (D1-D3): il segno che supera di piu' il suo massimo atteso, poi l'asse piu' alto fra
    quelli del segno e i neutri"""
    pos = [a for a in firma if a in POSITIVE]
    neg = [a for a in firma if a not in POSITIVE and a not in NEUTRE]
    neu = [a for a in firma if a in NEUTRE]
    if pos and neg:
        mp, mn = max(firma[a] for a in pos), max(firma[a] for a in neg)
        peso = min(1.0, max(0.0, (ALTA - mn) / (ALTA - BASSA)))
        segno = pos if mp >= mn - (E_MAX[22] - E_MAX[14]) * peso else neg
    else:
        segno = pos or neg
    return max(segno + neu, key=firma.get)


def dominante(firma):
    """emozione dominante della firma (dict), sempre con vettore (l'utente 09/11 sera): l'asse di asse_dominante (16/12);
    se non ha vettore, la media del suo petalo (PETALO); se no la piu' forte con vettore del suo segno"""
    top = asse_dominante(firma)
    if top in CON_VETTORE:
        return top
    if top in PETALO:
        return PETALO[top]
    stesso = [e for e in firma if e in CON_VETTORE and (e in POSITIVE) == (top in POSITIVE)]
    return max(stesso or [e for e in firma if e in CON_VETTORE] or firma, key=firma.get)
