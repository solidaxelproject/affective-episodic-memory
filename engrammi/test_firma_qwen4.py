# D4t di PIANO-AGENTE-QWEN4.md (10/12): la firma di un messaggio nuovo letta con Qwen4, come la fa firma_subito: profilo
# dal /props del server (FIRMA_URL, default la :8098 col GGUF del profilo qwen4; sola lettura), statistiche e vettori
# di Qwen4, z sui 44 assi, poi in chiaro (percentile 0-100) come entra nel meta del Lux, e ritorno in z esatto.
# Uso: cd engrammi && FIRMA_URL=... /data/jspace/venv/bin/python test_firma_qwen4.py   (il Python di firma-subito)
import os
import sys

os.environ["URL_FIRMA"] = os.environ.get("FIRMA_URL", "http://127.0.0.1:8098")
os.environ.pop("STATS_SE", None)   # dal profilo, come in produzione
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import firma_chiaro  # noqa: E402
import firma_subito as FS  # noqa: E402

s = FS.stats()["s"]
assert "qwen4" in s["lettore"].lower() and len(s["assi"]) == 44, s["lettore"]
FS.controlla_lettore()   # il server e' il lettore delle statistiche
assert abs(FS.FORTE_DELTA - s["forte_delta"]) < 1e-12, "FORTE_DELTA non preso dalle statistiche di Qwen4"

contesto = "[utente] oggi ho finito il lavoro sul modello nuovo"
testo = "[utente] sono felicissima, finalmente funziona tutto!"
f, salienza, dominante = FS.firma(contesto, testo)
assert len(f) == 44 and salienza == max(f.values()), f
chiaro = firma_chiaro.in_chiaro(f)
assert all(0 < p < 100 for p in chiaro.values()), chiaro
ritorno = firma_chiaro.in_z(chiaro)
assert max(abs(ritorno[a] - f[a]) for a in f) < 1e-6, "ritorno in z non esatto"
alte = sorted(chiaro.items(), key=lambda kv: -kv[1])[:5]
print("dominante", dominante, "salienza", round(salienza, 3), "| piu' alte:",
      ", ".join(f"{a} {p:.1f}%" for a, p in alte))
print("test_firma_qwen4: ok")
