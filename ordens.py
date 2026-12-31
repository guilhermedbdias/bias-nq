"""Quem atacou na primeira hora do dia (23:00 às 00:00 de Lisboa): compras e vendas verdadeiras, em milhares de dólares.

As ordens do NQ só a CME as tem, e cobra. Aqui usam-se as de dois contratos abertos a toda a gente que copiam o Nasdaq:
- `arquivo()` (corre com o hub): o do QQQ na Binance, pelo arquivo público. O ficheiro de cada noite sai na manhã seguinte.
- `python ordens.py` (ordens.yml, todas as noites): fica à escuta do da Hyperliquid enquanto o IB se forma. É o que negoceia mais a essa hora,
  mas ela não guarda quem atacou, por isso tem de ser gravado na hora.

Cada dia: [[compras, vendas], ...] em 12 bocados de 5 minutos. São informação, não são sinal: em 179 noites o lado com mais ordens
acertou na primeira quebra do IB em 54%."""
import io, json, os, subprocess, sys, time
from datetime import datetime, timezone
import pandas as pd
import requests
from ib import abertura

NY = "America/New_York"
MOEDA = "xyz:XYZ100"
ESPERA = 3.2 * 3600       # segundos: o GitHub atrasa os arranques, por isso chega-se cedo e espera-se
GUARDA = 40


def le(f):
    try:
        return json.load(open(f))
    except (OSError, ValueError):
        return {}


