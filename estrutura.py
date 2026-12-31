"""Estrutura do NQ para a página Estrutura: swings, BOS, nível protegido, canais, zona de valor e perfil de volume.

Três escalas com a mesma conta: mês (velas de 1 hora), semana (velas de 15 minutos) e o quadro maior (60 dias, velas de 4 horas)."""
import json
import os
import numpy as np
import pandas as pd
from vp import STEP, profile, value_area

# sessões, vela, tamanho mínimo de um swing (em dias médios), número de canais
VISTAS = {"mes": (20, "1h", .85, 5), "semana": (5, "15min", .32, 6)}
MAIOR = ("4h", 1.6)
FATIAS = 84                  # fatias de preço no desenho do perfil
LINHA = (7, "15min")         # sessões e vela do gráfico de linha


def velas(d, regra):
    """Junta as velas de 5 minutos a partir das 18:00 de Nova Iorque, para não misturar duas sessões."""
    x = d.resample(regra, offset="2h" if regra == "4h" else None).agg({"Open": "first", "High": "max", "Low": "min", "Close": "last"})
    return x.dropna()


def swings(h, l, minimo):
    """Zigue-zague: [(vela, preço, 1 topo ou -1 fundo, vela que o confirmou)]. O último ainda não está confirmado (None)."""
    P, lado, a, b = [], 0, 0, 0              # a = topo candidato, b = fundo candidato
    for i in range(len(h)):
        if lado >= 0 and h[i] >= h[a]:
            a = i
        if lado <= 0 and l[i] <= l[b]:
            b = i
        if lado == 0:
            if h[i] - l[b] >= minimo and b < i:
                P.append((b, l[b], -1, i))
                lado, a = 1, i
            elif h[a] - l[i] >= minimo and a < i:
                P.append((a, h[a], 1, i))
                lado, b = -1, i
        elif lado > 0 and h[a] - l[i] >= minimo and i > a:
            P.append((a, h[a], 1, i))
            lado, b = -1, i
        elif lado < 0 and h[i] - l[b] >= minimo and i > b:
            P.append((b, l[b], -1, i))
            lado, a = 1, i
    if lado:
        P.append((a, h[a], 1, None) if lado > 0 else (b, l[b], -1, None))
    return P


def leitura(h, l, c, P):
    """Percorre as velas: BOS é um fecho para lá do último swing confirmado, a favor da estrutura.
    A estrutura vira quando um fecho passa o nível protegido (o extremo de onde saiu o último BOS)."""
    lado, prot, bos, usados, k, H, L = 0, None, None, set(), 0, None, None
    hist = []
    conf = [p for p in P if p[3] is not None]
    for i in range(len(c)):
        while k < len(conf) and conf[k][3] <= i:
            if conf[k][2] > 0:
                H = conf[k]
            else:
                L = conf[k]
            k += 1
        novo = None
        if lado > 0 and prot and c[i] < prot[1]:
            novo = (-1, prot, True)
        elif lado < 0 and prot and c[i] > prot[1]:
            novo = (1, prot, True)
        elif lado >= 0 and H and H[0] not in usados and c[i] > H[1]:
            novo = (1, H, False)
        elif lado <= 0 and L and L[0] not in usados and c[i] < L[1]:
            novo = (-1, L, False)
        if novo:
            lado, nivel, virou = novo
            usados.add(nivel[0])
            j = nivel[0]
            prot = (j + int(np.argmin(l[j:i + 1])), float(l[j:i + 1].min())) if lado > 0 else (j + int(np.argmax(h[j:i + 1])), float(h[j:i + 1].max()))
            bos = {"i": i, "de": int(nivel[0]), "v": float(nivel[1]), "lado": lado, "virou": virou}
            hist.append(bos)
    return lado, prot, hist


def canais(h, l, P, n):
    """Duas linhas paralelas à volta de cada perna: a inclinação é a da perna, a largura é a que apanha todas as velas."""
    out = []
    for p, q in list(zip(P[:-1], P[1:]))[-n:]:
        i, j = p[0], q[0]
        if j - i < 5:
            continue
        x = np.arange(i, j + 1)
        m = (h[i:j + 1] + l[i:j + 1]) / 2
        a, b = np.polyfit(x, m, 1)
        r = a * x + b
        out.append([int(i), int(j), *(round(float(v)) for v in (r[0] + (h[i:j + 1] - r).max(), r[-1] + (h[i:j + 1] - r).max(), r[0] + (l[i:j + 1] - r).min(), r[-1] + (l[i:j + 1] - r).min())), 1 if q[1] > p[1] else -1])
    return out


