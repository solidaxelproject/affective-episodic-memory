#!/usr/bin/env python3
"""Vettori dello steering in uso in un npz senza torch (PIANO-MODULO-STEERING.md, l'utente 10/11/2026): un vettore per
emozione, copiato senza modifiche dal file della sua fonte (steering.fonti()), strati 15-31, con la norma di ogni strato.
Uso: /data/jspace/venv/bin/python esporta_vettori_steering.py [profilo, default occamy: profili/<nome>.json]"""
import json
import sys

import numpy as np
import torch

import profilo
import steering as ST

ST.usa(profilo.carica(sys.argv[1] if len(sys.argv) > 1 else "occamy"))   # 10/12 (PIANO-AGENTE-QWEN4, C3)

FILE = {"sé-medio": "vettori-se-medio", "sé-nuovo": "vettori-se-nuovi", "sé-esterno": "vettori-se-esterno",
        "sé-interno": "vettori-se-interno", "sé-proprio": "vettori-se-proprie"}
fonte = ST.fonti()
src = {f: torch.load(f"{ST.O}/{FILE[f]}.pt", weights_only=False)["vettori"] for f in set(fonte.values())}
np.savez(ST.VETTORI, strati=np.array(ST.STRATI), fonte=json.dumps(fonte, ensure_ascii=False),
         **{a: np.stack([src[f][a][l].float().numpy() for l in ST.STRATI]) for a, f in fonte.items()},
         # la norma calcolata da torch: con quella numpy i conti escono identici al bit alle prove (10/11)
         **{f"{a}|norma": np.array([src[f][a][l].float().norm().item() for l in ST.STRATI], dtype=np.float32)
            for a, f in fonte.items()})
print(f"{len(fonte)} vettori in {ST.VETTORI}")
