# riflesso_riepilogo.py: parte di riflesso.py, spostata con manutenzione/sposta_riflesso.py (PIANO-DIVISIONE-RIFLESSO.md).
import contextlib
import difflib
import functools
import json
import re
import subprocess
import time
from pathlib import Path
import riflesso_stato as S
import riflesso_comune as C
import riflesso_immagini as IM
import riflesso_vettore as VT
import riflesso_metadati as MD
import riflesso_cache as CA
import riflesso_taratura as TA


ATTESA_ALTRO_S = 300    # oltre, il riepilogo di quello scambio salta (valore di CC)


# --- riepilogo a catena di montaggio (l'utente 20/10, PIANO-RIEPILOGO-KV.md): dopo ogni risposta all'utente,
# l'agente scrive il succo dello scambio in una riga; le righe si accodano in una CW a parte (riepilogo.kv) e alla
# dormita diventano il blocco in testa alla chat nuova. Solo la chat, mai il pensatoio (20/10).
RIEPILOGO = Path("/data/memoria-episodica-affettiva/riepilogo.json")
RIEPILOGO_PROMUOVI = Path("/data/memoria-episodica-affettiva/.riepilogo-promuovi")   # lo scrive dormi-esegui.sh
RIEPILOGO_KV = "riepilogo.kv"
RIEPILOGO_BASE = "riepilogo-base.kv"   # K2 (10/11): la parte fissa sola, punto di partenza della CW nuova
# le righe della sessione, scritte dal riflesso; il file riparte vuoto a ogni sessione nuova
RIEPILOGO_LOG = Path("/data/workspace/memoria/logRiepilogo.md")
RIEPILOGO_TETTO = 40_000    # token (caratteri / 3): oltre, via le righe piu' vecchie. Valore di CC
INTESTAZIONE_RIEPILOGO = ("Ecco dov'ero rimasta, questo è il succo della conversazione fino al momento in cui mi "
                          "sono addormentata:")
# FASE E di PIANO-AGENTE-QWEN4 (piano syncache, l'utente 30/11 e 09/12): la riga la scrive Qwen4 nello slot 1, che vede solo
# lo scambio (D11), con la skill q273 finche' la chat dalla fine dell'ultimo riepilogo resta entro 50.000 token, oltre
# con la q272 (regola dei 50kt). Prompt IDENTICO al banco del ciclo (confronto_skill.py una_isolata con QWEN4=1 ISOLA=1
# PREFISSO=1 CKPT_FISSO=1 EFFORT=low TEMP=0.2 PENSIERO_TOKEN=700, D10). Skill accanto al codice, mai nel volume dell'agente (D6).
SINTESI = Path(__file__).resolve().parent / "sintesi"
SLOT_SINTESI = 1
SOGLIA_50KT = 50_000
ISTRUZIONE_RIEPILOGO = (   # ramo riepilogo-prefill 4a1ac86, seconda persona (16/11)
    "Devi scrivere il succo di quest'ultimo messaggio o di quello dell'utente se necessario: le informazioni salienti "
    "che vuoi conservare dell'ultimo scambio. Non i messaggi precedenti. Lo scrivi con la skill "
    "compressione-semantica, in una riga. Se necessario puoi inserire il codice di un ricordo che reputi utile per "
    "questo riassunto. Se in questo scambio ti è affiorato un ricordo, aggiungi il suo codice. Lo scrivi con "
    "write_file in /workspace/memoria/logRiepilogo.md.")
PREFILL_RIEPILOGO = ("<tool_call>\n<function=write_file>\n<parameter=path>\n/workspace/memoria/logRiepilogo.md\n"
                     "</parameter>\n<parameter=content>\n")
FINE_RIGA = "</parameter>"
PENSIERO_TOKEN = 700
RIGA_TOKEN = 2048
CAMPIONE = {"temperature": 0.2}
EFFORT = "low"
# 09/12: slot da 13.000 token; "se ci sono testi piu' lunghi si dividono in una seconda chiamata":
# 13.000 - prefisso q272 5.269 - istruzione e formato 136 - ragionamento 700 - riga 2.048 = 4.847
SCAMBIO_MAX = 4_847


SEPARATORE = "══"   # da questa riga in poi il system di Hermes cambia fra le sessioni (MEMORY, data)
CWSWITCH = re.compile(r"\[cwswitch\]", re.I)
# lo switch = la dormita di oggi: agente-dormi.path -> dormi-esegui.sh (sessione nuova + .riepilogo-promuovi)
DORMI_FLAG = Path("/data/workspace/memoria/.dormi-richiesto")
SWITCH_IN_CORSO = Path("/data/memoria-episodica-affettiva/.switch-in-corso")   # lo tiene dormi-esegui.sh mentre gira
SWITCH_RITENTA_S = 900   # switch chiesto ma nessuna promozione: si richiede dopo 15 min (valore di CC)
_switch = {"motivo": None, "chiesto": 0.0}   # motivo (rimandato o in attesa della promozione); ultima richiesta


def _q4(s):
    """il formato del FN scritto a mano -> formato stretto di Qwen4 (confronto_skill._q4 del banco, identico)"""
    return (s.replace("<think>\n\n</think>\n\n", "<think></think>").replace("\n</think>\n\n", "</think>")
            .replace("<|im_start|>assistant\n<think>\n", "<|im_start|>assistant\n<think>"))


def _completa(prompt, ckpt, **x):
    return C._chiedi("/completion", {"prompt": _q4(prompt), "cache_prompt": True, "id_slot": SLOT_SINTESI,
                                     "checkpoint_at": [ckpt], **CAMPIONE, **x})


