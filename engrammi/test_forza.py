#!/usr/bin/env python3
"""test di Lux.forza (PIANO-STEERING-RIFLESSO.md punto 7a, 11/11): dominante e S_e del punto 7 di PIANO-LUX-FASI, sola
lettura; la dominante e' emo_tag di memoria.db (memoria.dominante dal 09/11, memoria vuole torch e il Lux no). Uso: cd engrammi && /data/venv-spacy/bin/python test_forza.py"""
import lux_engrammi as X

L = X.Lux.struttura(X.DIR)
dom = {n: r["dominante"] for n, r in L.ricordi.items() if r.get("dominante")}   # 09/12: dalla 1.20.0 nel meta
S, nessuno = [], 0
for nid, emo in dom.items():
    s = L.forza(nid, emo)
    if s is None:
        nessuno += 1
        continue
    S.append(s)
# la misura del punto 5 (633 ricordi del Lux 1.13.0: mediana 1.13) valeva sulla firma grezza; dalla 1.15.0 la carica
# e' firma x fattore e S_e scende col fattore della dominante (test_tabella_115.py)
assert len(S) >= 633, len(S)

# a mano su un ricordo (09/12, formula della 1.18.0 "stessa proporzione"): S_e = somma di w_i x F0_i,e / somma delle
# cariche della nascita w0; w_i = cariche di adesso degli archi con C0 che toccano l'engramma i
nid = next(n for n in sorted(dom) if L.forza(n, dom[n]) is not None and "dominante_nascita" not in L.ricordi[n])
e = X.EMOZIONI.index(dom[nid])
w, w0 = {}, 0.0
for j in L.per_ricordo[nid]:
    if L.C0[j].any():
        for i in {int(L.A[j, 2]), int(L.A[j, 3])}:
            w[i] = w.get(i, 0.0) + float(L.C[j, e])
            w0 += float(L.C0[j, e])
atteso = sum(wi * float(L.F0[i, e]) for i, wi in w.items()) / w0
assert abs(L.forza(nid, dom[nid]) - atteso) < 1e-6
# 1.21.0 (D5): emozione presa dopo la nascita -> media delle F di adesso pesata con le cariche di adesso
nn = [n for n in sorted(L.ricordi) if "dominante_nascita" in L.ricordi[n] and L.ricordi[n].get("dominante")
      and L.ricordi[n]["dominante"] != L.ricordi[n]["dominante_nascita"] and L.forza(n, L.ricordi[n]["dominante"]) is not None]
for n in nn[:3]:
    e2 = X.EMOZIONI.index(L.ricordi[n]["dominante"])
    w2 = {}
    for j in L.per_ricordo[n]:
        if L.C0[j].any():
            for i in {int(L.A[j, 2]), int(L.A[j, 3])}:
                w2[i] = w2.get(i, 0.0) + float(L.C[j, e2])
    assert abs(L.forza(n, L.ricordi[n]["dominante"]) - sum(wi * float(L.F[i, e2]) for i, wi in w2.items()) / sum(w2.values())) < 1e-6
print(f"ramo della dominante dopo la nascita: {len(nn[:3])} ricordi controllati")
assert L.forza(-5, "joy") is None and L.forza(nid, "nessuna") is None, "ricordo o emozione sconosciuti"
print(f"test_forza: ok ({len(S)} ricordi, {nessuno} senza forza)")
