"""Mesa de cripto: todas as manhãs procura anomalias do dia anterior e escreve o relatório. Grava docs/data/mesa.json.

  dados → anomalias → simulação da ideia em estudo → relatório (site e, se houver chave, Telegram)
Só lê ficheiros públicos. Não tem chaves de corretora nem código para enviar ordens."""
import io, json, os
import numpy as np
import pandas as pd
import requests
import binance as B
import estudos as S

OUT = "docs/data/mesa.json"
MERCADOS = 100
VOL_X, FUND_X, OI_X = 3, 0.0005, 0.20       # volume 3x o normal; funding de 0,05% por 8 horas; contratos em aberto ±20%
# Ideia em simulação: comprar o pânico (estudos.py). Desde 1 de dezembro de 2026, o primeiro dia que o estudo não viu.
INICIO, HORAS, PARTE = pd.Timestamp("2026-12-01"), 12, 0.05


def funding8(premio):
    """Estimativa do funding por 8 horas a partir do prémio do perpétuo (fórmula da Binance)."""
    return premio + min(max(0.0001 - premio, -0.0005), 0.0005)


def horas(S_, dias):
    P = [(s, str(d.date())) for s in S_ for d in dias]
    x = B.varios(lambda a: B.ficheiro(f"daily/klines/{a[0]}/1h/{a[0]}-1h-{a[1]}.zip"), P, 48)
    K = {}
    for (s, _), b in zip(P, x):
        if b:
            K.setdefault(s, []).append(B.velas(b))
    ix = pd.date_range(dias[0], dias[-1] + pd.Timedelta(hours=23), freq="h")
    t = ix.values.astype("datetime64[ms]").astype("int64")
    K = {s: pd.concat(v) for s, v in K.items()}
    return {c: pd.DataFrame({s: K[s][c].reindex(t) for s in K}).set_axis(ix) for c in "ocv"}


def anomalias(D, dia, premio, oi):
    """Compara o dia com a mediana dos 30 dias anteriores."""
    v = D["v"].resample("D").sum(min_count=20)
    med = v[v.index < dia].tail(30).median()
    d = str(dia.date())
    ret = D["c"].loc[d].iloc[-1] / D["o"].loc[d].iloc[0] - 1
    R = [{"m": s, "ret": round(100 * float(ret[s]), 2), "vol": round(float(v.loc[dia, s] / med[s]), 2), "usd": round(float(v.loc[dia, s]) / 1e6, 1),
          "fund": None if premio.get(s) is None else round(100 * funding8(premio[s]), 4), "oi": None if oi.get(s) is None else round(100 * oi[s], 1)}
         for s in v.columns if np.isfinite(v.loc[dia, s]) and med[s] > 0 and np.isfinite(ret[s])]
    return {"todos": len(R), "btc": next((x for x in R if x["m"] == "BTCUSDT"), None),
            "volume": sorted((x for x in R if x["vol"] >= VOL_X), key=lambda x: -x["vol"]),
            "funding": sorted((x for x in R if x["fund"] is not None and abs(x["fund"]) >= 100 * FUND_X), key=lambda x: -abs(x["fund"])),
            "oi": sorted((x for x in R if x["oi"] is not None and abs(x["oi"]) >= 100 * OI_X), key=lambda x: -abs(x["oi"]))}


def panico(D, e):
    """Avança a conta simulada `e`. Cada operação usa 5% da conta e fecha 12 horas depois da entrada."""
    c, o = D["c"], D["o"]
    ev = (D["v"] / D["v"].rolling(720, min_periods=360).median().shift(1) > 5) & (c / c.shift(1) - 1 < -.03)
    fim, ate = c.index[-1], pd.Timestamp(e["ate"])
    abertas, ja = [], {}
    for t in c.index[(c.index > ate - pd.Timedelta(hours=HORAS)) & (c.index >= INICIO)]:
        for s in ev.columns[ev.loc[t]]:
            if str(t) < max(e["livre"].get(s, ""), ja.get(s, "")):
                continue
            t2 = t + pd.Timedelta(hours=HORAS)
            if t2 > fim:
                ja[s] = str(t + pd.Timedelta(hours=24))
                if t < fim:
                    abertas.append({"m": s, "t": str(t + pd.Timedelta(hours=1)), "ent": float(o.loc[t + pd.Timedelta(hours=1), s])})
                continue
            e["livre"][s] = str(t + pd.Timedelta(hours=24))
            a, b = float(o.loc[t + pd.Timedelta(hours=1), s]), float(c.loc[t2, s])
            if not (np.isfinite(a) and np.isfinite(b)):
                continue
            r = b / a - 1 - S.CUSTO
            e["cap"] *= 1 + PARTE * r
            e["n"] += 1
            e["ganhas"] += r > 0
            e["soma"] += r
            e["ops"].append({"m": s, "t": str(t + pd.Timedelta(hours=1)), "ent": a, "sai": b, "r": round(100 * r, 2)})
    e["ate"], e["abertas"], e["ops"] = str(fim), abertas, e["ops"][-60:]
    e["livre"] = {s: t for s, t in e["livre"].items() if t > str(fim - pd.Timedelta(days=2))}
    return e


