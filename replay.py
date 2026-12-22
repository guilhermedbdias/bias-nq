"""Corre o hub como se fosse outra hora, com dados só até essa hora. Uso: python replay.py "2026-12-21 11:00" pasta"""
import sys
import pandas as pd
import hub

now = pd.Timestamp(sys.argv[1], tz=hub.NY)
hub.OUT = sys.argv[2]
real = hub.yf_bars


def cut(t, period, interval, **k):
    d = real(t, period, interval, **k)
    if interval[-1] in "mh":
        return d[d.index < now - pd.Timedelta(minutes=10)]
    return d[d.index < pd.Timestamp(now.date())]


class Stamp(pd.Timestamp):
    @classmethod
    def now(cls, tz=None):
        return now


hub.yf_bars = cut
hub.pd = type("pd", (), {**{k: getattr(pd, k) for k in dir(pd) if not k.startswith("__")}, "Timestamp": type("T", (), {"now": staticmethod(lambda tz=None: now), "__new__": staticmethod(lambda c, *a, **k: pd.Timestamp(*a, **k))})})
hub.main()
