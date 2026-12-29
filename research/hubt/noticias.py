"""Notícias (cripto e Nasdaq) e preços de cripto. Só títulos, hora e ligação para o site de origem.

Corre com o hub.py e também sozinho, de hora a hora, porque a cripto não fecha."""
import html, json, os, re, sys, traceback
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import requests

OUT = "docs/data"
UA = {"User-Agent": "Mozilla/5.0 (compatible; rss-reader)"}
CRIPTO = [("Portal do Bitcoin", "pt", "https://portaldobitcoin.uol.com.br/feed/"), ("Livecoins", "pt", "https://livecoins.com.br/feed/"), ("Cointelegraph Brasil", "pt", "https://br.cointelegraph.com/rss"),
          ("The Block", "en", "https://www.theblock.co/rss.xml"), ("Decrypt", "en", "https://decrypt.co/feed"), ("Cointelegraph", "en", "https://cointelegraph.com/rss"), ("Bitcoin Magazine", "en", "https://bitcoinmagazine.com/feed")]
BOLSA = [("Jornal de Negócios", "pt", "https://www.jornaldenegocios.pt/rss"), ("ECO", "pt", "https://eco.sapo.pt/feed/"), ("CNBC", "en", "https://www.cnbc.com/id/100003114/device/rss/rss.html"),
         ("CNBC", "en", "https://www.cnbc.com/id/19854910/device/rss/rss.html"), ("MarketWatch", "en", "https://feeds.content.dowjones.io/public/rss/mw_topstories"), ("Reserva Federal", "en", "https://www.federalreserve.gov/feeds/press_monetary.xml")]
MOEDAS = [("BTC", "Bitcoin"), ("ETH", "Ethereum"), ("SOL", "Solana"), ("XRP", "XRP"), ("BNB", "BNB"), ("DOGE", "Dogecoin"), ("ADA", "Cardano"), ("LINK", "Chainlink"), ("AVAX", "Avalanche"), ("SUI", "Sui")]
TAG = {"BTC": r"(?i:\bbitcoins?\b|\bbtc\b)", "ETH": r"(?i:\bethereum\b|\bether\b)|\bETH\b", "SOL": r"(?i:\bsolana\b)|\bSOL\b", "XRP": r"\bXRP\b|\b[Rr]ipple\b", "BNB": r"\bBNB\b|(?i:\bbinance coin\b)",
       "DOGE": r"(?i:\bdogecoin\b)|\bDOGE\b", "ADA": r"(?i:\bcardano\b)|\bADA\b", "LINK": r"(?i:\bchainlink\b)", "AVAX": r"(?i:\bavalanche\b)|\bAVAX\b", "SUI": r"\bSUI\b|\bSui\b"}
EMP = {"AAPL": r"\bApple\b|\biPhone\b", "NVDA": r"(?i:\bnvidia\b)", "MSFT": r"\bMicrosoft\b", "AMZN": r"\bAmazon\b", "TSLA": r"\bTesla\b", "MU": r"\bMicron\b", "AMD": r"\bAMD\b", "META": r"\bMeta\b", "WMT": r"\bWalmart\b",
       "GOOGL": r"\bGoogle\b|\bAlphabet\b", "GOOG": r"\bGoogle\b|\bAlphabet\b", "AVGO": r"\bBroadcom\b", "NFLX": r"\bNetflix\b", "COST": r"\bCostco\b", "PLTR": r"\bPalantir\b", "INTC": r"\bIntel\b"}
MACRO = r"(?i:\bnasdaq\b|\bwall street\b|\bs&p 500\b|\bfed\b|\bfomc\b|federal reserve|reserva federal|\bpowell\b|\binflation\b|\binfla[cç][aã]o\b|\bcpi\b|\bpce\b|\bpayrolls?\b|\bjobs report\b|\btariffs?\b|\btarifas\b|\btreasury yields?\b|\bjuros da d[ií]vida\b|\brate (?:cut|hike)s?\b|\bsemiconductors?\b|\bsemicondutores\b|\bchips?\b|\bstocks\b|\bbolsas?\b)|\bEUA\b|\bOpenAI\b|\bAnthropic\b|(?i:export (?:curbs?|controls?|bill))"
BONS = r"(?i:reuters|bloomberg|cnbc|marketwatch|wall street journal|barron|associated press|^ap\b|yahoo finance$|investing\.com|financial times|fortune|techcrunch|the verge|business insider)"
FORA = r"(?i:comunicado de imprensa|press release|patrocinad|sponsored|publieditorial|casino|cassino|cramer|\bbetting\b|apostas)"


