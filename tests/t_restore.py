# Se l'app viene eliminata: le ore tornano dagli Excel esportati (anche se aperti e risalvati), promemoria backup
from helpers import *
from playwright.sync_api import sync_playwright
import base64, io, os, tempfile
from openpyxl import load_workbook
SHARE = """()=>{window.__f=null;navigator.canShare=()=>true;navigator.share=async o=>{const f=o.files[0];const b=new Uint8Array(await f.arrayBuffer());let s='';for(const x of b)s+=String.fromCharCode(x);window.__f={name:f.name,b64:btoa(s)}}}"""
tmp = tempfile.mkdtemp()
def export(pg, month=None, year=False):
    pg.evaluate(SHARE)
    if year: pg.click("#yearBtn"); pg.click("#yXlsx")
    else:
        pg.click("#exportBtn")
        if month: pg.click(f"[data-xm='{month}']")
        pg.click("#xXlsx")
    pg.wait_for_timeout(300); pg.keyboard.press("Escape"); pg.wait_for_timeout(30)
    f = pg.evaluate("window.__f"); path = os.path.join(tmp, f["name"]); open(path, "wb").write(base64.b64decode(f["b64"])); return path
with sync_playwright() as p:
    b = p.chromium.launch()
    D = {d: {"p": [shift(d, "07:30", "12:00"), shift(d, "12:45", "16:20")]} for d in ["2026-10-05", "2026-10-06", "2026-11-23", "2026-11-24", "2026-11-25"]}
    D["2026-11-24"]["n"] = "nota & <prova> \"ok\" è"; D["2026-11-24"]["s"] = "Via Roma 12"; D["2026-11-24"]["car"] = True; D["2026-11-24"]["km"] = 36
    D["2026-10-07"] = {"p": [], "t": "ferie", "h": 8}
    pg = page(b, start="2026-11-26T10:00:00"); seed(pg, dict(D), {"target": 8, "week": [8,8,8,8,8,0,0], "pay": 11})
    nov = export(pg, "2026-11"); ott = export(pg, "2026-10"); yr = export(pg, year=True)
    orig = data(pg)["days"]
    pg.close()
    # Excel aperto e risalvato da un altro programma (compresso, testi condivisi)
    wb = load_workbook(nov); resaved = os.path.join(tmp, "risalvato.xlsx"); wb.save(resaved)
    # telefono nuovo / app eliminata: app vuota
    pg = page(b, start="2026-11-27T10:00:00"); seed(pg, {})
    pg.click("#backupBtn"); pg.wait_for_timeout(50)
    check("Backup: avviso chiaro sull'eliminazione dell'app", "Se elimini l'icona" in pg.inner_text("#sheet"))
    pg.set_input_files("#bFile", [nov, ott]); pg.wait_for_timeout(300)
    check("due Excel (ottobre e novembre): trovati tutti i giorni", "6 giorni nuovi" in pg.inner_text("#bErr"), pg.inner_text("#bErr"))
    pg.click("#bOk"); pg.wait_for_timeout(50)
    got = data(pg)
    check("ore rimesse identiche (timbrature, nota, cantiere, auto, ferie)", got["days"] == orig, [k for k in orig if got["days"].get(k) != orig[k]])
    check("telefono nuovo: anche le impostazioni (paga) tornano", got["settings"].get("pay") == 11)
    check("si può annullare", pg.inner_text("#toastAct") == "Annulla")
    pg.close()
    pg = page(b, start="2026-11-27T10:00:00"); seed(pg, {"2026-11-23": {"p": [shift("2026-11-23", "08:00", "09:00")]}})
    pg.click("#backupBtn"); pg.wait_for_timeout(50); pg.set_input_files("#bFile", resaved); pg.wait_for_timeout(400)
    check("Excel risalvato da un altro programma: letto", "giorni nuovi" in pg.inner_text("#bErr"), pg.inner_text("#bErr"))
    pg.click("#bOk"); pg.wait_for_timeout(50)
    got = data(pg)["days"]
    check("i giorni già presenti non vengono toccati", got["2026-11-23"]["p"] == [shift("2026-11-23", "08:00", "09:00")] and got["2026-11-24"] == orig["2026-11-24"])
    pg.click("#backupBtn"); pg.wait_for_timeout(50); pg.set_input_files("#bFile", yr); pg.wait_for_timeout(300)
    check("Excel dell'anno: aggiunge ottobre", "3 giorni nuovi" in pg.inner_text("#bErr"), pg.inner_text("#bErr"))
    pg.keyboard.press("Escape")
    # file Excel qualunque: messaggio chiaro
    from openpyxl import Workbook
    other = os.path.join(tmp, "altro.xlsx"); w2 = Workbook(); w2.active["A1"] = "ciao"; w2.save(other)
    pg.click("#backupBtn"); pg.wait_for_timeout(50); pg.set_input_files("#bFile", other); pg.wait_for_timeout(300)
    check("Excel non dell'app: spiegato", "non ci sono dati" in pg.inner_text("#bErr"))
    check("nessun errore JS", not pg._errs, pg._errs)
    pg.close()
    # promemoria
    DAY = 86400000
    pg = page(b, start="2026-11-26T10:00:00"); seed(pg, dict(D)); pg.evaluate(f"localStorage.setItem('timbrature.backup', String({ms('2026-11-17T10:00:00')}))"); pg.reload(); pg.clock.run_for(16000)
    check("backup di 9 giorni fa: promemoria settimanale, rimandabile", pg.is_visible("#bkCard") and pg.is_visible("#bkLater"))
    pg.click("#bkLater"); pg.wait_for_timeout(30)
    check("Più tardi: lo nasconde fino a domani", not pg.is_visible("#bkCard"))
    pg.evaluate(f"localStorage.setItem('timbrature.backup', String({ms('2026-11-05T10:00:00')}))"); pg.reload(); pg.clock.run_for(16000)
    check("backup di 3 settimane fa: avviso fisso, non si può rimandare", pg.is_visible("#bkCard") and not pg.is_visible("#bkLater") and "perdi le ore" in pg.inner_text("#bkCard"))
    pg.close(); b.close()
summary()
# --- due tipi di Excel ---
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = page(b, start="2026-11-26T10:00:00"); seed(pg, dict(D))
    pg.evaluate(SHARE); pg.click("#exportBtn"); pg.click("#xXlsxSend"); pg.wait_for_timeout(300); pg.keyboard.press("Escape")
    f = pg.evaluate("window.__f"); path = os.path.join(tmp, f["name"]); open(path, "wb").write(base64.b64decode(f["b64"]))
    wb = load_workbook(path); flat = " ".join(str(c) for ws in wb for r in ws.iter_rows(values_only=True) for c in r if c is not None)
    check("Excel da inviare: nome, niente backup, niente note", f["name"] == "Ore-2026-11-da-inviare.xlsx" and "_backup" not in wb.sheetnames and "nota & <prova>" not in flat and "Note" not in [c.value for c in wb["Timbrature"][1]], (f["name"], wb.sheetnames))
    check("Excel da inviare: orari, cantiere e km ci sono", "Via Roma 12" in flat and "36" in flat and "07:30" in flat)
    pg.click("#backupBtn"); pg.wait_for_timeout(50); pg.set_input_files("#bFile", path); pg.wait_for_timeout(300)
    check("l'Excel da inviare non viene scambiato per un backup", "non ci sono dati" in pg.inner_text("#bErr"))
    pg.close(); b.close()
summary()