def soma(t, compra, venda, abre):
    """t em segundos; devolve os 12 bocados de 5 minutos."""
    o = [[0., 0.] for _ in range(12)]
    for a, c, v in zip(t, compra, venda):
        i = int((a - abre) // 300)
        if 0 <= i < 12:
            o[i][0] += c
            o[i][1] += v
    return [[round(c / 1e3), round(v / 1e3)] for c, v in o]


def da_binance(csv, abre):
    k = pd.read_csv(io.BytesIO(csv) if isinstance(csv, bytes) else io.StringIO(csv), header=None, low_memory=False)
    k = k[pd.to_numeric(k[0], errors="coerce").notna()].astype(float)
    t = k[0].where(k[0] < 1e14, k[0] / 1000) / 1000
    return soma(t, k[10], k[7] - k[10], abre)


def arquivo(dias, out):
    """dias = datas das sessões, por ordem. Só vai buscar as que faltam."""
    import binance
    f = os.path.join(out, "ordens.json")
    tem = {d: v for d, v in le(f).items() if d in dias}

    def um(d):
        a = abertura(d, NY)
        x = binance.ficheiro(f"daily/klines/QQQUSDT/1m/QQQUSDT-1m-{a.tz_convert('UTC').date()}.zip") if a < pd.Timestamp.now(tz=NY) else None
        return d, x and da_binance(x, a.timestamp())
    novos = {d: v for d, v in binance.varios(um, [d for d in dias if d not in tem], 8) if v and sum(map(sum, v))}
    if novos:
        json.dump(dict(sorted({**tem, **novos}.items())), open(f, "w"), separators=(",", ":"))
    return novos


def normal(abre):
    """Quanto se costuma negociar nesta hora (mediana das últimas noites), em milhares de dólares."""
    r = requests.post("https://api.hyperliquid.xyz/info", timeout=20, json={"type": "candleSnapshot", "req": {
        "coin": MOEDA, "interval": "1h", "startTime": int(abre - 20 * 86400) * 1000, "endTime": int(abre - 3600) * 1000}}).json()
    v = [float(k["v"]) * float(k["c"]) / 1e3 for k in r if (t := pd.Timestamp(k["t"], unit="ms", tz="UTC").tz_convert(NY)).hour == 18 and t.dayofweek not in (4, 5)]
    return round(float(pd.Series(v).median())) if len(v) >= 5 else None


def escuta(abre, fim):
    """Junta os negócios todos entre abre e fim. Se a ligação cair, volta a ligar; os repetidos não contam duas vezes."""
    import websocket
    N, desde, falha = {}, None, 0
    while time.time() < fim:
        try:
            w = websocket.create_connection("wss://api.hyperliquid.xyz/ws", timeout=20)
            w.send(json.dumps({"method": "subscribe", "subscription": {"type": "trades", "coin": MOEDA}}))
            desde, ping = desde or time.time(), time.time()
            while time.time() < fim:
                if time.time() - ping > 25:
                    w.send('{"method":"ping"}')
                    ping = time.time()
                m = json.loads(w.recv())
                for x in m["data"] if m.get("channel") == "trades" else []:
                    if abre <= x["time"] / 1000 < fim:
                        N[x["tid"]] = (x["time"] / 1000, x["side"], float(x["px"]) * float(x["sz"]))
            w.close()
        except Exception as e:
            falha += 1
            print("ligação caiu:", repr(e)[:120], flush=True)
            time.sleep(min(20, 2 * falha))
    return list(N.values()), desde


def envia(f):
    r = lambda *a: subprocess.run(a, check=True, timeout=120, capture_output=True, text=True)
    r("git", "config", "user.name", "bias-bot")
    r("git", "config", "user.email", "bias-bot@users.noreply.github.com")
    r("git", "add", f)
    r("git", "commit", "-qm", "ordens da abertura do dia")
    for i in range(5):
        try:
            r("git", "pull", "-q", "--rebase")
            return r("git", "push", "-q")
        except subprocess.CalledProcessError as e:
            print("envio falhou:", (e.stderr or "").strip()[-200:], flush=True)
            time.sleep(3 * (i + 1))
    sys.exit("não consegui enviar as ordens")


def alvo(now, fer):
    """A sessão que abre a seguir (ou que abriu há menos de 3 minutos), se vale a pena esperar por ela."""
    d = (now - pd.Timedelta(minutes=3) + pd.Timedelta(hours=6)).normalize().tz_localize(None)
    a = abertura(d, NY)
    if now > a + pd.Timedelta(minutes=3):
        d += pd.Timedelta(days=1)
        a = abertura(d, NY)
    if d.dayofweek > 4 or fer.get(str(d.date())) == 0 or (a - now).total_seconds() > ESPERA:
        return None, None
    return str(d.date()), a


def main():
    f = "docs/data/ordens_hl.json"
    d, a = alvo(pd.Timestamp.now(tz=NY), le("docs/data/hub.json").get("fer") or {})
    if not d or d in le(f):
        return print("nada para gravar agora")
    abre = a.timestamp()
    print("espero pela abertura de", d, flush=True)
    time.sleep(max(0, abre - 20 - time.time()))
    N, desde = escuta(abre, abre + 3600)
    if desde is None or desde > abre + 300 or not N:
        sys.exit("a gravação falhou: não escrevo uma hora incompleta")
    s = soma([x[0] for x in N], [x[2] if x[1] == "B" else 0 for x in N], [x[2] if x[1] == "A" else 0 for x in N], abre)
    try:
        n = normal(abre)
    except Exception as e:
        n = print("volume normal:", repr(e)[:120])
    subprocess.run(["git", "pull", "-q", "--rebase"], check=False, timeout=120)
    x = {**le(f), d: {"m": s, "normal": n, "n": len(N)}}
    json.dump(dict(sorted(x.items())[-GUARDA:]), open(f, "w"), separators=(",", ":"))
    print(d, "compras", sum(c for c, _ in s), "vendas", sum(v for _, v in s), "normal", n, "negócios", len(N))
    envia(f)


if __name__ == "__main__":
    if "teste" in sys.argv:              # 25 segundos à escuta, sem escrever nada
        t = time.time()
        N, _ = escuta(t - 60, t + 25)
        print("::notice::ordens: %d negócios, compras %.0f k$, vendas %.0f k$, normal %s" % (len(N), *(sum(x[2] for x in N if x[1] == k) / 1e3 for k in "BA"), normal(t)))
        sys.exit(0 if N else "nada")
    main()
