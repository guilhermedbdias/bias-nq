"""Os três níveis de gamma do dia, iguais em todo o lado: call wall, put wall e zero gamma.

Antes cada página fazia a sua conta, sempre com o preço do momento, e as walls mudavam de sítio várias vezes na mesma sessão.
Os contratos em aberto só mudam de manhã, por isso agora os níveis ficam fechados na abertura das 9h30:
- call wall: o strike acima do preço com mais gamma de calls a sobrar depois de descontar as puts, vencimentos até 7 dias;
- put wall: o mesmo para as puts, abaixo do preço;
- zero gamma: onde o gamma total (NDX e QQQ, 45 dias) passa de negativo a positivo.
Cada dia fica gravado e é avaliado: o preço virou 0,3% antes de passar 0,3%? Compara-se com a mesma distância noutros dias."""
import json
import os
import numpy as np
import pandas as pd
import rails

PERTO = 0.015        # só strikes a menos de 1,5% da abertura
MINIMO = 0.0008      # um nível colado à abertura não se avalia


def walls(ch, S, ts):
    """(call wall, put wall) em strikes do QQQ. S = QQQ na abertura; ts = essa hora."""
    ks, n = rails.by_strike(ch, rails.gamma_at(ch, [S], [ts], "c") - rails.gamma_at(ch, [S], [ts], "p"))
    n, d = n[0], ks / S - 1
    up, dn = (d > .0005) & (d <= PERTO) & (n > 0), (d < -.0005) & (d >= -PERTO) & (n < 0)
    return (float(ks[up][np.argmax(n[up])]) if up.any() else None, float(ks[dn][np.argmin(n[dn])]) if dn.any() else None)


def sessoes(q5):
    x = q5.between_time("09:30", "15:59")
    return {str(d): y for d, y in x.groupby(x.index.date) if len(y) >= 36}


def avalia(z, D):
    """Junta ao dia já fechado o que aconteceu em cada wall: [virou, o normal à mesma distância]."""
    x = D.get(z["d"])
    if x is None:
        return
    o = float(x.Open.iloc[0])
    for k in ("c", "p"):
        if z.get(k) is None or "r" + k in z:
            continue
        g = z[k] / o - 1
        r = rails.react(x.High.values, x.Low.values, z[k], g > 0) if abs(g) >= MINIMO else None
        b = [] if r is None else [w for e, y in D.items() if e != z["d"] for w in [rails.react(y.High.values, y.Low.values, float(y.Open.iloc[0]) * (1 + g), g > 0)] if w is not None]
        z["r" + k] = [r, round(float(np.mean(b)), 3)] if b else None


def razao(z, D, nq):
    """Dias guardados com a conversão da véspera: mede a desse dia, se o contrato do NQ ainda for o mesmo."""
    x = D.get(z["d"])
    if x is None or z.get("fm"):
        return
    r = (nq.Close / x.Close).dropna()
    if len(r) >= 12 and abs(r.median() / z["f"] - 1) < 0.002:
        z["f"], z["fm"] = round(float(r.median()), 4), 1


def resumo(log):
    o = {"dias": sum("rc" in z or "rp" in z for z in log), "de": min((z["d"] for z in log), default=None)}
    for k in ("c", "p"):
        r = [z["r" + k] for z in log if z.get("r" + k)]
        o[k] = {"n": len(r), "sim": int(sum(a for a, _ in r)), "base": round(float(np.mean([b for _, b in r])), 3)} if r else None
    return o


def run(q, f, q5, px, now, day, zero, out, medida=True, nq=None):
    """q = opções do QQQ; f = NQ por QQQ; q5 = QQQ a 5 minutos, 60 dias; zero = zero gamma em NQ; medida = f já é de hoje; nq = NQ a 5 minutos."""
    p, ph = os.path.join(out, "niveis_log.json"), os.path.join(out, "gamma_hist.json")
    log = {z["d"]: z for z in (json.load(open(p)) if os.path.exists(p) else [])}
    hoje, D = str(day), sessoes(q5)
    for t in json.load(open(ph)) if os.path.exists(ph) else []:      # dias guardados antes de isto existir
        d = t.split(";")[1]
        if d < hoje and d not in log and d in D:
            c, u = walls(rails.destexto(t).query("exp <= @lim", local_dict={"lim": str((pd.Timestamp(d) + pd.Timedelta(days=rails.DAYS)).date())}), float(D[d].Open.iloc[0]), D[d].index[0])
            log[d] = {"d": d, "f": float(t.split(";")[2]), "c": c, "p": u, "z": None, "ok": 1, "v": 1}
    x = q5[(q5.index.date == day) & (q5.index.hour * 60 + q5.index.minute >= 570)]
    aberto = now.date() == day and len(x) > 0
    z = log.get(hoje)
    if not (z and z.get("ok")):
        S, ts = (float(x.Open.iloc[0]), x.index[0]) if aberto else (px / f, now)
        c, u = walls(rails.chain(q, S, day), S, ts)
        z = log[hoje] = {"d": hoje, "f": round(f, 4), "c": c, "p": u, "z": zero and round(zero), "ok": int(aberto), "h": now.isoformat()}
    if not z.get("fm"):               # a conversão para NQ também fecha, assim que houver minutos desta sessão para a medir
        z["z"] = z["z"] and round(z["z"] * f / z["f"])
        z["f"] = round(f, 4)
        if aberto and medida:
            z["fm"] = 1
    f = z["f"]
    for y in log.values():
        if y["d"] < hoje:
            avalia(y, D)
            if nq is not None:
                razao(y, D, nq)
    L = [log[d] for d in sorted(log) if d <= hoje][-400:]
    json.dump(L, open(p, "w"), separators=(",", ":"))
    nq = lambda k: None if k is None else round(k * f * 4) / 4
    return {"day": hoje, "fixo": bool(z["ok"]), "certo": bool(z.get("fm")), "h": z.get("h"), "f": f, "ck": z["c"], "pk": z["p"], "cw": nq(z["c"]), "pw": nq(z["p"]),
            "zg": z["z"], "test": resumo(L)}
