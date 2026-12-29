"""Testes automáticos do robô e da mesa. Dados inventados, sem internet: python testes.py"""
import json, os, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import numpy as np
import pandas as pd
import estudos, mesa, robo

G = np.random.default_rng(7)


def minutos(n=6000, seed=1):
    g, D = np.random.default_rng(seed), {}
    t = (np.arange(n) + 29000000) * 60000
    for s in robo.MOEDAS + ("BTC",):
        c = 10 * np.exp(np.cumsum(g.normal(0, .002, n)))
        o = np.concatenate([[10], c[:-1]])
        D[s] = pd.DataFrame({"o": o, "h": np.maximum(o, c) * 1.0005, "l": np.minimum(o, c) * .9995, "c": c, "v": g.lognormal(0, 1, n)}, t)
    return D


def horas(n=2400, S=12):
    ix = pd.date_range("2026-10-20", periods=n, freq="h")
    r = G.normal(0, .01, (n, S)) - (G.random((n, S)) < .01) * .06
    c = pd.DataFrame(np.exp(np.cumsum(r, 0)), ix, [f"M{i}USDT" for i in range(S)])
    v = pd.DataFrame(G.lognormal(0, .4, (n, S)), ix, c.columns) * np.where(r < -.03, 12, 1)
    o = c.shift(1).fillna(1.0)
    return {"o": o, "c": c, "v": v, "f": c * 0.0}


def test_sinais_nao_veem_o_futuro():
    D = minutos()
    _, X = robo.sinais(D)
    _, Y = robo.sinais({s: D[s].iloc[:3000] for s in D})
    for s in robo.MOEDAS:
        assert (X[s]["sinal"][:3000] == Y[s]["sinal"]).all()
        assert (X[s]["sinal"] != 0).sum() > 20


def test_mudar_o_futuro_nao_muda_o_passado():
    D = minutos()
    E = {s: d.copy() for s, d in D.items()}
    for s in E:
        E[s].iloc[4000:, :4] *= 1.5
    cfg = {"alav": .3, "dia": None}
    a = [robo.corre(*robo.sinais(x), robo.nova(), cfg) for x in (D, E)]
    lim = int(D["BTC"].index[4000] // 60000)
    f = [[o for o in x if o["t2"] < lim] for x in a]
    assert f[0] == f[1] and len(f[0]) > 5


def test_dia_a_dia_igual_a_tudo_de_uma_vez():
    D = minutos()
    T, X = robo.sinais(D)
    for cfg in robo.CONTAS.values():
        a, b = robo.nova(), robo.nova()
        b["prox"] = int(T[0])
        x = robo.corre(T, X, a, cfg, cfg["saida"])
        y = []
        for k in (1500, 1501, 3700, len(T)):
            y += robo.corre(T[:k], {s: {q: v[:k] for q, v in X[s].items()} for s in X}, b, cfg, cfg["saida"])
        assert x == y and a == b


def test_contas_de_uma_operacao():
    n = 80
    t = (np.arange(n) + 29000000) * 60000
    base = pd.DataFrame({"o": 100.0, "h": 100.1, "l": 99.9, "c": 100.0, "v": 1.0}, t)
    D = {s: base.copy() for s in robo.MOEDAS + ("BTC",)}
    k = D["AVAX"]
    k.iloc[40] = [100, 101, 100, 101, 10]       # quebra com volume 10x: entra na abertura da vela 41
    k.iloc[41:] = [101, 101.1, 100.9, 101, 1]
    k.iloc[50] = [101, 101, 90, 95, 1]          # cai a direito: sai no stop, 1,5% abaixo
    c = robo.nova(1000)
    o, = robo.corre(*robo.sinais(D), c, {"alav": 1, "dia": None})
    assert o["m"] == "AVAX" and o["ent"] == 101 and o["pq"] == "stop" and abs(o["sai"] - 101 * .985) < 1e-9
    assert abs(c["cap"] - (1000 - 1000 * .015 - 1000 * .0005 * (1 + .985))) < 1e-6


def test_limite_diario_trava_novas_entradas():
    D = minutos()
    T, X = robo.sinais(D)
    a = robo.corre(T, X, robo.nova(), {"alav": 5, "dia": None})
    b = robo.corre(T, X, robo.nova(), {"alav": 5, "dia": .02})
    assert len(b) < len(a)


def test_panico_igual_ao_estudo():
    D = horas()
    ret, vol = D["c"] / D["c"].shift(1) - 1, D["v"] / D["v"].rolling(720, min_periods=360).median().shift(1)
    ev = (vol > 5) & (ret < -.03)
    ev = ev & (ev.index >= mesa.INICIO)[:, None]
    x = estudos.estudo(D, ev, 1, 12)
    novo = lambda: {"cap": 1000.0, "n": 0, "ganhas": 0, "soma": 0.0, "ate": str(mesa.INICIO), "livre": {}, "ops": [], "abertas": []}
    e = mesa.panico(D, novo())
    assert e["n"] == len(x) > 20 and abs(e["soma"] - x.r.sum()) < 1e-9
    f = novo()
    for fim in pd.date_range("2026-12-02", D["c"].index[-1] + pd.Timedelta(hours=1), freq="D"):
        f = mesa.panico({k: v[v.index < fim] for k, v in D.items()}, f)
    f = mesa.panico(D, f)
    assert f["n"] == e["n"] and abs(f["cap"] - e["cap"]) < 1e-6


def test_estudo_nao_usa_a_hora_do_sinal():
    D = horas()
    ev = D["c"] / D["c"].shift(1) - 1 < -.03
    x = estudos.estudo(D, ev, 1, 4)
    s = next(s for s in ev if ev[s].any())
    i = int(np.flatnonzero(ev[s].values)[0])
    r = D["c"][s].iloc[i + 4] / D["o"][s].iloc[i + 1] - 1 - estudos.CUSTO
    assert np.isclose(x[x.t == ev.index[i]].r, r).any()


def test_telegram_envia_e_nao_mostra_a_chave(capt=[]):
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            capt.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
            self.send_response(200); self.end_headers(); self.wfile.write(b"{}")

        def log_message(self, *a):
            pass
    h = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=h.serve_forever, daemon=True).start()
    velho = dict(os.environ)
    os.environ.update(TELEGRAM_TOKEN="123:abc", TELEGRAM_CHAT="42", TELEGRAM_API=f"http://127.0.0.1:{h.server_port}", NO_PROXY="127.0.0.1", no_proxy="127.0.0.1")
    try:
        mesa.telegram("olá")
    finally:
        os.environ.clear(); os.environ.update(velho); h.shutdown()
    assert capt == [("/bot123:abc/sendMessage", {"chat_id": "42", "text": "olá"})]


if __name__ == "__main__":
    fs = [(n, f) for n, f in list(globals().items()) if n.startswith("test_")]
    for n, f in fs:
        f()
        print("passa", n[5:].replace("_", " "))
    print(len(fs), "testes passaram")
