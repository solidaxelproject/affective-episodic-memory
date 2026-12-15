"""Registro dei turni veri dell'agente (PIANO-SCHEMI-FASE4.md, S13; l'utente 14/12, D1-D4).

accendi("<processo>") nel punto di avvio: da li' sys.monitoring (Python 3.12) vede ogni funzione dell'agente (file dentro
RADICI) e scrive in schemi/turni/<processo>-AAAA-MM-GG.jsonl una riga per turno (la chiamata piu' esterna dell'agente in un
thread): funzioni attraversate con chiamate e tempi, eccezioni prese, esito. I cicli eterni (while True senza break ne'
return) scrivono a TRATTI di giri uguali, con il battito (ora dell'ultimo giro) in un file vuoto. Il modello non vede
niente; al primo errore interno la traccia si spegne da sola e l'agente continua.
Fase 5 (PIANO-SCHEMI-FASE5.md, D1-D3): i tratti di tempo proprio di ogni funzione (seg) e le attese sui lucchetti (att):
accendi avvolge i threading.Lock a livello di modulo e fcntl.flock. VINCOLO: accendi va chiamata prima di far partire
thread e server, cosi' nessun lucchetto e' tenuto mentre lo si avvolge.
"""
import ast
import atexit
import dis
import fcntl
import heapq
import hashlib
import inspect
import itertools
import json
import os
import signal
import sys
import textwrap
import threading
import time
import types

M = sys.monitoring
E = M.events
_QUESTO = os.path.abspath(__file__)
_QUI = os.path.dirname(_QUESTO)
RADICI = [_QUI + os.sep, "/data/workspace/memoria/"]   # D5: il repo di questo file (anche un worktree) + stato.py
DIR = os.path.join(_QUI, "schemi", "turni")
GIORNI = 7                                   # S13: registro a rotazione di 7 giorni
ETICHETTE = {"riflesso_cache._flusso"}       # D2: il valore restituito dice il tipo del turno (chat, pensatoio, altro)
LENTO, LENTO_S = 1.5, 0.050                  # D4: giro "diverso" se piu' lento di 1,5 volte e di 50 ms
ESCLUSE = {"StopIteration", "GeneratorExit", "StopAsyncIteration"}
SEG_MIN, TETTO = 0.001, 300                  # fase 5, D1: tratti e attese sotto 1 ms fuori; al massimo 300 tratti a turno

_tool = None
_proc = ""
_dir = DIR
_nomi = {}          # code -> "modulo.qualname" | False (fuori dall'agente)
_cicli = {}         # code -> offset della testa del while True eterno (dove salta all'indietro a fine giro) | False
_loc = threading.local()
_aperti = {}        # thread -> suo stato, finche' ha un turno o un ciclo aperto (per scriverli all'uscita)
_conta = itertools.count(1)   # next() e' atomico: niente id doppi fra i thread del riflesso (revisione del codice)
_giorno = [""]
_uscito = [None]   # esito dello script (accendi(script=True)): codice di sys.exit o eccezione non presa
_script = [None]   # stato del thread principale se accendi(script=True)
_attivo = [False]  # gli involucri dei lucchetti misurano solo finche' la traccia e' accesa
_avvolti = {}      # nome del lucchetto -> involucro (D2)
_LOCK = type(threading.Lock())
_flock_vero = fcntl.flock


def _nome(code):
    """nome 'modulo.qualname' di una funzione dell'agente, False per tutto il resto (in cache per code)"""
    n = _nomi.get(code)
    if n is None:
        f = code.co_filename
        f = "" if f.startswith("<") else os.path.abspath(f)   # '<frozen importlib...>' no (prova sul Lux vero 14/12);
        n = _nomi[code] = (f and f != _QUESTO and f.startswith(tuple(RADICI))   # relativo se gira come __main__
                           and code.co_flags & inspect.CO_OPTIMIZED   # i corpi di modulo e di classe (import) no
                           and os.path.splitext(os.path.basename(f))[0] + "." + code.co_qualname)
    return n


_DEF = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)


