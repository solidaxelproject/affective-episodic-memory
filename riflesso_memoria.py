# riflesso_memoria.py: parte di riflesso.py, spostata con manutenzione/sposta_riflesso.py (PIANO-DIVISIONE-RIFLESSO.md).
import collections
import http.client
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
import steering
import via_emotiva as VE
import riflesso_stato as S
import riflesso_comune as C
import riflesso_immagini as IM
import riflesso_firma as FI
import riflesso_fonte as FO
import riflesso_vettore as VT
import riflesso_metadati as MD
import riflesso_via_emotiva as RVE


_ultima_lettura = {}  # 25/07: il freno vero, l'impronta del testo già affiorato; 4g.2 (13/12): una per flusso

# ---- MEMORIA INVOLONTARIA (l'utente 11/10, piano del refactoring Lux + richiamo):
# il Lux degli engrammi sceglie fino a 3 ricordi per messaggio (TRATTI_MAX, l'utente 16/12; prima 4), tutti con la stessa dominante (fase 2 step b, l'utente
# 09/11 + 11/11; dal 09/11 era uno solo), sopra soglia, mai uno già consegnato nella conversazione; i ricordi
# entrano insieme in un turno del tool col nome §ricordo:, che non e' dichiarato fra gli strumenti: l'agente non puo'
# chiamarlo (D5, l'utente 15/11, PIANO-ALUX-QLUX.md; prima era memorinvolontaria e l'agente ne imitava le chiamate).
LUX = "http://127.0.0.1:8132/consegna"
# Hermes non conserva i turni aggiunti qui: il riflesso li ricorda e li rimette
# al loro posto a ogni richiesta (dopo il messaggio che li ha fatti affiorare),
# così il ricordo resta nel contesto e il prefisso della cache resta stabile.
CONSEGNE = Path("/data/workspace/memoria/consegne-memorinvolontaria.json")
_consegne_lock = threading.Lock()
# PIANO-VETTORE-OLTRE-CW (16/12): al pisolino dormi-esegui.sh mette qui le consegne della CW chiusa; la prima
# consegna della chat nella CW nuova e' il ricordo dell'ultimo vettore (D1), poi il file si cancella
CW_CHIUSA = "consegne-cw-chiusa.json"   # accanto a CONSEGNE (anche nei test che la spostano)
DIARIO_CODA = 2_000_000   # byte del diario letti dalla fine per trovare l'ultimo vettore
_RICOMBINAZIONE = re.compile(r"^\d+° ricombinazione mnemonica")


