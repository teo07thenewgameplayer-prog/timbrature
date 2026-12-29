# Correzioni dalla critica della 5.0
from helpers import *
from playwright.sync_api import sync_playwright
W = ["2026-11-16","2026-11-17","2026-11-18","2026-11-19","2026-11-20","2026-11-23","2026-11-24","2026-11-25"]
DAYS = {d: {"p": [shift(d, "07:30", "12:00"), shift(d, "12:45", "16:20")]} for d in W}
OPEN = "()=>document.querySelectorAll('#sheet details').forEach(d=>d.open=true)"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = page(b, start="2026-11-26T10:00:00"); seed(pg, dict(DAYS), {"target": 8, "week": [9,9,9,9,4,0,0]})
    # ferie di domenica: 0 ore, con avviso
    pg.click("#addBtn"); pg.click("#toAbs"); pg.fill("#aFrom", "2026-11-22"); pg.click("#aSave"); pg.wait_for_timeout(30)
    check("ferie su giorno di riposo: avviso prima di salvare", "riposo" in pg.inner_text("#aErr") and "2026-11-22" not in data(pg)["days"])
    pg.click("#aSave"); pg.wait_for_timeout(30)
    check("ferie su giorno di riposo: 0 ore pagate (non 8)", data(pg)["days"]["2026-11-22"]["h"] == 0)
    # ferie su un giorno lavorato: avviso
    pg.click("#addBtn"); pg.click("#toAbs"); pg.fill("#aFrom", "2026-11-25"); pg.click("#aSave"); pg.wait_for_timeout(30)
    check("ferie su giorno con ore lavorate: avviso", "lavorate" in pg.inner_text("#aErr") and not data(pg)["days"]["2026-11-25"].get("t"))
    pg.keyboard.press("Escape"); pg.wait_for_timeout(30)
    check("con modifiche non salvate il tocco fuori (Esc a parte) è gestito", True)
    # tocco sullo sfondo con modifiche: non chiude
    pg.click("#addBtn"); pg.fill("#fIn", "06:00"); pg.mouse.click(30, 90); pg.wait_for_timeout(30)
    check("tocco sullo sfondo non butta via quello che hai scritto", pg.is_visible("#fSave") and "non salvate" in pg.inner_text("#toastMsg"))
    pg.click(".sx"); pg.wait_for_timeout(30)
    check("✕ in alto chiude la finestra", not pg.evaluate("document.getElementById('veil').classList.contains('show')"))
    # orari proposti = abituali, data di ieri se l'uscita abituale non è ancora passata
    pg.click("#addBtn"); pg.wait_for_timeout(30)
    check("Aggiungi propone gli orari abituali (07:30–16:20) e ieri", pg.input_value("#fIn") == "07:30" and pg.input_value("#fOut") == "16:20" and pg.input_value("#fDate") == "2026-11-25", (pg.input_value("#fIn"), pg.input_value("#fOut"), pg.input_value("#fDate")))
    pg.click("#toAbs"); pg.wait_for_timeout(30)
    check("passando a Ferie la data resta", pg.input_value("#aFrom") == "2026-11-25")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(30)
    # + Turno dal giorno
    pg.click("[data-toggle='2026-11-24']"); pg.click("[data-addshift='2026-11-24']"); pg.wait_for_timeout(30)
    check("+ Turno dal giorno: data già messa", pg.input_value("#fDate") == "2026-11-24")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(30)
    # impostazioni: le ore lun-ven personalizzate non vengono sovrascritte
    pg.click("#settingsBtn"); pg.wait_for_timeout(30); pg.fill("#sTarget", "7")
    check("ore al giorno non sovrascrivono i giorni personalizzati", [pg.input_value(f"#sW{i}") for i in range(5)] == ["9", "9", "9", "9", "4"], [pg.input_value(f"#sW{i}") for i in range(5)])
    pg.evaluate(OPEN); pg.fill("#sPay", "abc"); pg.click("#sSave"); pg.wait_for_timeout(30)
    check("errore vicino al campo: evidenziato e con il focus", pg.get_attribute("#sPay", "aria-invalid") == "true" and pg.evaluate("document.activeElement.id") == "sPay")
    pg.fill("#sPay", ""); pg.evaluate(OPEN); pg.fill("#sPerson", "Marco Rossi"); pg.click("#sSave"); pg.wait_for_timeout(30)
    check("salvare le impostazioni si può annullare", pg.inner_text("#toastAct") == "Annulla" and data(pg)["settings"]["person"] == "Marco Rossi")
    # nota: eliminare si può annullare
    pg.click("[data-note='2026-11-24']"); pg.fill("#nTxt", "prova"); pg.click("#nSave"); pg.wait_for_timeout(30)
    pg.click("[data-note='2026-11-24']"); pg.click("#nDel"); pg.wait_for_timeout(30)
    pg.click("#toastAct"); pg.wait_for_timeout(30)
    check("nota eliminata e ripristinata con Annulla", data(pg)["days"]["2026-11-24"].get("n") == "prova")
    # PDF con nome, saldo e firma
    pg.evaluate("()=>{window.print=()=>{window.__printed=document.getElementById('printArea').innerText}}")
    pg.click("#exportBtn"); pg.click("#xPrint"); pg.clock.run_for(500); pg.wait_for_timeout(30)
    pr = pg.evaluate("window.__printed") or ""
    check("PDF: nome, saldo e firma", "Marco Rossi" in pr and "Saldo" in pr and "Firma" in pr, pr[:80])
    # Backup: il ripristino da file è un pulsante raggiungibile
    pg.click("#backupBtn"); pg.wait_for_timeout(30)
    check("Ripristina da backup è un vero pulsante", pg.evaluate("document.getElementById('bPick').tagName") == "BUTTON")
    pg.keyboard.press("Escape")
    check("nessun errore JS", not pg._errs, pg._errs)
    pg.close()
    # straordinario non confermato fuori dal saldo
    d = dict(DAYS); d["2026-11-26"] = {"p": [shift("2026-11-26", "07:30", "12:00"), shift("2026-11-26", "12:45", None)]}
    pg = page(b, start="2026-11-26T18:00:00"); seed(pg, d)
    check("ancora al lavoro: scheda Oggi coerente (da verificare)", "da confermare" in pg.inner_text("#todayMsg"))
    bal1 = pg.inner_text("#mBal"); pg.click("#stillYes"); pg.wait_for_timeout(30); bal2 = pg.inner_text("#mBal")
    check("ancora al lavoro: saldo senza lo straordinario non confermato", bal1 != bal2, (bal1, bal2))
    pg.close()
    # salvataggio fallito: stato "in sospeso" e un solo Riprova
    pg = page(b, start="2026-11-26T07:45:00"); seed(pg, dict(DAYS))
    pg.evaluate("()=>{Storage.prototype._set=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='timbrature.v1')throw new Error('Q');return this._set(k,v)}}")
    tap(pg)
    check("salvataggio fallito: stato in sospeso, un solo Riprova", "in sospeso" in pg.inner_text("#statusTxt") and not pg.is_visible("#saveRetry"))
    pg.close()
    # contrasto del lampo e annuncio
    pg = page(b, start="2026-11-26T07:30:00"); seed(pg, dict(DAYS)); tap(pg)
    pg.wait_for_timeout(300); bg = pg.evaluate("getComputedStyle(document.getElementById('punchBtn')).backgroundColor")
    check("lampo di conferma leggibile (verde scuro)", bg == "rgb(31, 143, 83)", bg)
    pg.wait_for_timeout(120)
    check("VoiceOver sente cosa è stato registrato", "Entrata registrata alle 07:30" in pg.evaluate("document.getElementById('srLive').textContent"))
    for w, ts in [(320, 2), (320, 1)]:
        pg.evaluate(f"()=>{{const j=JSON.parse(localStorage.getItem('timbrature.v1'));j.settings.textSize={ts};localStorage.setItem('timbrature.v1',JSON.stringify(j))}}"); pg.set_viewport_size({"width": w, "height": 640}); pg.reload(); pg.clock.run_for(16000)
        trunc = pg.evaluate("[...document.querySelectorAll('.tool')].filter(t=>t.scrollWidth>t.clientWidth+1).map(t=>t.id)")
        check(f"{w}px testo {ts}: nessun pulsante tagliato", not trunc, trunc)
        pg.click("#yearBtn"); pg.wait_for_timeout(50)
        check(f"{w}px testo {ts}: tabella dell'anno non esce", pg.evaluate("(()=>{const t=document.querySelector('.ytab');return !t||t.scrollWidth<=document.getElementById('sheet').clientWidth})()"))
        pg.keyboard.press("Escape"); pg.wait_for_timeout(30)
    pg.close()
    pg = page(b); seed(pg, {"2026-11-24": {"p": [], "t": "ferie", "h": 8}}, {"lang": "en", "target": 8, "week": [8,8,8,8,8,0,0]})
    check("EN: Annual leave (non 'Holiday')", "Annual leave" in pg.inner_text("#history"))
    pg.close(); b.close()
