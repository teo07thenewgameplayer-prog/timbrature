# Versione 5.0: DATI INTATTI dopo l'aggiornamento, inglese, cantiere, anno, ore decimali, festività, PDF, copie di sicurezza
from helpers import *
from playwright.sync_api import sync_playwright
import shutil, subprocess, time, os, base64, io
from openpyxl import load_workbook
SHARE = """()=>{window.__f=null;navigator.canShare=()=>true;navigator.share=async o=>{const f=o.files[0];const b=new Uint8Array(await f.arrayBuffer());let s='';for(const x of b)s+=String.fromCharCode(x);window.__f={name:f.name,b64:btoa(s)}}}"""
ROOT = os.path.dirname(URL[7:])
def raw(pg): return pg.evaluate("localStorage.getItem('timbrature.v1')")
with sync_playwright() as p:
    b = p.chromium.launch()
    # ---------- 1. aggiornamento reale dalla 4.2 alla 5.0 sullo stesso sito ----------
    srv = "/tmp/srv5"; shutil.rmtree(srv, ignore_errors=True); os.makedirs(srv)
    shutil.copy("/tmp/index_v42.html", srv + "/v42.html"); shutil.copy(ROOT + "/index.html", srv + "/index.html")
    proc = subprocess.Popen(["python3", "-m", "http.server", "8771"], cwd=srv, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        ctx = b.new_context(viewport={"width": 390, "height": 844}, locale="en-US", timezone_id="Europe/Rome")   # telefono in inglese
        pg = ctx.new_page(); pg.clock.install(time=T("2026-12-14T07:30:00"))
        pg.goto("http://localhost:8771/v42.html"); pg.evaluate("localStorage.setItem('timbrature.ver','4.2')"); pg.reload(); pg.wait_for_timeout(300)
        # dati creati davvero con la versione 4.2: timbrature, pausa, assenza, nota, auto, impostazioni
        old = {"2026-12-01": {"p": [shift("2026-12-01", "07:30", "12:00"), shift("2026-12-01", "12:45", "16:20")], "n": "cantiere Bergamo", "car": True, "km": 36.5},
               "2026-12-02": {"p": [], "t": "ferie", "h": 8}, "2026-12-03": {"p": [shift("2026-12-03", "22:00", None)]},
               "2026-11-28": {"p": [shift("2026-11-28", "06:00", "14:00")], "car": False}}
        sett = {"target": 8, "week": [8,8,8,8,8,4,0], "pay": 11.5, "ot": 30, "name": "Ore Marco", "color": "#2fbf71", "round": 15, "kmRate": 0.3}
        pg.evaluate("([d,s])=>localStorage.setItem('timbrature.v1',JSON.stringify({days:d,settings:s,saved:1}))", [old, sett]); pg.reload(); pg.wait_for_timeout(300)
        pg.click("#punchBtn"); pg.wait_for_timeout(100)
        before = json.loads(raw(pg))
        check("4.2: timbratura fatta con la vecchia versione", "2026-12-14" in before["days"])
        pg.goto("http://localhost:8771/index.html"); pg.wait_for_timeout(500)
        after = json.loads(raw(pg))
        check("DOPO L'AGGIORNAMENTO tutti i giorni sono identici", all(after["days"].get(k) == v for k, v in before["days"].items()) and set(after["days"]) == set(before["days"]), [k for k in before["days"] if after["days"].get(k) != before["days"][k]])
        check("impostazioni intatte (paga, orario, nome, arrotondamento)", all(after["settings"].get(k) == v for k, v in sett.items()))
        check("chi aveva già l'app resta in italiano (telefono in inglese)", "Timbra uscita" in pg.inner_text("#punchBtn") and after["settings"].get("lang") in (None, "it"), pg.inner_text("#punchBtn"))
        check("finestra novità 5.0", pg.is_visible("#wnOk") and "5.0" in pg.inner_text("#sheet"))
        pg.click("#wnOk"); pg.wait_for_timeout(50)
        safe = json.loads(pg.evaluate("localStorage.getItem('timbrature.safe')"))[0]
        check("copia di sicurezza automatica creata", safe["day"] == "2026-12-14")
        check("la copia contiene i dati di prima", json.loads(safe["raw"])["days"] == before["days"])
        pg.click("#punchBtn"); pg.wait_for_timeout(100)
        a2 = json.loads(raw(pg))
        check("dopo una nuova timbratura i vecchi giorni restano", all(a2["days"][k] == v for k, v in before["days"].items() if k != "2026-12-14") and a2["days"]["2026-12-14"]["p"][0]["o"] is not None)
        # torna alla 4.2 (per sicurezza: i dati 5.0 restano leggibili anche dalla versione vecchia)
        pg.goto("http://localhost:8771/v42.html"); pg.wait_for_timeout(300)
        check("i dati restano leggibili anche dalla 4.2", "2026-12-01" in json.loads(raw(pg))["days"] and not pg._impl_obj.is_closed())
        ctx.close()
    finally:
        proc.terminate()
    # ---------- 2. dati danneggiati: messi da parte intatti ----------
    pg = page(b); pg.evaluate("localStorage.setItem('timbrature.v1','{\"days\":{\"2026-11-20\":{\"p\":[{\"i\":17') "); pg.reload(); pg.clock.run_for(16000)
    check("dati danneggiati: copia intatta messa da parte", pg.evaluate("localStorage.getItem('timbrature.rescue')") == '{"days":{"2026-11-20":{"p":[{"i":17')
    check("avviso chiaro", pg.is_visible("#note") and "danneggiati" in pg.inner_text("#note"))
    tap(pg)
    check("anche dopo una timbratura la copia resta", pg.evaluate("localStorage.getItem('timbrature.rescue')") == '{"days":{"2026-11-20":{"p":[{"i":17')
    pg.close()
    # ---------- 3. ripristino di una copia e copia prima del ripristino ----------
    pg = page(b, start="2026-11-26T10:00:00"); W = {d: {"p": [shift(d, "08:00", "16:00")]} for d in ["2026-11-23", "2026-11-24", "2026-11-25"]}
    seed(pg, W)
    seed_raw = raw(pg)
    pg.evaluate("localStorage.setItem('timbrature.safe', JSON.stringify([{day:'2026-11-20',at:Date.now()-6*86400000,raw:localStorage.getItem('timbrature.v1')}]))")
    pg.evaluate("localStorage.setItem('timbrature.v1', JSON.stringify({days:{'2026-11-26':{p:[{i:%d,o:null}]}},settings:{target:8,week:[8,8,8,8,8,0,0]}}))" % ms("2026-11-26T08:00:00")); pg.reload(); pg.clock.run_for(16000)
    pg.click("#backupBtn"); pg.wait_for_timeout(50)
    check("Backup mostra la copia buona di prima (non quella identica di oggi)", pg.locator("[data-copy^='safe']").count() == 1 and pg.locator("[data-copy='safe1']").count() == 1, pg.locator("[data-copy^='safe']").count())
    pg.click("[data-copy='safe1']"); pg.click("[data-copy='safe1']"); pg.wait_for_timeout(50)
    d = data(pg)["days"]
    check("copia ripristinata (3 giorni)", set(d) == {"2026-11-23", "2026-11-24", "2026-11-25"})
    check("i dati sostituiti sono stati salvati prima", "2026-11-26" in (pg.evaluate("localStorage.getItem('timbrature.rescue.before')") or ""))
    pg.click("#backupBtn"); pg.wait_for_timeout(50)
    check("e si possono rimettere", pg.locator("[data-copy='before']").count() == 1)
    pg.keyboard.press("Escape")
    # ---------- 4. cantiere ----------
    pg.click("[data-toggle='2026-11-25']"); pg.wait_for_timeout(30)
    pg.click("[data-site='2026-11-25']"); pg.wait_for_timeout(50); pg.fill("#sSite", "Via Roma 12, Bergamo"); pg.click("#stSave"); pg.wait_for_timeout(30)
    check("cantiere salvato e mostrato", data(pg)["days"]["2026-11-25"]["s"] == "Via Roma 12, Bergamo" and "Via Roma 12" in pg.inner_text("#history"))
    pg.click("[data-toggle='2026-11-24']"); pg.wait_for_timeout(30)
    pg.click("[data-site='2026-11-24']"); pg.wait_for_timeout(50)
    check("cantieri recenti a un tocco", pg.locator("[data-site-pick]").count() == 1)
    pg.click("[data-site-pick]"); pg.wait_for_timeout(30)
    check("il cantiere recente riempie il campo (si conferma con Salva)", pg.input_value("#sSite") == "Via Roma 12, Bergamo")
    pg.click("#stSave"); pg.wait_for_timeout(30)
    check("scelta dal recente salvata", data(pg)["days"]["2026-11-24"]["s"] == "Via Roma 12, Bergamo")
    tap(pg); pg.clock.run_for(1300)
    pg.click("#todaySite"); pg.wait_for_timeout(50)
    check("cantiere anche dalla scheda Oggi", pg.is_visible("#sSite"))
    pg.keyboard.press("Escape")
    pg.evaluate(SHARE); pg.click("#exportBtn"); pg.click("#xXlsx"); pg.wait_for_timeout(300); pg.keyboard.press("Escape")
    wb = load_workbook(io.BytesIO(base64.b64decode(pg.evaluate("window.__f")["b64"])))
    check("cantiere nell'Excel", any("Via Roma 12, Bergamo" in [c for c in r] for r in wb["Giorni"].iter_rows(values_only=True)))
    # ---------- 5. riepilogo anno ----------
    pg.click("#yearBtn"); pg.wait_for_timeout(50)
    check("riepilogo anno con novembre", "Novembre" in pg.inner_text("#sheet") and "24h 00m" in pg.inner_text("#sheet"), pg.inner_text("#sheet")[:200])
    pg.evaluate(SHARE); pg.click("#yXlsx"); pg.wait_for_timeout(300)
    f = pg.evaluate("window.__f"); wb = load_workbook(io.BytesIO(base64.b64decode(f["b64"])))
    rows = list(wb.active.iter_rows(values_only=True))
    check("Excel dell'anno: riga di novembre e totale", f["name"] == "Ore-2026.xlsx" and any(r[0] == "Novembre 2026" for r in rows) and rows[-1][0] == "Totale", rows[:3])
    pg.keyboard.press("Escape")
    # ---------- 6. stampa / PDF ----------
    pg.evaluate("()=>{window.print=()=>{window.__printed=document.getElementById('printArea').innerText}}")
    pg.click("#exportBtn"); pg.click("#xPrint"); pg.clock.run_for(500); pg.wait_for_timeout(50)
    pr = pg.evaluate("window.__printed") or ""
    check("stampa del mese con giorni e totali", "Novembre 2026" in pr and "Ore lavorate" in pr and "Via Roma" in pr, pr[:120])
    # ---------- 7. ore decimali, festività, patrono, valuta ----------
    pg.click("#settingsBtn"); pg.wait_for_timeout(50); pg.evaluate("()=>document.querySelectorAll('#sheet details').forEach(d=>d.open=true)"); 
    pg.click("#sFmt [data-f='dec']"); pg.fill("#sPatron", "25/11"); pg.click("#sCur [data-cu='CHF']"); pg.fill("#sPay", "30"); pg.click("#sSave"); pg.wait_for_timeout(30)
    st = data(pg)["settings"]
    check("impostazioni nuove salvate", st["fmt"] == "dec" and st["patron"] == "11-25" and st["cur"] == "CHF")
    check("ore decimali (24,00 h)", "24,00 h" in pg.inner_text("#histTot") or "16,00 h" in pg.inner_text("#histTot"), pg.inner_text("#histTot"))
    check("patrono riconosciuto", "Santo patrono" in pg.inner_text("#history"))
    check("valuta CHF nella stima", "CHF" in pg.inner_text("#histTot"), pg.inner_text("#histTot"))
    pg.click("#settingsBtn"); pg.wait_for_timeout(50); pg.fill("#sPatron", "31/02"); pg.click("#sSave"); pg.wait_for_timeout(30)
    check("patrono non valido rifiutato", "giorno/mese" in pg.inner_text("#sErr"))
    pg.keyboard.press("Escape")
    check("nessun errore JS", not pg._errs, pg._errs)
    pg.close()
    pg = page(b, start="2026-12-25T10:00:00"); seed(pg, {}, {"target": 8, "week": [8,8,8,8,8,0,0], "hol": "none"})
    check("festività disattivate: Natale è giorno normale", "Mancano 8h" in pg.inner_text("#todayMsg"), pg.inner_text("#todayMsg"))
    pg.close()
    # ---------- 8. inglese ----------
    pg = page(b, start="2026-11-26T07:30:00"); seed(pg, dict(W), {"target": 8, "week": [8,8,8,8,8,0,0], "lang": "en", "pay": 10})
    check("EN: pulsante e stato", "Clock in" in pg.inner_text("#punchBtn") and "Off duty" in pg.inner_text("#statusTxt"), pg.inner_text("#punchBtn"))
    check("EN: testi fissi", pg.inner_text("#hStorico") == "History" and pg.inner_text("#settingsBtn") == "Settings" and pg.inner_text("#hOggi").lower() == "today")
    check("EN: data in inglese", "November" in pg.inner_text("#today") and pg.evaluate("document.documentElement.lang") == "en", pg.inner_text("#today"))
    tap(pg)
    check("EN: conferma e Annulla", "Clocked in at 07:30" in pg.inner_text("#confirm") and pg.inner_text("#cfUndo") == "Undo")
    pg.clock.run_for(1300)
    for btn, word in [("#settingsBtn", "Language"), ("#infoBtn", "How it works"), ("#backupBtn", "Data backup"), ("#exportBtn", "Export hours"), ("#yearBtn", "summary"), ("#addBtn", "Work shift")]:
        pg.click(btn); pg.wait_for_timeout(60)
        txt = pg.inner_text("#sheet")
        it_words = [w for w in ["Annulla", "Salva", "Chiudi", "Giorno", "Entrata", "Uscita", "Impostazioni", "Ore lavorate", "Mese"] if w in txt.split()]
        check(f"EN: finestra {btn} in inglese", word in txt and not it_words, it_words or txt[:80])
        pg.keyboard.press("Escape"); pg.wait_for_timeout(30)
    pg.evaluate(SHARE); pg.click("#exportBtn"); pg.click("#xXlsx"); pg.wait_for_timeout(300); pg.keyboard.press("Escape")
    f = pg.evaluate("window.__f"); wb = load_workbook(io.BytesIO(base64.b64decode(f["b64"])))
    check("EN: Excel in inglese", wb.sheetnames == ["Punches", "Days", "Totals", "_backup"] and f["name"].startswith("Hours-"), wb.sheetnames)
    pg.click("#settingsBtn"); pg.wait_for_timeout(50); pg.click("#sLang [data-l='it']"); pg.click("#sSave"); pg.wait_for_timeout(50)
    check("cambio lingua → italiano subito", pg.inner_text("#hStorico") == "Storico" and "Timbra uscita" in pg.inner_text("#punchBtn"))
    check("nessun errore JS (EN)", not pg._errs, pg._errs)
    pg.close()
    # nuova installazione con telefono in inglese → inglese
    ctx = b.new_context(viewport={"width": 390, "height": 844}, locale="en-GB"); pg = ctx.new_page(); pg.goto(URL); pg.wait_for_timeout(300)
    check("nuovo utente con telefono in inglese: app in inglese", "Clock in" in pg.inner_text("#punchBtn"))
    for w in (320, 390):
        pg.set_viewport_size({"width": w, "height": 800}); pg.wait_for_timeout(50)
        check(f"EN {w}px: niente scorrimento orizzontale", not pg.evaluate("document.documentElement.scrollWidth > innerWidth"))
    ctx.close()
    b.close()
summary()
# --- cantiere lungo: il totale del giorno resta visibile ---
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (320, 430):
        pg = page(b, w=w, start="2026-11-26T10:00:00")
        seed(pg, {"2026-11-24": {"p": [shift("2026-11-24", "08:00", "16:00")], "s": "Cantiere via Giuseppe Garibaldi 12, Milano nord, lotto B"}}, {"textSize": 2 if w == 320 else 0})
        r = pg.evaluate("(()=>{const d=document.querySelector(\".day[data-day='2026-11-24']\").getBoundingClientRect(),t=document.querySelector(\".day[data-day='2026-11-24'] .tot\").getBoundingClientRect();return t.right<=d.right+1&&t.width>20})()")
        check(f"{w}px: con un cantiere lungo il totale del giorno si vede", r)
        pg.close()
    b.close()
summary()
