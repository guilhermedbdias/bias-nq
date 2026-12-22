#!/usr/bin/env python3
"""Lê a exportação do Journal do NQ Hub e diz onde se ganha, onde se perde e quanto custou cada hábito.
Uso: python3 analisar.py nq-journal-2026-12-22.json [--dias 7] [--de AAAA-MM-DD] [--ate AAAA-MM-DD] [--notas 40]"""
import argparse, json, random, statistics as st
from collections import defaultdict
from datetime import date, timedelta

SEM = "segunda terça quarta quinta sexta sábado domingo".split()


def num(v):
    try:
        return float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None


def mins(h):
    try:
        a, b = str(h).split(":")[:2]
        return int(a) * 60 + int(b)
    except ValueError:
        return None


def ler(t, d):
    e, s, sl, q, pnl = (num(t.get(k)) for k in ("entry", "exit", "sl", "qty", "pnl"))
    lado = -1 if t.get("dir") == "Short" else 1
    pts = lado * (s - e) if e is not None and s is not None else pnl / (q * (2 if t.get("inst") == "MNQ" else 20)) if q and pnl is not None else None
    a, b = mins(t.get("hora")), mins(t.get("hora2"))
    return {"d": d, "h": t.get("hora") or "", "m": a, "dur": (b - a) % 1440 if a is not None and b is not None else None, "dir": t.get("dir") or "", "inst": t.get("inst") or "", "q": q, "e": e, "s": s, "sl": sl,
            "pts": pts, "r": pts / sl if pts is not None and sl and sl > 0 else None, "pnl": pnl or 0.0, "mult": max(1, num(t.get("mult")) or 1), "fase": t.get("phase") or "", "grau": t.get("grade") or "", "tf": t.get("tf") or "",
            "setup": (t.get("setup") or "").strip(), "nota": (t.get("notes") or "").strip()}


def juntar(l):
    """A mesma entrada copiada para outra firma é uma decisão só."""
    vis, out = {}, []
    for t in l:
        k = (t["d"], t["h"], t["dir"], t["e"], t["s"])
        if t["h"] and t["e"] is not None and k in vis:
            vis[k]["copias"] += 1
            vis[k]["total"] += t["pnl"] * t["mult"]
            continue
        t.update(copias=1, total=t["pnl"] * t["mult"])
        vis[k] = t
        out.append(t)
    return out


def intervalo(l, n=4000):
    """Intervalo de 90% da média em R, a sortear dias inteiros (as trades do mesmo dia não são independentes)."""
    g = defaultdict(list)
    for t in l:
        if t["r"] is not None:
            g[t["d"]].append(t["r"])
    ds, rd, o = list(g.values()), random.Random(1), []
    if len(ds) < 5:
        return None
    for _ in range(n):
        x = [r for _ in ds for r in rd.choice(ds)]
        o.append(sum(x) / len(x))
    o.sort()
    return o[int(.05 * n)], o[int(.95 * n)]