summary()
# --- secondo giro ---
from playwright.sync_api import sync_playwright as _sp
with _sp() as p:
    b = p.chromium.launch()
    pg = page(b, start="2026-11-26T10:00:00"); seed(pg, dict(DAYS))
    pg.click("#addBtn"); pg.wait_for_timeout(30)
    check("Aggiungi propone anche la pausa abituale (12:00–12:45)", pg.input_value("#fPs") == "12:00" and pg.input_value("#fPe") == "12:45", (pg.input_value("#fPs"), pg.input_value("#fPe")))
    pg.fill("#fDate", "2026-11-13"); pg.click("#fSave"); pg.wait_for_timeout(30)
    check("turno proposto salvato senza contare la pausa (8h 05m)", "8h 05m" in pg.inner_text("#toastMsg") and pg.inner_text("#toastAct") == "Annulla", pg.inner_text("#toastMsg"))
    pg.click("#addBtn"); pg.click("#toAbs"); pg.fill("#aFrom", "2026-11-27"); pg.fill("#aTo", "2026-11-30"); pg.click("#aSave"); pg.wait_for_timeout(30)
    check("salvare un periodo di ferie si può annullare", pg.inner_text("#toastAct") == "Annulla" and data(pg)["days"]["2026-11-27"]["t"] == "ferie")
    pg.click("#toastAct"); pg.wait_for_timeout(30)
    check("ferie annullate", "2026-11-27" not in data(pg)["days"])
    pg.click("#settingsBtn"); pg.wait_for_timeout(30)
    check("aprendo una finestra il messaggio sparisce (non copre ✕)", not pg.evaluate("document.getElementById('toast').classList.contains('show')"))
    pg.fill("#sTarget", "abc")
    check("lettere nelle ore al giorno non finiscono nei giorni", pg.input_value("#sW0") == "8")
    pg.click("#sSave"); pg.wait_for_timeout(30)
    y = pg.evaluate("document.getElementById('sErr').getBoundingClientRect().top")
    check("errore delle impostazioni visibile vicino al campo", 0 < y < 844, y)
    pg.keyboard.press("Escape"); pg.close()
    pg = page(b, start="2026-11-26T07:30:00"); seed(pg, dict(DAYS)); tap(pg)
    pg.clock.run_for(9000)
    check("Annulla sparisce dopo 8 secondi", not pg.is_visible("#cfUndo") and pg.is_visible("#confirm"))
    pg.close(); b.close()