def perfil(d, lo, hi):
    vol = profile(d)
    va = value_area(vol)
    passo = max(STEP, int(np.ceil((hi - lo) / FATIAS / STEP)) * STEP)
    f = {}
    for b, v in vol.items():
        f[int(b * STEP // passo)] = f.get(int(b * STEP // passo), 0) + v
    mx = max(f.values())
    return va, {"passo": passo, "f": [[k * passo, round(v / mx * 100)] for k, v in sorted(f.items())]}


def vista(d5, day, px, R, sess, regra, tam, ncan):
    dias = sorted(d5.day[d5.day <= day].unique())[-sess:]
    antes = d5[d5.day <= day]
    B = velas(antes, regra)
    n0 = int((B.index < antes.index[antes.day >= dias[0]][0]).sum())
    h, l, c = B.High.values, B.Low.values, B.Close.values
    P = swings(h, l, tam * R)                       # com o que vem de trás, para a estrutura não começar do zero
    lado, prot, hist = leitura(h, l, c, P)
    d = antes[antes.day >= dias[0]]
    hi, lo = float(d.High.max()), float(d.Low.min())
    va, pf = perfil(d, lo, hi)
    H, L = h[n0:], l[n0:]
    ih, il = int(H.argmax()), int(L.argmin())
    dentro = [(i - n0, v, s) for i, v, s, f in P if i >= n0 and f is not None and i - n0 not in (ih, il)]
    # internos que contam: o último topo e o último fundo confirmados que não são os extremos do range
    inte = [next(([int(i), float(v), s] for i, v, s in reversed(dentro) if s == k), None) for k in (1, -1)]
    z = lambda x: round(float(x) * 4) / 4
    r = lambda b: None if b is None else {"t": int(B.index[b["i"]].timestamp()), "i": max(b["i"] - n0, 0), "de": max(b["de"] - n0, 0), "v": z(b["v"]), "lado": b["lado"], "virou": b["virou"]}
    return {"bars": [[int(t.timestamp()), *(z(v) for v in q)] for t, q in zip(B.index[n0:], B[["Open", "High", "Low", "Close"]].values[n0:])],
            "hi": [ih, z(hi)], "lo": [il, z(lo)], "int": [x and [x[0], z(x[1]), x[2]] for x in inte],
            "canais": canais(H, L, [(i - n0, v, s, f) for i, v, s, f in P if i >= n0], ncan),
            "lado": lado, "prot": prot and [max(prot[0] - n0, 0), z(prot[1])], "bos": r(hist[-1] if hist else None), "de": str(pd.Timestamp(dias[0]).date()),
            "va": va and {k: z(v) for k, v in va.items()}, "perfil": pf, "pos": round((px - lo) / (hi - lo) * 100)}


def maior(d5, day, R):
    B = velas(d5[d5.day <= day], MAIOR[0])
    h, l, c = B.High.values, B.Low.values, B.Close.values
    P = swings(h, l, MAIOR[1] * R)
    lado, prot, hist = leitura(h, l, c, P)
    z = lambda x: round(float(x) * 4) / 4
    t = lambda i: int(B.index[i].timestamp())
    b = hist[-1] if hist else None
    return {"zz": [[t(0), z(B.Open.iloc[0])]] * (P[0][0] > 0) + [[t(p[0]), z(p[1])] for p in P] + [[t(len(c) - 1), z(c[-1])]] if P else [], "lado": lado,
            "prot": prot and [t(prot[0]), z(prot[1])], "bos": b and {"t": t(b["i"]), "v": z(b["v"]), "lado": b["lado"], "virou": b["virou"]}, "de": str(B.index[0].date())}


def casca(x, y, s):
    """Casca convexa por cima (s=1) ou por baixo (s=-1) dos fechos."""
    H = []
    for p in zip(x, s * y):
        while len(H) > 1 and (H[-1][0] - H[-2][0]) * (p[1] - H[-2][1]) >= (p[0] - H[-2][0]) * (H[-1][1] - H[-2][1]):
            H.pop()
        H.append(p)
    return [(a, s * b) for a, b in H]


def tangente(x, y, s):
    """A linha de tendência que encosta aos topos (s=1) ou aos fundos (s=-1) a meio da janela, sem cortar nenhum fecho."""
    H, m, w = casca(x, y, s), (x[0] + x[-1]) / 2, x[-1] - x[0]
    a, b = next(((a, b) for a, b in zip(H[:-1], H[1:]) if a[0] <= m <= b[0]), (H[0], H[-1]))
    k = (b[1] - a[1]) / (b[0] - a[0])
    i, j = max(x[0], a[0] - .18 * w), min(x[-1], b[0] + .18 * w)
    return [round(float(i), 1), round(float(a[1] + k * (i - a[0]))), round(float(j), 1), round(float(a[1] + k * (j - a[0])))]


def desenhos(c):
    """Consolidações, curvas e canais no gráfico de linha. Cada janela leva uma nota e ficam as melhores que não se sobrepõem."""
    n, C, X = len(c), [], np.arange(len(c), dtype=float)
    for w in (14, 18, 24, 32, 42, 56, 72):
        ini = range(0, n - w + 1, 2)
        if not len(ini):
            continue
        G = np.array([np.ptp(c[i:i + w]) for i in ini])
        md = float(np.median(G)) or 1
        for i, g in zip(ini, G):
            y, x = c[i:i + w], np.arange(w) - (w - 1) / 2
            tot = ((y - y.mean()) ** 2).sum() or 1
            q = np.polyfit(x, y, 2)
            r2, fundo, meio = 1 - ((y - np.polyval(q, x)) ** 2).sum() / tot, abs(q[0]) * (w / 2) ** 2, -q[1] / (2 * q[0]) if q[0] else 1e9
            r1 = 1 - ((y - np.polyval(np.polyfit(x, y, 1), x)) ** 2).sum() / tot
            res = y - np.polyval(q, x)
            fora = abs(res.min() if q[0] > 0 else res.max())      # quanto a curva teria de sair do preço para não o cortar
            apice = np.polyval(q, meio) + (res.min() if q[0] > 0 else res.max()) if abs(meio) < w else 1e9
            if fora < .22 * g and abs(apice - (y.min() if q[0] > 0 else y.max())) < .08 * g and r2 > .74 and fundo > .55 * g and abs(meio) < .24 * w and g > .35 * md:
                C.append(((r2 - .5) * np.sqrt(w) * 1.25, i, i + w, "curva", q))
            elif g < .7 * md and r1 < .7:
                C.append(((.95 - g / md) * np.sqrt(w), i, i + w, "faixa", None))
            elif r1 > .86 and w >= 24:
                C.append(((r1 - .68) * np.sqrt(w), i, i + w, "canal", None))
    fica = []
    for z in sorted(C, key=lambda z: -z[0]):
        if all(min(z[2], k[2]) - max(z[1], k[1]) <= .08 * (z[2] - z[1]) for k in fica):
            fica.append(z)
    out = []
    for _, i, j, tipo, q in sorted(fica, key=lambda z: z[1]):
        x, y = X[i:j], c[i:j]
        if tipo == "curva":
            u = np.arange(j - i) - (j - i - 1) / 2
            r = y - np.polyval(q, u)
            d = r.min() if q[0] > 0 else r.max()        # encosta por fora
            a, b = u[0], u[-1]
            va, vb = np.polyval(q, a) + d, np.polyval(q, b) + d
            out.append(["c", i, round(float(va)), round((i + j - 1) / 2, 1), round(float(va + (2 * q[0] * a + q[1]) * (b - a) / 2)), j - 1, round(float(vb))])
            t = tangente(x, y, 1 if q[0] > 0 else -1)
            if abs(t[3] - t[1]) < .3 * np.ptp(y):            # a borda da curva só ajuda quando é quase plana
                out.append(["l", *t])
        else:
            out += [["l", *tangente(x, y, s)] for s in (1, -1)]
    return out


def linha(d5, day, R):
    """Gráfico de linha: fechos de 15 minutos com as consolidações desenhadas, a liquidez tirada e por tirar, as zonas dos extremos e a Ásia."""
    antes = d5[d5.day <= day]
    dias = sorted(antes.day.unique())[-LINHA[0]:]
    B = velas(antes[antes.day >= dias[0]], LINHA[1])
    h, l, c, n = B.High.values, B.Low.values, B.Close.values, len(B)
    z = lambda x: round(float(x) * 4) / 4
    liq = []
    for i, v, s, f in swings(h, l, .2 * R):
        if f is None:
            continue
        pas = np.flatnonzero(h[f + 1:] > v if s > 0 else l[f + 1:] < v)
        j = int(f + 1 + pas[0]) if len(pas) else None
        if (j is None or j - i >= 14) and all(abs(v - q[1]) > .025 * R or q[3] != s for q in liq):
            liq.append([int(i), z(v), j, s])
    # as que já foram tiradas: só as que demoraram mais; por tirar: as três mais perto de cada lado
    tir = sorted([q for q in liq if q[2] is not None], key=lambda q: q[0] - q[2])[:9]
    por = [q for s in (1, -1) for q in sorted([q for q in liq if q[2] is None and q[3] == s], key=lambda q: s * q[1])[:3]]
    zon = []
    for i, v, s, f in swings(h, l, .4 * R):
        if f is None:
            continue
        g = B.iloc[max(0, i - 2):i + 3]
        corpo = float(np.maximum(g.Open, g.Close).max() if s > 0 else np.minimum(g.Open, g.Close).min())
        alt = min(max(abs(v - corpo), .035 * R), .09 * R)
        lo, hi = (v - alt, v) if s > 0 else (v, v + alt)
        pas = np.flatnonzero(c[f + 1:] > hi if s > 0 else c[f + 1:] < lo)
        zon.append([int(i), int(f + 1 + pas[0]) if len(pas) else None, z(lo), z(hi), s])
    hm = np.array([t.hour * 60 + t.minute for t in B.index])
    sess = []
    for nome, a, b in (("Ásia", 1200, 1440), ("Londres", 120, 300), ("NY AM", 570, 660), ("NY PM", 810, 960)):
        m = (hm >= a) & (hm < b)
        k = np.flatnonzero(m & ~np.r_[False, m[:-1]])
        for i in k:
            j = i
            while j + 1 < n and m[j + 1]:
                j += 1
            if j - i >= 2 or j == n - 1:
                sess.append([nome, int(i), int(j), z(h[i:j + 1].max()), z(l[i:j + 1].min())])
    return {"c": [[int(t.timestamp()), z(v)] for t, v in zip(B.index, c)], "des": desenhos(c), "liq": tir + por, "zon": zon[-7:], "sess": sess}


def opcoes(q, f, primeiro):
    """Max pain do próximo vencimento e puts por cada call em aberto (opções do QQQ)."""
    if q is None or not len(q) or not f:
        return None
    o = q[q.oi > 0]
    e = [x for x in sorted(o.exp.unique()) if x >= primeiro]
    if not e:
        return None
    x = o[o.exp == e[0]]
    K = np.sort(x.K.unique())
    C, P = x[x.sgn > 0], x[x.sgn < 0]
    dor = [float((np.maximum(k - C.K, 0) * C.oi).sum() + (np.maximum(P.K - k, 0) * P.oi).sum()) for k in K]
    call = float(o.oi[o.sgn > 0].sum())
    k = float(K[int(np.argmin(dor))])
    return {"exp": e[0], "pain": round(k * f), "pk": k, "pcr": round(float(o.oi[o.sgn < 0].sum()) / call, 2) if call else None}


def run(d5, px, now, day, out, q=None, f=None):
    D = d5[d5.day < day].groupby("day").agg({"High": "max", "Low": "min"})
    R = float((D.High - D.Low).tail(20).mean())            # tamanho médio de uma sessão inteira
    r = {"updated": now.isoformat(), "day": str(day.date()), "px": round(px * 4) / 4, "R": round(R), "v": {k: vista(d5, day, px, R, *a) for k, a in VISTAS.items()}, "maior": maior(d5, day, R), "linha": linha(d5, day, R)}
    try:
        r["op"] = opcoes(q, f, str(day.date()))
    except Exception as e:
        print("max pain:", repr(e)[:120])
        r["op"] = None
    with open(os.path.join(out, "estrutura.json"), "w") as fh:
        json.dump(r, fh, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return r