def _resa_sintesi(skill, utente):
    corpo = skill.split("---", 2)[2] if skill.startswith("---") else skill   # via l'intestazione (name, description)
    return C._chiedi("/apply-template", {
        "messages": [{"role": "system", "content": "Ecco la skill:\n\n" + corpo.strip()},
                     {"role": "user", "content": utente}],
        "chat_template_kwargs": {"reasoning_effort": EFFORT}})["prompt"]


def _prefisso_sintesi(versione):
    """lo slot 1 riportato al prefisso della versione (system con la skill fino al messaggio dell'utente), dal suo file;
    il file si rifa' se manca o se la skill e' cambiata (impronta). Torna (skill, posizione del checkpoint fisso)"""
    skill = (SINTESI / f"SKILL-compressione-{versione}.md").read_text(encoding="utf-8")
    p0 = _resa_sintesi(skill, "§§§").split("§§§")[0]
    ckpt = len(C._chiedi("/tokenize", {"content": p0})["tokens"]) - 8   # come _pos_fissa del banco
    nome = f"sintesi-{versione}.kv"
    segno, imp = CA.KV_RAM / (nome + ".impronta"), C._impronta(p0)
    if not (segno.exists() and segno.read_text() == imp and CA._slot("restore", nome, SLOT_SINTESI)):
        _completa(p0, ckpt, n_predict=1)
        if not CA._slot("save", nome, SLOT_SINTESI):
            raise RuntimeError(f"save di {nome} fallita")
        segno.write_text(imp)
    return skill, ckpt


def _una_sintesi(skill, ckpt, utente, agente):
    resa = _resa_sintesi(skill, utente)
    if resa.endswith("<think>\n"):
        resa += "\n</think>\n\n"
    elif resa.endswith("<think>"):   # template di Qwen4: turno dell'agente gia' scritto, think vuoto
        resa += "</think>"
    prompt = (resa + agente + "<|im_end|>\n<|im_start|>user\n" + ISTRUZIONE_RIEPILOGO
              + "<|im_end|>\n<|im_start|>assistant\n<think>\n")
    ps = _completa(prompt, ckpt, n_predict=PENSIERO_TOKEN, stop=["</think>"])
    gen = _completa(prompt + (ps.get("content") or "").strip("\n") + "\n</think>\n\n" + PREFILL_RIEPILOGO, ckpt,
                    n_predict=RIGA_TOKEN, stop=[FINE_RIGA])
    return " ".join((gen.get("content") or "").split())


def _dividi(testo, posto, n):
    """a paragrafi, pezzi di al massimo posto token. ponytail: un paragrafo da solo oltre il tetto resta intero (lo
    slot ha ~1.400 token di margine sulla riga vista); a parole se capitasse"""
    pezzi, cur = [], ""
    for par in testo.split("\n\n"):
        prova = cur + "\n\n" + par if cur else par
        if cur and n(prova) > posto:
            pezzi.append(cur)
            prova = par
        cur = prova
    return pezzi + [cur]


def _pezzi(utente, agente):
    """l'utente 09/12 (R36): uno scambio oltre SCAMBIO_MAX token si divide in piu' chiamate: la risposta dell'agente a
    paragrafi, ogni pezzo col messaggio dell'utente. R38 (l'utente 10/12, [...]): se il messaggio dell'utente
    supera meta' dello spazio, si divide anche lui; pezzi dell'utente e dell'agente di al massimo meta' dello spazio, in
    ordine, e chi finisce prima lascia il vuoto. Torna [(utente, agente), ...]"""
    n = lambda t: len(C._chiedi("/tokenize", {"content": t})["tokens"])   # noqa: E731
    if n(utente) + n(agente) <= SCAMBIO_MAX:
        return [(utente, agente)]
    meta = SCAMBIO_MAX // 2
    if n(utente) <= meta:
        return [(utente, s) for s in _dividi(agente, SCAMBIO_MAX - n(utente), n)]
    h = C._HANDLE.match(utente)
    testa = f"[{h.group(1)}] " if h else ""
    ls = _dividi(utente[len(testa):], meta, n)
    ss = _dividi(agente, meta, n) if n(agente) > meta else [agente]
    return [(testa + (ls[k] if k < len(ls) else ""), ss[k] if k < len(ss) else "") for k in range(max(len(ls), len(ss)))]


def _sintesi(utente, agente, dopo_riepilogo):
    """la riga dello scambio, scritta nello slot 1; q273 entro i 50.000 token dalla fine dell'ultimo riepilogo, oltre
    q272 (09/12). Lo slot 1 torna al prefisso prima e dopo (30/11). Solo dentro _slot_libero"""
    versione = "q273" if dopo_riepilogo <= SOGLIA_50KT else "q272"
    skill, ckpt = _prefisso_sintesi(versione)
    righe = []
    try:
        for pl, ps in _pezzi(utente, agente):
            if righe:
                CA._slot("restore", f"sintesi-{versione}.kv", SLOT_SINTESI)
            righe.append(_una_sintesi(skill, ckpt, pl, ps))
    finally:
        with contextlib.suppress(Exception):
            CA._slot("restore", f"sintesi-{versione}.kv", SLOT_SINTESI)
    return " ".join(r for r in righe if r), versione


