# Permessi: ore (anche 1:30) nell'app, nel saldo e nell'Excel
from helpers import *
from playwright.sync_api import sync_playwright
import base64, io
from openpyxl import load_workbook
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = page(b, start="2026-11-26T18:00:00")
    seed(pg, {"2026-11-23": {"p": [shift("2026-11-23", "07:00", "11:30")]}}, {"target": 8, "week": [8,8,8,8,8,0,0]})
    pg.click("#addBtn"); pg.click("#toAbs"); pg.click("#aType [data-a='permesso']"); pg.fill("#aFrom", "2026-11-23"); pg.fill("#aH", "3:30")
    pg.click("#aSave"); pg.wait_for_timeout(30); pg.click("#aSave"); pg.wait_for_timeout(30)   # conferma: quel giorno ha già ore lavorate
    d = data(pg)["days"]["2026-11-23"]
    check("permesso 3:30 salvato come 3,5 ore insieme al turno", d.get("t") == "permesso" and d.get("h") == 3.5 and len(d["p"]) == 1, d)
    check("nello storico: permesso e totale 8h (4h30 + 3h30)", "Permesso 3,5h" in pg.inner_text(".day[data-day='2026-11-23']") and pg.inner_text(".day[data-day='2026-11-23'] .tot") == "8h 00m", pg.inner_text(".day[data-day='2026-11-23']"))
    check("riepilogo del mese: permesso 3h 30m", "Permesso\n3h 30m" in pg.inner_text("#histTot"), pg.inner_text("#histTot"))
    pg.evaluate("""()=>{window.__f=null;navigator.canShare=()=>true;navigator.share=async o=>{const f=o.files[0];const b=new Uint8Array(await f.arrayBuffer());let s='';for(const x of b)s+=String.fromCharCode(x);window.__f={name:f.name,b64:btoa(s)}}}""")
    pg.click("#exportBtn"); pg.click("#xXlsxSend"); pg.wait_for_timeout(300); pg.keyboard.press("Escape")
    wb = load_workbook(io.BytesIO(base64.b64decode(pg.evaluate("window.__f")["b64"])))
    t1 = [r for r in wb["Timbrature"].iter_rows(values_only=True) if r[2] == "Permesso"]
    gi = [r for r in wb["Giorni"].iter_rows(values_only=True) if r[0] is not None and str(r[0]).startswith("2026-11-23")]
    to = {r[0]: r[1] for r in wb["Totali"].iter_rows(values_only=True)}
    check("Excel Timbrature: riga Permesso con 3,5 ore", t1 and abs(t1[0][5] - 3.5) < 0.01, t1)
    check("Excel Totali: Permesso (ore) 3,5", abs((to.get("Permesso (ore)") or 0) - 3.5) < 0.01, to)
    check("nessun errore JS", not pg._errs, pg._errs)
    pg.close(); b.close()
summary()
