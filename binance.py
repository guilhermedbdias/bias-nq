"""Ficheiros públicos da Binance (futuros em USDT). Sem chaves e sem contas: só leitura do arquivo oficial."""
import io, os, re, threading, time, zipfile
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
import requests

RAIZ = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
UM = "data/futures/um"
_L = threading.local()             # uma ligação aberta por linha de execução: muito mais rápido


def _abre(url):
    for i in range(4):
        try:
            if not hasattr(_L, "s"):
                _L.s = requests.Session()
            r = _L.s.get(url, timeout=60)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return r.content
        except requests.RequestException as e:
            erro = e
        time.sleep(1 + 2 * i)
    raise erro


def ficheiro(caminho, guarda=False):
    """Conteúdo do CSV dentro do zip, ou None se a Binance não o tem. Com guarda=True fica em cache/."""
    c = "cache/" + os.path.basename(caminho)
    if guarda and os.path.exists(c):
        with open(c, "rb") as fh:
            b = fh.read()
    else:
        b = _abre(f"{RAIZ}/{UM}/{caminho}")
        if b is None:
            return None
        if guarda:
            os.makedirs("cache", exist_ok=True)
            with open(c + ".tmp", "wb") as fh:
                fh.write(b)
            os.replace(c + ".tmp", c)
    z = zipfile.ZipFile(io.BytesIO(b))
    return z.read(z.namelist()[0])


def velas(x):
    """open_time em índice; abertura, máximo, mínimo, fecho e volume em dólares."""
    d = pd.read_csv(io.BytesIO(x), header=0 if x[:9] == b"open_time" else None, usecols=[0, 1, 2, 3, 4, 7])
    d.columns = ["t", "o", "h", "l", "c", "v"]
    return d.set_index("t").astype(float)


def varios(f, itens, n=32):
    with ThreadPoolExecutor(n) as ex:
        return list(ex.map(f, itens))


def moedas():
    """Todos os contratos perpétuos em USDT que já existiram, incluindo os que saíram da Binance."""
    r, m = [], ""
    while True:
        x = _abre(f"{RAIZ}?prefix={UM}/daily/klines/&delimiter=/&marker={m}").decode()
        p = re.findall(r"<Prefix>[^<]*/klines/([^/<]+)/</Prefix>", x)
        r += p
        if "<IsTruncated>true" not in x or not p:
            return sorted(s for s in set(r) if re.fullmatch(r"[A-Z0-9]+USDT", s))
        m = f"{UM}/daily/klines/{p[-1]}/"