def f(v, d=2):
    return ("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):.{d}f}".replace(".", ",")


def linha(nome, l):
    r = [t["r"] for t in l if t["r"] is not None]
    g = sum(t["pnl"] > 0 for t in l)
    return f"  {nome:<34} {len(l):>4} {"trade " if len(l) == 1 else "trades"}  {g / len(l) * 100:>3.0f}% ganhas  média {f(st.mean(r)) + 'R' if r else '–':>7}  soma {f(sum(r), 1) + 'R' if r else '–':>7}  ${sum(t['pnl'] for t in l):.0f}" + ("   (poucas)" if len(l) < 10 else "")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("ficheiro"); p.add_argument("--dias", type=int); p.add_argument("--de"); p.add_argument("--ate"); p.add_argument("--notas", type=int, default=40)
    a = p.parse_args()
    o = json.load(open(a.ficheiro, encoding="utf-8"))
    dias, planos = o.get("days") or {}, {}
    for k, v in (o.get("plans") or {}).items():       # plano-2026-12-5: sem zeros à esquerda
        q = k.split("-")
        if len(q) == 4 and all(x.isdigit() for x in q[1:]):
            try:
                planos["%04d-%02d-%02d" % tuple(map(int, q[1:]))] = json.loads(v) if isinstance(v, str) else v
            except ValueError:
                pass
    ate = a.ate or (max(dias) if dias else str(date.today()))
    de = a.de or (str(date.fromisoformat(ate) - timedelta(days=a.dias - 1)) if a.dias else "")
    ks = sorted(k for k in dias if de <= k <= ate)
    T = juntar(sorted((ler(t, k) for k in ks for t in dias[k].get("trades") or []), key=lambda t: (t["d"], t["m"] if t["m"] is not None else 9999)))
    sem = [k for k in ks if not dias[k].get("trades") and num(dias[k].get("pnlM")) is not None]
    if not T:
        print("Sem trades com detalhe neste período." + (f" Dias só com o PnL: {len(sem)}." if sem else ""))
        return
    por = defaultdict(list)
    for t in T:
        por[t["d"]].append(t)
    for l in por.values():
        for i, t in enumerate(l):
            t["n"], t["ant"] = i + 1, l[i - 1] if i else None
    R = [t["r"] for t in T if t["r"] is not None]
    G, P = [t for t in T if t["pnl"] > 0], [t for t in T if t["pnl"] < 0]
    print(f"PERÍODO {ks[0]} a {ks[-1]}: {len(T)} decisões em {len(por)} dias" + (f"; {len(sem)} só com PnL, fora das contas" if sem else ""))
    print(linha("Tudo (por conta, sem cópias)", T))
    if any(t["copias"] > 1 or t["mult"] > 1 for t in T):
        print(f"  Somando todas as contas: ${sum(t['total'] for t in T):.0f}")
    iv = intervalo(T)
    if iv:
        print(f"  Média verdadeira, com 90% de confiança: entre {f(iv[0])}R e {f(iv[1])}R." + (" Inclui zero: ainda não se sabe se há vantagem." if iv[0] <= 0 <= iv[1] else ""))
    if len(R) < len(T):
        print(f"  Sem stop registado, fora das contas em R: {len(T) - len(R)}")
    rg, rp = [t["r"] for t in G if t["r"] is not None], [t["r"] for t in P if t["r"] is not None]
    if rg and rp:
        print(f"  Ganho médio {f(st.mean(rg))}R, perda média {f(st.mean(rp))}R. Para empatar basta acertar {-st.mean(rp) / (st.mean(rg) - st.mean(rp)) * 100:.0f}%.")
    dg, dp = [t["dur"] for t in G if t["dur"]], [t["dur"] for t in P if t["dur"]]
    if len(dg) >= 5 and len(dp) >= 5:
        print(f"  Duração (mediana): ganhas {st.median(dg):.0f} min, perdidas {st.median(dp):.0f} min.")
    mx = k = 0
    for t in T:
        k = k + 1 if t["pnl"] < 0 else 0
        mx = max(mx, k)
    print(f"  Maior série de perdas: {mx}")

    def plano(t):
        return planos.get(t["d"]) or {}
    feitos = lambda d: sum(bool(v) for v in ((planos.get(d) or {}).get("c") or {}).values())
    H = [("Entrou até 15 min depois de perder", lambda t: t["ant"] and t["ant"]["pnl"] < 0 and t["m"] is not None and t["ant"]["m"] is not None and 0 <= t["m"] - (t["ant"]["m"] + (t["ant"]["dur"] or 0)) <= 15),
         ("Aumentou os contratos depois de perder", lambda t: t["ant"] and t["ant"]["pnl"] < 0 and t["q"] and t["ant"]["q"] and t["inst"] == t["ant"]["inst"] and t["q"] > t["ant"]["q"]),
         ("3.ª trade do dia ou mais", lambda t: t["n"] >= 3),
         ("Depois de 2 perdas no mesmo dia", lambda t: sum(x["pnl"] < 0 for x in por[t["d"]][:t["n"] - 1]) >= 2),
         ("Perdeu mais do que o stop (−1,1R)", lambda t: t["r"] is not None and t["r"] < -1.1),
         ("Sem stop registado", lambda t: t["sl"] is None),
         ("Contra o bias que escreveu", lambda t: (plano(t).get("bias"), t["dir"]) in (("Alta", "Short"), ("Baixa", "Long"))),
         ("Em dia marcado NO TRADE", lambda t: plano(t).get("dec") == "NO TRADE"),
         ("Checklist abaixo de metade", lambda t: t["d"] in planos and feitos(t["d"]) < 8),
         ("Qualidade B ou C", lambda t: t["grau"] in ("B", "C"))]
    print("\nHÁBITOS, do mais caro para o menos caro (podem repetir-se entre linhas)")
    L = [(n, [t for t in T if c(t)]) for n, c in H]
    for n, l in sorted((x for x in L if x[1]), key=lambda x: sum(t["r"] if t["r"] is not None else 0 for t in x[1])):
        print(linha(n, l))
        resto = [t["r"] for t in T if t not in l and t["r"] is not None]
        if resto and any(t["r"] is not None for t in l):
            print(f"  {'':<34} o resto: média {f(st.mean(resto))}R")
    vz = [n for n, l in L if not l]
    if vz:
        print("  Não aconteceu: " + "; ".join(vz))

    print("\nGRUPOS")
    for nome, ch in (("Hora", lambda t: t["h"][:2] + "h" if t["h"] else ""), ("Direção", lambda t: t["dir"]), ("Dia", lambda t: SEM[date.fromisoformat(t["d"]).weekday()]), ("Qualidade", lambda t: t["grau"]), ("POI", lambda t: t["tf"]), ("Conta", lambda t: t["fase"])):
        g = defaultdict(list)
        for t in T:
            if ch(t):
                g[ch(t)].append(t)
        for k in sorted(g):
            print(linha(f"{nome}: {k}", g[k]))
    N = [t for t in T if t["setup"] or t["nota"]][-a.notas:]
    if N:
        print("\nNOTAS (as mais recentes)")
        for t in N:
            print(f"  {t['d']} {t['h']} {t['dir']} {f(t['r'], 1) + 'R' if t['r'] is not None else '$%.0f' % t['pnl']} | {' / '.join(x for x in (t['setup'], t['nota']) if x)[:300]}")
    for k in ks[-10:]:
        if (dias[k].get("review") or "").strip():
            print(f"  Revisão de {k}: {dias[k]['review'].strip()[:300]}")


if __name__ == "__main__":
    main()
