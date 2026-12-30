# Pausa pranzo automatica: timbri solo entrata e uscita, la pausa si toglie da sola (venerdì 0)
from helpers import *
from playwright.sync_api import sync_playwright
import base64, io
from openpyxl import load_workbook
SET = {"target": 8, "week": [8, 8, 8, 8, 4.5, 0, 0], "autoBrk": True, "abStart": "12:00", "abMin": [60, 60, 60, 60, 0, 0, 0]}
with sync_playwright() as p:
    b = p.chromium.launch()
    D = {"2026-11-23": {"p": [shift("2026-11-23", "07:00", "16:00")]},            # lun: 9h - 1h = 8h
         "2026-11-24": {"p": [shift("2026-11-24", "07:00", "12:00"), shift("2026-11-24", "12:30", "16:00")]},   # pausa timbrata: vale quella
         "2026-11-25": {"p": [shift("2026-11-25", "07:00", "11:00")]},             # uscito prima della pausa: niente tolto
         "2026-11-20": {"p": [shift("2026-11-20", "07:00", "11:30")]},             # venerdì: 0 minuti
         "2026-11-19": {"p": [shift("2026-11-19", "07:00", "12:30")]}}             # esce a metà pausa: tolti 30 min
    pg = page(b, start="2026-11-26T07:00:00"); seed(pg, dict(D), dict(SET))
    pg.click(".showall") if pg.is_visible(".showall") else None; pg.wait_for_timeout(30)
    tot = lambda k: pg.inner_text(f".day[data-day='{k}'] .tot")
    check("lunedì 07–16 con pausa automatica = 8h 00m", tot("2026-11-23") == "8h 00m", tot("2026-11-23"))
    check("pausa timbrata: conta quella vera (8h 30m)", tot("2026-11-24") == "8h 30m", tot("2026-11-24"))
    check("uscito alle 11: niente tolto (4h 00m)", tot("2026-11-25") == "4h 00m", tot("2026-11-25"))
    check("venerdì (0 minuti): niente tolto (4h 30m)", tot("2026-11-20") == "4h 30m", tot("2026-11-20"))
    check("uscito alle 12:30: tolti solo 30 min (5h 00m)", tot("2026-11-19") == "5h 00m", tot("2026-11-19"))
    pg.click("[data-toggle='2026-11-23']"); pg.wait_for_timeout(30)
    check("nello storico si vede la pausa automatica", "Pausa automatica 12:00 → 13:00" in pg.inner_text(".day[data-day='2026-11-23']"))
    # oggi: si timbra solo entrata, l'uscita prevista include la pausa
    tap(pg); pg.clock.run_for(1300)
    check("uscita prevista 16:00 (8h + 1h di pausa)", "Uscita prevista alle 16:00" in pg.inner_text("#punchBtn"), pg.inner_text("#punchBtn"))
    at(pg, "2026-11-26T12:30:00"); pg.clock.run_for(16000)
    check("durante la pausa: stato 'pausa automatica' e ore ferme (5h 00m)", "Pausa automatica fino alle 13:00" in pg.inner_text("#statusTxt") and pg.inner_text("#todayTot") == "5h 00m", (pg.inner_text("#statusTxt"), pg.inner_text("#todayTot")))
    at(pg, "2026-11-26T16:00:00"); pg.clock.run_for(16000); tap(pg); pg.clock.run_for(1300)
    check("uscita alle 16: oggi 8h 00m, niente straordinario", pg.inner_text("#todayTot") == "8h 00m", pg.inner_text("#todayTot"))
    # Excel
    pg.evaluate("""()=>{window.__f=null;navigator.canShare=()=>true;navigator.share=async o=>{const f=o.files[0];const b=new Uint8Array(await f.arrayBuffer());let s='';for(const x of b)s+=String.fromCharCode(x);window.__f={name:f.name,b64:btoa(s)}}}""")
    pg.click("#exportBtn"); pg.click("#xXlsx"); pg.wait_for_timeout(300); pg.keyboard.press("Escape")
    wb = load_workbook(io.BytesIO(base64.b64decode(pg.evaluate("window.__f")["b64"])))
    row = [r for r in wb["Timbrature"].iter_rows(values_only=True) if r[3] == "07:00" and r[4] == "16:00"][0]
    check("Excel: ore nette e nota della pausa automatica", abs(row[5] - 8) < 0.01 and "pausa automatica 60 min" in row[2], row[:6])
    g = [r for r in wb["Giorni"].iter_rows(values_only=True) if r[2] is not None and isinstance(r[2], float)]
    # impostazioni: attivare/disattivare
    pg.click("#settingsBtn"); pg.wait_for_timeout(50)
    check("impostazioni: sezione aperta perché attiva, venerdì 0", pg.evaluate("document.getElementById('sAbBox').open") and pg.input_value("#sAbM4") == "0")
    pg.click("#sAB [data-ab='0']"); pg.click("#sSave"); pg.wait_for_timeout(50)
    check("disattivata: lunedì torna 9h 00m", tot("2026-11-23") == "9h 00m" and data(pg)["settings"]["autoBrk"] is False, tot("2026-11-23"))
    pg.click("#settingsBtn"); pg.wait_for_timeout(50); pg.evaluate("()=>document.getElementById('sAbBox').open=true")
    pg.fill("#sAbM0", "abc"); pg.click("#sSave"); pg.wait_for_timeout(30)
    check("minuti non validi rifiutati", "Minuti di pausa" in pg.inner_text("#sErr"))
    pg.keyboard.press("Escape")
    check("nessun errore JS", not pg._errs, pg._errs)
    pg.close()
    # senza pausa automatica, aggiungere a mano propone la pausa; con la pausa automatica no
    pg = page(b, start="2026-11-26T10:00:00"); seed(pg, {}, dict(SET))
    pg.click("#addBtn"); pg.wait_for_timeout(30)
    check("con pausa automatica, Aggiungi non propone la pausa", pg.input_value("#fPs") == "")
    pg.close(); b.close()
summary()
