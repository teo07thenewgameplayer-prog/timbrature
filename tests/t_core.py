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
    check("doppio tocco: non timbra due volte e Annulla resta", len(data(pg)["days"]["2026-11-26"]["p"]) == 1 and "Già registrata alle 07:30" in pg.inner_text("#toastMsg") and pg.is_visible("#toastAct"), pg.inner_text("#toastMsg"))
    # --- pausa, rientro, giornata finita ---
    at(pg, "2026-11-26T12:00:00"); tap(pg)
    check("uscita pranzo: In pausa", "In pausa dalle 12:00" in pg.inner_text("#statusTxt"))
    check("domanda auto in linea (non finestra)", pg.is_visible("#carAsk") and not pg.evaluate("document.getElementById('veil').classList.contains('show')"))
    at(pg, "2026-11-26T13:00:00"); tap(pg)
    check("rientro registrato (grammatica)", "Rientro registrato alle 13:00" in pg.inner_text("#confirm"), pg.inner_text("#confirm"))
    check("stato mostra prima entrata e pausa", "In servizio dalle 07:30" in pg.inner_text("#statusTxt") and "pausa 1h 00m" in pg.inner_text("#statusTxt"), pg.inner_text("#statusTxt"))
    at(pg, "2026-11-26T16:40:00"); tap(pg)
    check("a ore fatte: Giornata finita (non In pausa)", "Giornata finita" in pg.inner_text("#statusTxt"), pg.inner_text("#statusTxt"))
    check("lampo di conferma sul pulsante", "✓ Registrata alle 16:40" in pg.inner_text("#punchBtn"), pg.inner_text("#punchBtn"))
    pg.clock.run_for(1300)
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
    check("uscita dimenticata: l'entrata di oggi NON è bloccata", "Timbra entrata" in pg3.inner_text("#punchBtn"))
    check("uscita dimenticata: avviso sotto il pulsante", pg3.is_visible("#forgotCard") and "Manca l'uscita di mercoledì 25 novembre" in pg3.inner_text("#forgotCard"), pg3.inner_text("#forgotCard"))
    check("totali senza il turno fantasma (settimana 16h)", pg3.inner_text("#wTot") == "16h 00m", pg3.inner_text("#wTot"))
    check("avviso 'Totali da verificare'", pg3.is_visible("#statsWarn") and "da verificare" in pg3.inner_text("#statsWarn"))
    check("saldo non gonfiato (0h)", pg3.inner_text("#mBal") in ("+0h 00m",), pg3.inner_text("#mBal"))
    tap(pg3)
    check("si può timbrare l'entrata di oggi", "In servizio dalle 09:00" in pg3.inner_text("#statusTxt") and pg3.is_visible("#forgotCard"), pg3.inner_text("#statusTxt"))
    pg3.click("#forgotFix"); pg3.wait_for_timeout(50)
    check("finestra uscita dimenticata: niente 'vuoto = in corso', Elimina non in primo piano", "vuoto" not in pg3.inner_text("#sheet") and not pg3.is_visible(".btns #fDel"))
    pg3.fill("#fOut", "17:00"); pg3.click("#fSave"); pg3.wait_for_timeout(30)
    check("dopo la correzione i totali tornano e l'avviso sparisce", pg3.inner_text("#wTot").startswith("25h") and not pg3.is_visible("#statsWarn") and not pg3.is_visible("#forgotCard"), pg3.inner_text("#wTot"))
    pg3.close()
    # --- uscita prevista con pausa abituale ---
    days = {d: {"p": [shift(d, "07:30", "12:00"), shift(d, "12:45", "16:15")]} for d in W}
    days["2026-11-26"] = {"p": [shift("2026-11-26", "07:30", None)]}
    pg4 = page(b, start="2026-11-26T10:00:00"); seed(pg4, days)
    check("uscita prevista non ripetuta nella scheda Oggi", "uscita prevista" not in pg4.inner_text("#todayMsg").lower(), pg4.inner_text("#todayMsg"))
    check("sottotitolo pulsante: uscita prevista", "Uscita prevista alle 16:15" in pg4.inner_text("#punchBtn"), pg4.inner_text("#punchBtn"))
    # --- storico: oggi non doppio, limite 5, mostra tutto, grafico tocca ---
    check("oggi non ripetuto nello storico (è nella scheda Oggi)", pg4.locator(".day[data-day='2026-11-26']").count() == 0)
    check("storico limitato a 5 giorni + pulsante", pg4.locator(".day").count() == 5 and pg4.is_visible(".showall"), pg4.locator(".day").count())
    pg4.click(".showall"); pg4.wait_for_timeout(30)
    check("Mostra tutto il mese (senza oggi)", pg4.locator(".day").count() == 8, pg4.locator(".day").count())
    pg4.click("[data-goto='2026-11-17']"); pg4.wait_for_timeout(50)
    check("tocco sulla barra apre il giorno", pg4.get_attribute("[data-toggle='2026-11-17']", "aria-expanded") == "true")
    check("Esporta", "Esporta ore" in pg4.inner_text("#exportBtn"), pg4.inner_text("#exportBtn"))
    check("riepilogo a blocchi con i giorni", "9 giorni" in pg4.inner_text("#histTot"), pg4.inner_text("#histTot"))
    pg4.close()
    # --- ferie in pari = neutro, straordinario = verde ---
    pg5 = page(b, start="2026-11-26T20:00:00")
    seed(pg5, {"2026-11-24": {"p": [], "t": "ferie", "h": 8}, "2026-11-25": {"p": [shift("2026-11-25", "08:00", "18:00")]}})
    check("ferie: colore neutro (attenuato, non verde)", pg5.get_attribute(".day[data-day='2026-11-24'] .tot", "class").split() in (["tot"], ["tot", "abs"]))
    check("straordinario: verde", "over" in pg5.get_attribute(".day[data-day='2026-11-25'] .tot", "class"))
    pg5.close()
    check("nessun errore JS", not pg._errs, pg._errs)
    b.close()
summary()