def _eterno(code):
    """while True senza break ne' return (le funzioni interne non contano, i cicli annidati solo per il return): restituisce
    le destinazioni del salto all'indietro della sua testa, cosi' un for o una comprensione dentro il giro non lo
    spezzano (revisione del codice 14/12, punti 4 e 5); False se non e' un ciclo eterno"""
    c = _cicli.get(code)
    if c is None:
        c = False
        try:
            fn = ast.parse(textwrap.dedent(inspect.getsource(code))).body[0]
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) or fn.name != code.co_name:
                fn = None   # genexpr, lambda: getsource da' le righe di chi le contiene
            w = next((w for w in _nodi(fn.body if fn else [])
                      if isinstance(w, ast.While) and isinstance(w.test, ast.Constant) and w.test.value is True
                      and not any(isinstance(x, ast.Return) for x in _nodi(w.body))
                      and not any(isinstance(x, ast.Break) for x in _nodi(w.body, cicli=True))), None)
            if w is not None:
                riga = code.co_firstlineno + w.lineno - 1
                c = frozenset(i.argval for i in dis.get_instructions(code)
                              if i.opname == "JUMP_BACKWARD" and i.positions.lineno == riga) or False
        except Exception:   # sorgente illeggibile (anche TokenError di tokenize, provato 14/12): non e' un ciclo
            pass
        _cicli[code] = c
    return c


def _nodi(corpo, cicli=False):
    """i nodi di un corpo senza entrare in funzioni e classi interne; cicli=True: neanche nei cicli annidati (un loro
    break non esce da quello di fuori)"""
    da = list(corpo)
    while da:
        x = da.pop()
        yield x
        if not isinstance(x, _DEF) and not (cicli and isinstance(x, (ast.While, ast.For))):
            da.extend(ast.iter_child_nodes(x))


def _st():
    """stato del thread: pila delle funzioni dell'agente aperte, turno o giro in corso, ciclo, tratto, prese"""
    s = getattr(_loc, "s", None)
    if s is None:
        s = _loc.s = types.SimpleNamespace(p=[], t=None, ciclo=None, testa=(), tr=None, prese=[], seg_t=0.0)
    return s


def _nuovo(radice):
    """un turno (o un giro) vuoto che comincia adesso"""
    return {"id": f"{_proc}-{os.getpid()}-{next(_conta)}", "t": time.time(), "t0": time.perf_counter(),
            "radice": radice, "etichetta": None, "f": {}, "err": {}, "seg": [], "uniti": 0}


def _radice(nome, frame):
    """nome della radice: 'rotta:<modulo> <METODO> <percorso>' per un gestore HTTP, se no 'funzione:<nome>'"""
    s = frame.f_locals.get("self") if frame is not None else None
    if s is not None and isinstance(getattr(s, "command", None), str) and isinstance(getattr(s, "path", None), str):
        return f"rotta:{nome.split('.', 1)[0]} {s.command} {s.path.split('?', 1)[0]}"
    return f"funzione:{nome}"


def _entra(code, frame):
    """una funzione dell'agente comincia o riprende: in cima alla pila; se la pila era vuota apre il turno o il ciclo"""
    nome = _nome(code)
    if not nome:
        return False
    s = _st()
    p = s.p
    if not p:
        testa = _eterno(code)
        if testa:
            s.ciclo, s.testa = code, testa
            M.set_local_events(_tool, code, E.JUMP)
            s.tr = {"tratto": None, "radice": f"ciclo:{nome}", "nome": nome}
            s.t = _nuovo(f"ciclo:{nome}")
            _battito(nome)
        else:
            s.ciclo = None
            s.t = _nuovo(_radice(nome, frame))
        _aperti[threading.get_ident()] = s
    adesso = time.perf_counter()
    if p and s.t is not None:
        _tratto(s.t, p[-1][1], s.seg_t, adesso)
    s.seg_t = adesso
    p.append([code, nome, adesso, 0.0])
    return True


