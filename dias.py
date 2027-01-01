"""Os últimos dias do NQ na sessão de Nova Iorque com o gamma que cada strike tinha nesse dia, para o gráfico "5 dias".

De cada dia ficam as velas de 5 minutos, os contratos em aberto dessa manhã (a página faz a conta do gamma em cada vela)
e o preço do QQQ onde se negociou mais dinheiro. O dark pool por preço é pago, por isso não entra aqui nem se inventa."""
import json
import os
import numpy as np
import pandas as pd
import rails

NY = "America/New_York"
SESSOES = 6
JANELA = 0.5             # dólares do QQQ à volta do preço com mais dinheiro
CURTO = {"CPI": "CPI", "NFP": "Emprego", "PPI": "PPI", "PCE": "PCE", "ISM": "ISM", "Fed": "Fed"}


def rth(d, dia):
    m = d.index.hour * 60 + d.index.minute
    return d[(d.index.date == dia) & (m >= 570) & (m < 960)]


def dinheiro(x):
    """(preço, dólares) da faixa de meio dólar do QQQ onde se negociou mais dinheiro nesse dia. x = velas de 5 minutos com volume."""
    if not len(x) or "Volume" not in x or not x.Volume.sum() > 0:
        return None
    p = 0.1
    a = int(np.floor(x.Low.min() / p))
    b = np.zeros(int(np.ceil(x.High.max() / p)) - a + 1)
    for h, l, c, v in zip(x.High, x.Low, x.Close, x.Volume):
        i, j = int(np.floor(l / p)) - a, int(np.floor(h / p)) - a
        b[i:j + 1] += c * v / (j - i + 1)            # o volume da vela repartido por igual entre o low e o high
    n = int(round(JANELA / p))
    s = np.convolve(b, np.ones(n), "valid") if len(b) >= n else np.array([b.sum()])
    k = int(np.argmax(s))
    return round((a + k + n / 2) * p, 2), float(s[k])


def cadeia(ch):
    """Tabela de opções em listas: vencimentos e, por strike, [calls, puts, volatilidade ‰] de cada um."""
    exps = sorted(ch.exp.unique())
    L = []
    for k, g in ch.groupby("K"):
        z = {e: [int(c), int(p), int(round(float(iv) * 1000))] for e, c, p, iv in zip(g.exp, g.c, g.p, g.iv) if c + p > 0}
        if z:
            L.append([float(k), [z.get(e, 0) for e in exps]])
    return {"e": exps, "k": L}


def agenda(velha, ev, hoje):
    """Notícias fortes que aí vêm: as que já se conheciam mais as desta semana. [quando, nome curto]"""
    import quando
    K = {n: k for k, n in CURTO.items()}
    A = {(t[:10], n): [t, n] for t, n in velha if n not in K or not quando.mudou(ev, t[:10], K[n])}
    for e in ev + quando.ano(ev, pd.Timestamp(hoje)):
        k = next((k for nome, k, _ in quando.NOMES if e["name"].startswith(nome)), None)
        if k and e.get("imp") == 3:
            t = pd.Timestamp(e["t"]).tz_convert("UTC")
            A[(str(t.date()), CURTO[k])] = [t.strftime("%Y-%m-%dT%H:%M:%SZ"), CURTO[k]]
    return sorted(x for x in A.values() if str(hoje) <= x[0][:10] <= str((pd.Timestamp(hoje) + pd.Timedelta(days=35)).date()))


def run(d5, q5, q, f, px, now, day, ev, liq, out):
    """q = opções do QQQ (pode faltar); f = NQ por QQQ agora; day = sessão de hoje (date)."""
    le = lambda n, v: json.load(open(os.path.join(out, n))) if os.path.exists(os.path.join(out, n)) else v
    antes = {x["d"]: x for x in le("dias.json", {}).get("d", [])}
    hist = {t.split(";")[1]: t for t in le("gamma_hist.json", [])}
    m = now.hour * 60 + now.minute
    dias = sorted({d for d in d5.index.date if d <= day and len(rth(d5, d)) >= 3})[-SESSOES:]
    if day not in dias:
        dias.append(day)                              # antes da abertura vai só o gamma, para se ver onde pesa hoje
    z4, D, V = lambda v: round(float(v) * 4) / 4, [], []
    for d in dias:
        x, y, s = rth(d5, d), rth(q5, d), str(d)
        j = x.Close.reindex(y.index) / y.Close if len(y) else pd.Series(dtype=float)
        fd = float(j.median()) if j.notna().sum() >= 6 else float(f)      # medida nesse dia: a razão muda quando o contrato muda
        v = antes.get(s, {})
        c, fixo = v.get("c"), v.get("fixo", 0)
        if not fixo:
            if d == day and q is not None and len(q):
                c, fixo = cadeia(rails.chain(q, px / f, day)), int(now.date() == day and 535 <= m <= 660)
            elif s in hist:
                c, fixo = cadeia(rails.destexto(hist[s])), 1
        i = (x.index.hour * 60 + x.index.minute - 570) // 5
        D.append({"d": s, "f": round(fd, 4), "fixo": fixo, "c": c, "b": [[int(a)] + [z4(p) for p in b] for a, b in zip(i, x[["Open", "High", "Low", "Close"]].values)]})
        g = dinheiro(y)
        if g:
            V.append([s, z4(g[0] * fd), g[0], round(g[1] / 1e6)])
    r = {"updated": now.isoformat(), "day": str(day), "px": z4(px), "d": D, "vol": V, "liq": liq or [], "agenda": agenda(le("dias.json", {}).get("agenda", []), ev, now.date())}
    with open(os.path.join(out, "dias.json"), "w") as fh:
        json.dump(r, fh, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return r
