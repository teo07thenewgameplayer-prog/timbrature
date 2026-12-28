# Controlli specifici per le correzioni della versione 4.1
from helpers import *
from playwright.sync_api import sync_playwright
import urllib.parse
W = ["2026-11-16","2026-11-17","2026-11-18","2026-11-19","2026-11-20","2026-11-23","2026-11-24","2026-11-25"]
DAYS = {d: {"p": [shift(d, "07:30", "12:00"), shift(d, "12:45", "16:20")]} for d in W}
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = page(b, start="2026-11-26T15:30:00"); d = dict(DAYS); d["2026-11-26"] = {"p": [shift("2026-11-26", "07:45", None)]}; seed(pg, d, {"target": 8, "week": [8,8,8,8,8,0,0], "pay": 11})
    inmain = pg.evaluate("['.stats','#history','.tools','#payCard'].every(s=>document.querySelector('main').contains(document.querySelector(s)))")
    check("struttura corretta: totali, storico e pulsanti dentro la zona principale", inmain)
    pg.click("#settingsBtn"); pg.wait_for_timeout(50)
    check("con una finestra aperta tutta la pagina dietro è inattiva", pg.evaluate("['.stats','#history','.tools','#foot'].every(s=>document.querySelector(s).closest('[inert]'))"))
    pg.keyboard.press("Escape")
    check("barra di avanzamento con testo per VoiceOver", "di 8h 00m" in (pg.get_attribute("#todayBarWrap", "aria-valuetext") or ""), pg.get_attribute("#todayBarWrap", "aria-valuetext"))
    check("mese selezionato annunciato (aria-pressed)", pg.get_attribute("#months button.sel", "aria-pressed") == "true")
    check("titolo Storico senza '+ Aggiungi' dentro", pg.inner_text("#hStorico") == "Storico")
    check("barre del grafico fuori dall'ordine di tabulazione", pg.evaluate("[...document.querySelectorAll('.cb')].every(b=>b.tabIndex===-1)"))
    check("grafico in due colori: parte verde solo per lo straordinario", pg.locator(".cx").count() > 0 and pg.evaluate("[...document.querySelectorAll('.cx')].some(x=>parseFloat(x.style.height)>0)"))
    check("giorno con 5 minuti in più non è verde nello storico", "over" not in pg.get_attribute(".day[data-day='2026-11-25'] .tot", "class"))
    check("pulsante 'Mostra tutti i N giorni segnati'", "giorni segnati" in pg.inner_text(".showall"), pg.inner_text(".showall"))
    check("stima e backup sotto lo storico", pg.evaluate("document.getElementById('payCard').getBoundingClientRect().top > document.getElementById('history').getBoundingClientRect().top"))
    # sottotitolo coerente dopo la pausa
    pg.close()
    pg = page(b, start="2026-11-26T17:00:00"); d = dict(DAYS); d["2026-11-26"] = {"p": [shift("2026-11-26", "07:30", "12:00"), shift("2026-11-26", "12:45", None)]}; seed(pg, d)
    check("sottotitolo riferito alla giornata (straordinario)", "Oggi 8h 45m · straordinario +0h 45m" in pg.inner_text("#punchBtn"), pg.inner_text("#punchBtn"))
    # avviso "Sei ancora al lavoro?" non sposta il pulsante
    y0 = pg.query_selector("#punchBtn").bounding_box()["y"]
    pg.close()
    pg = page(b, start="2026-11-26T16:00:00"); seed(pg, d)
    y_before = pg.query_selector("#punchBtn").bounding_box()["y"]
    at(pg, "2026-11-26T17:10:00")
    vis = pg.is_visible("#still"); y_after = pg.query_selector("#punchBtn").bounding_box()["y"]
    check("'Sei ancora al lavoro?' compare sotto e il pulsante non si sposta", vis and abs(y_after - y_before) < 1, (vis, y_before, y_after))
    check("'Correggi: uscito alle…' è un pulsante secondario", "btn s" in pg.get_attribute("#stillNo", "class") and "Uscito alle" in pg.inner_text("#stillNo"))
    pg.close()
    # salvataggio fallito: Riprova salva con l'ora originale
    pg = page(b, start="2026-11-26T07:45:00"); seed(pg, {})
    pg.evaluate("()=>{Storage.prototype._set=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='timbrature.v1')throw new Error('Q');return this._set(k,v)}}")
    tap(pg)
    check("avviso con l'ora della timbratura persa", "07:45" in pg.inner_text("#saveErr") and "navigazione privata" not in pg.inner_text("#saveErr"), pg.inner_text("#saveErr"))
    at(pg, "2026-11-26T07:52:00")
    pg.evaluate("()=>{Storage.prototype.setItem=Storage.prototype._set}")
    pg.click("#saveRetry"); pg.wait_for_timeout(30)
    ps = data(pg)["days"].get("2026-11-26", {}).get("p", [])
    check("Riprova salva l'entrata con l'ora vera (07:45, non 07:52)", len(ps) == 1 and hm(ps[0]["i"]) == "07:45" and not pg.is_visible("#saveErr"), [hm(x["i"]) for x in ps])
    pg.close()
    # scorciatoia ?punch=1
    pg = b.new_page(viewport={"width": 390, "height": 844}, locale="it-IT", timezone_id="Europe/Rome")
    pg.clock.install(time=T("2026-11-26T07:40:00")); pg.goto(URL); seed(pg, {})
    pg.goto(URL + "?punch=1"); pg.clock.run_for(2000); pg.wait_for_timeout(100)
    ps = data(pg)["days"].get("2026-11-26", {}).get("p", [])
    check("?punch=1 timbra subito e pulisce l'indirizzo", len(ps) == 1 and "punch" not in pg.url and pg.is_visible("#toastAct"), (len(ps), pg.url[-20:]))
    pg.reload(); pg.clock.run_for(2000)
    check("ricaricando non timbra di nuovo", len(data(pg)["days"]["2026-11-26"]["p"]) == 1)
    pg.close()
    # focus non perso con il ridisegno ogni 15 secondi
    pg = page(b, start="2026-11-26T15:30:00"); d = dict(DAYS); d["2026-11-26"] = {"p": [shift("2026-11-26", "07:45", None)]}; seed(pg, d)
    pg.focus("[data-toggle='2026-11-24']"); pg.clock.run_for(31000)
    check("focus resta sul giorno dopo il ridisegno", pg.evaluate("document.activeElement.dataset.toggle") == "2026-11-24", pg.evaluate("document.activeElement.tagName"))
    pg.click(".showall"); pg.wait_for_timeout(50)
    check("dopo 'Mostra tutti' il focus va sul primo giorno nuovo", pg.evaluate("document.activeElement.classList.contains('day-h')"))
    pg.close()
    # testo molto grande a 320: totali in righe, niente sbordi
    pg = page(b, w=320, h=640, start="2026-11-26T15:30:00"); seed(pg, DAYS, {"target": 8, "week": [8,8,8,8,8,0,0], "textSize": 2})
    over = pg.evaluate("[...document.querySelectorAll('.stat')].some(s=>[...s.children].some(c=>c.getBoundingClientRect().right>s.getBoundingClientRect().right+1))")
    check("320 px testo molto grande: etichette e valori dentro le caselle", not over)
    pg.close()
    pg = page(b, w=320, h=640, start="2026-11-26T15:30:00"); seed(pg, DAYS)
    over = pg.evaluate("[...document.querySelectorAll('.stat')].some(s=>[...s.querySelectorAll('.label,.v')].some(c=>c.scrollWidth>c.clientWidth+1||c.getBoundingClientRect().right>s.getBoundingClientRect().right-4))")
    tools2 = pg.evaluate("[...document.querySelectorAll('.tool')].filter(t=>t.getBoundingClientRect().height>56).length")
    check("320 px: 'Settimana' e valori stanno nelle caselle; pulsanti in fondo su una riga", not over and tools2 == 0, (over, tools2))
    pg.close()
    # spiegazione del saldo
    pg = page(b, start="2026-11-26T15:30:00"); seed(pg, DAYS)
    pg.click("#balBtn"); pg.wait_for_timeout(150)
    check("tocco su 'Saldo mese' apre la spiegazione giusta", pg.is_visible("#i-saldo") and pg.evaluate("(()=>{const r=document.getElementById('i-saldo').getBoundingClientRect();return r.top>=0&&r.top<innerHeight})()"))
    pg.keyboard.press("Escape")
    check("nessun errore JS", not pg._errs, pg._errs)
    pg.close()
    # riduci movimento: niente scorrimento animato
    check("scorrimento animato solo senza 'Riduci movimento'", 'behavior: "smooth"' not in open("../index.html").read())
    b.close()
summary()
