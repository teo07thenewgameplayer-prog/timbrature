# Controlli specifici per le correzioni della versione 4.2
from helpers import *
from playwright.sync_api import sync_playwright
import base64, io
from openpyxl import load_workbook
SHARE = """()=>{window.__f=null;navigator.canShare=()=>true;navigator.share=async o=>{const f=o.files[0];const b=new Uint8Array(await f.arrayBuffer());let s='';for(const x of b)s+=String.fromCharCode(x);window.__f={name:f.name,b64:btoa(s)}}}"""
W = ["2026-11-16","2026-11-17","2026-11-18","2026-11-19","2026-11-20","2026-11-23","2026-11-24","2026-11-25"]
DAYS = {d: {"p": [shift(d, "07:30", "12:00"), shift(d, "12:45", "16:20")]} for d in W}
FAIL = "()=>{Storage.prototype._set=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='timbrature.v1')throw new Error('Q');return this._set(k,v)}}"
OKS = "()=>{Storage.prototype.setItem=Storage.prototype._set}"
def over(pg, a, b):
    ra, rb = pg.query_selector(a).bounding_box(), pg.query_selector(b).bounding_box()
    return not (ra["y"] + ra["height"] <= rb["y"] or rb["y"] + rb["height"] <= ra["y"])
with sync_playwright() as p:
    b = p.chromium.launch()
    # --- 1. messaggio Annulla non copre i pulsanti della finestra ---
    pg = page(b, start="2026-11-26T07:30:00"); seed(pg, dict(DAYS))
    check("avviso Safari visibile fuori dalla Home", pg.is_visible("#safariCard"))
    pg.click("#safariOk"); pg.wait_for_timeout(30)
    check("Ho capito: avviso Safari nascosto e ricordato", not pg.is_visible("#safariCard") and pg.evaluate("localStorage.getItem('timbrature.safariOk')") == "1")
    check("giornata vuota: scheda Oggi compatta", pg.evaluate("document.getElementById('todayTot').closest('.card').classList.contains('compact')"))
    check("nessuna nota di oggi finché non hai timbrato", not pg.is_visible("#todayNote"))
    tap(pg)
    check("Annulla anche accanto alla conferma", pg.is_visible("#cfUndo"))
    pg.click("#addBtn"); pg.wait_for_timeout(50)
    check("con una finestra aperta nessun messaggio la copre", not pg.evaluate("document.getElementById('toast').classList.contains('show')") or not over(pg, "#toast", "#fSave"))
    pg.keyboard.press("Escape"); pg.wait_for_timeout(30)
    pg.click("#cfUndo"); pg.wait_for_timeout(30)
    check("Annulla della conferma toglie la timbratura", not data(pg)["days"].get("2026-11-26"))
    tap(pg); pg.clock.run_for(1300)
    check("dopo l'entrata: scheda non più compatta, pulsante nota visibile", not pg.evaluate("document.getElementById('todayTot').closest('.card').classList.contains('compact')") and pg.is_visible("#todayNote"))
    pg.click("#todayNote"); pg.wait_for_timeout(50)
    check("Nota di oggi apre la finestra nota", pg.evaluate("document.getElementById('veil').classList.contains('show')") and "nota" in pg.inner_text("#sheet").lower())
    pg.keyboard.press("Escape"); pg.wait_for_timeout(30)
    check("chiusa la finestra il focus torna al pulsante nota", pg.evaluate("document.activeElement.id") == "todayNote")
    pg.close()
    # --- 2. salvataggio fallito: il pulsante diventa Riprova ---
    pg = page(b, start="2026-11-26T07:45:00"); seed(pg, dict(DAYS))
    pg.evaluate(FAIL); tap(pg)
    check("dopo l'errore il pulsante dice Riprova con l'ora", "Riprova a salvare" in pg.inner_text("#punchBtn") and "07:45" in pg.inner_text("#punchBtn"), pg.inner_text("#punchBtn"))
    check("avviso di errore sotto il pulsante", pg.evaluate("document.getElementById('punchBtn').getBoundingClientRect().top < document.getElementById('saveErr').getBoundingClientRect().top"))
    at(pg, "2026-11-26T07:52:00"); pg.evaluate(OKS); tap(pg)
    ps = data(pg)["days"]["2026-11-26"]["p"]
    check("toccando Riprova salva le 07:45 (non le 07:52) e non timbra due volte", len(ps) == 1 and hm(ps[0]["i"]) == "07:45" and ps[0]["o"] is None, [hm(x["i"]) for x in ps])
    pg.clock.run_for(1300)
    check("pulsante tornato normale", "Timbra uscita" in pg.inner_text("#punchBtn") and not pg.is_visible("#saveErr"))
    pg.close()
    # --- 3. straordinario incerto mentre c'è "Sei ancora al lavoro?" ---
    d = dict(DAYS); d["2026-11-26"] = {"p": [shift("2026-11-26", "07:30", "12:00"), shift("2026-11-26", "12:45", None)]}
    pg = page(b, start="2026-11-26T18:00:00"); seed(pg, d)
    check("avviso ancora al lavoro visibile", pg.is_visible("#still"))
    check("straordinario segnato come da verificare", "da confermare" in pg.inner_text("#punchBtn"), pg.inner_text("#punchBtn"))
    check("barra non verde finché è da verificare", "done" not in (pg.get_attribute("#todayBar", "class") or ""))
    check("annuncio per VoiceOver", "ancora al lavoro" in pg.inner_text("#srLive").lower() or "esci" in pg.evaluate("document.getElementById('srLive').textContent"), pg.evaluate("document.getElementById('srLive').textContent"))
    pg.click("#stillYes"); pg.wait_for_timeout(30)
    check("Sono ancora qui: focus sul pulsante", pg.evaluate("document.activeElement.id") == "punchBtn")
    check("poi straordinario normale e barra verde", "straordinario +" in pg.inner_text("#punchBtn") and "done" in (pg.get_attribute("#todayBar", "class") or ""), pg.inner_text("#punchBtn"))
    pg.close()
    # --- 4. domanda auto nascosta mentre manca un'uscita ---
    d = dict(DAYS); d["2026-11-25"] = {"p": [shift("2026-11-25", "08:00", None)]}; d["2026-11-26"] = {"p": [shift("2026-11-26", "08:00", "12:00")]}
    pg = page(b, start="2026-11-26T12:10:00"); seed(pg, d)
    check("uscita dimenticata: domanda auto rimandata", pg.is_visible("#forgotCard") and not pg.is_visible("#carAsk"))
    check("Inserisci l'uscita: pulsante evidenziato ma non in competizione con Timbra", "warn" in pg.get_attribute("#forgotFix", "class").split())
    pg.close()
    # --- 5. esportare luglio ---
    ctx = b.new_context(viewport={"width": 390, "height": 844}, locale="it-IT", timezone_id="Europe/Rome")
    pg = ctx.new_page(); pg._errs = []; pg.on("pageerror", lambda e: pg._errs.append(str(e)))
    pg.clock.install(time=T("2026-12-28T20:00:00")); pg.goto(URL); pg.evaluate("v=>localStorage.setItem('timbrature.ver',v)", VER)
    d = {"2026-07-14": {"p": [shift("2026-07-14", "07:00", "12:00"), shift("2026-07-14", "13:00", "16:00")]},
         "2026-07-15": {"p": [shift("2026-07-15", "07:00", "15:00")]},
         "2026-12-21": {"p": [shift("2026-12-21", "08:00", "17:00")]}}
    seed(pg, d)
    pg.click("#exportBtn"); pg.wait_for_timeout(50)
    check("finestra Esporta con selettore del mese", pg.is_visible("#xMonth") and pg.input_value("#xMonth") == "2026-12")
    check("mesi con timbrature come scorciatoie", pg.locator("[data-xm]").count() == 2)
    pg.click("[data-xm='2026-07']"); pg.wait_for_timeout(30)
    check("scelto luglio: testo e pulsante aggiornati", "luglio" in pg.inner_text("#sheet").lower() and "3 timbrature" in pg.inner_text("#sheet") and pg.is_enabled("#xXlsx"), pg.inner_text("#sheet")[:200])
    pg.evaluate(SHARE); pg.click("#xXlsx"); pg.wait_for_timeout(300)
    f = pg.evaluate("window.__f")
    wb = load_workbook(io.BytesIO(base64.b64decode(f["b64"])))
    rows = [r for ws in wb for r in ws.iter_rows(values_only=True)]
    flat = " ".join(str(c) for r in rows for c in r if c is not None)
    check("Excel di luglio: nome giusto e solo giorni di luglio", f["name"] == "Ore-2026-07.xlsx" and "2026-07-14" in flat.replace("/", "-") or "14/07" in flat, f["name"])
    check("Excel di luglio non contiene dicembre", "2026-12-21" not in flat and "21/12" not in flat)
    pg.fill("#xMonth", "2026-03"); pg.dispatch_event("#xMonth", "change"); pg.wait_for_timeout(30)
    check("mese senza dati: avviso e pulsante Excel disattivato", "Nessun dato" in pg.inner_text("#sheet") and pg.is_disabled("#xXlsx"))
    check("nessun errore JS (export)", not pg._errs, pg._errs)
    ctx.close()
    # --- 6. colore caldo: entrata resta blu, uscita rossa ---
    pg = page(b, start="2026-11-26T07:00:00"); seed(pg, dict(DAYS), {"target": 8, "week": [8,8,8,8,8,0,0], "color": "#ff8a3d", "theme": "dark"})
    bg = pg.evaluate("getComputedStyle(document.getElementById('punchBtn')).backgroundColor")
    check("accento arancione: pulsante entrata non arancione", bg not in ("rgb(255, 138, 61)",) and "61)" not in bg, bg)
    # --- 7. testi e date ---
    check("data in alto con iniziale maiuscola", pg.inner_text("#today")[:1].isupper(), pg.inner_text("#today"))
    for w in (320, 390):
        pg.set_viewport_size({"width": w, "height": 800}); pg.wait_for_timeout(30)
        wide = pg.evaluate("document.documentElement.scrollWidth > innerWidth")
        check(f"{w}px: niente scorrimento orizzontale", not wide)
        tl = pg.evaluate("[...document.querySelectorAll('.tools:not(.two-up) .tool')].filter(t=>t.offsetParent).map(t=>Math.round(t.getBoundingClientRect().top))")
        check(f"{w}px: Impostazioni, Backup e Info su una riga", len(set(tl)) == 1 and len(tl) == 3, tl)
    check("nessun errore JS", not pg._errs, pg._errs)
    pg.close()
    b.close()
summary()