def texto(J, robo=None, exame=None, est=None):
    p = lambda v, d=1: f"{v:+.{d}f}%".replace(".", ",").replace("-", "−")
    n = lambda s: s.removesuffix("USDT")
    b, a = J["btc"], J
    L = [f"Mesa de cripto · {pd.Timestamp(J['dia']).strftime('%d/%m/%Y')}", ""]
    if b:
        L.append(f"Bitcoin {p(b['ret'], 2)}, volume {b['vol']:.1f}x o normal".replace(".", ","))
    L += [f"Mercados vistos: {a['todos']}", f"Volume fora do normal: {len(a['volume'])}" + (" (" + ", ".join(f"{n(x['m'])} {x['vol']:.0f}x" for x in a["volume"][:4]) + ")" if a["volume"] else ""),
          f"Funding extremo: {len(a['funding'])}" + (" (" + ", ".join(f"{n(x['m'])} {p(x['fund'], 2)}" for x in a["funding"][:4]) + ")" if a["funding"] else ""),
          f"Contratos em aberto a mexer 20% ou mais: {len(a['oi'])}", ""]
    if exame and est:
        L.append(f"Ideias testadas: {exame['n'] + est['n']}. Aprovadas: {exame['passam'] + est['passam']}.")
    if robo:
        L += [f"{c['nome']}: ${c['estado']['cap']:.2f}".replace(".", ",") for c in robo["contas"].values()]
    e = J["panico"]
    L += [f"Comprar o pânico: ${e['cap']:.2f}".replace(".", ",") + f" (começou com $1000), {e['ganhas']} ganhas em {e['n']}", "", "Tudo em simulação."]
    return "\n".join(L)


def telegram(txt):
    tk, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT")
    if not (tk and chat):
        print("Telegram: sem chave, não enviei")
        return
    try:
        r = requests.post(f"{os.environ.get('TELEGRAM_API', 'https://api.telegram.org')}/bot{tk}/sendMessage", json={"chat_id": chat, "text": txt}, timeout=30)
        print("Telegram:", "enviado" if r.ok else f"recusado ({r.status_code})")
    except requests.RequestException as x:       # nunca escrever o erro completo: traz a chave no endereço
        print("Telegram: falhou", type(x).__name__)


def main():
    J = json.load(open(OUT)) if os.path.exists(OUT) else None
    dia = pd.Timestamp.now("UTC").tz_localize(None).normalize() - pd.Timedelta(days=1)
    if B.ficheiro(f"daily/klines/BTCUSDT/1h/BTCUSDT-1h-{dia.date()}.zip") is None:
        print("a Binance ainda não publicou", dia.date())
        return
    if J and J["dia"] == str(dia.date()):
        print("relatório já feito:", J["dia"])
        return
    d = str(dia.date())
    um = B.varios(lambda s: (s, B.ficheiro(f"daily/klines/{s}/1d/{s}-1d-{d}.zip")), B.moedas(), 48)
    V = sorted(((float(B.velas(x).v.iloc[0]), s) for s, x in um if x), reverse=True)
    topo = [s for _, s in V if s not in S.FORA][:MERCADOS]
    est = J["panico"] if J else {"cap": 1000.0, "n": 0, "ganhas": 0, "soma": 0.0, "ate": str(INICIO), "livre": {}, "ops": [], "abertas": []}
    antes = pd.Timestamp(est["ate"]).normalize() - pd.Timedelta(days=31)
    U = json.load(open(S.OUT))["lista"]
    D = horas(sorted(set(topo) | set(U)), pd.date_range(min(antes, dia - pd.Timedelta(days=31)), dia))
    pr = B.varios(lambda s: (s, B.ficheiro(f"daily/premiumIndexKlines/{s}/1h/{s}-1h-{d}.zip")), topo, 48)
    pr = {s: float(pd.read_csv(io.BytesIO(x), header=0 if x[:9] == b"open_time" else None).iloc[-8:, 4].mean()) for s, x in pr if x}
    mt = B.varios(lambda s: (s, B.ficheiro(f"daily/metrics/{s}/{s}-metrics-{d}.zip")), topo, 48)
    oi = {}
    for s, x in mt:
        if x:
            q = pd.read_csv(io.BytesIO(x)).sort_values("create_time").sum_open_interest
            if len(q) > 1 and q.iloc[0] > 0:
                oi[s] = float(q.iloc[-1] / q.iloc[0] - 1)
    N = {"dia": d, **anomalias({k: x[[s for s in topo if s in x]] for k, x in D.items()}, dia, pr, oi)}
    N["panico"] = panico({k: x[[s for s in U if s in x]] for k, x in D.items()}, est)
    ler = lambda f: json.load(open(f)) if os.path.exists(f) else None
    N["texto"] = texto(N, ler("docs/data/robo.json"), ler("docs/data/robo_exame.json"), ler(S.OUT))
    txt = json.dumps(N, ensure_ascii=False, separators=(",", ":"))
    with open(OUT, "w") as fh:
        fh.write(txt)
    print(N["texto"])
    telegram(N["texto"])


if __name__ == "__main__":
    main()
