#!/usr/bin/env python3
"""Diz se uma lista de trades mostra vantagem ou só sorte.
Uso: python3 avaliar.py trades.csv [--custo 4.5] [--controlo acaso.csv]
Aceita o CSV "Lista de trades" do TradingView ou um CSV com a coluna r (e data, opcional)."""
import argparse, csv, random, re, statistics as st, sys
from collections import defaultdict


def num(v):
    v = re.sub(r"[^\d,.\-−]", "", str(v or "")).replace("−", "-")
    if "," in v and "." in v:
        v = v.replace(",", "") if v.rfind(".") > v.rfind(",") else v.replace(".", "").replace(",", ".")
    elif "," in v:
        v = v.replace(",", "") if re.fullmatch(r"-?\d{1,3}(,\d{3})+", v) else v.replace(",", ".")
    try:
        return float(v)
    except ValueError:
        return None


def ler(f):
    raw = open(f, encoding="utf-8-sig", newline="").read()
    first = raw.split("\n", 1)[0]
    rows = list(csv.DictReader(raw.splitlines(), delimiter=";" if first.count(";") > first.count(",") else "\t" if first.count("\t") > first.count(",") else ","))
    if not rows:
        sys.exit("O ficheiro não tem linhas.")
    cols = [c for c in rows[0] if c]
    ach = lambda *p: next((c for q in p for c in cols if re.search(q, c.strip(), re.I)), None)
    cr = ach(r"^r$", r"^r[ _-]?mult")
    cv = cr or ach(r"^net p&?l(?! ?%)(?!.*%)", r"^p&l(?!.*%)", r"^profit(?!.*%)", r"^lucro(?!.*%)", r"^pnl", r"^resultado")
    if not cv:
        sys.exit("Não encontro a coluna do resultado. Colunas: " + ", ".join(cols))
    cd, cn, ct = ach(r"date", r"^data", r"time", r"^hora"), ach(r"^trade ?#", r"^trade number", r"^n\.?º", r"^#$"), ach(r"^type", r"^tipo")
    out, vis = [], {}
    for x in rows:
        v = num(x[cv])
        if v is None:
            continue
        t = (str(x[cd]).strip() if cd else "", v)
        if cn and ct:                       # TradingView: duas linhas por trade, entrada e saída
            sai = bool(re.search(r"exit|sa[ií]da", x[ct] or "", re.I))
            if x[cn] not in vis or sai:
                vis[x[cn]] = t
        else:
            out.append(t)
    out += list(vis.values())
    dt = [re.match(r"\d{4}-\d{2}-\d{2}", d) for d, _ in out]
    if all(dt):
        out.sort(key=lambda t: t[0])
    return [(m.group(0) if m else f"#{i}", v) for i, ((d, v), m) in enumerate(zip(out, dt))], "R" if cr else "$", all(dt)


def medias(l, n=5000):
    g = defaultdict(list)
    for d, v in l:
        g[d].append(v)
    ds, rd, o = list(g.values()), random.Random(1), []
    for _ in range(n):
        s = c = 0
        for x in rd.choices(ds, k=len(ds)):
            s += sum(x); c += len(x)
        o.append(s / c)
    return sorted(o)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("ficheiro"); p.add_argument("--custo", type=float, default=0.0); p.add_argument("--controlo")
    a = p.parse_args()
    l, u, datas = ler(a.ficheiro)
    l = [(d, v - a.custo) for d, v in l]
    V = [v for _, v in l]
    n = len(V)
    if n < 10:
        sys.exit(f"Só {n} trades: é pouco para dizer alguma coisa.")
    f = lambda v: ("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):.2f}".replace(".", ",") + u
    m, B = st.mean(V), medias(l)
    lo, hi, mau = B[int(.025 * len(B))], B[int(.975 * len(B))], sum(b <= 0 for b in B) / len(B)
    h1, h2, sem3 = st.mean(V[:n // 2]), st.mean(V[n // 2:]), sum(V) - sum(sorted(V)[-3:])
    g, pr = [v for v in V if v > 0], [v for v in V if v < 0]
    k = mx = 0; s = pico = queda = 0.0
    for v in V:
        k = k + 1 if v < 0 else 0; mx = max(mx, k); s += v; pico = max(pico, s); queda = max(queda, pico - s)
    print(f"Trades: {n}" + (f" em {len({d for d, _ in l})} dias, {l[0][0]} a {l[-1][0]}" if datas else " (sem datas legíveis: a ordem é a do ficheiro)") + (f", já com {a.custo:g}{u} de custo cada" if a.custo else ""))
    print(f"Média por trade: {f(m)}, com 95% de confiança entre {f(lo)} e {f(hi)}")
    print(f"Hipótese de a média verdadeira ser zero ou pior: {mau * 100:.0f}%")
    print(f"Ganhas: {len(g) / n * 100:.0f}%. Ganho médio {f(st.mean(g)) if g else '–'}, perda média {f(st.mean(pr)) if pr else '–'}")
    print(f"1.ª metade: {f(h1)}. 2.ª metade: {f(h2)}")
    print(f"Soma: {f(sum(V))}. Sem as 3 melhores: {f(sem3)}")
    print(f"Maior série de perdas: {mx}. Maior queda: {f(-queda)}")
    dif = None
    if a.controlo:
        c, uc, _ = ler(a.controlo)
        if uc != u:
            sys.exit(f"O controlo está em {uc} e o teste em {u}: têm de estar na mesma unidade.")
        c = [(d, v - a.custo) for d, v in c]
        C, rd = medias(c), random.Random(2)
        D = sorted(x - y for x, y in zip(rd.sample(B, len(B)), rd.sample(C, len(C))))
        dif = D[int(.025 * len(D))], D[int(.975 * len(D))]
        print(f"Controlo: {len(c)} trades, média {f(st.mean([v for _, v in c]))}. Diferença entre {f(dif[0])} e {f(dif[1])}")
    if m <= 0 or mau > .2 or (dif and dif[1] <= 0):
        ver = "NÃO MOSTRA VANTAGEM"
        falha = ["em média não ganha" if m <= 0 else "não ganha ao controlo" if dif and dif[1] <= 0 else "o ganho é tão pequeno que pode ser só sorte"]
    else:
        falha = [t for ok, t in ((n >= 100, f"só tem {n} trades, são precisas 100"), (lo > 0, "o intervalo inclui zero"), (h1 > 0 and h2 > 0, "uma das metades perde"),
                                 (sem3 > 0, "o lucro vem todo das 3 melhores trades"), (dif is None or dif[0] > 0, "não se distingue do controlo")) if not ok]
        ver = "PROMETE" if falha else "AGUENTA-SE"
    print(f"\nVEREDICTO: {ver}" + (" (" + "; ".join(falha) + ")" if falha else ""))
    if dif is None:
        print("Falta comparar com o acaso: usa --controlo antes de confiar.")


if __name__ == "__main__":
    main()
