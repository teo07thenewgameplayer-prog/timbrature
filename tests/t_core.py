# Flussi principali + correzioni della versione 4.0
from helpers import *
from playwright.sync_api import sync_playwright
W = ["2026-11-16","2026-11-17","2026-11-18","2026-11-19","2026-11-20","2026-11-23","2026-11-24","2026-11-25"]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = page(b); seed(pg, {})
    # --- timbratura, conferma, Annulla ---
    at(pg, "2026-11-26T07:30:00"); tap(pg)
    check("entrata: stato In servizio", "In servizio dalle 07:30" in pg.inner_text("#statusTxt"), pg.inner_text("#statusTxt"))
    check("conferma fissa sotto il pulsante", pg.is_visible("#confirm") and "Entrata registrata alle 07:30" in pg.inner_text("#confirm"))
    check("messaggio con Annulla", pg.is_visible("#toastAct") and pg.inner_text("#toastAct") == "Annulla")
    tw = pg.query_selector("#toast").bounding_box()
    check("messaggio largo (non a metà schermo)", tw["width"] > 300, tw["width"])
    pg.click("#toastAct"); pg.wait_for_timeout(30)
    check("Annulla toglie la timbratura", not data(pg)["days"].get("2026-11-26") and "Fuori servizio" in pg.inner_text("#statusTxt"))
    tap(pg); pg.clock.run_for(2000)
    tap(pg)
    check("doppio tocco: non timbra due volte e dice 'già registrata'", len(data(pg)["days"]["2026-11-26"]["p"]) == 1 and pg.inner_text("#toastMsg").endswith("già registrata"), pg.inner_text("#toastMsg"))
    # --- pausa, rientro, giornata finita ---
    at(pg, "2026-11-26T12:00:00"); tap(pg)
    check("uscita pranzo: In pausa", "In pausa dalle 12:00" in pg.inner_text("#statusTxt"))
    check("domanda auto in linea (non finestra)", pg.is_visible("#carAsk") and not pg.evaluate("document.getElementById('veil').classList.contains('show')"))
    at(pg, "2026-11-26T13:00:00"); tap(pg)
    check("rientro registrato (grammatica)", "Rientro registrato alle 13:00" in pg.inner_text("#confirm"), pg.inner_text("#confirm"))
    check("stato mostra prima entrata e pausa", "In servizio dalle 07:30" in pg.inner_text("#statusTxt") and "pausa 1h 00m" in pg.inner_text("#statusTxt"), pg.inner_text("#statusTxt"))
    at(pg, "2026-11-26T16:40:00"); tap(pg)
    check("a ore fatte: Giornata finita (non In pausa)", "Giornata finita" in pg.inner_text("#statusTxt"), pg.inner_text("#statusTxt"))
    check("pulsante: 'Solo se riprendi a lavorare'", "Solo se riprendi" in pg.inner_text("#punchBtn"))
    # --- auto in linea ---
    pg.click("#carYes"); pg.wait_for_timeout(30)
    check("Sì auto: salvato e chip aggiornata", data(pg)["days"]["2026-11-26"].get("car") is True and "Oggi con la tua auto" in pg.inner_text("#carAsk"))
    # --- weekend default + setup ---
    pg2 = page(b, start="2026-11-28T08:00:00"); seed(pg2, {}, {"target": 8})
    check("orario mai scelto: scheda 'Che orario fai?'", pg2.is_visible("#setupCard"))
    check("sabato di default = riposo", "Giorno di riposo" in pg2.inner_text("#todayMsg"), pg2.inner_text("#todayMsg"))
    pg2.click("#setupSix"); pg2.wait_for_timeout(30)
    check("'Anche il sabato' salva l'orario e nasconde la scheda", data(pg2)["settings"]["week"] == [8,8,8,8,8,8,0] and not pg2.is_visible("#setupCard"))
    check("ora il sabato ha 8 ore", "Mancano 8h 00m" in pg2.inner_text("#todayMsg"), pg2.inner_text("#todayMsg"))
    pg2.close()
    # --- turno dimenticato fuori dai totali ---
    days = {d: {"p": [shift(d, "08:00", "12:00"), shift(d, "13:00", "17:00")]} for d in W}
    days["2026-11-25"] = {"p": [shift("2026-11-25", "08:00", None)]}
    pg3 = page(b, start="2026-11-26T09:00:00"); seed(pg3, days)
    check("uscita dimenticata: pulsante chiede l'ora", "Inserisci l'ora di uscita" in pg3.inner_text("#punchBtn"))
    check("totali senza il turno fantasma (settimana 16h)", pg3.inner_text("#wTot") == "16h 00m", pg3.inner_text("#wTot"))
    check("avviso 'Totali da verificare'", pg3.is_visible("#statsWarn") and "da verificare" in pg3.inner_text("#statsWarn"))
    check("saldo non gonfiato (0h)", pg3.inner_text("#mBal") in ("+0h 00m",), pg3.inner_text("#mBal"))
    pg3.click("#punchBtn"); pg3.fill("#fOut", "17:00"); pg3.click("#fSave"); pg3.wait_for_timeout(30)
    check("dopo la correzione i totali tornano (settimana 25h)", pg3.inner_text("#wTot") == "25h 00m" and not pg3.is_visible("#statsWarn"), pg3.inner_text("#wTot"))
    pg3.close()
    # --- uscita prevista con pausa abituale ---
    days = {d: {"p": [shift(d, "07:30", "12:00"), shift(d, "12:45", "16:15")]} for d in W}
    days["2026-11-26"] = {"p": [shift("2026-11-26", "07:30", None)]}
    pg4 = page(b, start="2026-11-26T10:00:00"); seed(pg4, days)
    check("uscita prevista include la pausa (16:15)", "uscita prevista alle 16:15" in pg4.inner_text("#todayMsg") and "pausa di 0h 45m" in pg4.inner_text("#todayMsg"), pg4.inner_text("#todayMsg"))
    check("sottotitolo pulsante: uscita prevista", "Uscita prevista alle 16:15" in pg4.inner_text("#punchBtn"), pg4.inner_text("#punchBtn"))
    # --- storico: oggi non doppio, limite 5, mostra tutto, grafico tocca ---
    check("oggi non aperto due volte nello storico", not pg4.is_visible(".day[data-day='2026-11-26'] .edit"))
    check("giorno in corso con colore neutro", pg4.get_attribute(".day[data-day='2026-11-26'] .tot", "class").strip() == "tot")
    check("storico limitato a 5 giorni + pulsante", pg4.locator(".day").count() == 5 and pg4.is_visible(".showall"), pg4.locator(".day").count())
    pg4.click(".showall"); pg4.wait_for_timeout(30)
    check("Mostra tutto il mese", pg4.locator(".day").count() == 9, pg4.locator(".day").count())
    pg4.click("[data-goto='2026-11-17']"); pg4.wait_for_timeout(50)
    check("tocco sulla barra apre il giorno", pg4.get_attribute("[data-toggle='2026-11-17']", "aria-expanded") == "true")
    check("Esporta con il nome del mese", pg4.inner_text("#exportBtn") == "Esporta novembre", pg4.inner_text("#exportBtn"))
    check("plurale corretto", "in 9 giorni" in pg4.inner_text("#histTot"), pg4.inner_text("#histTot"))
    pg4.close()
    # --- ferie in pari = neutro, straordinario = verde ---
    pg5 = page(b, start="2026-11-26T20:00:00")
    seed(pg5, {"2026-11-24": {"p": [], "t": "ferie", "h": 8}, "2026-11-25": {"p": [shift("2026-11-25", "08:00", "18:00")]}})
    check("ferie in pari: colore neutro", pg5.get_attribute(".day[data-day='2026-11-24'] .tot", "class").strip() == "tot")
    check("straordinario: verde", "over" in pg5.get_attribute(".day[data-day='2026-11-25'] .tot", "class"))
    pg5.close()
    check("nessun errore JS", not pg._errs, pg._errs)
    b.close()
summary()
