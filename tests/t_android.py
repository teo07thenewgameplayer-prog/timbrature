# Android (Chrome): installazione, testi, Excel/backup condivisi o scaricati, manuale
from helpers import *
from playwright.sync_api import sync_playwright
import os
ROOT = os.path.dirname(URL[7:])
with sync_playwright() as p:
    b = p.chromium.launch()
    dev = p.devices["Pixel 7"]
    ctx = b.new_context(**dev, locale="it-IT", timezone_id="Europe/Rome")
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.clock.install(time=T("2026-11-26T07:30:00")); pg.goto(URL); pg.evaluate("v=>localStorage.setItem('timbrature.ver',v)", VER)
    pg.evaluate("localStorage.setItem('timbrature.v1', JSON.stringify({days:{'2026-11-24':{p:[{i:1795509000000,o:1795537800000}]},'2026-11-25':{p:[{i:1795595400000,o:1795624200000}]}},settings:{target:8,week:[8,8,8,8,8,0,0]}}))")
    pg.reload(); pg.clock.run_for(16000)
    sc = pg.inner_text("#safariCard") if pg.is_visible("#safariCard") else ""
    check("Android nel browser: invito a installare con il menu ⋮ (niente Safari)", "Installa app" in sc and "Safari" not in sc, sc[:80])
    pg.tap("#punchBtn"); pg.wait_for_timeout(100)
    check("timbrare col dito funziona", "Entrata registrata alle 07:30" in pg.inner_text("#confirm"))
    pg.click("#backupBtn"); pg.wait_for_timeout(50); t = pg.inner_text("#sheet")
    check("Backup: Google Drive, non iCloud", "Google Drive" in t and "iCloud" not in t, t[:120])
    pg.keyboard.press("Escape"); pg.click("#infoBtn"); pg.wait_for_timeout(50); t = pg.inner_text("#sheet")
    check("Info: niente iPhone/iCloud/Safari", "iCloud" not in t and "su questo iPhone" not in t and "non da Safari" not in t)
    pg.keyboard.press("Escape")
    # export: con condivisione file (Chrome Android) oppure download
    pg.evaluate("()=>{window.__f=null;navigator.canShare=()=>true;navigator.share=async o=>{window.__f=o.files[0].name}}")
    pg.click("#exportBtn"); pg.click("#xXlsx"); pg.wait_for_timeout(300)
    check("Excel condiviso col pannello di Android", (pg.evaluate("window.__f") or "").endswith(".xlsx"))
    pg.keyboard.press("Escape")
    pg.evaluate("()=>{navigator.canShare=()=>false}")
    with pg.expect_download() as dl:
        pg.click("#exportBtn"); pg.click("#xXlsxSend")
    check("senza condivisione: il file si scarica", dl.value.suggested_filename.endswith("da-inviare.xlsx"))
    for w in (360, 412):
        pg.set_viewport_size({"width": w, "height": 800}); pg.wait_for_timeout(50)
        check(f"Android {w}px: niente scorrimento orizzontale", not pg.evaluate("document.documentElement.scrollWidth > innerWidth"))
    check("nessun errore JS", not errs, errs)
    m = ctx.new_page(); m.goto("file://" + os.path.join(ROOT, "manuale.html"))
    check("manuale: istruzioni per Android", "Installa app" in m.inner_text("body") and "Chrome" in m.inner_text("body"))
    ctx.close()
    # inglese su Android
    ctx = b.new_context(**dev, locale="en-GB"); pg = ctx.new_page(); pg.goto(URL); pg.wait_for_timeout(300)
    check("Android inglese: Install app", "Install app" in (pg.inner_text("#safariCard") if pg.is_visible("#safariCard") else ""))
    ctx.close(); b.close()
summary()