def _consegne_carica():
    try:
        return json.loads(CONSEGNE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _voce_conv(msgs):
    tutte = _consegne_carica()
    conv, vecchia = MD._chiavi(msgs)
    return tutte.get(conv) or tutte.get(vecchia) or {}


def _portata():
    """D1, D3, D4 (PIANO-VETTORE-OLTRE-CW): il ricordo che ha acceso l'ultimo vettore della chat (diario: ultima consegna
    della chat con vettore) e la sua voce nella CW chiusa, con la prima riga rinumerata come prima consegna:
    {"codici", "risposta", "vettore": [emozione, dose]} o None"""
    try:
        chiuse = json.loads(CONSEGNE.with_name(CW_CHIUSA).read_text(encoding="utf-8"))
        with open(C.DIARIO, "rb") as f:
            f.seek(0, os.SEEK_END)
            f.seek(max(0, f.tell() - DIARIO_CODA))
            righe = f.read().decode("utf-8", "replace").splitlines()
    except (OSError, ValueError):
        return None
    ultimo = None
    for r in reversed(righe):
        try:
            d = json.loads(r)
        except ValueError:
            continue
        if d.get("flusso") == "chat" and isinstance(d.get(FO.TOOL_RICORDO), list) and isinstance(d.get("vettore"), list):
            ultimo = d
            break
    if ultimo is None:
        return None
    voce = next((v for c in sorted(chiuse.values(), key=lambda c: c.get("ts", 0), reverse=True)   # la piu' recente
                 for v in reversed(c.get("voci", [])) if _codici(v) == ultimo[FO.TOOL_RICORDO]), None)
    if voce is None:
        return None
    return {"codici": _codici(voce), "risposta": _RICOMBINAZIONE.sub("1° ricombinazione mnemonica", voce["risposta"], 1),
            "vettore": ultimo["vettore"]}


def _voci(msgs):
    return _voce_conv(msgs).get("voci", [])


# 1.21.0 (l'utente 11/11 punti 3-4, PIANO-FASE2-C-ARCHI-E-CODA.md): i ricordi selezionati con un'emozione diversa
# aspettano in coda nella voce della conversazione ([codice, ora del recupero]); dopo 30 minuti escono e tornano
# richiamabili
CODA_DURATA = 1800


def _consegne_salva(tutte, tieni=None):
    """le CONSEGNE_MAX conversazioni piu' recenti; quella della chat in corso (tieni) non si scarta mai (revisione
    del blocco B, punto 7: i pensieri del pensatoio la buttavano fuori)"""
    vive = dict(sorted(tutte.items(), key=lambda kv: kv[1]["ts"])[-S.CONSEGNE_MAX:])
    if tieni in tutte:
        vive[tieni] = tutte[tieni]
    tmp = CONSEGNE.with_suffix(".tmp")
    tmp.write_text(json.dumps(vive, ensure_ascii=False), encoding="utf-8")
    tmp.replace(CONSEGNE)


def _codici(voce):
    """codici di una consegna; le voci salvate prima della 1.10.0 hanno un codice solo"""
    return voce.get("codici") or [voce["codice"]]


def _turni_tool(voce):
    """chiamata + risposta del tool, come le scrive il formato chat dell'API"""
    cid = f"ricordo_{_codici(voce)[0]}"
    return [{"role": "assistant", "content": "",
             "tool_calls": [{"id": cid, "type": "function",
                             "function": {"name": FO.NOME_CONSEGNA, "arguments": "{}"}}]},
            {"role": "tool", "tool_call_id": cid, "content": IM.parti(voce["risposta"])}]   # 1.27.0: D9


def _rimetti(msgs, voci):
    """ogni ricordo consegnato torna subito dopo il messaggio che l'ha fatto
    affiorare; se quel messaggio non c'è più (contesto compresso) il ricordo
    resta fuori. K6 (10/11): TUTTI restano, ognuno al suo posto in modo univoco: impronta del testo + indice
    del messaggio (con messaggi uguali vince il piu' vicino all'indice); le voci di prima del 10/11 hanno l'impronta
    del testo CON l'ora davanti, che si ricostruisce"""
    ore = MD._ore_vecchie(C._conversazione(msgs))

    def combacia(c, v):
        c = c if isinstance(c, str) else IM.testo(c)   # 1.27.0: le stringhe come prima, le parti (immagini) col loro testo
        if not c:
            return False
        imp = C._impronta(c)
        return v["dopo"] == imp or (imp in ore and v["dopo"] == C._impronta(f"{ore[imp]} {c}"))

    pos = []
    for v in voci:
        cand = [k for k in range(len(msgs)) if combacia(msgs[k].get("content"), v)]
        if cand:
            ind = v.get("indice")
            pos.append((cand[-1] if ind is None else min(cand, key=lambda k: (abs(k - ind), -k)), v))
    for i, v in sorted(pos, key=lambda x: -x[0]):
        msgs[i + 1:i + 1] = _turni_tool(v)


def _sam_accesa(dove=S.UPSTREAM):
    """25/10: col 35B spento nessun ricordo, ne' consegnato ne' rinforzato nel Lux. I cron di Hermes
    partono lo stesso e senza questo freno il riflesso registrava consegne che la barra mostrava in chat"""
    up = http.client.HTTPConnection(*dove, timeout=3)
    try:
        up.request("GET", "/health")
        r = up.getresponse()
        r.read()
        return r.status == 200
    except OSError:
        return False
    finally:
        up.close()


def _lux_consegna(testo, esclusi, emozione=None, coda=None, numero=None, immagini=()):
    """{codici, risposta} oppure {} = nessun ricordo (1.19.0: con l'emozione anche "traccia"; 1.21.0: con la coda
    anche "coda", la coda nuova). Mai bloccare la parola dell'agente."""
    corpo = {"testo": testo, "esclusi": esclusi, "quanti": 4}   # fase 2 step b: fino a 4, stessa dominante (la regola e' nel Lux)
    if numero is not None:   # Lux 1.22.0 (13/11): ricombinazione mnemonica, la N-esima della conversazione
        corpo.update(tratti=True, numero=numero)
    if emozione:
        corpo["emozione"] = emozione
    if coda is not None:
        corpo["coda"] = coda
    if immagini:
        corpo["immagini"] = list(immagini)   # 1.27.0 (D16)
    try:
        req = urllib.request.Request(LUX, json.dumps(corpo).encode(), {"Content-Type": "application/json"})
        return json.load(urllib.request.urlopen(req, timeout=30))
    except Exception as e:
        C._diario({"lux": f"consegna fallita: {e}"})
        return {}


# +lux e qlux (l'utente 09/11, PIANO-MEMORINVOLONTARIA-LUX.md): il plugin memorinvolontaria di Hermes chiama
# POST /memorinvolontaria con gli argomenti dell'agente; +lux = ricordo forzato nella coda di firma-subito (entra nel Lux in
# pochi secondi), qlux = ricerca volontaria, il ricordo piu' vicino, uno per volta. Risposte approvate dall'utente 09/11.
R_AGGIUNTO = "Aggiunto alla tua memoria."
R_VUOTO_ALUX = "Cosa vuoi ricordare? Scrivilo come vorrai ritrovarlo."   # D3, l'utente 15/11 (PIANO-ALUX-QLUX.md)
R_VUOTO_QLUX = "Cosa vuoi cercare? Scrivi poche parole o una data."   # D3, l'utente 15/11
R_NESSUNO = "Nessun ricordo trovato."
R_GIU = "La memoria non risponde, riprova più tardi."
_esclusi_chat = [set()]   # codici nell'ultima richiesta della chat, piu' quelli dati da qlux dopo
_esclusi_lock = threading.Lock()
MESI = {m: i for i, m in enumerate(("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre "
                                     "novembre dicembre").split(), 1)}
_PRIMA = r"(?:\b(?:il|l'|a|ad|del|dell'|nel|nell'|di|da|dal|dall')\s*)?"
_DATE = [re.compile(_PRIMA + r, re.I) for r in (
    r"\b(?P<g>\d{1,2})/(?P<m>\d{1,2})(?:/(?P<a>\d{4}|\d{2}))?\b",
    r"\b(?P<g>\d{1,2}°?|primo)\s+(?P<mese>" + "|".join(MESI) + r")(?:\s+(?P<a>\d{4}))?\b",
    r"\b(?P<mese>" + "|".join(MESI) + r")(?:\s+(?P<a>\d{4}))?\b",
    r"\b(?P<rel>l'altro ieri|ieri|oggi)\b")]


def _data(testo, adesso=None):
    """(testo senza la data, da, a): la prima data riconosciuta nella ricerca diventa una finestra [da, a) sul momento
    del ricordo (un giorno o un mese); anno mancante = il piu' recente passato. Nessuna data: (testo, None, None)"""
    adesso = time.time() if adesso is None else adesso
    oggi = time.localtime(adesso)
    trovate = [x for rx in _DATE for x in [rx.search(testo)] if x]
    x = min(trovate, key=lambda x: (x.start(), -x.end()), default=None)   # la prima nel testo, la piu' lunga
    if x:
        g = x.groupdict()
        if g.get("rel"):
            indietro = {"oggi": 0, "ieri": 1, "l'altro ieri": 2}[g["rel"].lower()]
            t = time.localtime(time.mktime((oggi.tm_year, oggi.tm_mon, oggi.tm_mday - indietro, 12, 0, 0, 0, 0, -1)))
            a, m, gg = t.tm_year, t.tm_mon, t.tm_mday
        else:
            m = int(g["m"]) if g.get("m") else MESI[g["mese"].lower()]
            gg = (1 if g["g"].lower() == "primo" else int(g["g"].rstrip("°"))) if g.get("g") else None
            a = (int(g["a"]) + (2000 if len(g["a"]) == 2 else 0)) if g.get("a") else oggi.tm_year
            if not g.get("a") and (m, gg or 1) > (oggi.tm_mon, oggi.tm_mday):
                a -= 1
        try:
            if not 1 <= m <= 12:
                raise ValueError
            da = time.mktime((a, m, gg or 1, 0, 0, 0, 0, 0, -1))
            if gg and time.localtime(da)[:3] != (a, m, gg):   # 30/2 e simili
                raise ValueError
        except (ValueError, OverflowError):   # 30/2, 29 febbraio non bisestile: nessuna data, resta testo
            return testo, None, None
        fine = (a, m, gg + 1) if gg else ((a + 1, 1, 1) if m == 12 else (a, m + 1, 1))
        resto = " ".join((testo[:x.start()] + " " + testo[x.end():]).split())
        return resto, da, time.mktime((*fine, 0, 0, 0, 0, 0, -1))
    return testo, None, None


def _ammesso(ip):
    """/memorinvolontaria solo dal PC e dalla rete docker (il riflesso ascolta su 0.0.0.0: niente ricordi alla LAN)"""
    p = ip.split(".")
    return ip == "127.0.0.1" or (len(p) == 4 and p[0] == "172" and p[1].isdigit() and 16 <= int(p[1]) <= 31)


def _lux_cerca(testo, esclusi):
    """qlux: {codici, risposta} o {} = niente; un errore del Lux si alza (R_GIU, mai confuso con "nessun ricordo")"""
    resto, da, a = _data(testo)
    corpo = {"testo": resto, "esclusi": sorted(esclusi), "quanti": 1, "soglia": 0}
    if da is not None:
        corpo.update(da=da, a=a)
    req = urllib.request.Request(LUX, json.dumps(corpo).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=30))