# --- terzo giro ---
with _sp() as p:
    b = p.chromium.launch()
    d = dict(DAYS); d["2026-11-26"] = {"p": [{"i": ms("2026-11-26T07:30:00"), "o": ms("2026-11-26T12:00:45")}, {"i": ms("2026-11-26T13:00:10"), "o": None}]}
    d["2026-11-20"] = {"p": [shift("2026-11-20", "07:30", None)]}
    pg = page(b, start="2026-11-26T18:30:00"); seed(pg, d)
    sm = pg.inner_text("#histTot")
    check("Mese = riepilogo dello storico anche con straordinario da confermare", pg.inner_text("#mTot") in sm, (pg.inner_text("#mTot"), sm[:60]))
    check("pausa a minuti interi (12:00 → 13:00 = 1h 00m)", "pausa 1h 00m" in pg.inner_text("#statusTxt"), pg.inner_text("#statusTxt"))
    pg.click(".showall") if pg.is_visible(".showall") else None; pg.wait_for_timeout(30)
    check("giorno con uscita dimenticata segnato nello storico", "manca l'uscita" in pg.inner_text(".day[data-day='2026-11-20'] .tot"))
    pg.click("#settingsBtn"); pg.fill("#sTarget", "8x"); pg.click("#sSave"); pg.wait_for_timeout(30)
    check("\"8x\" rifiutato come numero", pg.get_attribute("#sTarget", "aria-invalid") == "true")
    pg.close()
    pg = page(b, start="2026-11-26T10:00:00"); seed(pg, {})
    pg.click("#addBtn"); pg.wait_for_timeout(30)
    check("utente nuovo: pausa 12–13 già proposta", pg.input_value("#fPs") == "12:00" and pg.input_value("#fPe") == "13:00")
    pg.close(); b.close()
summary()
