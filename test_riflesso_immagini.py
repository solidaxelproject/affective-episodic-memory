#!/usr/bin/env python3
"""1.27.0 fase 2 (PIANO-1.27-IMMAGINI): immagini nel riflesso. Senza server. Uso: python3 test_riflesso_immagini.py"""
import base64, hashlib, io, json, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
import riflesso_comune as C
import riflesso_immagini as IM

C.DIARIO = "/dev/null"   # mai il diario vero (come test_riflesso.py:28)
D = Path(tempfile.mkdtemp())
IM.TMP, IM.ARCHIVIO = D / "tmp", D / "arch"
IM.ARCHIVIO.mkdir()


def url(w, h, fmt="JPEG"):
    b = io.BytesIO()
    Image.fromarray(np.random.default_rng(w).integers(0, 255, (h, w, 3), np.uint8)).save(b, fmt)
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(b.getvalue()).decode()


# cornice di D12
for (w, h), atteso in {(3000, 4000): (768, 1024), (4000, 3000): (1024, 768), (5000, 5000): (768, 768),
                       (1108, 412): (1024, 381), (800, 600): (800, 600)}.items():
    assert IM.cornice(w, h) == atteso, (w, h, IM.cornice(w, h))
# 16 bit: idempotente (ripassare un'immagine gia' fatta non la cambia)
im = Image.open(io.BytesIO(base64.b64decode(url(64, 48).split(",")[1])))
assert np.array_equal(np.asarray(IM.a16(IM.a16(im))), np.asarray(IM.a16(im)))
# prepara: ridotta, a 16 bit, PNG nell'area temporanea, stesso risultato la seconda volta
u = url(1200, 1200)
nuovo, sha = IM.prepara(u)
dati = base64.b64decode(nuovo.split(",")[1])
assert Image.open(io.BytesIO(dati)).size == (768, 768) and (IM.TMP / f"{sha}.png").read_bytes() == dati
assert IM.prepara(u) == (nuovo, sha) and IM.prepara(nuovo)[0] == nuovo   # gia' pronta: uguale
# testo di un messaggio: parti testo unite, l'allegato di Hermes tolto
c = [{"type": "text", "text": "[utente] guarda\n\n[Image attached at: /home/x/img_1.png] [screenshot]"},
     {"type": "image_url", "image_url": {"url": u}}]
assert IM.testo(c) == "[utente] guarda" and IM.testo("[utente] ciao") == "[utente] ciao"
# normalizza: le immagini del turno (dall'ultimo user in poi), richiesta riscritta
corpo = {"messages": [{"role": "user", "content": [{"type": "image_url", "image_url": {"url": url(900, 900, "PNG")}}]},
                      {"role": "assistant", "content": "visto"}, {"role": "user", "content": c}]}
b2, turno = IM.normalizza(json.dumps(corpo).encode())
assert turno == [sha], turno
assert json.loads(b2)["messages"][2]["content"][1]["image_url"]["url"] == nuovo
assert IM.normalizza(b'{"messages": [{"role": "user", "content": "x"}]}')[1] == []
# parti: la riga del ricordo-immagine diventa l'immagine dell'archivio
px = "ab" * 32
Image.open(io.BytesIO(dati)).save(IM.ARCHIVIO / f"{px}.webp", lossless=True)
p = IM.parti(f"1°\nc0d1c3\n{IM.MARCA}{px}\n2°\nc0d2\nun testo")
assert [x["type"] for x in p] == ["text", "image_url", "text"], p
assert p[0]["text"] == "1°\nc0d1c3\n" and p[2]["text"] == "2°\nc0d2\nun testo"
assert np.array_equal(np.asarray(Image.open(io.BytesIO(base64.b64decode(p[1]["image_url"]["url"].split(",")[1])))),
                      np.asarray(Image.open(io.BytesIO(dati))))
assert IM.parti("1°\nc\nsolo testo") == "1°\nc\nsolo testo"
assert IM.parti(f"1°\nc\n{IM.MARCA}{'cd' * 32}") == "1°\nc"   # immagine assente: testo pulito, mai la riga cruda
(IM.ARCHIVIO / f"{'ef' * 32}.webp").write_bytes(b"rotto")
assert IM.parti(f"1°\nc\n{IM.MARCA}{'ef' * 32}") == "1°\nc"   # file rovinato: come assente, nessuna eccezione
# un ricordo-immagine fra i risultati degli strumenti non e' un'immagine nuova del turno
corpo2 = {"messages": [{"role": "user", "content": "[utente] cerca"},
                       {"role": "tool", "tool_call_id": "ricordo_x", "content": [{"type": "image_url", "image_url": {"url": u}}]}]}