def _stato_adesso():
    """alux, D6 (l'utente 15/11, PIANO-ALUX-QLUX.md): lo stato emotivo dell'agente nel momento in cui registra, col ritorno
    eutimico del tempo passato come lo vede l'omeostato"""
    try:
        return VE.omeostato.carica()
    except Exception as e:
        C._diario({"+lux": f"stato illeggibile: {e}"})
        return None


def memorinvolontaria(args):
    """la risposta che l'agente riceve dal plugin"""
    aggiungi, cerca = args.get("+lux"), args.get("qlux")
    if aggiungi is None and cerca is None:
        return R_GIU
    parti = []
    if aggiungi is not None:
        t = str(aggiungi).strip()
        if t:
            FI._accoda_forzato(t, _recenti(), _stato_adesso())   # 1.24.0: un ricordo voluto dopo una pagina viene da li'
            C._diario({"+lux": t[:80]})
        parti.append(R_AGGIUNTO if t else R_VUOTO_ALUX)
    if cerca is not None and not str(cerca).strip():
        parti.append(R_VUOTO_QLUX)
    elif cerca is not None:
        with _esclusi_lock:
            esclusi = set(_esclusi_chat[0])
        try:
            r = _lux_cerca(str(cerca), esclusi)
        except Exception as e:
            C._diario({"qlux": f"fallito: {e}"})
            parti.append(R_GIU)
        else:
            if r.get("codici"):
                with _esclusi_lock:
                    _esclusi_chat[0] |= set(r["codici"])
                C._diario({"qlux": r["codici"]})
            parti.append(r.get("risposta") or R_NESSUNO)
    return "\n\n".join(parti)


