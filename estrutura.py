"""Estrutura do NQ em números, para a página Crítica: range, BOS, nível protegido, zona de valor e liquidez por tirar.

Duas escalas com a mesma conta: mês (velas de 1 hora) e semana (velas de 15 minutos). Não há desenho nenhum disto no site."""
import json
import os
import numpy as np
import pandas as pd
from vp import profile, value_area, nos

# sessões, vela, tamanho mínimo de um swing (em dias médios)
VISTAS = {"mes": (20, "1h", .85), "semana": (5, "15min", .32)}


def velas(d, regra):
    x = d.resample(regra).agg({"Open": "first", "High": "max", "Low": "min", "Close": "last"})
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


def vista(d5, day, px, R, sess, regra, tam):
    antes = d5[d5.day <= day]
    ini = sorted(antes.day.unique())[-sess:][0]
    B = velas(antes, regra)
    h, l, c = B.High.values, B.Low.values, B.Close.values
    lado, prot, hist = leitura(h, l, c, swings(h, l, tam * R))      # com o que vem de trás, para a estrutura não começar do zero
    d = antes[antes.day >= ini]
    hi, lo = float(d.High.max()), float(d.Low.min())
    va, b = value_area(profile(d)), hist[-1] if hist else None
    z = lambda x: round(float(x) * 4) / 4
    return {"lado": lado, "prot": prot and z(prot[1]), "bos": b and {"t": int(B.index[b["i"]].timestamp()), "v": z(b["v"]), "lado": b["lado"], "virou": b["virou"]},
            "lo": z(lo), "hi": z(hi), "va": va and {k: z(v) for k, v in va.items()}, "pos": round((px - lo) / (hi - lo) * 100)}


def liquidez(d5, day, R, sess=7, n=3):
    """Topos e fundos de 15 minutos que nenhuma vela voltou a passar: os mais perto de cada lado, [1 topo ou -1 fundo, preço, quando]."""
    x = d5[d5.day <= day]
    B = velas(x[x.day >= sorted(x.day.unique())[-sess:][0]], "15min")
    h, l = B.High.values, B.Low.values
    por = [[s, round(float(v) * 4) / 4, int(B.index[i].timestamp())] for i, v, s, f in swings(h, l, .2 * R)
           if f is not None and not ((h[f + 1:] > v).any() if s > 0 else (l[f + 1:] < v).any())]
    return [q for s in (1, -1) for q in sorted([q for q in por if q[0] == s], key=lambda q: s * q[1])[:n]]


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
    r = {"updated": now.isoformat(), "day": str(day.date()), "px": round(px * 4) / 4, "R": round(R), "v": {k: vista(d5, day, px, R, *a) for k, a in VISTAS.items()}, "liq": liquidez(d5, day, R),
         "hvn": nos(d5[d5.day.isin(sorted(d5.day[d5.day < day].unique())[-5:])])}
    try:
        r["op"] = opcoes(q, f, str(day.date()))
    except Exception as e:
        print("max pain:", repr(e)[:120])
        r["op"] = None
    with open(os.path.join(out, "estrutura.json"), "w") as fh:
        json.dump(r, fh, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return r