def get(u, **k):
    r = requests.get(u, headers=UA, timeout=20, **k)
    r.raise_for_status()
    return r


def rss(raw, src, lang):
    out = []
    for it in ET.fromstring(raw).iter("item"):
        f = {}
        for c in it:
            f.setdefault(c.tag.split("}")[-1], []).append((c.text or "").strip())
        t, u, d = (f.get(k, [""])[0] for k in ("title", "link", "pubDate"))
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html.unescape(html.unescape(t)))).strip()
        if not t or not re.match(r"https://[^\s\"'<>]+$", u) or re.search(FORA, t + " " + " ".join(f.get("category", []))):
            continue
        try:
            d = parsedate_to_datetime(d)
        except (TypeError, ValueError):
            continue
        out.append({"t": (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).astimezone(timezone.utc), "h": t[:220], "u": u, "s": src, "l": lang})
    return out


def fetch(feeds):
    """Uma fonte que falhe não estraga as outras."""
    def one(f):
        try:
            raw = get(f[2]).content
            return rss(raw, f[0], f[1]) if len(raw) < 3_000_000 else []
        except Exception as e:
            print("fonte falhou:", f[0], repr(e)[:120], file=sys.stderr)
            return []
    with ThreadPoolExecutor(8) as p:
        return [x for l in p.map(one, feeds) for x in l]


STOP = set("the a an of to in on for and as is at by with from its after over new says will be de da do das dos em no na nos nas um uma e o os as para por com que se ao mais diz após sobre how what why it are this that crypto cripto bitcoin btc".split())


def words(h):
    return {w[:6] for w in re.findall(r"[\w$]+", h.lower()) if w not in STOP and len(w) > 2}


def tidy(l, now, hours, n):
    """Ordena, tira repetidas e junta a mesma história contada por vários sites (n = quantos)."""
    l = sorted((x for x in l if now - timedelta(hours=hours) < x["t"] <= now + timedelta(minutes=10)), key=lambda x: (x["l"] != "pt", -x["t"].timestamp()))
    keep = []
    for x in l:
        w, slug = words(x["h"]), x["u"].rstrip("/").split("/")[-1].split("?")[0]
        dup = next((k for k in keep if k["slug"] == slug or (k["l"] == x["l"] and len(w & k["w"]) >= 4 and len(w & k["w"]) / max(1, min(len(w), len(k["w"]))) >= .6)), None)
        if dup:
            dup["src"].add(x["s"].replace(" Brasil", ""))
            continue
        keep.append({**x, "w": w, "slug": slug, "src": {x["s"].replace(" Brasil", "")}})
    keep.sort(key=lambda x: x["t"], reverse=True)
    return [{"t": x["t"].strftime("%Y-%m-%dT%H:%M:%SZ"), "h": x["h"], "u": x["u"], "s": x["s"], "l": x["l"], "n": len(x["src"]), "k": x.get("k", [])} for x in keep[:n]]


def yahoo(tk):
    import yfinance as yf
    def one(s):
        out = []
        try:
            for a in yf.Ticker(s).news or []:
                c = a.get("content") or {}
                u = ((c.get("clickThroughUrl") or c.get("canonicalUrl")) or {}).get("url") or ""
                if c.get("title") and re.search(BONS, (c.get("provider") or {}).get("displayName") or "") and re.match(r"https://[^\s\"'<>]+$", u) and c.get("pubDate"):
                    out.append({"t": datetime.fromisoformat(c["pubDate"].replace("Z", "+00:00")), "h": html.unescape(c["title"])[:220], "u": u, "s": ((c.get("provider") or {}).get("displayName") or "Yahoo")[:40], "l": "en"})
        except Exception as e:
            print("yahoo falhou:", s, repr(e)[:120], file=sys.stderr)
        return out
    with ThreadPoolExecutor(5) as p:
        return [x for l in p.map(one, tk) for x in l]