_emozione_turno = {}   # 14/11: (flusso, impronta dell'ultimo messaggio user) -> nome italiano del primo vettore del turno


def _emozione_del_turno(msgs, flusso, vettore):
    """14/11: l'emozione del blocco metadati. Il primo vettore del turno la fissa e resta per tutti i giri del
    turno (il blocco sta all'inizio del messaggio dell'utente: cambiarlo a meta' turno rifarebbe la cache); turno senza
    vettore = niente riga. Si tengono solo gli ultimi turni"""
    u = next((m for m in reversed(msgs) if m.get("role") == "user"), None)
    if u is None:
        return None
    c = u.get("content")
    k = (flusso, C._impronta(c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)))
    if vettore and k not in _emozione_turno:
        _emozione_turno[k] = vettore[0]
        while len(_emozione_turno) > 20:
            _emozione_turno.pop(next(iter(_emozione_turno)))
    return _emozione_turno.get(k)


def _dentro_alux_qlux(msgs):
    """D2 (l'utente 15/11, PIANO-ALUX-QLUX.md): l'ultimo messaggio dell'agente chiama alux o qlux e dopo ci sono solo le
    risposte degli strumenti = la chiamata e' in corso, il riflesso e' in pausa"""
    for m in reversed(msgs):
        if m.get("role") != "tool":
            return m.get("role") == "assistant" and any(
                (tc.get("function") or {}).get("name") in ("alux", "qlux") for tc in m.get("tool_calls") or [])
    return False


