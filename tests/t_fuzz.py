# Uso casuale intensivo con controllo delle regole interne
import random, datetime as dt
from helpers import *
from playwright.sync_api import sync_playwright
problems = []
def inv(pg, step):
    d = data(pg); now = pg.evaluate("Date.now()"); iv = []; opn = 0
    for k, v in d["days"].items():
        for x in v["p"]:
            forgotten = x["o"] is None and now - x["i"] > 14*3600e3
            if x["o"] is None and not forgotten: opn += 1
            e = x["o"] if x["o"] is not None else (x["i"] if forgotten else now)
            if e < x["i"]: problems.append((step, "durata negativa", k))
            if x["o"] is not None and e - x["i"] > 16*3600e3: problems.append((step, "turno >16h", k))
            if dt.datetime.fromtimestamp(x["i"]/1000, R).strftime("%Y-%m-%d") != k: problems.append((step, "giorno sbagliato", k))
            iv.append((x["i"], e))
    if opn > 1: problems.append((step, "più turni aperti attivi"))
    iv.sort()
    for a, b2 in zip(iv, iv[1:]):
        if b2[0] < a[1]: problems.append((step, "sovrapposizione"))
with sync_playwright() as p:
    b = p.chromium.launch()
    for seed_ in range(5):
        random.seed(seed_); pg = page(b, start="2026-11-02T07:00:00"); seed(pg, {})
        t = T("2026-11-02T07:00:00")
        for step in range(70):
            t += dt.timedelta(minutes=random.choice([0, 1, 3, 20, 60, 90, 180, 240, 400, 600, 900, 1500]), seconds=17)
            pg.clock.set_system_time(t); pg.clock.run_for(16000)
            op = random.random()
            try:
                if pg.evaluate("document.getElementById('veil').classList.contains('show')"):
                    if pg.is_visible("#fSave") and random.random() < .5: pg.fill("#fOut", random.choice(["", "17:00", "06:00", "23:59"])); pg.click("#fSave", timeout=2000)
                    else: pg.keyboard.press("Escape")
                elif op < .5: pg.click("#punchBtn", timeout=2000)
                elif op < .58 and pg.is_visible("#toastAct"): pg.click("#toastAct", timeout=2000)
                elif op < .64 and pg.is_visible("#carYes"): pg.click(random.choice(["#carYes", "#carNo"]), timeout=2000)
                elif op < .70 and pg.is_visible("#forgotFix"): pg.click("#forgotFix", timeout=2000)
                elif op < .76:
                    pg.click("#addBtn", timeout=2000); d = (t - dt.timedelta(days=random.randint(0, 6))).strftime("%Y-%m-%d"); h1 = random.randint(0, 22)
                    pg.fill("#fDate", d); pg.fill("#fIn", f"{h1:02d}:{random.choice([0, 15, 30]):02d}")
                    pg.fill("#fOut", random.choice(["", f"{min(23, h1 + random.randint(0, 9)):02d}:00", "03:00"]))
                    if random.random() < .3: pg.fill("#fPs", f"{min(23, h1 + 2):02d}:00"); pg.fill("#fPe", f"{min(23, h1 + 3):02d}:00")
                    pg.click("#fSave", timeout=2000)
                elif op < .9:
                    vis = [e for e in pg.query_selector_all(".edit[data-k]") if e.is_visible()]
                    if vis:
                        random.choice(vis).click(timeout=2000)
                        if random.random() < .4: pg.click("#fDel", timeout=2000); pg.click("#fDel", timeout=2000)
                        else: pg.fill("#fIn", f"{random.randint(0, 23):02d}:{random.randint(0, 59):02d}"); pg.click("#fSave", timeout=2000)
                else:
                    tg = [e for e in pg.query_selector_all("[data-toggle], .showall, [data-goto]") if e.is_visible()]
                    if tg: random.choice(tg).click(timeout=2000)
            except Exception as e:
                if "Timeout" not in str(e) and "not attached" not in str(e): problems.append((seed_, step, "azione", str(e)[:100]))
            inv(pg, (seed_, step))
        if pg._errs: problems.append((seed_, "errori JS", pg._errs[:2]))
        pg.close()
    b.close()
seen = set()
for pr in problems:
    k = pr[1] if isinstance(pr[1], str) else pr[2]
    if k not in seen: seen.add(k); print("PROBLEMA:", pr)
check("350 azioni casuali senza violare le regole né errori", not problems, len(problems))
summary()
