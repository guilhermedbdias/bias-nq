#!/usr/bin/env python3
"""Simula uma conta de prop firm: hipótese de passar ou rebentar, por risco. Só usa a biblioteca padrão.
Uso: python3 conta.py --alvo 3000 --perda 2000 --acerto 40 --rr 2 --stop 40"""
import argparse, random


def simular(risco, a, n=3000, semente=7):
    rd, p, passa, rebenta, dias = random.Random(semente).random, a.acerto / 100, 0, 0, []
    for _ in range(n):
        b = pico = float(a.feito)
        chao, fim, d = b - a.margem, 0, 0
        while d < 250 and not fim:
            d += 1
            hoje = perdas = 0
            for _ in range(a.tpd):
                g = rd() < p
                x = risco * a.rr if g else -risco
                b += x; hoje += x; perdas += not g
                if b <= chao:
                    fim = -1; break
                if b >= a.alvo:
                    fim = 1; break
                if a.tipo == "direto":
                    pico = max(pico, b); chao = max(chao, min(a.trava, pico - a.perda))
                if (a.dia and hoje <= -a.dia) or (a.maxperdas and perdas >= a.maxperdas):
                    break
            if not fim and a.tipo == "fim":
                pico = max(pico, b); chao = max(chao, min(a.trava, pico - a.perda))
        if fim > 0:
            passa += 1; dias.append(d)
        elif fim < 0:
            rebenta += 1
    dias.sort()
    return passa / n, rebenta / n, dias[len(dias) // 2] if dias else None


def serie(p, n=50, k=3000):
    rd, o = random.Random(3).random, []
    for _ in range(k):
        m = c = 0
        for _ in range(n):
            c = 0 if rd() < p else c + 1
            m = max(m, c)
        o.append(m)
    o.sort()
    return o[k // 2], o[int(k * .9)]


def main():
    q = argparse.ArgumentParser()
    q.add_argument("--alvo", type=float, required=True); q.add_argument("--perda", type=float, required=True, help="perda máxima da conta")
    q.add_argument("--acerto", type=float, default=40); q.add_argument("--rr", type=float, default=2); q.add_argument("--stop", type=float)
    q.add_argument("--risco", type=float); q.add_argument("--tipo", choices=("fim", "direto", "fixa"), default="fim"); q.add_argument("--dia", type=float, default=0)
    q.add_argument("--tpd", type=int, default=2); q.add_argument("--maxperdas", type=int, default=2); q.add_argument("--feito", type=float, default=0); q.add_argument("--margem", type=float)
    q.add_argument("--trava", type=float, default=0, help="onde a perda máxima deixa de subir (0 = saldo inicial)")
    a = q.parse_args()
    if not (0 < a.acerto < 100 and a.rr > 0 and a.perda > 0 and a.alvo > a.feito and a.tpd > 0):
        q.error("valores fora do possível")
    if a.margem is None:
        a.margem = a.perda if a.tipo == "fixa" and not a.feito else a.perda + (a.feito if a.tipo == "fixa" else 0)
    if a.margem <= 0:
        q.error("a margem tem de ser maior do que zero")
    ev = a.acerto / 100 * a.rr - (1 - a.acerto / 100)
    s = lambda v, d=2: ("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):.{d}f}".replace(".", ",")
    print(f"Falta ganhar ${a.alvo - a.feito:.0f}. Margem até rebentar: ${a.margem:.0f}. Média por trade: {s(ev)}R" + ("  <- sem vantagem: nenhum tamanho resolve isto" if ev <= 0 else ""))
    print(f"{'Risco':>7} {'Perdas até rebentar':>20} {'Passa':>7} {'Rebenta':>8} {'Dias':>5}" + (f" {'MNQ':>5} {'NQ':>4}" if a.stop else ""))
    for r in sorted({round(a.perda * k) for k in (.025, .05, .075, .1, .15, .2)} | ({round(a.risco)} if a.risco else set())):
        p, b, d = simular(r, a)
        print(f"{'$%d' % r:>7} {-(-a.margem // r):>20.0f} {p * 100:>6.0f}% {b * 100:>7.0f}% {d if d else '–':>5}" + (f" {int(r // (a.stop * 2)):>5} {int(r // (a.stop * 20)):>4}" if a.stop else "") + ("  <- o teu" if a.risco and r == round(a.risco) else ""))
    m, x = serie(a.acerto / 100)
    print(f"Em 50 trades é normal apanhar {m} perdas seguidas; uma vez em cada dez, {x} ou mais.")
    if a.tipo == "direto":
        print("Em tempo real é uma aproximação: conta o lucro de cada trade fechada, não o que esteve aberto e voltou. O real é mais apertado.")


if __name__ == "__main__":
    main()