def memoria(body, flusso=None, righe=None, fuori=None):
    """Memoria involontaria: a ogni lettura nuova il Lux sceglie fino a 3 ricordi
    con la stessa dominante (fase 2 step b) nella risposta del tool; i ricordi già consegnati nella conversazione tornano al loro posto.
    10/11 (blocco A): con righe, il blocco metadati entra DOPO la query e l'impronta "dopo" ma PRIMA della
    vettore del ricordo; fuori["senza"] = corpo senza. PIANO-STEERING-RIFLESSO 7c (11/11): fuori["vettore"] = (emozione,
    dose, strati) del ricordo nuovo, lo accende _inoltra dopo il prefill senza vettore."""
    d = json.loads(body)
    msgs = d.get("messages", [])
    if not msgs or flusso not in S.KV_FLUSSO or not _sam_accesa():   # 11/11: niente ricordi ai cron
        return MD._con_metadati(body, righe, fuori, flusso)
    conv, vecchia = MD._chiavi(msgs)
    with _consegne_lock:
        voce_conv = _voce_conv(msgs)
    voci = voce_conv.get("voci", [])
    adesso = time.time()
    coda = [x for x in voce_conv.get("coda", []) if adesso - x[1] < CODA_DURATA]
    # 25/07, l'utente: la familiarità deve arrivare su ciò che l'agente LEGGE, non
    # solo su ciò che le viene detto (pagine, file, output dei tool).
    i, fonte = FO._fonte_indice(msgs)
    foto = IM.impronte(msgs[i].get("content")) if fonte else []   # 1.27.0 (D16): la stessa foto richiama il suo ricordo
    h = C._HANDLE.match(fonte.strip()) if fonte else None
    solo_foto = bool(h and not h.group(2).strip())
    if solo_foto and not foto:   # 1.27.0: un messaggio senza testo e senza foto leggibili non interroga il Lux
        fonte = ""
    if fonte and msgs[i].get("role") != "user":   # 15/11: una consegna sola dopo ogni suo messaggio, mai sui risultati dei tool
        fonte = ""
    if fonte and _dentro_alux_qlux(msgs):   # D2 (15/11): pausa durante alux e qlux
        fonte = ""
    # 25/07, l'utente: il freno è la lettura. Sullo STESSO testo non riaffiora
    # (Hermes rimanda la stessa fonte a ogni giro di tool): un ricordo per messaggio.
    if fonte:
        impronta = hash((fonte, tuple(foto)))
        if impronta == _ultima_lettura.get(flusso):
            fonte = ""
        else:
            _ultima_lettura[flusso] = impronta
    nuova = portata = None
    if fonte and flusso == "chat" and not voci:   # PIANO-VETTORE-OLTRE-CW: prima consegna della CW nuova
        with _consegne_lock:   # revisione: due richieste insieme non la consegnano due volte
            if CONSEGNE.with_name(CW_CHIUSA).exists():
                portata = _portata()
                CONSEGNE.with_name(CW_CHIUSA).unlink(missing_ok=True)   # M3: una volta sola, trovata o no
                if portata is None:
                    C._diario({"portata": "ricordo dell'ultimo vettore non trovato"})   # D3
    visti = {c for v in voci for c in _codici(v)} | FO._codici_nei_messaggi(msgs)   # qlux compresi (09/11)
    if flusso == "chat":
        with _esclusi_lock:   # Lux 1.22.0: i ricordi dei tratti restano chiedibili interi con qlux
            _esclusi_chat[0] = {c for v in voci if not v.get("tratti") for c in _codici(v)} | FO._codici_nei_messaggi(msgs)
    if fonte:
        emozione, voce = RVE._via_emotiva(msgs, i, flusso)
        r = {"codici": portata["codici"], "risposta": portata["risposta"]} if portata else \
            _lux_consegna("" if solo_foto else FO.query_riflesso(fonte), sorted(visti), emozione,
                          None if coda is None else [c for c, _ in coda], numero=len(voci) + 1,
                          **({"immagini": foto} if foto else {}))   # D2: la portata non passa dal Lux
        if coda is not None and isinstance(r.get("coda"), list):   # chi c'era tiene l'ora del suo recupero
            prima = dict(map(tuple, coda))
            coda = [[c, prima.get(c, adesso)] for c in r["coda"]]
        if voce:
            try:
                if portata:   # revisione: la consegna di questo messaggio e' la portata, non una scelta del Lux
                    voce["portata"] = True
                tr = r.get("traccia") or {}
                voce.update(candidati=[[n, round(p, 5), round(a, 4)] for n, p, a in tr.get("candidati", [])],
                            scelto=tr.get("scelti", []), senza=tr.get("senza", []),
                            oltre_soglia=tr.get("oltre_soglia", False), da_coda=tr.get("da_coda", []),
                            testa=tr.get("testa", []))   # Lux 1.22.0: il primo del richiamo
                VE.diario(voce)
            except Exception as e:
                C._diario({"via emotiva": f"diario non scritto: {e}"})
        if r.get("codici"):
            nuova = {"dopo": C._impronta(c if isinstance(c := msgs[i]["content"], str) else IM.testo(c)), "indice": i,
                     "codici": r["codici"], "risposta": r["risposta"], "tratti": True}
            voci = voci + [nuova]
            with _consegne_lock:
                tutte = _consegne_carica()
                tutte.pop(vecchia, None)     # la voce di prima del 10/11 passa alla chiave senza ora
                tutte[conv] = {"ts": time.time(), "voci": voci, "coda": coda or []}
                _consegne_salva(tutte, tieni=conv if flusso == "chat" else None)
    _rimetti(msgs, voci)
    vettore = None
    if nuova:
        ricordi = [(x["codice"], *VT._emo_del_ricordo(x)) for x in r.get("ricordi", [])]
        # RIFLESSO_COLLAUDO=1 blocca i vettori: mai più test che iniettano
        # sulla produzione (incidente del 14/07)
        # PIANO-STEERING-RIFLESSO 7c (11/11): il vettore lo accende _inoltra, nel ragionamento; con piu' codici
        # (catena di correzioni o ricordi della stessa dominante) quello a dose piu' alta (09/11: il massimo, niente media)
        if C.vettori_attivi() and not os.environ.get("RIFLESSO_COLLAUDO"):
            try:
                VT._usa_profilo()
                dosi = [x for c, _, emo, fat in ricordi if emo for x in [VT._dose(emo, VT._forza(c, emo), fat)] if x]
                if portata:   # D1: il vettore esatto dell'ultimo prima del pisolino
                    emo, dose = portata["vettore"]
                    vettore = (emo, dose, steering.strati(emo, dose))
                    fuori["vettore"] = vettore
                elif dosi:
                    emo, dose, _ = max(dosi, key=lambda x: x[2])   # dosi assolute e posizioni: si confronta f
                    vettore = (emo, dose, steering.strati(emo, dose))
                    fuori["vettore"] = vettore
            except Exception as e:
                C._diario({"vettore": f"non preparato: {e}"})
    if righe:   # 14/11: [emozione] in fondo al blocco, l'emozione del primo vettore del turno, fissa nel turno
        tag = _emozione_del_turno(msgs, flusso, vettore)
        fuori["senza"] = json.dumps(d).encode()
        MD._metti_metadati(msgs, righe + ([f"[{tag}]"] if tag else []), flusso)
    if nuova:
        # 30/09 persistenza: gli id servono alla notturna (solo diario)
        if portata:   # D6: senza nid ne' impronta, se no riconsolidamento, taratura e umore la conterebbero due volte
            C._diario({FO.TOOL_RICORDO: nuova["codici"], "vettore": [vettore[0], round(vettore[1], 5)] if vettore else None,
                       "flusso": flusso, "tratti": True, "portata": True})
        else:
            C._diario({FO.TOOL_RICORDO: nuova["codici"], "vettore": [vettore[0], round(vettore[1], 5)] if vettore else None,
                       "nid": [int(n) for _, n, _, _ in ricordi if n is not None], "flusso": flusso,   # 1.14.0: il momento
                       "tratti": True, "impronta": r.get("impronta")})   # Lux 1.22.0: barra-prefill imprime solo questa
    return json.dumps(d).encode()