def _esce(code, ret=None, exc=None, ritorno=False):
    """una funzione dell'agente esce: tempi nel turno; se era la radice chiude il turno (o il ciclo) e lo scrive"""
    s = _st()
    p = s.p
    if not p or p[-1][0] is not code:
        return
    _, nome, t, figli = p.pop()
    t1 = time.perf_counter()
    d = t1 - t
    turno = s.t
    if turno is None:
        return
    _tratto(turno, nome, s.seg_t, t1)
    s.seg_t = t1
    if p:
        p[-1][3] += d
    ciclo = s.ciclo
    if not (ciclo is code and not p):   # la radice di un ciclo non e' nelle funzioni del giro
        a = turno["f"].get(nome)
        if a is None:
            a = turno["f"][nome] = [0, t - turno["t0"], 0.0, 0.0, 0.0]
        a[0] += 1
        a[2] += d
        a[3] = max(a[3], d)
        a[4] += d - figli
    if ritorno and nome in ETICHETTE:
        turno["etichetta"] = str(ret)
    if p:
        return
    if ciclo is code:
        _giro(s, t1, exc)
        _chiudi_tratto(s)
        M.set_local_events(_tool, code, 0)
        s.ciclo = None
    else:
        turno["dur"] = t1 - turno["t0"]
        turno["esito"] = "ok" if exc is None else type(exc).__name__
        _scrivi_turno(turno)
    s.t = None
    s.prese = []   # niente eccezioni (traceback, frame, socket) tenute vive fra un turno e l'altro (revisione, punto 6)
    _aperti.pop(threading.get_ident(), None)


def _tratto(turno, nome, a, b):
    """D1: un pezzo di tempo proprio di `nome` da a a b (perf_counter). Unito al tratto prima se e' della stessa funzione
    a meno di SEG_MIN; da solo sotto SEG_MIN si scarta. Oltre 2 x TETTO si comprime subito: la lista non cresce senza
    limite in uno stream lungo"""
    seg = turno["seg"]
    a -= turno["t0"]
    b -= turno["t0"]
    if seg and seg[-1][0] == nome and a - seg[-1][2] < SEG_MIN:
        seg[-1][2] = b
    elif b - a >= SEG_MIN:
        seg.append([nome, a, b])
        if len(seg) > 2 * TETTO:
            _comprimi(turno)


def _comprimi(turno):
    """D1: unisce i tratti attorno ai buchi piu' corti finche' sono TETTO; il gruppo prende il nome di chi ci sta di piu'"""
    seg = turno["seg"]
    n = len(seg) - TETTO
    if n <= 0:
        return
    unisci = set(heapq.nsmallest(n, range(len(seg) - 1), key=lambda i: seg[i + 1][1] - seg[i][2]))
    nuovi, gruppo = [], [seg[0]]
    for i in range(1, len(seg)):
        if i - 1 in unisci:
            gruppo.append(seg[i])
            continue
        nuovi.append(_gruppo(gruppo))
        gruppo = [seg[i]]
    nuovi.append(_gruppo(gruppo))
    turno["seg"] = nuovi
    turno["uniti"] += n


def _gruppo(g):
    """un tratto solo da tratti consecutivi"""
    if len(g) == 1:
        return g[0]
    tempo = {}
    for x in g:
        tempo[x[0]] = tempo.get(x[0], 0.0) + x[2] - x[1]
    return [max(tempo, key=tempo.get), g[0][1], g[-1][2]]


def _fase5(turno):
    """campi seg, seg_uniti, att della riga (arrotondati a 0,1 ms)"""
    _comprimi(turno)
    r = {"seg": [[n, round(a, 4), round(b, 4)] for n, a, b in turno["seg"]]}
    if turno["uniti"]:
        r["seg_uniti"] = turno["uniti"]
    if turno.get("att"):
        r["att"] = turno["att"]
    return r


def _scrivi_turno(turno):
    """la riga del turno, coi tempi arrotondati al microsecondo"""
    _scrivi({"id": turno["id"], "proc": _proc, "t": round(turno["t"], 3), "dur": round(turno["dur"], 6),
             "radice": turno["radice"], "etichetta": turno["etichetta"], "f": _tondi(turno["f"]),
             "err": turno["err"], "esito": turno["esito"], **_fase5(turno)})


def _tondi(f):
    """aggregati delle funzioni arrotondati al microsecondo"""
    return {k: [v[0]] + [round(x, 6) for x in v[1:]] for k, v in f.items()}