def _utente_sintesi(msgs):
    """D11 (30/11): il messaggio dell'utente come nei sintetici, "[utente] " + testo, senza ora e metadati"""
    c = next((m.get("content") for m in reversed(msgs) if m.get("role") == "user"), "")
    if isinstance(c, list):   # con un'immagine: solo il testo
        c = "\n".join(p.get("text") or "" for p in c if isinstance(p, dict) and p.get("type") == "text")
    h = C._HANDLE.match(C._ORA.sub("", c).strip())
    return f"[{h.group(1)}] {h.group(2).strip()}" if h else c


def _dopo_riepilogo(sistema, blocco, tools):
    """token della chat dalla fine dell'ultimo testo di riepilogo (il blocco nel system) alla fine (09/12);
    misurati sul prompt reso: nel template di Qwen4 i tools stanno in un system prima di quello di Hermes"""
    if not blocco or blocco not in sistema:
        return S._tok_cw["chat"]
    resa = C._chiedi("/apply-template", {"messages": [{"role": "system", "content": sistema},
                                                      {"role": "user", "content": "."}], "tools": tools})["prompt"]
    i = resa.find(blocco)
    fino = len(C._chiedi("/tokenize", {"content": resa[:i + len(blocco)]})["tokens"]) if i >= 0 else 0
    return S._tok_cw["chat"] - fino


def _riepilogo_carica():
    vuoto = {"blocco": [], "nuovi": []}
    try:
        st = json.loads(RIEPILOGO.read_text(encoding="utf-8"))
        return {"blocco": list(st["blocco"]), "nuovi": list(st["nuovi"])}
    except FileNotFoundError:
        return vuoto
    except Exception as e:
        C._diario({"riepilogo": f"riepilogo.json illeggibile, niente blocco: {e}"})
        return vuoto


def _riepilogo_salva(st):
    tmp = RIEPILOGO.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
    tmp.replace(RIEPILOGO)


def _blocco(righe):
    return INTESTAZIONE_RIEPILOGO + "\n" + "\n".join(righe) + "\n\n" if righe else ""


def _nel_tetto(righe):
    while righe and len(_blocco(righe)) / 3 > RIEPILOGO_TETTO:
        righe = righe[1:]
    return righe


def _riga_separatore(testo):
    """dove comincia la riga ══, -1 se manca"""
    i = testo.find(SEPARATORE)
    return testo.rfind("\n", 0, i) + 1 if i >= 0 else -1


def _con_blocco(system, righe):
    """il blocco subito prima della riga ══: prima il system e' fisso fra le sessioni e la cache lo riusa"""
    i = _riga_separatore(system)
    if i < 0:
        C._diario({"riepilogo": "riga ══ non trovata: blocco in fondo al system"})
        return system + "\n\n" + _blocco(righe)
    return system[:i] + _blocco(righe) + system[i:]


def _metti_blocco(d, righe):
    """in place sul corpo di una richiesta della chat"""
    msgs = d.get("messages", [])
    if righe and msgs and msgs[0].get("role") == "system":
        msgs[0]["content"] = _con_blocco(msgs[0]["content"], righe)


# R6 (l'utente 24/10, PIANO-REVISIONI-FUORI-CACHE.md): la parte fissa del system (prima di ══, elenco skill compreso)
# cambia nella chat solo quando nasce una CW del riepilogo nuova. Qui: la fissa con cui e' nata la chat in corso, quella
# di riepilogo.kv in formazione e l'elenco skill adottato a meta' sessione (sotto 20 righe del log)
FISSA = Path("/data/memoria-episodica-affettiva/riepilogo-fissa.json")
ELENCO_DA = "## Skills (mandatory)\n"   # i marcatori fissi di prompt_builder.py (build_skills_system_prompt)
ELENCO_A = "Only proceed without loading a skill if genuinely none are relevant to the task."
ELENCO_RIGHE = 20
_elenco_ok = [None]          # CONTROLLO della sessione: None = da fare, poi True/False
_fissa_avvisata = [False]    # la sostituzione va nel diario una volta per sessione
# l'elenco come lo compone Hermes (system_prompt.py:260-285, postura di default); model_tools riempie il registry
SKILLS_HERMES = """import json, sys
import model_tools
from agent.prompt_builder import build_skills_system_prompt
t = set(json.loads(sys.stdin.read()))
ts = {x for x in map(model_tools.get_toolset_for_tool, t) if x}
print("\\n" + json.dumps(build_skills_system_prompt(available_tools=t, available_toolsets=ts)))
"""


def _fissa_carica():
    try:
        st = json.loads(FISSA.read_text(encoding="utf-8"))
    except FileNotFoundError:
        st = {}
    except Exception as e:
        C._diario({"riepilogo": f"riepilogo-fissa.json illeggibile: {e}"})
        st = {}
    return {k: st.get(k) for k in ("chat", "riepilogo", "elenco")}


def _fissa_salva(st):
    tmp = FISSA.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
    tmp.replace(FISSA)


def _fissa(testo):
    """la parte del system prima della riga ══, None se manca"""
    i = _riga_separatore(testo)
    return testo[:i] if i >= 0 else None


def _elenco(testo):
    """l'elenco skill dentro il system, None se mancano i marcatori"""
    i = testo.find(ELENCO_DA)
    j = testo.find(ELENCO_A, i)
    return testo[i:j + len(ELENCO_A)] if i >= 0 and j >= 0 else None