# 1.24.0 (l'utente 13/11, fase 3, engrammi/PIANO-1.24-FONTI.md): correggicordo. Testi approvati il 13/11: non cambiarli.
R_CORRETTO = "Ricordo corretto. Il nuovo codice è {codice}."   # D7
R_DUBBIO = "mmm non sono sicura che questa informazione sia veritiera, questa fonte, non mi pare ancora credibile"   # D6
R_CODICE = "Non trovo questo ricordo: controlla il codice e scrivi il testo corretto."
LETTURE_N, LETTURE_MIN = 5, 30   # D10: ultime 5 pagine, solo negli ultimi 30 minuti (numeri provvisori di CC)
LUX_BASE = LUX.rsplit("/", 1)[0]
_letture = collections.deque(maxlen=200)   # (ts, id della chiamata, dominio) delle pagine lette, in ordine
_letture_visti = set()   # id gia' registrati, senza tetto: una lettura uscita dal registro non rientra come nuova
_letture_lock = threading.Lock()


def registra_letture(msgs):
    """le pagine lette nella richiesta, una volta sola per chiamata (Hermes rimanda tutta la storia a ogni giro)"""
    with _letture_lock:
        for i, s in FO.letture(msgs):
            if i not in _letture_visti:
                _letture.append((time.time(), i, s))
                _letture_visti.add(i)


