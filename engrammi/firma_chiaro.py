"""1.26.0 (l'utente 09/12, PIANO-FIRMA-IN-CHIARO.md): la firma in chiaro. Sul disco la firma e' il percentile per asse sulla
popolazione di riferimento del modello (p = 100 x Phi(z)); dentro il Lux resta z. Solo math e json: si importa da ogni
ambiente (spacy per il Lux, torch per firma_subito)."""
import json
import math

FORMATO_FIRMA = "percentile-1"
Z_MAX = 6.0   # taglio: niente 0 o 100 esatti (le firme vere stanno entro +-4,6)


def _phi(z):
    return 0.5 * math.erfc(-z / math.sqrt(2.0))


def _phi_inv(q):
    """inversa di Phi: stima razionale (Acklam) e due passi di Newton"""
    a = (-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02,
         -3.066479806614716e+01, 2.506628277459239e+00)
    b = (-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01,
         -1.328068155288572e+01)
    c = (-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549671010336521e+00,
         4.374664141464968e+00, 2.938163982698783e+00)
    d = (7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00)
    if q < 0.02425:
        t = math.sqrt(-2 * math.log(q))
        x = (((((c[0] * t + c[1]) * t + c[2]) * t + c[3]) * t + c[4]) * t + c[5]) / ((((d[0] * t + d[1]) * t + d[2]) * t + d[3]) * t + 1)
    elif q > 1 - 0.02425:
        t = math.sqrt(-2 * math.log(1 - q))
        x = -(((((c[0] * t + c[1]) * t + c[2]) * t + c[3]) * t + c[4]) * t + c[5]) / ((((d[0] * t + d[1]) * t + d[2]) * t + d[3]) * t + 1)
    else:
        t = (q - 0.5) ** 2
        x = (((((a[0] * t + a[1]) * t + a[2]) * t + a[3]) * t + a[4]) * t + a[5]) * (q - 0.5) / \
            (((((b[0] * t + b[1]) * t + b[2]) * t + b[3]) * t + b[4]) * t + 1)
    for _ in range(2):
        x -= (_phi(x) - q) / (math.exp(-x * x / 2) / math.sqrt(2 * math.pi))
    return x


def in_chiaro(firma):
    """firma in z {asse: z} -> in chiaro {asse: percentuale}; None resta None; un valore non finito e' un errore"""
    if firma is None:
        return None
    out = {}
    for e, v in _d(firma).items():
        if not math.isfinite(float(v)):
            raise ValueError(f"firma: {e} = {v} non e' un numero")
        out[e] = 100.0 * _phi(max(-Z_MAX, min(Z_MAX, float(v))))
    return out


def in_z(firma):
    """firma in chiaro {asse: percentuale} -> z {asse: z}, arrotondata a 9 decimali: le firme z ne hanno 3 e tornano
    identiche bit per bit fino a |z| = 5,25 circa (oltre, errore < 2e-8; le firme vere stanno entro +-4,6); None resta None"""
    if firma is None:
        return None
    return {e: round(_phi_inv(float(v) / 100.0), 9) for e, v in _d(firma).items()}


def controlla_formato(meta):
    """guardia: niente meta con le scale mescolate. Senza "formato_firma" le firme sono z (|z| <= 10); con
    "percentile-1" sono percentuali (fra 0 e 100 esclusi)"""
    formato = meta.get("formato_firma")
    if formato not in (None, FORMATO_FIRMA):
        raise ValueError(f"formato della firma sconosciuto: {formato!r}")
    for nid, r in meta.get("ricordi", {}).items():
        for e, v in (_d(r.get("firma")) or {}).items():
            if not math.isfinite(v) or (formato is None and abs(v) > 10) or (formato == FORMATO_FIRMA and not 0.0 < v < 100.0):
                raise ValueError(f"ricordo {nid}, {e} = {v}: non e' una firma {formato or 'z'}")


def _d(firma):
    return json.loads(firma) if isinstance(firma, str) else firma