# step d (l'utente 12/11, PIANO-MEMORY-A-B.md): nel system della chat B, la copia di MEMORY.md e USER.md tenuta dal
# codice, al posto della copia di Hermes (A); B sta nella base della cache (parte fissa + B) e cambia solo di notte.
# Le voci di A diverse da B vanno nel blocco "informazioni aggiornate", subito dopo il riepilogo
MEMORIA_B = Path("/data/memoria-episodica-affettiva/memoria-b.json")
# 4g.3 (l'utente 13/12, PIANO-MEMORY-B-SESSIONE): la A della sessione della chat; di notte B prende questa, non il disco
MEMORIA_A = Path("/data/memoria-episodica-affettiva/memoria-a-sessione.json")
_a_vista = [None]   # l'ultima A salvata: niente scrittura a ogni turno
MASTER = Path("/data/memoria-episodica-affettiva/master.json")   # parte fissa, coda e tools per rifare la base di notte
CODA_HERMES = "\n\nConversation started:"   # system_prompt.py: dopo MEMORY e USER, la riga della data
DELIM = "\n§\n"   # memory_tool.py ENTRY_DELIMITER
_TESTATA = re.compile(r"^═{46}\n(MEMORY|USER) .*\n═{46}\n", re.M)
TESTO_AGGIORNATE = "informazioni aggiornate"            # testi approvati dall'utente 12/11 sera
TESTO_OBSOLETE = "avviso! informazioni obsolete:"
SOGLIA_STESSA_VOCE = 0.5   # valore di CC: dentro un replace, la voce di A e' quella di B cambiata
# la resa di A come la fa Hermes (filtro delle minacce, deduplica, limiti del config, unione come system_prompt.py)
B_HERMES = """import json
from hermes_cli.config import load_config
from tools.memory_tool import MemoryStore
m = load_config()["memory"]
s = MemoryStore(memory_char_limit=m["memory_char_limit"], user_char_limit=m["user_char_limit"])
s.load_from_disk()
parti = [s.format_for_system_prompt("memory") if m.get("memory_enabled") else None,
         s.format_for_system_prompt("user") if m.get("user_profile_enabled") else None]
print("\\n" + json.dumps("\\n\\n".join(x.strip() for x in parti if x and x.strip())))
"""
HERMES_FERMO = ["docker", "run", "--rm", "-i", "--entrypoint", "python3",
                "-v", "agente-dati:/home/agente/.hermes",
                "-v", "/data/agente-docker/config.yaml:/home/agente/.hermes/config.yaml:ro",
                "agente", "-"]


def _parti(h):
    """(F, A, T): parte fissa, blocchi MEMORY e USER, coda da "Conversation started:"; None senza la coda"""
    j = h.rfind(CODA_HERMES)
    if j < 0:
        return None
    i = _riga_separatore(h[:j])
    i = i if i >= 0 else j + 2
    return h[:i], h[i:j], h[j + 2:]


def _base(f, b):
    return f + (b + "\n\n" if b else "")


def _voci(testo):
    """{"MEMORY": [...], "USER": [...]} dai blocchi resi da Hermes, riconosciuti dall'intestazione"""
    v, pezzi = {"MEMORY": [], "USER": []}, _TESTATA.split(testo)
    for nome, corpo in zip(pezzi[1::2], pezzi[2::2]):
        v[nome] = [x for x in corpo.rstrip("\n").split(DELIM) if x]
    return v


@functools.lru_cache(maxsize=4)
def _aggiornate(a, b):
    """le voci di A nuove o cambiate rispetto a B, nella forma nuova, e le voci tolte (testi dell'utente 12/11).
    difflib allinea le voci uguali anche se le posizioni scalano; dentro un replace le coppie per somiglianza"""
    va, vb = _voci(a), _voci(b)
    # 4g.4 (14/12): anche spostata fra MEMORY e USER
    tutte_a, tutte_b = set(va["MEMORY"] + va["USER"]), set(vb["MEMORY"] + vb["USER"])
    nuove, tolte = [], []
    for nome in ("MEMORY", "USER"):
        A, B = va[nome], vb[nome]
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, B, A, autojunk=False).get_opcodes():
            # una voce solo spostata non e' cambiata di contenuto
            ii = [i for i in range(i1, i2) if B[i] not in tutte_a]
            jj = [j for j in range(j1, j2) if A[j] not in tutte_b]
            nuove += [(nome, j) for j in jj]
            prese_i, prese_j = set(), set()
            for r, i, j in sorted(((difflib.SequenceMatcher(None, B[i], A[j]).ratio(), i, j)
                                   for i in ii for j in jj), reverse=True):
                if r >= SOGLIA_STESSA_VOCE and i not in prese_i and j not in prese_j:
                    prese_i.add(i)
                    prese_j.add(j)
            tolte += [B[i] for i in ii if i not in prese_i]
    if not nuove and not tolte:
        return ""
    righe = [TESTO_AGGIORNATE]
    for nome, j in nuove:
        righe += [f"{nome}, voce {j + 1}", va[nome][j]]
    if tolte:
        righe += [TESTO_OBSOLETE] + tolte
    return "\n".join(righe) + "\n\n"


def _b_carica(percorso=None):
    percorso = percorso or MEMORIA_B
    try:
        return json.loads(percorso.read_text(encoding="utf-8"))["testo"]
    except FileNotFoundError:
        return None
    except Exception as e:
        C._diario({"riepilogo": f"{percorso.name} illeggibile: {e}"})
        return None


def _b_o(a):
    """B dal file; al primo avvio B = la A di questa sessione (l'agente non vede cambiare niente), mai un B vuoto salvato"""
    b = _b_carica()
    if b is None:
        b = a
        if a:
            _b_salva(b)
    return b


