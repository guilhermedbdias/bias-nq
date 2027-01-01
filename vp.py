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


def nos(d, passo=5, w=4, prom=.15):
    """HVN: preços com muito volume, picos do perfil alisado (20 pontos) que sobressaem pelo menos 15% do maior. [[preço, peso de 0 a 100]]"""
    vol = {}
    for h, l, v in zip(d["High"].values, d["Low"].values, d["Volume"].values):
        if v > 0 and h == h and l == l:
            a, b = int(np.floor(l / passo)), int(np.floor(h / passo))
            for k in range(a, b + 1):
                vol[k] = vol.get(k, 0.0) + v / (b - a + 1)
    if not vol:
        return []
    lo, hi = min(vol), max(vol)
    p = np.array([vol.get(k, 0.0) for k in range(lo, hi + 1)])
    g = np.exp(-.5 * (np.arange(-3 * w, 3 * w + 1) / w) ** 2)
    q = np.convolve(np.pad(p, 3 * w), g / g.sum(), "same")[3 * w:-3 * w]
    q = q / q.max()
    r = []
    for i in range(1, len(q) - 1):
        if q[i] >= q[i - 1] and q[i] > q[i + 1]:
            lado = []
            for y in (q[:i][::-1], q[i + 1:]):
                m = y > q[i]
                lado.append(y[:int(np.argmax(m)) if m.any() else len(y)].min())
            if q[i] - max(lado) >= prom:
                r.append([(lo + i + .5) * passo, int(round(q[i] * 100))])
    return r
