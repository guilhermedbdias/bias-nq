import requests, json, time, xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
F = {
 "coindesk": "https://www.coindesk.com/arc/outboundfeeds/rss/", "ct": "https://cointelegraph.com/rss", "ct_br": "https://br.cointelegraph.com/rss", "theblock": "https://www.theblock.co/rss.xml",
 "decrypt": "https://decrypt.co/feed", "portalbtc": "https://portaldobitcoin.uol.com.br/feed/", "livecoins": "https://livecoins.com.br/feed/", "criptofacil": "https://www.criptofacil.com/feed/", "btcmag": "https://bitcoinmagazine.com/feed",
 "yahoo_rss": "https://feeds.finance.yahoo.com/rss/2.0/headline?s=NVDA,AAPL,MSFT,AMZN,GOOGL,META,AVGO,TSLA,QQQ&region=US&lang=en-US", "cnbc_top": "https://www.cnbc.com/id/100003114/device/rss/rss.html", "cnbc_tech": "https://www.cnbc.com/id/19854910/device/rss/rss.html",
 "mw": "https://feeds.content.dowjones.io/public/rss/mw_topstories", "fed": "https://www.federalreserve.gov/feeds/press_monetary.xml", "eco": "https://eco.sapo.pt/feed/", "negocios": "https://www.jornaldenegocios.pt/rss", "infomoney": "https://www.infomoney.com.br/mercados/feed/"}
A = {"fng": "https://api.alternative.me/fng/?limit=8", "cg_global": "https://api.coingecko.com/api/v3/global", "cg_mk": "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=bitcoin,ethereum,solana&price_change_percentage=1h,24h,7d&sparkline=false",
 "okx_f": "https://www.okx.com/api/v5/public/funding-rate?instId=BTC-USDT-SWAP", "okx_oi": "https://www.okx.com/api/v5/public/open-interest?instType=SWAP&instId=BTC-USDT-SWAP", "bv": "https://data-api.binance.vision/api/v3/ticker/24hr?symbols=%5B%22BTCUSDT%22,%22ETHUSDT%22%5D",
 "bv_k": "https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=1h&limit=3", "deribit": "https://www.deribit.com/api/v2/public/get_index_price?index_name=btc_usd", "cb": "https://api.exchange.coinbase.com/products/BTC-USD/stats"}
H = {"User-Agent": "Mozilla/5.0 (compatible; rss-reader)", "Origin": "https://example.github.io"}
def g(kv):
    k, u = kv; t = time.time()
    try:
        r = requests.get(u, headers=H, timeout=15); o = {"s": r.status_code, "ms": round((time.time() - t) * 1000), "cors": r.headers.get("access-control-allow-origin"), "n": len(r.content)}
        if k in F and r.ok:
            x = ET.fromstring(r.content); I = x.findall(".//item"); o["itens"] = len(I); o["ex"] = [[c.tag.split("}")[-1] + ":" + (c.text or "")[:110] for c in i][:9] for i in I[:2]]
        elif r.ok: o["ex"] = r.text[:500]
        else: o["ex"] = r.text[:120]
        return k, o
    except Exception as e: return k, {"erro": repr(e)[:200]}
with ThreadPoolExecutor(8) as p: R = dict(p.map(g, list(F.items()) + list(A.items())))
import yfinance as yf
def t(n, f):
    try: R[n] = f()
    except Exception as e: R[n] = {"erro": repr(e)[:300]}
t("yf_news", lambda: json.loads(json.dumps(yf.Ticker("QQQ").news[:2], default=str)))
t("yf_hold", lambda: yf.Ticker("QQQ").funds_data.top_holdings.reset_index().astype(str).values.tolist())
t("yf_cal", lambda: {s: str(yf.Ticker(s).calendar) for s in ("NVDA", "AAPL", "MU")})
t("yf_px", lambda: {s: yf.Ticker(s).history(period="5d", interval="5m", prepost=True)["Close"].tail(2).to_string() for s in ("NVDA", "BTC-USD", "ES=F", "RTY=F", "^TNX", "DX-Y.NYB", "GC=F", "CL=F", "^VIX", "^SOX")})
json.dump(R, open("sonda.json", "w"), indent=1, ensure_ascii=False, default=str)
# 2