def _b_salva(testo, percorso=None):
    percorso = percorso or MEMORIA_B
    tmp = percorso.with_suffix(".tmp")
    tmp.write_text(json.dumps({"testo": testo, "data": time.strftime("%Y-%m-%d %H:%M:%S")}, ensure_ascii=False),
                   encoding="utf-8")
    tmp.replace(percorso)


def _a_salva(a):
    if a and a != _a_vista[0]:
        _b_salva(a, MEMORIA_A)
        _a_vista[0] = a


def _b_da_hermes():
    """MEMORY.md e USER.md resi da Hermes: dal container acceso, se no da uno usa e getta sul volume"""
    try:
        p = subprocess.run(["docker", "exec", "-i", "agente", "python3", "-"], input=B_HERMES,
                           capture_output=True, text=True, timeout=60, check=True)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):   # es. a meta' dello stop dello switch
        p = subprocess.run(HERMES_FERMO, input=B_HERMES, capture_output=True, text=True, timeout=120)
        if p.returncode:
            raise RuntimeError(f"docker run: {p.stderr.strip()[-300:]}")
    return json.loads(p.stdout.strip().splitlines()[-1])


def _master_salva(m):
    try:
        if json.loads(MASTER.read_text(encoding="utf-8")) == m:
            return
    except (FileNotFoundError, ValueError):
        pass
    tmp = MASTER.with_suffix(".tmp")
    tmp.write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
    tmp.replace(MASTER)


def _taglio(resa):
    """nel prompt reso, dove comincia la coda di Hermes ("Conversation started:"); -1 se manca"""
    return resa.rfind(CODA_HERMES[2:])