def _recenti(adesso=None):
    """D10: i domini delle ultime LETTURE_N pagine, solo dentro gli ultimi LETTURE_MIN minuti"""
    adesso = time.time() if adesso is None else adesso
    with _letture_lock:
        ultime = list(_letture)[-LETTURE_N:]
    return list(dict.fromkeys(s for t, _, s in ultime if adesso - t <= LETTURE_MIN * 60))


def _lux_post(percorso, corpo, attesa=45):
    req = urllib.request.Request(LUX_BASE + percorso, json.dumps(corpo).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=attesa))


def correggicordo(args):
    """la risposta che l'agente riceve. D5/D10: rifiuto se fra le letture recenti c'e' un sito non certo; D3: la correzione
    entra subito (il Lux abbassa la fiducia dei siti del ricordo corretto)"""
    codice, testo = str(args.get("codice", "")).strip(), str(args.get("testo", "")).strip()
    recenti = _recenti()
    try:
        certi = _lux_post("/fiducia", {"siti": recenti})["certi"] if recenti else {}
        if not all(certi.get(s) for s in recenti):
            C._diario({"correggicordo": "rifiutata", "siti": recenti})
            return R_DUBBIO
        fonte = "@utente:localhost" if S._fonte_utente[0] else "@agente:localhost"
        r = _lux_post("/correggi", {"codice": codice, "testo": testo, "fonte": fonte, "siti": recenti})
    except urllib.error.HTTPError as e:
        return R_CODICE if e.code == 400 else R_GIU
    except Exception:
        return R_GIU
    C._diario({"correggicordo": r["codice"], "corretto": codice, "fonte": fonte, "siti": recenti})
    return R_CORRETTO.format(codice=r["codice"])
