"""Mantém o site atualizado durante a sessão: corre o hub.py aos :13 e :43 até ao fecho de Nova Iorque, e às 10:32 (IB fechado).

Os horários do GitHub falham arranques. Assim basta que arranque uma vez por dia:
essa execução fica ligada e, perto do limite de 6 horas, passa a vez a outra.
Se arrancar de madrugada, espera pela sessão em vez de se desligar.
`python sessao.py vigia` (corre com as notícias) liga uma se não houver nenhuma.
"""
import json, os, subprocess, sys, time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
SLOTS = (13, 43)
IB = 992                 # 10:32 de Nova Iorque: o IB de 60 minutos acabou de fechar
START = 630              # 04:30 de Nova Iorque (9h30 de Lisboa), em minutos desde as 18:00 da véspera
ESPERA = 480             # minutos antes de START em que já vale a pena ficar ligada
LAST = 5                 # minutos depois do fecho em que ainda faz a última
LIMIT = 5 * 3600         # segundos; o GitHub corta às 6 horas
GAP = 480                # nunca duas atualizações a menos de 8 minutos


def minuto(now):
    n = now.astimezone(NY) + timedelta(hours=6)
    return str(n.date()), n.hour * 60 + n.minute


def in_session(h, now, antes=0):
    """h = hub.json. Fora da sessão, ao fim de semana e em feriados o dia do hub não é o de hoje."""
    d, m = minuto(now)
    return d == h["day"] and START - antes <= m < h["close_m"] + LAST


def falta_ligar(h, now, vivas):
    """Devia haver uma execução ligada e não há. Se o hub ficou num dia antigo também conta; num feriado ele já está no dia seguinte."""
    d, m = minuto(now)
    if vivas or datetime.fromisoformat(d).weekday() > 4 or h["day"] > d:
        return False
    return START - ESPERA <= m < (h["close_m"] if h["day"] == d else 1320) - 10


def next_slot(now, gap=GAP):
    t = (now + timedelta(seconds=gap)).replace(second=0, microsecond=0) + timedelta(minutes=1)
    while t.minute not in SLOTS and minuto(t)[1] != IB or minuto(t)[1] < START:
        t += timedelta(minutes=1)
    return t


def sh(*a, timeout=120, check=True):
    return subprocess.run(a, check=check, timeout=timeout, capture_output=True, text=True).stdout.strip()


def others(runs, me, after):
    """Execuções mais antigas do que esta e ainda ligadas (a que lhe passou a vez não conta)."""
    return [r["databaseId"] for r in runs if r["status"] == "in_progress" and r["databaseId"] < me and r["databaseId"] != after]


def update():
    branch = os.environ["GITHUB_REF_NAME"]
    sh("git", "fetch", "-q", "origin", branch)
    sh("git", "reset", "-q", "--hard", f"origin/{branch}")     # apanha também o código novo
    subprocess.run([sys.executable, "hub.py"], check=True, timeout=480)
    sh("git", "add", "docs/data", "docs/panel_hist.json")
    if not sh("git", "diff", "--cached", "--name-only"):
        return
    sh("git", "commit", "-qm", "dados")
    for i in range(4):
        try:
            sh("git", "pull", "-q", "--rebase", "-X", "theirs", "origin", branch)   # em conflito ficam os dados desta
            sh("git", "push", "-q", "origin", f"HEAD:{branch}")
            return
        except subprocess.CalledProcessError as e:
            print("envio falhou:", (e.stderr or "").strip()[-300:], flush=True)
            sh("git", "rebase", "--abort", check=False)
            time.sleep(4 * (i + 1))
    raise RuntimeError("não consegui enviar os dados")


def vigia():
    h = json.load(open("docs/data/hub.json"))
    runs = json.loads(sh("gh", "run", "list", "-w", "hub.yml", "-L", "20", "--json", "databaseId,status"))
    if falta_ligar(h, datetime.now(timezone.utc), [r for r in runs if r["status"] != "completed"]):
        sh("gh", "workflow", "run", "hub.yml", "--ref", os.environ["GITHUB_REF_NAME"])
        print("não havia nenhuma ligada: liguei uma")
    else:
        print("nada a fazer")


def main():
    t0, bad = time.time(), 0
    me, after = int(os.environ["GITHUB_RUN_ID"]), int(os.environ.get("DEPOIS") or 0)
    hub = lambda: json.load(open("docs/data/hub.json"))
    now = lambda: datetime.now(timezone.utc)
    if not in_session(hub(), now(), ESPERA):
        return print("fora da sessão: fica só esta atualização")
    runs = json.loads(sh("gh", "run", "list", "-w", "hub.yml", "-b", os.environ["GITHUB_REF_NAME"], "-L", "40", "--json", "databaseId,status"))
    if others(runs, me, after):
        return print("já há outra ligada:", others(runs, me, after))
    while True:
        t = next_slot(now())
        if not in_session(hub(), t):
            print("sessão acabada")
            break
        if time.time() - t0 + (t - now()).total_seconds() > LIMIT:
            time.sleep(max(0, LIMIT - (time.time() - t0)))     # só passa a vez no fim, para não encadear arranques
            sh("gh", "workflow", "run", "hub.yml", "--ref", os.environ["GITHUB_REF_NAME"], "-f", f"depois={me}")
            print("passa a vez a outra execução")
            break
        print("próxima:", t.strftime("%H:%M UTC"), flush=True)
        time.sleep(max(0, (t - now()).total_seconds()))
        try:
            update()
            bad = 0
        except Exception as e:                       # uma falha não pára o dia; quatro seguidas sim
            bad += 1
            print("falhou:", repr(e)[:400], flush=True)
            if bad == 4:
                raise
    if bad:
        sys.exit("a última atualização falhou")


if __name__ == "__main__":
    vigia() if "vigia" in sys.argv else main()
