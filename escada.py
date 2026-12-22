"""Escada de strikes: opções do QQQ, SPY e SPX por vencimento, para o site calcular gamma, vanna e delta em cada strike.

Só guarda contratos em aberto e volatilidade. As contas são feitas na página, com o preço do momento."""
import json
import os
from datetime import timedelta
import numpy as np
import options

DAYS = 11           # vencimentos até 11 dias
LADO = 24           # strikes para cada lado do preço
SYMS = [("QQQ", "QQQ"), ("SPY", "SPY"), ("SPX", "^SPX")]


def degrau(K, spot):
    """Passo da escada: 1 no QQQ e no SPY, 5 ou 10 no SPX."""
    k = np.sort(np.unique(K[np.abs(K / spot - 1) < 0.02]))
    return float(np.median(np.diff(k))) if len(k) > 3 else 1.0


def tabela(o, spot, day):
    """{exps, rows: [strike, [calls, puts, volatilidade ‰] por vencimento]} à volta do preço."""
    o = o[o.exp <= str(day + timedelta(days=DAYS))]
    exps = sorted(o.exp.unique())
    st = degrau(o.K.values, spot)
    o = o[(np.abs(o.K - spot) <= LADO * st + st / 2) & (np.abs(o.K / st - (o.K / st).round()) < 1e-6)]
    rows = []
    for k, g in o.groupby("K"):
        r = []
        for e in exps:
            z = g[g.exp == e]
            c, p = int(z.oi[z.sgn > 0].sum()), int(z.oi[z.sgn < 0].sum())
            r.append([c, p, int(round(float(z.iv.iloc[0]) * 1000))] if c + p else 0)
        rows.append([float(k), r])
    return {"spot": round(spot, 2), "exps": exps, "rows": rows}


def run(q, px, f, now, day, last_rth, preco, out):
    """q = opções do QQQ já lidas; preco(símbolo) devolve o último preço."""
    T = {}
    for nome, sym in SYMS:
        try:
            s = px / f if nome == "QQQ" else float(preco(sym if sym != "^SPX" else "^GSPC"))
            o = q if nome == "QQQ" else options.load(sym, s, now, last_rth, DAYS, True)[0]
            t = tabela(o, s, day)
            if len(t["rows"]) >= 10:
                T[nome] = t
        except Exception as e:
            print("escada sem", nome, repr(e))
    if "QQQ" not in T:
        raise ValueError("sem QQQ")
    json.dump({"updated": now.isoformat(), "day": str(day), "f": round(f, 4), "px": px, "t": T}, open(os.path.join(out, "escada.json"), "w"), separators=(",", ":"))
    return T
