#!/usr/bin/env python3
"""Vê se o NQ Hub está a atualizar e bem montado. Uso: python3 saude.py"""
import json, re, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

RAW = "https://raw.githubusercontent.com/guilhermedbdias/bias-nq/main/docs/data/"
NY = ZoneInfo("America/New_York")
agora = datetime.now(timezone.utc)
ny = agora.astimezone(NY)
sessao = ny.weekday() < 5 and 9 * 60 + 30 <= ny.hour * 60 + ny.minute < 16 * 60
fds = ny.weekday() == 5 or (ny.weekday() == 6 and ny.hour < 18)
mal = 0


def diz(ok, texto):
    global mal
    mal += not ok
    print(("ok    " if ok else "VER   ") + texto)


def ler(nome):
    with urllib.request.urlopen(RAW + nome, timeout=15) as r:
        return json.load(r)


# minutos aceitáveis: durante a sessão, fora dela
for nome, dentro, fora in (("hub.json", 75, 1500), ("rails.json", 75, 1500), ("mercado.json", 75, 1500), ("dias.json", 75, 1500), ("cripto.json", 180, 180)):
    try:
        d = ler(nome)
        t = d.get("updated")
        if not t:
            diz(False, f"{nome}: não diz quando foi feito")
            continue
        t = datetime.fromisoformat(str(t).replace("Z", "+00:00"))
        idade = (agora - t.astimezone(timezone.utc)).total_seconds() / 60
        lim = (dentro if sessao else fora) + (2900 if fds and nome != "cripto.json" else 0)
        diz(idade <= lim, f"{nome}: feito há {idade / 60:.1f} h" if idade > 90 else f"{nome}: feito há {idade:.0f} min")
        for w in d.get("warn") or []:
            diz(False, f"{nome} avisa: {w}")
        if nome == "dias.json":
            falta = (d.get("agenda") or [["2000"]])[-1][0][:10]
            diz((datetime.fromisoformat(falta).date() - agora.date()).days >= 8, f"notícias do mês marcadas até {falta}: quando faltar, pôr as datas oficiais do ano novo em agenda_ano.json")
        if nome == "rails.json":
            diz(bool(d.get("text")), "texto do gamma para colar no TradingView")
        if d.get("limpas"):
            print(f"      {len(d['limpas'])} preços falsos do Yahoo já retirados")
    except Exception as e:
        diz(False, f"{nome}: não consegui ler ({type(e).__name__})")
try:
    cal = ler("calendar.json")
    futuros = [e for e in cal if datetime.fromisoformat(e["t"].replace("Z", "+00:00")) > agora]
    diz(bool(cal), f"calendário: {len(futuros)} notícias por sair")
except Exception as e:
    diz(False, f"calendário: não consegui ler ({type(e).__name__})")

raiz = next((p for p in [Path.cwd(), *Path.cwd().parents, *Path(__file__).resolve().parents] if (p / "docs/app.js").exists()), None)
if raiz:
    doc = raiz / "docs"
    js = (doc / "app.js").read_text()
    menu = re.findall(r"\['([a-z]+)','", js.split("var MENU=", 1)[1].split("\n", 1)[0])
    falta = [m for m in menu if not (doc / f"{m}.html").exists()]
    diz(not falta, f"menu com {len(menu)} páginas" + (f", faltam: {', '.join(falta)}" if falta else ""))
    vs = {v for f in [*doc.glob("*.html"), *doc.glob("*.js")] for v in re.findall(r"\?v=(\d+)", f.read_text())}
    diz(len(vs) == 1, "versão das páginas: " + ", ".join(sorted(vs)))
    ind = (doc / "indicadores.html").read_text()
    for p in sorted((doc / "tv").glob("*.pine")):
        diz(f'data-f="{p.stem}"' in ind, f"indicador {p.stem}: botão para copiar")
    for s in sorted((raiz / ".claude/skills").glob("*/SKILL.md")):
        c = s.read_text()
        if not re.match(rf"---\nname: {re.escape(s.parent.name)}\ndescription: \S", c):
            diz(False, f"skill {s.parent.name}: cabeçalho errado")
print("Tudo bem." if not mal else f"{mal} coisas para ver.")
sys.exit(bool(mal))
