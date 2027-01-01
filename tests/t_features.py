# Regressione delle funzioni esistenti
import base64, json, subprocess, time, os, shutil
from helpers import *
from playwright.sync_api import sync_playwright
SHARE = """()=>{window.__f=null;navigator.canShare=()=>true;navigator.share=async o=>{const f=o.files[0];const b=new Uint8Array(await f.arrayBuffer());let s='';for(const x of b)s+=String.fromCharCode(x);window.__f={name:f.name,b64:btoa(s)}}}"""
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, locale="it-IT", timezone_id="Europe/Rome")
    ctx.grant_permissions(["clipboard-read", "clipboard-write"])
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.clock.install(time=T("2026-11-30T20:00:00")); pg.goto(URL)
    seed(pg, {}, {"target": 8, "week": [8,8,8,8,6,0,0], "theme": "dark"})
    def add(d, a, o, ps="", pe=""):
        pg.click("#addBtn"); pg.fill("#fDate", d); pg.fill("#fIn", a); pg.fill("#fOut", o); pg.fill("#fPs", ""); pg.fill("#fPe", "")
        if ps or pe: pg.fill("#fPs", ps); pg.fill("#fPe", pe)
        pg.click("#fSave"); pg.wait_for_timeout(30)
        e = pg.inner_text("#fErr") if pg.is_visible("#fSave") else ""
        if pg.is_visible("#fCancel"): pg.click("#fCancel")
        return e
    add("2026-11-06", "08:00", "15:00"); add("2026-11-07", "08:00", "12:00"); add("2026-11-09", "08:00", "16:00")
    pg.evaluate("m=>{const b=document.querySelector(`[data-m='${m}']`);if(b)b.click()}", "2026-11"); pg.wait_for_timeout(30)
    check("orari per giorno: saldo +5h", pg.inner_text("#mBal") == "+5h 00m", pg.inner_text("#mBal"))
    add("2026-11-02", "09:00", "18:00", "12:30", "13:30")
    ps = data(pg)["days"]["2026-11-02"]["p"]
    check("pausa a mano: due turni, 8h", [(hm(x["i"]), hm(x["o"])) for x in ps] == [("09:00","12:30"),("13:30","18:00")])
    check("pausa sbagliata: errore", "tra l'entrata" in add("2026-11-03", "09:00", "18:00", "19:00", "19:30"))
    check("sovrapposizione bloccata", "sovrappone" in add("2026-11-02", "12:00", "19:00"))
    # ferie su un periodo
    pg.click("#addBtn"); pg.click("#toAbs"); pg.click("[data-a='ferie']"); pg.fill("#aFrom", "2026-11-16"); pg.fill("#aTo", "2026-11-22"); pg.click("#aSave"); pg.wait_for_timeout(30)
    fer = sorted(k for k, v in data(pg)["days"].items() if v.get("t") == "ferie")
    check("ferie lun–dom: 5 giorni, venerdì 6h", fer == ["2026-11-16","2026-11-17","2026-11-18","2026-11-19","2026-11-20"] and data(pg)["days"]["2026-11-20"]["h"] == 6, fer)
    # nota
    pg.click(".showall") if pg.is_visible(".showall") else None
    if not pg.is_visible("[data-note='2026-11-09']"): pg.click("[data-toggle='2026-11-09']")
    pg.click("[data-note='2026-11-09']"); pg.fill("#nTxt", "Cantiere <Bergamo> & co"); pg.click("#nSave"); pg.wait_for_timeout(30)
    check("nota salvata e mostrata in modo sicuro", data(pg)["days"]["2026-11-09"]["n"] == "Cantiere <Bergamo> & co" and "Cantiere <Bergamo> & co" in pg.inner_text("#history"))
    # auto da storico con km
    pg.click("[data-car='2026-11-09']"); pg.fill("#cKm", "36,5"); pg.click("#cYes"); pg.wait_for_timeout(30)
    check("auto propria con km dallo storico", data(pg)["days"]["2026-11-09"].get("km") == 36.5)
    # impostazioni: validazione + virgola + testo grande
    pg.click("#settingsBtn"); pg.evaluate("()=>document.querySelectorAll('#sheet details').forEach(d=>d.open=true)"); pg.fill("#sPay", "dieci"); pg.click("#sSave")
    check("paga non valida segnalata", "Paga" in pg.inner_text("#sErr"))
    pg.fill("#sPay", "10,50"); pg.fill("#sKmRate", "0,30"); pg.click("#sText [data-x='1']"); pg.click("#sSave"); pg.wait_for_timeout(30)
    st = data(pg)["settings"]
    check("impostazioni salvate (paga 10,5, rimborso 0,3, testo grande)", st["pay"] == 10.5 and st["kmRate"] == 0.3 and st["textSize"] == 1 and pg.evaluate("document.documentElement.classList.contains('ts1')"))
    # esportazione testo + Excel
    pg.click("#exportBtn"); pg.click("#xMore summary"); pg.click("#xCopy"); pg.wait_for_timeout(60)
    txt = pg.evaluate("navigator.clipboard.readText()")
    check("testo esportato per Controllo_ore", "2026-11-02;09:00;12:30" in txt and "2026-11-02;13:30;18:00" in txt)
    pg.evaluate(SHARE); pg.click("#xXlsx"); pg.wait_for_timeout(300); pg.keyboard.press("Escape")
    f = pg.evaluate("window.__f"); open("/tmp/t4.xlsx", "wb").write(base64.b64decode(f["b64"]))
    from openpyxl import load_workbook
    wb = load_workbook("/tmp/t4.xlsx"); tot = {r[0]: r[1] for r in wb["Totali"].iter_rows(values_only=True)}
    check("Excel creato e leggibile (3 fogli + backup nascosto, ore e km)", wb.sheetnames == ["Timbrature","Giorni","Totali","_backup"] and wb["_backup"].sheet_state == "hidden" and abs(tot["Ore lavorate"] - 27) < 0.01 and tot.get("Km totali con auto propria") == 36.5, (wb.sheetnames, tot.get("Ore lavorate")))
    # backup completo e ripristino
    pg.click("#backupBtn"); pg.click("#bSave"); pg.wait_for_timeout(200); pg.keyboard.press("Escape")
    bk = base64.b64decode(pg.evaluate("window.__f.b64")); open("/tmp/bk4.json", "wb").write(bk)
    check("backup creato e data registrata", json.loads(bk)["days"]["2026-11-09"]["km"] == 36.5 and pg.evaluate("+localStorage.getItem('timbrature.backup')>0"))
    pg.evaluate("localStorage.removeItem('timbrature.v1')"); pg.reload(); pg.clock.run_for(16000)
    pg.click("#backupBtn"); pg.set_input_files("#bFile", "/tmp/bk4.json"); pg.wait_for_timeout(150); pg.click("#bOk"); pg.wait_for_timeout(50)
    d = data(pg)
    check("ripristino completo (ferie, nota, km, impostazioni)", d["days"]["2026-11-20"]["t"] == "ferie" and "Bergamo" in d["days"]["2026-11-09"]["n"] and d["settings"]["textSize"] == 1)
    # cambio ora + festività
    pg.evaluate("localStorage.setItem('timbrature.v1', JSON.stringify({days:{},settings:{target:8,week:[8,8,8,8,8,0,0]}}))"); pg.reload(); pg.clock.run_for(16000)
    add("2026-10-24", "22:00", "06:00"); x = data(pg)["days"]["2026-10-24"]["p"][0]
    check("turno di notte nel cambio ora: uscita 06:00", hm(x["o"]) == "06:00")
    add("2026-11-01", "09:00", "11:00"); pg.evaluate("m=>{const b=document.querySelector(`[data-m='${m}']`);if(b)b.click()}", "2026-11"); pg.wait_for_timeout(30)
    check("festività riconosciuta (Ognissanti)", "Ognissanti" in pg.inner_text("#history"))
    check("nessun errore JS", not errs, errs)
    ctx.close()
    # novità 4.0 a chi aggiorna dalla 3.4
    pg = b.new_page(viewport={"width": 390, "height": 844}); pg.goto(URL)
    pg.evaluate("localStorage.setItem('timbrature.v1', JSON.stringify({days:{'2026-11-10':{p:[{i:1794300000000,o:1794310000000}]}},settings:{target:8}}));localStorage.setItem('timbrature.ver','4.2')"); pg.reload(); pg.wait_for_timeout(200)
    t = pg.inner_text("#sheet") if pg.is_visible("#wnOk") else ""
    check("finestra novità: solo 5.0 per chi aveva la 4.2 (in italiano anche col telefono in inglese)", "versione 5.10" in t and "Versione 5.0" in t and "Versione 4.2" not in t, t[:60])
    pg.close()
    # offline (server locale)
    srv = "/tmp/srv4/timbrature"; shutil.rmtree("/tmp/srv4", ignore_errors=True); os.makedirs(srv)
    for f in ["index.html", "sw.js", "version.json"]: shutil.copy(os.path.join(os.path.dirname(URL[7:]), f), srv)
    proc = subprocess.Popen(["python3", "-m", "http.server", "8766"], cwd="/tmp/srv4", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        ctx = b.new_context(viewport={"width": 390, "height": 844}, locale="it-IT"); pg = ctx.new_page()
        pg.goto("http://localhost:8766/timbrature/"); pg.wait_for_timeout(1500); pg.reload(); pg.wait_for_timeout(800)
        ctx.set_offline(True); pg.reload(); pg.wait_for_timeout(800)
        ok = pg.is_visible("#punchBtn"); pg.click("#punchBtn"); pg.wait_for_timeout(100)
        check("senza internet si apre e timbra", ok and "In servizio" in pg.inner_text("#statusTxt"))
        ctx.close()
    finally:
        proc.terminate()
    b.close()
summary()