def rifai_master():
    """notturna (POST /memoria-b): B = A e base della CW del riepilogo (cache master) rifatta, all'agente addormentata.
    4g.3 (13/12): A e' la copia della sessione della chat, mai piu' avanti di quella che l'agente ha in mano"""
    b = _b_carica(MEMORIA_A)
    if b is None:
        return "B invariato: nessuna copia della sessione della chat"
    _b_salva(b)
    try:
        m = json.loads(MASTER.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return "B aggiornato; master.json assente, la base la rifa' il primo riepilogo"
    with _slot_libero() as libero:
        if not libero:
            return "B aggiornato; slot occupato, la base la rifa' il primo riepilogo"
        if S._vettore_vivo[0]:
            VT.calma()
        if S._cw[0] == "pensatoio":
            CA._interrompi_pensatoio()
        if S._cw[0] in S.KV_FLUSSO:
            CA._slot("save", S.KV_FLUSSO[S._cw[0]])
        CA._cambia_cw("altro")   # la prossima richiesta di ogni flusso rimette la sua cache (_scambia)
        resa = C._chiedi("/apply-template", {
            "messages": [{"role": "system", "content": _base(m["fissa"], b) + m["coda"]},
                         {"role": "user", "content": "."}], "tools": m["tools"]})["prompt"]
        i = _taglio(resa)
        if i < 0:
            raise ValueError("coda di Hermes non trovata nel prompt reso")
        _base_riepilogo(resa[:i])
    return "B aggiornato, base rifatta"


def _avvisa_fissa(diversa):
    if diversa and not _fissa_avvisata[0]:
        _fissa_avvisata[0] = True
        C._diario({"riepilogo": "parte fissa della cache al posto di quella di Hermes (skill cambiate)"})


def _metti_fissa(d, righe=()):
    """in place sul corpo di una richiesta della chat: la base della cache (parte fissa + B) al posto di quella di
    Hermes, poi il blocco del riepilogo e le informazioni aggiornate (step d). Torna il system e i nomi dei tool di
    Hermes com'erano (per il riepilogo e per l'elenco)"""
    msgs = d.get("messages", [])
    if not msgs or msgs[0].get("role") != "system":
        return None
    h = msgs[0]["content"]
    hermes = {"system": h, "tools": [t["function"]["name"] for t in d.get("tools") or [] if t.get("function")]}
    p = _parti(h)
    if p is None:   # system senza "Conversation started:": come prima dello step d
        fc, i = _fissa_carica()["chat"], _riga_separatore(h)
        if fc and SEPARATORE in fc:   # base con B + A di Hermes = MEMORY due volte: system intatto
            C._diario({"riepilogo": "system di Hermes senza 'Conversation started:': base non messa"})
        elif fc and i >= 0:
            _avvisa_fissa(h[:i] != fc)
            msgs[0]["content"] = fc + h[i:]
        _metti_blocco(d, righe)
        return hermes
    try:
        msgs[0]["content"] = _system_chat(*p, righe)
    except Exception as e:   # il riepilogo ha comunque il system di Hermes
        C._diario({"riepilogo": f"base non messa: {e}"})
        _metti_blocco(d, righe)
    return hermes


def _system_chat(f, a, t, righe):
    try:
        _a_salva(a)
    except Exception as e:
        C._diario({"riepilogo": f"A della sessione non salvata: {e}"})
    fs = _fissa_carica()
    base = fs["chat"]
    if base is not None:
        _avvisa_fissa(not base.startswith(f))
    else:
        base = _base(f, _b_o(a))
        fs["chat"] = base
        _fissa_salva(fs)
    if not a:   # Hermes senza memory (load_from_disk fallito): mai dire all'agente che e' tutto obsoleto
        if SEPARATORE in base:
            C._diario({"riepilogo": "system di Hermes senza MEMORY e USER: niente informazioni aggiornate"})
        return base + _blocco(righe) + t
    return base + _blocco(righe) + _aggiornate(a, base) + t


def _skills_da_hermes(tools):
    p = subprocess.run(["docker", "exec", "-i", "agente", "python3", "-c", SKILLS_HERMES], input=json.dumps(tools),
                       capture_output=True, text=True, timeout=5, check=True)
    return json.loads(p.stdout.strip().splitlines()[-1])


def _elenco_hermes(hermes):
    """l'elenco skill come lo comporrebbe Hermes adesso, se e' cambiato e il log del riepilogo ha meno di 20 righe;
    None = niente da cambiare. Fuori dai lucchetti (docker exec ~0,5 s, misura 10/11; tetto 5 s: il riepilogo aspetta)"""
    if not hermes or _elenco_ok[0] is False or len(_riepilogo_carica()["nuovi"]) >= ELENCO_RIGHE:
        return None
    in_uso = _fissa_carica()["elenco"] or _elenco(hermes["system"])
    if in_uso is None:
        return None
    try:
        uscita = _skills_da_hermes(hermes["tools"])
    except Exception as e:      # es. durante lo switch: si salta il giro, il CONTROLLO resta da fare
        C._diario({"riepilogo": f"elenco skill non letto da Hermes: {e}"})
        return None
    if _elenco_ok[0] is None:   # CONTROLLO: a skill invariate Hermes deve dare l'elenco che sta nel system
        _elenco_ok[0] = uscita == in_uso
        if not _elenco_ok[0]:
            C._diario({"riepilogo": "elenco skill di Hermes diverso da quello del system: spento per la sessione"})
        return None
    return uscita if uscita != in_uso else None


def _turno_finito(corpo, esito):
    """l'ultima risposta a un messaggio dell'utente nella chat, comunque sia finita, mai a meta' di un giro di tool:
    il background review e il memory flush di Hermes non cominciano con "[", il pensatoio si', ma il suo flusso
    e' un altro. Il corpo e' quello SENZA metadati: il blocco in testa comincia sempre con "[" """
    if CA._flusso(corpo) != "chat" or esito.get("tool_calls") or esito.get("interrotta"):
        return False
    msgs = json.loads(corpo).get("messages", [])
    ultimo = next((m.get("content") for m in reversed(msgs) if m.get("role") == "user"), "")
    ultimo = ultimo if isinstance(ultimo, str) else IM.testo(ultimo)   # 1.27.0: anche i turni con immagine
    return ultimo.startswith("[")


def _deve_riassumere(corpo, esito):
    """solo la risposta FINALE a un messaggio dell'utente, finita bene e con del testo"""
    return esito.get("finish") == "stop" and bool((esito.get("testo") or "").strip()) and _turno_finito(corpo, esito)


@contextlib.contextmanager
def _slot_libero(scadenza=None):
    """10/11: i lucchetti del riepilogo, presi solo con lo slot libero da richieste estranee (cron, servizi di
    Hermes): rimettere la chat sotto una di loro faceva salvare come chat.kv lo stato di un'altra conversazione.
    Si aspetta fuori dai lucchetti (la colorazione di quella usa _vettore_lock). True = presi, False = tempo scaduto.
    Revisione 3.5.3, punto 2: si aspetta anche una risposta della chat in volo (senza scadenza: finisce sempre) e il
    suo salvataggio, se no il restore rimette il chat.kv di prima e lo stato del turno nuovo si perde"""
    scadenza = scadenza or time.time() + ATTESA_ALTRO_S
    while True:
        while S._altro_in_volo[0] or S._chat_in_volo[0]:
            if S._altro_in_volo[0] and time.time() > scadenza:
                yield False
                return
            time.sleep(0.5)
        if S._salva_ultimo[0]:
            S._salva_ultimo[0].join()
        S._vettore_lock.acquire()
        S._cw_lock.acquire()
        if not S._altro_in_volo[0] and not S._chat_in_volo[0]:
            break
        S._cw_lock.release()
        S._vettore_lock.release()
    try:
        yield True
    finally:
        S._cw_lock.release()
        S._vettore_lock.release()


def _riassumi(corpo, risposta, senza=None, scadenza=None, hermes=None, elenco=None):
    """la sintesi scrive il succo dello scambio nello slot 1, la riga va in coda al blocco nella CW del
    riepilogo, la chat torna nello slot 0. Tutto dentro i lucchetti: una richiesta della chat che arriva intanto
    aspetta (~6 s). Gli errori vanno solo nel diario: mai bloccare la parola dell'agente.
    Torna l'esito: ok/vuoto/fallito."""
    esito = "fallito"
    with _slot_libero(scadenza) as libero:   # 10/11: mai con una richiesta estranea nello slot
        if not libero:
            C._diario({"riepilogo": "saltato: una richiesta estranea tiene lo slot da troppo"})
            return "fallito"
        if S._vettore_vivo[0]:    # niente vettori di steering nel riepilogo
            VT.calma()
        try:
            if S._cw[0] == "pensatoio":
                CA._interrompi_pensatoio()     # come fa la chat (spec punto 4)
            if S._cw[0] != "chat":
                CA._scambia("chat")
            d = json.loads(corpo)
            tools = d.get("tools") or []
            st = _riepilogo_carica()
            riga, versione = _sintesi(_utente_sintesi(json.loads(senza or corpo).get("messages", [])), risposta,
                                      _dopo_riepilogo(d["messages"][0]["content"], _blocco(st["blocco"]), tools))
            riga = " ".join(CWSWITCH.sub("", riga).split())   # la sintesi puo' copiarlo dalla risposta dell'agente
            if not riga:
                C._diario({"riepilogo": f"riassunto vuoto ({versione})"})
                return "vuoto"
            st["nuovi"].append(riga)
            _riepilogo_salva(st)
            with RIEPILOGO_LOG.open("a", encoding="utf-8") as f:
                f.write(riga + "\n")
            # il system della CW del riepilogo: quello ORIGINALE di Hermes (R6), con l'elenco skill adottato,
            # e il blocco delle righe di questa sessione
            sistema = hermes["system"] if hermes else d["messages"][0]["content"].replace(_blocco(st["blocco"]), "", 1)
            fs = _fissa_carica()
            if elenco and elenco != fs["elenco"]:
                fs["elenco"] = elenco
                _fissa_salva(fs)
                C._diario({"riepilogo": "elenco skill nuovo nella CW del riepilogo"})
            vecchio = _elenco(sistema)
            if fs["elenco"] and vecchio:
                sistema = sistema.replace(vecchio, fs["elenco"], 1)
            righe_blocco = _blocco(_nel_tetto(st["nuovi"]))
            p = _parti(sistema)
            if p and not hermes:   # quello inoltrato ha gia' B e le informazioni aggiornate al posto di A
                raise ValueError("manca il system originale di Hermes")
            if p:   # step d: parte fissa + B (la master), poi il blocco delle righe, poi la coda di Hermes
                f, a, t = p
                base = _base(f, _b_o(a))
                sis = base + righe_blocco + t
                _master_salva({"fissa": f, "coda": t, "tools": tools})
            else:
                base, sis = _fissa(sistema), _con_blocco(sistema, _nel_tetto(st["nuovi"]))
            resa = C._chiedi("/apply-template", {
                "messages": [{"role": "system", "content": sis},
                             {"role": "user", "content": "."}],   # il template vuole un user: si taglia via
                "tools": tools})["prompt"]
            i = _taglio(resa) if p else _riga_separatore(resa)
            if i < 0:
                raise ValueError("fine del blocco non trovata nel prompt reso")
            if not resa[:i].endswith(righe_blocco):
                raise ValueError("blocco del riepilogo non trovato nel prompt reso")
            # parte fissa o B cambiate: riepilogo.kv divergerebbe a meta', si riparte dalla base
            if (CA.KV_RAM / RIEPILOGO_KV).exists() and fs["riepilogo"] in (None, base):
                CA._slot("restore", RIEPILOGO_KV)
            else:
                _base_riepilogo(resa[:i - len(righe_blocco)])
            C._chiedi("/completion", {"prompt": resa[:i], "n_predict": 1, "cache_prompt": True,
                                    "checkpoint_tag": "riepilogo"})   # K3: una riga, un checkpoint protetto
            if not CA._slot("save", RIEPILOGO_KV):
                raise RuntimeError("save di riepilogo.kv fallita")
            fs["riepilogo"] = base
            _fissa_salva(fs)
            esito = "ok"
        except Exception as e:
            C._diario({"riepilogo": f"fallito: {e}"})
        finally:
            ok = False
            try:
                ok = CA._slot("restore", S.KV_FLUSSO["chat"])
            except Exception:
                pass
            if not ok:      # lo slot tiene il riepilogo: la prossima richiesta della chat rifa' il restore
                C._diario({"riepilogo": "chat non rimessa nello slot"})
            S._cw[0] = "chat" if ok else "altro"
            # niente prefill anticipato con un'altra richiesta della chat o con lo switch in arrivo
            if ok and senza and not S._chat_in_volo[0] and S._tok_cw["chat"] <= S.SOGLIA_CW:
                try:
                    MD._anticipa(senza, risposta)
                except Exception as e:
                    C._diario({"metadati": f"prefill anticipato fallito: {e}"})
    return esito


def _base_riepilogo(fissa):
    """K2 (10/11): la CW del riepilogo nuova parte dalla cache BASE (solo la parte fissa del system, tools
    compresi), rifatta solo quando la parte fissa cambia. Solo dentro _cw_lock"""
    imp, segno = C._impronta(fissa), CA.KV_RAM / (RIEPILOGO_BASE + ".impronta")
    if (CA.KV_RAM / RIEPILOGO_BASE).exists() and segno.exists() and segno.read_text() == imp \
            and CA._slot("restore", RIEPILOGO_BASE):
        return
    C._chiedi("/completion", {"prompt": fissa, "n_predict": 1, "cache_prompt": True, "checkpoint_tag": "sistema"})
    if CA._slot("save", RIEPILOGO_BASE):
        segno.write_text(imp)


AVVISO_DA = 10   # D9 (30/11): l'avviso compare a 10 messaggi stimati


def _conta_turno():
    """D9, a fine turno dell'utente: conto acceso quando i messaggi stimati prima di SOGLIA_CW ((SOGLIA_CW - token
    della chat) / token medi a scambio della sessione) scendono a AVVISO_DA; poi cala di 1 a turno, senza ricalcolo.
    True = arrivato a 0 (switch automatico)"""
    c, tok = S._conto_cw, S._tok_cw["chat"]
    if c["inizio"] is None:
        c["inizio"] = tok
    elif c["n"] is not None:
        c["n"] = max(c["n"] - 1, 0)   # a 0 resta 0 finche' lo switch non arriva (revisione G3)
    else:
        c["turni"] += 1
        media = (tok - c["inizio"]) / c["turni"]
        if media > 0 and (S.SOGLIA_CW - tok) / media <= AVVISO_DA:
            c["n"] = AVVISO_DA
    return c["n"] == 0


def _forse_switch(motivo_turno=None, esito_riepilogo="non fatto"):
    """Fine di un turno dell'utente (K4, K15, K18): switch di CW se l'agente l'ha chiesto o se la chat supera i 100k,
    qualunque sia stato l'esito del riepilogo. Mai con una risposta della chat in volo (docker stop la taglierebbe):
    si rimanda alla fine di quella. Uno solo finche' non c'e' la promozione (revisione del blocco B, punto 1)."""
    motivo = motivo_turno or ("oltre 100k" if S._tok_cw["chat"] > S.SOGLIA_CW else _switch["motivo"])
    if not motivo or time.time() - _switch["chiesto"] < SWITCH_RITENTA_S \
            or SWITCH_IN_CORSO.exists() or RIEPILOGO_PROMUOVI.exists():   # uno switch c'e' gia' (es. mezzanotte)
        return
    if S._chat_in_volo[0]:
        _switch["motivo"] = motivo
        return
    DORMI_FLAG.touch()
    _switch.update(motivo=motivo, chiesto=time.time())   # fino a _promuovi: si richiede se la rotazione fallisce (3.5.3)
    C._diario({"cw": f"switch: {motivo} ({S._tok_cw['chat']} tok), riepilogo {esito_riepilogo}"})


def _fine_chat(corpo, esito, salva, senza=None, hermes=None):
    """dopo l'ultima risposta di un turno dell'utente: riepilogo (se la risposta e' finita bene), poi lo switch.
    Uno switch rimandato parte alla fine di qualunque richiesta della chat fuori da un giro di tool (3.5.3, 3b)"""
    if not _turno_finito(senza or corpo, esito):
        if _switch["motivo"] and not esito.get("tool_calls") and not esito.get("interrotta"):
            _forse_switch()
        return
    if salva:
        salva.join()    # il conteggio dei token resta quello della chat appena salvata
    fatto = "non fatto"
    try:
        if _deve_riassumere(senza or corpo, esito):
            try:
                elenco = _elenco_hermes(hermes)
            except Exception as e:     # mai saltare il riepilogo per l'elenco
                elenco = None
                C._diario({"riepilogo": f"elenco skill: {e}"})
            fatto = _riassumi(corpo, esito["testo"], senza, hermes=hermes,
                                        elenco=elenco)
    except Exception as e:      # K18: lo switch parte comunque
        fatto = f"fallito: {e}"
        C._diario({"riepilogo": fatto})
    try:   # D9: [cwswitch] dell'agente vale col conto acceso (avviso nei metadati)
        conto = S._conto_cw["n"] is not None
        motivo = "[cwswitch]" if conto and CWSWITCH.search(esito.get("testo") or "") else None
        motivo = "conto alla rovescia a 0" if _conta_turno() else motivo
        _forse_switch(motivo, fatto)
    except Exception as e:
        C._diario({"cw": f"switch non chiesto: {e}"})


def _promuovi():
    """Prima richiesta della chat dopo una dormita (flag di dormi-esegui.sh): le righe della sessione chiusa
    diventano il blocco, riepilogo.kv (parte fissa + blocco gia' in cache) diventa la chat nuova e il riepilogo
    riparte da una CW vuota. Solo dentro _cw_lock."""
    if not RIEPILOGO_PROMUOVI.exists():
        return
    st = _riepilogo_carica()
    # revisione del blocco B, punto 1: un secondo switch prima di righe nuove tiene il blocco appena promosso
    blocco = _nel_tetto(st["nuovi"]) if st["nuovi"] else st["blocco"]
    if st["nuovi"] and len(blocco) < len(st["nuovi"]):
        C._diario({"riepilogo": f"oltre il tetto: tolte {len(st['nuovi']) - len(blocco)} righe vecchie"})
    _riepilogo_salva({"blocco": blocco, "nuovi": []})
    RIEPILOGO_LOG.write_text("", encoding="utf-8")   # la sessione nuova riparte da un log vuoto
    RIEPILOGO_PROMUOVI.unlink()
    TA.dimentica()   # 1.28.0 (D7): il turno salvato per la taratura era della CW di prima
    S._tok_cw["chat"] = 0     # il conteggio della chat vecchia non deve chiedere un altro switch
    _switch.update(motivo=None, chiesto=0.0)
    S._conto_cw.update(inizio=None, turni=0, n=None)
    kv = CA.KV_RAM / RIEPILOGO_KV
    fs = {"chat": None, "riepilogo": None, "elenco": None}   # R6: la chat nuova ha la parte fissa di riepilogo.kv
    if kv.exists():
        if S._cw[0] in S.KV_FLUSSO and S._cw[0] != "chat":
            if S._cw[0] == "pensatoio":
                CA._interrompi_pensatoio()
            CA._slot("save", S.KV_FLUSSO[S._cw[0]])
        if CA._slot("restore", RIEPILOGO_KV):
            fs["chat"] = _fissa_carica()["riepilogo"]
        CA._cambia_cw("chat")
    _fissa_salva(fs)
    _elenco_ok[0], _fissa_avvisata[0] = None, False
    for f in (kv, CA.KV_RAM / (RIEPILOGO_KV + ".ckpt")):
        f.unlink(missing_ok=True)
    C._diario({"riepilogo": f"dormita: {len(blocco)} righe nel blocco della chat nuova"})