def _giro(s, t1, exc=None):
    """un giro del ciclo e' finito (salto all'indietro o uscita): si unisce al tratto o lo chiude e ne apre un altro"""
    g = s.t
    if s.p:   # la radice del ciclo e' ancora aperta: il suo pezzo fino a qui sta nel giro
        _tratto(g, s.p[-1][1], s.seg_t, t1)
        s.seg_t = t1
    dur = t1 - g["t0"]
    tr = s.tr
    if exc is not None:
        g["err"].setdefault(tr["nome"], {})
        g["err"][tr["nome"]][type(exc).__name__] = g["err"][tr["nome"]].get(type(exc).__name__, 0) + 1
    uguale = (tr["tratto"] is not None and not g["err"] and not tr["err"] and set(g["f"]) == set(tr["f"])
              and not (dur >= LENTO * tr["primo"] and dur - tr["primo"] >= LENTO_S))
    if not uguale:
        _chiudi_tratto(s)
        tr.update(tratto=g["id"], t=g["t"], primo=dur, giri=0, dur=[dur, 0.0, dur], f={}, err=g["err"],
                  fase5=_fase5(g))   # D1: tratti e attese del primo giro del tratto
    tr["giri"] += 1
    tr["fine_t"] = g["t"] + dur
    tr["dur"][0] = min(tr["dur"][0], dur)
    tr["dur"][1] += dur
    tr["dur"][2] = max(tr["dur"][2], dur)
    for k, v in g["f"].items():
        a = tr["f"].setdefault(k, [0, 0.0, 0.0, 0.0])
        a[0] += v[0]
        a[1] += v[2]
        a[2] = max(a[2], v[3])
        a[3] += v[4]
    _battito(tr["nome"])
    s.t = _nuovo(tr["radice"])


def _chiudi_tratto(s):
    """scrive la riga del tratto aperto del ciclo"""
    tr = s.tr
    if not tr or tr.get("tratto") is None:
        return
    n = tr["giri"]
    if not n:   # SIGTERM arrivato fra l'apertura del tratto e il suo primo giro
        return
    _scrivi({"tratto": tr["tratto"], "proc": _proc, "radice": tr["radice"], "t": round(tr["t"], 3),
             "fine_t": round(tr["fine_t"], 3), "giri": n,
             "dur": [round(tr["dur"][0], 6), round(tr["dur"][1] / n, 6), round(tr["dur"][2], 6)],
             "f": {k: [v[0], round(v[1], 6), round(v[2], 6), round(v[3], 6)] for k, v in tr["f"].items()},
             "err": tr["err"], **tr["fase5"]})
    tr["tratto"] = None


def _battito(nome):
    """ora dell'ultimo giro di un ciclo eterno: solo la data di modifica di un file vuoto"""
    f = os.path.join(_dir, f"battito-{_proc}-{nome}")
    try:
        os.utime(f)
    except FileNotFoundError:
        open(f, "a").close()


def _scrivi(riga):
    """una riga nel file del giorno del processo; al cambio di giorno la rotazione"""
    g = time.strftime("%Y-%m-%d")
    if g != _giorno[0]:
        _giorno[0] = g
        _ruota()
    _append(os.path.join(_dir, f"{_proc}-{g}.jsonl"), riga)


