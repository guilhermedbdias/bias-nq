"""Perfil de volume (POC e zona de 70% do volume)."""
import numpy as np

STEP = 10  # pontos por nível de preço no perfil


def profile(d):
    vol = {}
    for h, l, v in zip(d["High"].values, d["Low"].values, d["Volume"].values):
        if not (v > 0) or np.isnan(h) or np.isnan(l):
            continue
        lo, hi = int(np.floor(l / STEP)), int(np.floor(h / STEP))
        n = hi - lo + 1
        for b in range(lo, hi + 1):
            vol[b] = vol.get(b, 0.0) + v / n
    return vol


def value_area(vol):
    if not vol:
        return None
    tot = sum(vol.values())
    poc = max(vol, key=vol.get)
    lo = hi = poc
    acc = vol[poc]
    for _ in range(2000):
        if acc >= 0.7 * tot:
            break
        ups = [k for k in vol if k > hi]
        dns = [k for k in vol if k < lo]
        if not ups and not dns:
            break
        nu = min(ups) if ups else None
        nd = max(dns) if dns else None
        if nd is None or (nu is not None and (vol[nu] >= vol[nd] if nu - hi == 1 and lo - nd == 1 else nu - hi <= lo - nd)):
            hi = nu
            acc += vol[nu]
        else:
            lo = nd
            acc += vol[nd]
    return {"poc": poc * STEP + STEP / 2, "vah": hi * STEP + STEP, "val": lo * STEP}