assert IM.normalizza(json.dumps(corpo2).encode(), lambda m, msgs: m.get("tool_call_id", "").startswith("ricordo_"))[1] == []
assert IM.normalizza(json.dumps(corpo2).encode())[1] == [sha]
# image_url come stringa: preparata lo stesso
b3, t3 = IM.normalizza(json.dumps({"messages": [{"role": "user", "content": [{"type": "image_url", "image_url": u}]}]}).encode())
assert t3 == [sha] and json.loads(b3)["messages"][0]["content"][0]["image_url"]["url"] == nuovo
# chiave della conversazione: una foto sola non e' "[utente]" per tutte le sessioni
solo_foto = [{"type": "text", "text": "[utente]\n\n[Image attached at: /x.png]"}, {"type": "image_url", "image_url": {"url": nuovo}}]
assert IM.testo_chiave(solo_foto).startswith("[utente]data:image/png") and IM.testo_chiave(c) == "[utente] guarda"
print("test_riflesso_immagini: verde")

import os
os.environ["CODA_FIRMA"] = str(D / "coda.jsonl")
import importlib, riflesso_firma as FI
importlib.reload(FI)
esito = {"finish": "stop", "testo": "Un golden retriever sul prato.", "tool_calls": None}
FI._accoda_firma("chat", IM.testo(c), 1.0, esito, (), [sha])                  # testo + immagine
FI._accoda_firma("chat", "[utente]", 2.0, esito, (), [sha])                      # solo immagine
FI._accoda_firma("chat", "[utente]", 3.0, esito, (), [])                         # niente: come prima
righe = [json.loads(r) for r in open(D / "coda.jsonl")]
assert [r.get("testo") for r in righe] == ["guarda", esito["testo"], esito["testo"]], righe
assert righe[1]["immagini"] == [sha] and righe[2]["immagini"] == [sha] and "immagini" not in righe[0]
assert righe[1]["messaggio"] == 1.0 and righe[1]["mittente"] == "@utente:localhost"
print("test_riflesso_immagini (firma): verde")

import riflesso  # noqa: F401,E402  (percorsi e moduli come in produzione)
import riflesso_memoria as RM, riflesso_fonte as FO  # noqa: E402
voce = {"codici": ["c0d1c3aaaaaaaaaa"], "risposta": f"1°\nc0d1c3aaaaaaaaaa\n{IM.MARCA}{px}"}
t = RM._turni_tool(voce)[1]["content"]
assert isinstance(t, list) and t[1]["type"] == "image_url", t
msgs = RM._turni_tool(voce)
assert "c0d1c3aaaaaaaaaa" in FO._codici_nei_messaggi(msgs), FO._codici_nei_messaggi(msgs)
print("test_riflesso_immagini (consegna): verde")
# fase 3 (D16): impronte dei pixel delle foto di un messaggio, uguali a quelle del Lux e di luxifer
cnt = [{"type": "text", "text": "[utente]"}, {"type": "image_url", "image_url": {"url": nuovo}}]
im = Image.open(io.BytesIO(base64.b64decode(nuovo.split(",")[1]))).convert("RGB")
assert IM.impronte(cnt) == [hashlib.sha256(np.asarray(im).tobytes()).hexdigest()]
assert IM.impronte("[utente] ciao") == [] and IM.impronte([{"type": "image_url", "image_url": {"url": "http://x"}}]) == []
print("test_riflesso_immagini (impronte): verde")
# 15/12 (l'utente, PIANO-VISION-SOLO-IMMAGINE): l'immagine di vision_analyze arriva da sola, senza il testo di Hermes
img = {"type": "image_url", "image_url": {"url": url(40, 30, "PNG")}}
hermes = {"type": "text", "text": "Image loaded into your context — you can see it natively now. Use your built-in "
                                  "vision to answer the user.\n\nQuestion: Descrivi questa gif"}
ricordo_img = {"type": "text", "text": "N°1\nabc123\n"}
corpo = {"messages": [{"role": "user", "content": "[utente] guarda"},
                      {"role": "tool", "tool_call_id": "t1", "content": [hermes, img]},
                      {"role": "tool", "tool_call_id": "t2", "content": [ricordo_img, img]},
                      {"role": "tool", "tool_call_id": "t3", "content": [hermes]}]}
ms = json.loads(IM.normalizza(json.dumps(corpo).encode())[0])["messages"]
assert [p["type"] for p in ms[1]["content"]] == ["image_url"], ms[1]
assert ms[2]["content"][0] == ricordo_img and ms[3]["content"] == [hermes], "ricordi-immagine e testi soli intatti"
# D4 (l'utente 15/12, scelta 1): nei turni dopo Hermes la rimanda come stringa col segnaposto: resta solo "[screenshot]"
salvato = hermes["text"] + "\n[screenshot]"
corpo = {"messages": [{"role": "user", "content": "[utente] e questa?"},
                      {"role": "tool", "tool_call_id": "t1", "content": salvato},
                      {"role": "tool", "tool_call_id": "t2", "content": "risultato qualunque"}]}
ms = json.loads(IM.normalizza(json.dumps(corpo).encode())[0])["messages"]
assert ms[1]["content"] == "[screenshot]" and ms[2]["content"] == "risultato qualunque", ms
assert IM.normalizza(json.dumps({"messages": [corpo["messages"][2]]}).encode())[0] == \
    json.dumps({"messages": [corpo["messages"][2]]}).encode(), "senza vision il corpo non si riscrive"
print("test_riflesso_immagini (vision da sola): verde")