def _append(f, riga):
    """una sola write in O_APPEND: righe intere anche fra thread e processi"""
    fd = os.open(f, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        os.write(fd, (json.dumps(riga, ensure_ascii=False) + "\n").encode())
    finally:
        os.close(fd)


def _ruota():
    """toglie i file dei turni piu' vecchi di GIORNI (avvii.jsonl resta)"""
    limite = time.time() - GIORNI * 86400
    for n in os.listdir(_dir):
        if n.endswith(".jsonl") and n != "avvii.jsonl":
            f = os.path.join(_dir, n)
            try:
                if os.path.getmtime(f) < limite:
                    os.unlink(f)
            except FileNotFoundError:   # un altro processo l'ha gia' tolto
                pass


def _scrivi_avvio():
    """ad accendi, prima di ogni turno (revisione del codice, punto 1): hash dei file dell'agente caricati, cosi' il controllo
    riconosce una messa in produzione dal codice che gira e non dai commit (revisione del piano, punto 6). Gli import
    pigri arrivati dopo non ci sono: il controllo confronta solo i file dei due avvii (revisione del codice, punto 2)"""
    file = {}
    for m in list(sys.modules.values()):
        f = os.path.abspath(getattr(m, "__file__", None) or "-")
        r = next((r for r in RADICI if f.startswith(r)), None)
        if r and f != _QUESTO:
            try:   # nome relativo alla sua radice: stesso codice = stesso elenco anche in un worktree
                file[f[len(r):]] = hashlib.sha1(open(f, "rb").read()).hexdigest()[:12]
            except OSError:
                pass
    file["traccia.py"] = hashlib.sha1(open(_QUESTO, "rb").read()).hexdigest()[:12]   # fase 5: cambiare solo lei e'
    # una messa in produzione (revisione del piano, punto 4)
    _append(os.path.join(_dir, "avvii.jsonl"), {"avvio": round(time.time(), 3), "proc": _proc, "pid": os.getpid(),
                                                "file": file, "lucchetti": lucchetti()})


# ---------- fase 5, D2-D3: attese sui lucchetti ----------

def _turno_id():
    """id del turno aperto nel thread, o None"""
    s = getattr(_loc, "s", None)
    return s.t["id"] if s is not None and s.t is not None else None


def _attesa(nome, t, chi, preso=True):
    """un'attesa di almeno SEG_MIN cominciata a t (perf_counter) nel turno aperto del thread; un acquire(timeout=...)
    scaduto ha un quinto campo "scaduta"; al massimo TETTO attese a turno (revisione del codice, punto 4)"""
    d = time.perf_counter() - t
    s = getattr(_loc, "s", None)
    if d >= SEG_MIN and s is not None and s.t is not None and len(s.t.setdefault("att", [])) < TETTO:
        s.t["att"].append([nome, round(t - s.t["t0"], 4), round(d, 4), chi] + ([] if preso else ["scaduta"]))


class _Lucchetto:
    """D2: involucro di un threading.Lock dell'agente; il lucchetto vero fa tutto, l'involucro guarda solo quanto si aspetta
    e chi lo teneva. `chi` sta qui e non nel thread: l'agente rilascia anche da un altro thread (riflesso_via_emotiva)"""
    __slots__ = ("_vero", "nome", "chi", "__weakref__")

    def __init__(self, vero, nome):
        """avvolge il lucchetto vero `vero` col nome del modello (modulo.attributo)"""
        self._vero, self.nome, self.chi = vero, nome, None

    def acquire(self, blocking=True, timeout=-1):
        """come Lock.acquire; se deve aspettare, l'attesa va nel turno"""
        if not blocking or not _attivo[0]:
            ok = self._vero.acquire(blocking, timeout)
        else:
            ok = self._vero.acquire(False)
            if not ok:
                t, chi = time.perf_counter(), self.chi
                ok = self._vero.acquire(True, timeout)
                try:
                    _attesa(self.nome, t, chi, ok)
                except Exception as e:
                    _guasto(e)
        if ok:
            try:
                self.chi = _turno_id() if _attivo[0] else None
            except Exception as e:
                _guasto(e)
        return ok

    def release(self):
        """come Lock.release, da qualunque thread"""
        self.chi = None
        self._vero.release()

    def __enter__(self):
        """with lucchetto:"""
        return self.acquire()

    def __exit__(self, *a):
        """fine del with"""
        self.release()

    def __getattr__(self, nome):
        """locked, _at_fork_reinit e il resto: quelli del lucchetto vero"""
        if nome == "_vero":   # oggetto senza slot (copy.copy): niente ricorsione (revisione del codice, punto 2)
            raise AttributeError(nome)
        return getattr(self._vero, nome)

    def __repr__(self):
        """come il lucchetto vero"""
        return repr(self._vero)


def _flock(fd, operation):
    """D3: fcntl.flock che misura le attese bloccanti chiamate da una funzione dell'agente; LOCK_NB e lo sblocco passano
    diretti, mai un tentativo in piu' (una conversione SH<->EX fallita toglierebbe il lucchetto che c'era)"""
    if not _attivo[0] or operation & fcntl.LOCK_NB or not operation & (fcntl.LOCK_EX | fcntl.LOCK_SH):
        return _flock_vero(fd, operation)
    t = time.perf_counter()
    try:
        return _flock_vero(fd, operation)
    finally:
        try:
            nome = _nome(sys._getframe(1).f_code)
            if nome:
                _attesa(nome.split(".", 1)[0] + ".flock", t, None)
        except Exception as e:
            _guasto(e)


def lucchetti():
    """nomi dei lucchetti avvolti (la pagina dice quali attese sono misurate)"""
    return sorted(_avvolti) + (["*.flock"] if fcntl.flock is _flock else [])


def _avvolgi():
    """D2: i threading.Lock a livello di modulo dei moduli dell'agente gia' caricati; D3: fcntl.flock del processo"""
    for m in list(sys.modules.values()):
        f = os.path.abspath(getattr(m, "__file__", None) or "-")
        if f == _QUESTO or not f.startswith(tuple(RADICI)):
            continue
        modulo = os.path.splitext(os.path.basename(f))[0]
        for k, v in list(vars(m).items()):
            if type(v) is _LOCK:
                n = f"{modulo}.{k}"
                if n not in _avvolti or _avvolti[n]._vero is not v:   # stesso nome, lucchetto diverso: mai fusi (punto 3)
                    _avvolti[n] = _Lucchetto(v, n)
                setattr(m, k, _avvolti[n])
    setattr(fcntl, "flock", _flock)


# ---------- callback di sys.monitoring: mai un'eccezione verso l'agente (revisione, punto 1: DISABLE solo dagli eventi
# locali PY_START, PY_RESUME, PY_RETURN, PY_YIELD, JUMP; dagli altri Python cambierebbe l'eccezione dell'agente) ----------

def _cb_entra(code, off):
    """PY_START, PY_RESUME"""
    try:
        if not _entra(code, sys._getframe(1)):
            return M.DISABLE
    except Exception as e:
        _guasto(e)


def _cb_throw(code, off, exc):
    """PY_THROW: un generatore o un context manager riprende con un'eccezione (o un close)"""
    try:
        _entra(code, None)
    except Exception as e:
        _guasto(e)


def _cb_ritorna(code, off, ret):
    """PY_RETURN: il valore restituito serve alle ETICHETTE"""
    try:
        if not _nome(code):
            return M.DISABLE
        _esce(code, ret=ret, ritorno=True)
    except Exception as e:
        _guasto(e)


def _cb_cede(code, off, ret):
    """PY_YIELD"""
    try:
        if not _nome(code):
            return M.DISABLE
        _esce(code)
    except Exception as e:
        _guasto(e)


def _cb_unwind(code, off, exc):
    """PY_UNWIND: la funzione esce con un'eccezione"""
    try:
        if _nome(code):
            _esce(code, exc=exc)
    except Exception as e:
        _guasto(e)


def _cb_preso(code, off, exc):
    """EXCEPTION_HANDLED: un'eccezione presa in una funzione dell'agente (ripiego, S14)"""
    try:
        nome = _nome(code)
        s = _st()
        if nome and s.t is not None and type(exc).__name__ not in ESCLUSE:
            e = s.t["err"].setdefault(nome, {})
            e[type(exc).__name__] = e.get(type(exc).__name__, 0) + 1
            s.prese = s.prese[-19:] + [(code, id(exc))]   # un with dentro un try ne apre piu' d'una (prova 14/12)
    except Exception as e:
        _guasto(e)


def _cb_rilancia(code, off, exc):
    """finally e with che rilanciano: la presa della stessa eccezione nella stessa funzione si annulla"""
    try:
        s = _st()
        i = next((i for i in range(len(s.prese) - 1, -1, -1) if s.prese[i][0] is code and s.prese[i][1] == id(exc)), None)
        if i is not None and s.t is not None:
            del s.prese[i]
            turno = s.t
            e = turno["err"].get(_nome(code), {})
            k = type(exc).__name__
            if e.get(k):
                e[k] -= 1
                if not e[k]:
                    del e[k]
                if not e:
                    turno["err"].pop(_nome(code), None)
    except Exception as e:
        _guasto(e)


def _cb_salto(code, off, dest):
    """JUMP, acceso solo sul codice dei cicli eterni: il salto alla testa del while True chiude un giro"""
    try:
        s = _st()
        if s.ciclo is not code:
            return M.DISABLE
        if dest in s.testa and len(s.p) == 1:
            _giro(s, time.perf_counter())
    except Exception as e:
        _guasto(e)


_EVENTI = (E.PY_START, E.PY_RESUME, E.PY_THROW, E.PY_RETURN, E.PY_YIELD, E.PY_UNWIND, E.EXCEPTION_HANDLED,
           E.RERAISE, E.JUMP)


def _spegni():
    """toglie tutti gli eventi e i callback: da qui la traccia non costa niente"""
    if _tool is None:
        return
    M.set_events(_tool, 0)
    for code in [c for c, v in _cicli.items() if v]:
        M.set_local_events(_tool, code, 0)
    for ev in _EVENTI:
        M.register_callback(_tool, ev, None)


def _guasto(e):
    """errore interno della traccia: si spegne, lascia una riga di guasto, l'agente continua"""
    try:
        _attivo[0] = False
        _spegni()
        _append(os.path.join(_dir, f"{_proc}-{time.strftime('%Y-%m-%d')}.jsonl"),
                {"guasto": f"{type(e).__name__}: {e}"[:300], "proc": _proc, "t": round(time.time(), 3)})
    except Exception:
        pass


def _fine():
    """uscita normale del processo: tratti e turno dello script aperti si scrivono"""
    try:
        s = _script[0]
        if s is not None and s.t is not None:
            adesso = time.perf_counter()
            _tratto(s.t, s.p[0][1], s.seg_t, adesso)   # il pezzo di script dopo l'ultima chiamata
            s.t["dur"] = adesso - s.t["t0"]
            s.t["esito"] = _uscito[0] or "ok"
            _scrivi_turno(s.t)
            s.t = None
        for s in list(_aperti.values()):
            if s.ciclo is not None and s.tr:
                _chiudi_tratto(s)
    except Exception as e:
        _guasto(e)


def _uscita():
    """atexit: scrive quello che e' aperto, poi spegne"""
    _fine()
    _spegni()   # alla chiusura di Python i callback restano senza modulo e stamperebbero errori (prova 14/12)


def _uscita_script(esci, hook):
    """accendi(script=True): l'esito del turno dello script e' il codice di sys.exit o l'eccezione non presa
    (la sentinella esce con 1 in CRITICO; revisione del codice, punto 10)"""
    def exit(codice=0):
        if codice not in (0, None):
            _uscito[0] = f"exit {codice}" if isinstance(codice, int) else "exit 1"
        return esci(codice)

    def excepthook(tipo, valore, tb):
        _uscito[0] = tipo.__name__
        return hook(tipo, valore, tb)
    return exit, excepthook


def _sigterm(prima):
    """gestore di SIGTERM (systemctl stop): scrive quello che e' aperto, poi fa quello che faceva il gestore di prima"""
    def h(sig, frame):
        _fine()
        if callable(prima):
            return prima(sig, frame)
        signal.signal(signal.SIGTERM, prima if prima is not None else signal.SIG_DFL)
        os.kill(os.getpid(), signal.SIGTERM)
    return h


def accendi(proc, script=False):
    """script=True: chi lavora a livello di modulo e' un turno solo, 'script:<proc>', chiuso all'uscita"""
    global _tool, _proc, _dir
    try:
        if _tool is not None:
            return
        _proc, _dir = proc, os.environ.get("SAM_TRACCIA_DIR") or DIR
        os.makedirs(_dir, exist_ok=True)
        libero = next((i for i in (4, 3) if M.get_tool(i) is None), None)
        if libero is None:
            raise RuntimeError("id di sys.monitoring occupati")
        M.use_tool_id(libero, "traccia-agente")
        _tool = libero
        # una riga per evento: il generatore degli schemi vede i callback come chiamati da accendi
        M.register_callback(_tool, E.PY_START, _cb_entra)
        M.register_callback(_tool, E.PY_RESUME, _cb_entra)
        M.register_callback(_tool, E.PY_THROW, _cb_throw)
        M.register_callback(_tool, E.PY_RETURN, _cb_ritorna)
        M.register_callback(_tool, E.PY_YIELD, _cb_cede)
        M.register_callback(_tool, E.PY_UNWIND, _cb_unwind)
        M.register_callback(_tool, E.EXCEPTION_HANDLED, _cb_preso)
        M.register_callback(_tool, E.RERAISE, _cb_rilancia)
        M.register_callback(_tool, E.JUMP, _cb_salto)
        atexit.register(_uscita)
        if threading.current_thread() is threading.main_thread():
            signal.signal(signal.SIGTERM, _sigterm(signal.getsignal(signal.SIGTERM)))
        _avvolgi()
        _attivo[0] = True
        _scrivi_avvio()
        if script:   # in fondo alla pila un posto finto che non esce mai: le funzioni chiamate dal modulo stanno dentro
            s = _script[0] = _st()
            s.t = _nuovo(f"script:{proc}")
            s.p.append([None, f"script:{proc}", time.perf_counter(), 0.0])
            s.seg_t = s.p[-1][2]   # revisione del codice, punto 1: il primo tratto parte da qui, non da 0
            sys.exit, sys.excepthook = _uscita_script(sys.exit, sys.excepthook)
        M.set_events(_tool, sum(ev for ev in _EVENTI if ev != E.JUMP))
    except Exception as e:
        _guasto(e)
