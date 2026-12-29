"""Velas diárias do NQ coerentes com o intradiário.

Na mudança de contrato (março, junho, setembro, dezembro) as velas diárias do Yahoo para NQ=F podem
continuar no contrato antigo enquanto o intradiário já está no novo. Em dezembro de 2026 isso deu
centenas de pontos de diferença no fecho, PDH e PDL. Aqui as sessões recentes são refeitas a partir
das velas de 1 hora, para que tudo no site use o mesmo contrato."""
from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd

NY = "America/New_York"
COLS = {"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}
MIN_BARS = 20      # sessão completa = 23 velas de 1h; feriados com meia sessão ficam abaixo disto
STATUS = {"src": "diário"}   # "intradiário" quando a correção foi aplicada
_H1 = None


def sessions(h1, today):
    """Agrega velas de 1h em sessões CME (18:00-17:00 NY). O fecho é o das 16:00 NY, exceto hoje (último preço)."""
    d = h1.copy()
    d.index = d.index.tz_convert(NY)
    day = (d.index.tz_localize(None) + pd.Timedelta(hours=6)).normalize()
    out = d.groupby(day).agg(COLS)
    out["n"] = d.groupby(day).size()
    m = d.index.hour < 16                # velas até às 16:00 NY (o dia da sessão é o próprio dia)
    c16 = d["Close"][m].groupby(day[m]).last()
    past = [x for x in c16.index if x.date() < today]
    out.loc[past, "Close"] = c16[past]
    return out


def merge(daily, h1, today):
    """Substitui em daily as sessões que existem no intradiário e acrescenta as completas que faltem."""
    d = daily.copy()
    d.index = pd.to_datetime(d.index).tz_localize(None).normalize()
    s = sessions(h1, today)
    s = s.iloc[1:]                       # a primeira sessão pode vir cortada
    s = s[s.index.isin(d.index) | (s["n"] >= MIN_BARS) | (s.index.date == today)]
    s = s[(s.index.weekday < 5) & (s.index.date <= today)]
    cols = [c for c in COLS if c in d.columns]
    d = d[cols].astype(float)
    return pd.concat([d[~d.index.isin(s.index)], s[cols].astype(float)]).sort_index()


def fix(daily):
    """Devolve daily corrigido. Se o intradiário falhar, devolve daily como veio e deixa STATUS em 'diário'."""
    global _H1
    try:
        if _H1 is None:
            import yfinance as yf
            h = yf.download("NQ=F", period="60d", interval="1h", auto_adjust=True, progress=False)
            if isinstance(h.columns, pd.MultiIndex):
                h.columns = h.columns.get_level_values(0)
            h = h.dropna(subset=["Close"])
            if h.empty:
                raise ValueError("sem velas de 1h")
            _H1 = h
        out = merge(daily, _H1, datetime.now(ZoneInfo(NY)).date())
        STATUS["src"] = "intradiário"
        return out
    except Exception as e:
        print("AVISO: velas diárias sem correção de contrato:", e)
        return daily
