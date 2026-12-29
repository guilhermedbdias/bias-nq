#!/usr/bin/env python3
"""Resumo do dia de NQ a partir dos dados do NQ Hub. Uso: python3 dia.py [pasta docs/data]"""
import json, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

LX = ZoneInfo("Europe/Lisbon")
RAW = "https://raw.githubusercontent.com/guilhermedbdias/bias-nq/main/docs/data/"
DIAS = "segunda terça quarta quinta sexta sábado domingo".split()


def pasta():
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    for p in [Path.cwd(), *Path.cwd().parents, *Path(__file__).resolve().parents]:
        if (p / "docs/data/hub.json").exists():
            return p / "docs/data"


def ler(nome, base):
    try:
        if base:
            return json.loads((base / nome).read_text())
        with urllib.request.urlopen(RAW + nome, timeout=15) as r:
            return json.load(r)
    except Exception as e:
        print(f"(não consegui ler {nome}: {type(e).__name__})")


def n(v):
    return f"{round(v):,}".replace(",", " ")


def lx(t):
    return datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(LX)


def main():
    base = pasta()
    h = ler("hub.json", base)
    if not h:
        sys.exit("Sem dados do dia. Pede o texto do botão 'Copiar só o texto de hoje'.")
    agora = datetime.now(timezone.utc)
    upd, px = lx(h["updated"]), h["px"]
    idade = (agora - upd).total_seconds() / 60
    dia = datetime.fromisoformat(h["day"])
    print(f"Dados de {upd:%d/%m às %H:%M} (há {idade:.0f} min). Sessão de {DIAS[dia.weekday()]}, {dia:%d/%m}: {h['open']}–{h['close']} de Lisboa"
          + (", fecha mais cedo" if h.get("short") else ""))
    print(f"Preço {n(px)}, {h['chg']:+.1f}% desde o fecho anterior".replace(".", ","))

    b = h.get("bias")
    if b:
        print(f"Bias: {b['side']}, {b['p']}%. Por cima {n(b['up']['v'])} ({b['up']['name']}), por baixo {n(b['dn']['v'])} ({b['dn']['name']})")
    else:
        print("Bias: sem lado medido a esta hora")

    r = h.get("range") or {}
    if r.get("exp"):
        print(f"O dia já andou {n(r.get('so_far') or 0)} pts. O normal que falta: {n(r['exp'][2])} (entre {n(r['exp'][1])} e {n(r['exp'][3])})")

    a, f = r.get("avg20"), h.get("pdc")
    if a and f:
        d, lim = px - f, 0.15 * a
        abriu = agora.astimezone(LX).date() >= dia.date() and agora.astimezone(LX).strftime("%H:%M") >= h["open"]
        lado = "só longs" if d > lim else "só shorts, os mais fracos" if d < -lim else "sem lado"
        print(f"AMD NY: {n(abs(d))} pts {'acima' if d > 0 else 'abaixo'} do fecho de ontem (conta a partir de {n(lim)}). "
              + (f"Com este preço seria: {lado}. O que vale é o preço das {h['open']}, confirmar no indicador" if abriu else f"Se NY abrisse agora: {lado}"))

    g = (h.get("gamma") or {}).get("day") or {}
    c, p, z = g.get("call_wall"), g.get("put_wall"), g.get("zero")
    if c and p:
        onde = "por cima da call wall" if px > c else "por baixo da put wall" if px < p else "entre as walls"
        print(f"Call wall {n(c)}, put wall {n(p)}. O preço está {onde}")
    if z:
        print(f"Zero gamma {n(z)}: " + ("acima, dia de ida e volta" if px > z else "abaixo, movimentos mais longos"))

    niveis = [(x["v"], x["name"], x.get("taken")) for x in h.get("levels", [])]
    rails = ler("rails.json", base) or {}
    niveis += [(x["nq"], f"gamma {x['k']:g} QQQ", False) for x in rails.get("zones", []) if x.get("top")]
    for titulo, lista in (("Por cima", sorted(x for x in niveis if x[0] > px)), ("Por baixo", sorted((x for x in niveis if x[0] < px), reverse=True))):
        grupos = []
        for v, nome, gasto in lista:
            nome += " (já varrido)" if gasto else ""
            if grupos and abs(grupos[-1][0] - v) <= 12:
                if nome not in grupos[-1][1]:
                    grupos[-1][1].append(nome)
            elif len(grupos) < 5:
                grupos.append([v, [nome]])
            else:
                break
        print(f"{titulo}: " + " · ".join(f"{n(v)} {' + '.join(q)}" for v, q in grupos))

    cal = ler("calendar.json", base)
    if cal is not None:
        hoje = [e for e in cal if lx(e["t"]).date() == dia.date()]
        print("Notícias da sessão:" if hoje else "Notícias da sessão: nenhuma marcada")
        for e in hoje:
            print(f"  {lx(e['t']):%H:%M} {'!! ' if e['imp'] == 3 else ''}{e['name']}"
                  + (f" (esperado {e['f']}, antes {e['prev']})" if e.get("f") else ""))
    for w in h.get("warn") or []:
        print("Aviso:", w)


if __name__ == "__main__":
    main()