def mark(l, tags, extra=None):
    out = []
    for x in l:
        x["k"] = [k for k, r in tags.items() if re.search(r, x["h"])]
        if extra is None or x["k"] or re.search(extra, x["h"]):
            out.append(x)
    return out


def precos():
    def one(m):
        k = get("https://data-api.binance.vision/api/v3/klines", params={"symbol": m[0] + "USDT", "interval": "1h", "limit": 169}).json()
        c = [float(x[4]) for x in k]
        pc = lambda n: round((c[-1] / c[-1 - n] - 1) * 100, 2)
        return {"k": m[0], "name": m[1], "px": c[-1], "h1": pc(1), "h24": pc(24), "d7": pc(168), "vol": round(sum(float(x[7]) for x in k[-24:]) / 1e6), "hi": max(float(x[2]) for x in k[-24:]), "lo": min(float(x[3]) for x in k[-24:]),
                "s": [float(f"{v:.6g}") for v in (c if m[0] == "BTC" else c[::4])], "t0": k[0][0] // 1000}
    with ThreadPoolExecutor(5) as p:
        return list(p.map(one, MOEDAS))


def okx(s):
    g = lambda p, **q: get("https://www.okx.com/api/v5/public/" + p, params=q).json()["data"][0]
    return {"fund": round(float(g("funding-rate", instId=s + "-USDT-SWAP")["fundingRate"]) * 100, 4), "oi": round(float(g("open-interest", instType="SWAP", instId=s + "-USDT-SWAP")["oiUsd"]) / 1e6)}


def run(out=OUT, top=()):
    now = datetime.now(timezone.utc)
    rd = lambda f: json.load(open(f"{out}/{f}")) if os.path.exists(f"{out}/{f}") else {}
    def wr(f, o):
        with open(f"{out}/{f}", "w") as fh:
            json.dump(o, fh, ensure_ascii=False, separators=(",", ":"))
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    old, cr = rd("noticias.json"), rd("cripto.json")
    top = list(top) or [x["k"] for x in rd("mercado.json").get("top", [])] or ["AAPL", "NVDA", "MSFT", "AMZN", "TSLA", "META", "GOOGL"]
    emp = {k: v for k, v in EMP.items() if k in top and k != "GOOG"}
    c = tidy(mark(fetch(CRIPTO), TAG), now, 72, 90)
    b = tidy(mark(fetch(BOLSA) + yahoo([k for k in top if k != "GOOG"][:10]), emp, MACRO), now, 48, 60)
    wr("noticias.json", {"updated": stamp if c or b else old.get("updated"), "cripto": c or old.get("cripto", []), "bolsa": b or old.get("bolsa", [])})
    def part(k, f):       # cada parte guarda a sua hora; se falhar fica a anterior
        try:
            cr[k] = {"v": f(), "t": stamp}
        except Exception as e:
            print("cripto falhou:", k, repr(e)[:160], file=sys.stderr)
    part("moedas", precos)
    part("medo", lambda: [[int(x["timestamp"]), int(x["value"])] for x in get("https://api.alternative.me/fng/?limit=30").json()["data"]][::-1])
    part("fut", lambda: {s: okx(s) for s in ("BTC", "ETH")})
    part("dom", lambda: {k: round(v, 1) for k, v in get("https://api.coingecko.com/api/v3/global").json()["data"]["market_cap_percentage"].items() if k in ("btc", "eth")})
    cr["updated"] = stamp
    wr("cripto.json", cr)
    print("notícias:", len(c), "cripto,", len(b), "bolsa;", {k: v["t"] == stamp for k, v in cr.items() if isinstance(v, dict)})


if __name__ == "__main__":
    try:
        run()
    except Exception:
        traceback.print_exc()
        sys.exit(1)
