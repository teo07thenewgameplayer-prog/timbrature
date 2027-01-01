# genera manuale.html (IT) e manual.html (EN) dallo stesso modello
import html
CSS = """
:root{--bg:#f6f7f9;--card:#fff;--text:#15171c;--muted:#5f6779;--line:#d9dde4;--accent:#3f63b8}
@media (prefers-color-scheme:dark){:root{--bg:#0f1115;--card:#181b22;--text:#f2f4f8;--muted:#9aa2b3;--line:#2d323d;--accent:#7ea2ff}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--text);font:17px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:760px;margin:0 auto;padding:28px 20px 60px}
header p{color:var(--muted);margin:.2em 0 0}
h1{font-size:2rem;letter-spacing:-.5px;margin:0}
h2{font-size:1.35rem;margin:2.2em 0 .5em;padding-top:.6em;border-top:1px solid var(--line)}
h3{font-size:1.05rem;margin:1.4em 0 .3em}
a{color:var(--accent)}
.lang{float:right;font-size:.95rem}
nav.toc{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 18px;margin:22px 0}
nav.toc ol{margin:.3em 0 0;padding-left:1.3em;columns:2;column-gap:28px} nav.toc li{margin:.15em 0}
@media (max-width:560px){nav.toc ol{columns:1}}
.btn{display:inline-block;background:var(--accent);color:#fff;text-decoration:none;font-weight:600;padding:12px 18px;border-radius:12px;margin:6px 8px 6px 0}
video{width:100%;max-width:360px;display:block;margin:12px auto;border-radius:18px;border:1px solid var(--line);background:#000}
figure{margin:16px 0;text-align:center} figure img{width:100%;max-width:300px;border-radius:16px;border:1px solid var(--line)}
figcaption{color:var(--muted);font-size:.9rem;margin-top:6px}
.tip{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:14px 0}
.tip::before{content:"💡 "}.warn::before{content:"⚠️ "}
kbd{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:1px 6px;font:inherit;font-size:.92em}
ol.steps li{margin:.35em 0}
footer{margin-top:3em;color:var(--muted);font-size:.9rem}
.back{display:none;position:sticky;top:0;z-index:5;margin:-28px -20px 16px;padding:calc(env(safe-area-inset-top) + 10px) 20px 10px;background:var(--bg);border-bottom:1px solid var(--line)}
.back a{display:inline-flex;align-items:center;min-height:44px;font-weight:600;font-size:1.05rem;text-decoration:none}
@media (display-mode: standalone){ .back{display:block} .install{display:none} }
"""
APP = "https://teo07thenewgameplayer-prog.github.io/timbrature/"
def page(L):
    it = L == "it"
    t = lambda a, b: a if it else b
    fig = lambda n, cap: f'<figure><img src="guide/{L}-{n}.jpg" alt="{html.escape(cap)}" loading="lazy"><figcaption>{cap}</figcaption></figure>'
    secs = [
      ("install", t("Installare l'app", "Installing the app"), f"""
<p>{t("L'app si apre da un link e si aggiunge alla schermata Home come una normale app. Non serve l'App Store, non serve un account e non costa niente.", "The app opens from a link and is added to the Home Screen like a normal app. No App Store, no account, and it is free.")}</p>
<p class="install"><a class="btn" href="{APP}">{t("Apri l'app", "Open the app")}</a></p>
<h3>iPhone</h3>
<ol class="steps"><li>{t("Apri il link con <b>Safari</b>.", "Open the link in <b>Safari</b>.")}</li><li>{t("Tocca <b>Condividi</b> (il quadrato con la freccia in su).", "Tap <b>Share</b> (the square with the up arrow).")}</li><li>{t("Scegli <b>Aggiungi alla schermata Home</b> e poi <b>Aggiungi</b>.", "Choose <b>Add to Home Screen</b>, then <b>Add</b>.")}</li><li>{t("Da ora apri sempre l'app dall'icona sulla Home.", "From now on always open the app from its Home Screen icon.")}</li></ol>
<h3>Android</h3>
<ol class="steps"><li>{t("Apri il link con <b>Chrome</b>.", "Open the link in <b>Chrome</b>.")}</li><li>{t("Tocca il menu ⋮ e scegli <b>Installa app</b> (o <b>Aggiungi a schermata Home</b>).", "Tap the ⋮ menu and choose <b>Install app</b> (or <b>Add to Home screen</b>).")}</li></ol>
<div class="tip warn">{t("Le timbrature fatte dentro Safari <b>non passano</b> all'app sulla Home: sono due spazi separati. Usa sempre l'icona.", "Punches made inside Safari are <b>not shared</b> with the Home Screen app: they are separate. Always use the icon.")}</div>"""),
      ("first", t("Prima configurazione", "First setup"), f"""
<p>{t("Al primo avvio l'app chiede <b>che orario fai</b>: dal lunedì al venerdì, anche il sabato, oppure giorni personalizzati. Serve per contare bene straordinari e saldo.", "On first start the app asks <b>what your schedule is</b>: Monday to Friday, Saturday too, or custom days. This is needed to count overtime and the balance correctly.")}</p>
<p>{t("Se hai un orario fisso, apri <b>Impostazioni → Orario</b>, scegli <b>Entrata e uscita</b> e scrivi per ogni giorno entrata, uscita e minuti di pausa (es. lun–gio 07:00–17:00 con 60 minuti, venerdì 07:00–12:30). Le ore si calcolano da sole e l'app ti avvisa se non hai ancora timbrato. Le ore si possono scrivere anche con i minuti: <b>8:45</b> = 8 ore e 45 minuti.", "If you have a fixed schedule, open <b>Settings → Schedule</b>, choose <b>Start and finish</b> and enter start, finish and break minutes for each day (e.g. Mon–Thu 07:00–17:00 with 60 minutes, Friday 07:00–12:30). Hours are calculated automatically and the app reminds you if you haven't clocked in. Hours can also be written with minutes: <b>8:45</b> = 8 hours 45 minutes.")}</p>
<p>{t("In <b>Impostazioni</b> puoi poi cambiare le ore di ogni giorno (0 = riposo), la lingua, l'arrotondamento come il badge aziendale, la paga oraria per la stima e altro.", "In <b>Settings</b> you can later change the hours for each day (0 = rest), the language, rounding like the company badge, the hourly pay for the estimate and more.")}</p>"""),
      ("punch", t("Timbrare entrata e uscita", "Clocking in and out"), f"""
{fig("01", t("Il pulsante grande: entrata (blu) e uscita (rosso).", "The big button: clock in (blue) and clock out (red)."))}
<p>{t("Tocca <b>Timbra entrata</b> quando inizi e <b>Timbra uscita</b> quando finisci. L'ora è quella del telefono. Sotto il pulsante resta per un minuto la conferma, con <b>Annulla</b> se hai toccato per sbaglio.", "Tap <b>Clock in</b> when you start and <b>Clock out</b> when you finish. The time is the phone's. Under the button a confirmation stays for a minute, with <b>Undo</b> if you tapped by mistake.")}</p>
{fig("02", t("In servizio: l'app mostra l'uscita prevista.", "At work: the app shows the expected finish."))}
<p>{t("Mentre lavori vedi da che ora sei in servizio, quanto manca alle ore previste e l'<b>uscita prevista</b> (che tiene conto della tua pausa pranzo abituale).", "While working you see since when you are at work, how much is left to your expected hours and the <b>expected finish</b> (which includes your usual lunch break).")}</p>
<div class="tip">{t("Doppio tocco? Per 5 secondi il pulsante non timbra di nuovo.", "Double tap? For 5 seconds the button does not punch again.")}</div>"""),
      ("break", t("Pausa pranzo", "Lunch break"), f"""
<p>{t("Timbra l'uscita quando vai in pausa e il <b>rientro</b> quando torni. Le ore si sommano sulla stessa giornata e la pausa non viene contata. Se hai dimenticato di timbrare la pausa, puoi inserire una giornata a mano con <b>Pausa dalle / alle</b>.", "Clock out when you go on break and clock in again (<b>back from break</b>) when you return. The hours add up on the same day and the break is not counted. If you forgot to punch the break, enter the day by hand with <b>Break from / until</b>.")}</p>"""),
      ("autobreak", t("Pausa pranzo automatica", "Automatic lunch break"), f"""
<p>{t("Se fai sempre la stessa pausa, in <b>Impostazioni → Orario</b> metti <b>Togli la pausa in automatico: Sì</b>, scegli l'ora in cui inizia (es. 12:00) e scrivi i minuti nella colonna Pausa (es. 60 da lunedì a giovedì, 0 il venerdì se il pomeriggio non lavori). Poi timbri solo entrata e uscita: l'app toglie la pausa dalle ore lavorate.", "If you always take the same break, in <b>Settings → Schedule</b> set <b>Remove the break automatically: Yes</b>, choose when it starts (e.g. 12:00) and enter the minutes in the Break column (e.g. 60 Monday to Thursday, 0 on Friday if you don't work in the afternoon). Then clock in and out only: the app removes the break from the hours worked.")}</p>
<ul><li>{t("Si toglie solo la parte del turno che cade nella pausa: se esci alle 11 non toglie niente, se esci alle 12:30 toglie 30 minuti.", "Only the part of the shift inside the break is removed: leave at 11 and nothing is removed, leave at 12:30 and 30 minutes are removed.")}</li>
<li>{t("Se un giorno timbri la pausa, vale quella vera.", "If you punch the break one day, the real one counts.")}</li>
<li>{t("Nello storico e nell'Excel è scritto \"pausa automatica\", così si vede sempre.", "The history and Excel show \"automatic break\", so it is always visible.")}</li></ul>"""),
      ("forgot", t("Uscita dimenticata", "Forgotten clock-out"), f"""
{fig("03", t("\"Sei ancora al lavoro?\" compare 45 minuti dopo l'ora in cui esci di solito.", "\"Still at work?\" appears 45 minutes after your usual finishing time."))}
<p>{t("Dopo qualche giorno l'app impara a che ora esci di solito. Se il turno è ancora aperto 45 minuti dopo, ti chiede se sei ancora al lavoro: con un tocco registri l'uscita all'ora abituale. Se l'uscita manca da più di 14 ore, compare un avviso per inserirla; nel frattempo puoi timbrare l'entrata di oggi e quel turno non viene contato.", "After a few days the app learns when you usually leave. If the shift is still open 45 minutes later, it asks whether you are still at work: one tap records the exit at your usual time. If the clock-out has been missing for more than 14 hours, a warning asks you to enter it; meanwhile you can clock in today and that shift is not counted.")}</p>"""),
      ("history", t("Storico, correzioni e note", "History, corrections and notes"), f"""
{fig("04", t("Riepilogo del mese, grafico e giorni.", "Month summary, chart and days."))}
<p>{t("Sotto le schede trovi il riepilogo del mese, un grafico con una barra per giorno (verde = straordinario, a righe = assenze) e l'elenco dei giorni. Tocca un giorno per aprirlo: puoi <b>modificare</b> o eliminare una timbratura, aggiungere una <b>nota</b>, il <b>cantiere</b> e l'auto propria. Con <b>+ Aggiungi</b> inserisci un turno dimenticato.", "Below the cards you find the month summary, a chart with one bar per day (green = overtime, striped = absences) and the list of days. Tap a day to open it: you can <b>edit</b> or delete a punch, add a <b>note</b>, the <b>site</b> and own car. With <b>+ Add</b> you enter a forgotten shift.")}</p>
{fig("05", t("Aggiungere un turno a mano, anche con la pausa.", "Adding a shift by hand, with a break if needed."))}"""),
      ("absence", t("Ferie, malattia, permessi", "Annual leave, sick leave, time off"), f"""
<p>{t("<b>+ Aggiungi → Ferie / assenza</b>: scegli il tipo e il giorno, oppure un periodo (es. ferie dal 10 al 21 agosto). Nei periodi vengono saltati i giorni di riposo e le festività. Le ore pagate sono quelle previste per quel giorno, oppure quelle che scrivi (il permesso di solito è di qualche ora).", "<b>+ Add → Leave / absence</b>: choose the type and the day, or a period (e.g. annual leave from 10 to 21 August). Rest days and public holidays inside the period are skipped. Paid hours are the expected hours for that day, or the ones you enter (time off is usually a few hours).")}</p>"""),
      ("site", t("Cantiere e auto propria", "Site and own car"), f"""
{fig("06", t("Il cantiere del giorno: quelli usati di recente si scelgono con un tocco.", "The day's site: recently used ones are one tap away."))}
<p>{t("Con <b>📍 Cantiere</b> segni dove hai lavorato (dalla scheda Oggi o dallo storico). Dopo la prima uscita del giorno l'app chiede se sei andato con la <b>tua auto</b>: con Sì segna la giornata e i km, utili per il rimborso. Tutto finisce anche nel file Excel.", "With <b>📍 Site</b> you record where you worked (from the Today card or the history). After the first clock-out of the day the app asks if you used your <b>own car</b>: Yes marks the day with the km, useful for refunds. Everything also goes into the Excel file.")}</p>"""),
      ("export", t("Esportare le ore e controllare la busta paga", "Exporting hours and checking your payslip"), f"""
{fig("07", t("Scegli qualsiasi mese, anche passato.", "Choose any month, past ones too."))}
<p>{t("<b>Esporta le ore</b>: scegli il mese (dal selettore o dai mesi con timbrature), poi scegli: <b>Excel completo</b> (con note e backup, da tenere in iCloud Drive) oppure <b>Excel da inviare</b> (per il datore di lavoro: senza note né backup). Entrambi hanno le timbrature, il riepilogo per giorno e i totali (ordinarie, straordinari, notturne, festive, assenze, stima). <b>Stampa / salva PDF</b> crea un foglio pulito del mese: dal menu di stampa scegli \"Salva in File\" o condividi.", "<b>Export hours</b>: choose the month (from the picker or the months with punches), then choose <b>Full Excel</b> (with notes and backup, to keep in iCloud Drive) or <b>Excel to send</b> (for your employer: no notes, no backup). Both have the punches, a daily summary and the totals (regular, overtime, night, holiday, absences, estimate). <b>Print / save PDF</b> creates a clean sheet of the month: from the print menu choose \"Save to Files\" or share.")}</p>
<div class="tip">{t("Le buste paga usano spesso le ore decimali: in Impostazioni puoi mostrare 8,50 invece di 8h 30m.", "Payslips often use decimal hours: in Settings you can show 8.50 instead of 8h 30m.")}</div>"""),
      ("year", t("Riepilogo dell'anno", "Year summary"), f"""
{fig("08", t("Mese per mese: ore, straordinari, assenze.", "Month by month: hours, overtime, absences."))}
<p>{t("Sotto lo storico, <b>Riepilogo dell'anno</b> mostra ore lavorate, straordinari e assenze di ogni mese, i giorni di ferie e malattia usati e i km. Si scarica anche in Excel.", "Below the history, <b>Year summary</b> shows hours worked, overtime and absences for every month, holiday and sick days used, and km. It can also be downloaded as Excel.")}</p>"""),
      ("settings", t("Impostazioni, lingua ed estero", "Settings, language and working abroad"), f"""
{fig("09", t("Lingua, formato delle ore, orario e paga.", "Language, hour format, schedule and pay."))}
<ul><li>{t("<b>Lingua</b>: Italiano, English o automatica.", "<b>Language</b>: Italiano, English or automatic.")}</li>
<li>{t("<b>Ore decimali</b> come in busta paga.", "<b>Decimal hours</b> like on a payslip.")}</li>
<li>{t("<b>Festività nazionali</b>: Italia, oppure nessuna se lavori all'estero; <b>santo patrono</b> (giorno/mese).", "<b>Public holidays</b>: Italy, or none if you work abroad; a <b>local holiday</b> (day/month).")}</li>
<li>{t("<b>Valuta</b> per la stima: €, CHF, £, $.", "<b>Currency</b> for the estimate: €, CHF, £, $.")}</li>
<li>{t("<b>Testo più grande</b>, tema scuro/chiaro, colore e nome dell'app.", "<b>Larger text</b>, dark/light theme, colour and app name.")}</li></ul>"""),
      ("backup", t("Dati, backup e sicurezza", "Data, backup and safety"), f"""
<p>{t("Le timbrature restano <b>solo sul tuo telefono</b>: nessuno le vede. Per non perderle:", "Your punches stay <b>only on your phone</b>: nobody else sees them. To never lose them:")}</p>
<ul><li>{t("Fai ogni tanto un <b>Backup</b> e salvalo in File → iCloud Drive (l'app te lo ricorda ogni settimana). Con <b>Ripristina</b> lo rimetti su un telefono nuovo.", "Make a <b>Backup</b> now and then and save it in Files → iCloud Drive (the app reminds you every week). <b>Restore</b> puts it back on a new phone.")}</li>
<li>{t("L'app tiene da sola una <b>copia automatica</b> al giorno (le ultime 3) e salva i dati prima di ogni ripristino: le trovi in <b>Backup</b>.", "The app keeps an <b>automatic copy</b> each day (the last 3) and saves your data before any restore: you find them in <b>Backup</b>.")}</li>
<li><b>{t("Non cancellare l'icona dalla Home: su iPhone cancella anche tutte le ore che non sono in un backup.", "Do not delete the Home Screen icon: on iPhone it also deletes every hour that is not in a backup.")}</b></li>
<li>{t("Anche ogni <b>Excel esportato</b> contiene le ore del suo mese: in Backup → <b>Ripristina da backup o da Excel</b> scegli uno o più Excel e le ore mancanti tornano nell'app.", "Every <b>exported Excel file</b> also contains its month's hours: in Backup → <b>Restore from backup or Excel</b> pick one or more Excel files and the missing hours come back.")}</li>
<li>{t("Gli aggiornamenti non toccano mai i dati.", "Updates never touch your data.")}</li></ul>"""),
      ("more", t("Altre cose utili", "Other useful things"), f"""
<ul><li>{t("<b>Funziona senza internet</b>, anche in cantiere senza campo.", "<b>Works without internet</b>, even on a site with no signal.")}</li>
<li>{t("<b>Aggiornamenti</b>: quando esce una versione nuova compare in alto un avviso con il pulsante Aggiorna.", "<b>Updates</b>: when a new version comes out a banner with an Update button appears at the top.")}</li>

<li>{t("<b>Arrotondamento</b>: se l'azienda arrotonda le timbrature (5, 10, 15 o 30 minuti), attivalo in Impostazioni.", "<b>Rounding</b>: if your company rounds punches (5, 10, 15 or 30 minutes), turn it on in Settings.")}</li></ul>"""),
      ("faq", t("Domande frequenti", "Frequently asked questions"), f"""
<h3>{t("Ho timbrato per sbaglio.", "I punched by mistake.")}</h3><p>{t("Tocca <b>Annulla</b> accanto alla conferma, sotto il pulsante (resta 8 secondi). Dopo, apri il giorno nello storico e usa Modifica → Elimina.", "Tap <b>Undo</b> next to the confirmation, under the button (it stays 8 seconds). Later, open the day in the history and use Edit → Delete.")}</p>
<h3>{t("Le ore non tornano con la busta paga.", "The hours don't match my payslip.")}</h3><p>{t("Controlla in Impostazioni le ore di ogni giorno e l'arrotondamento, e che le assenze siano segnate. Esporta il mese in Excel per vedere giorno per giorno.", "Check the hours for each day and the rounding in Settings, and that absences are recorded. Export the month to Excel to see it day by day.")}</p>
<h3>{t("Cambio telefono.", "I'm changing phone.")}</h3><p>{t("Sul vecchio: Backup → Salva backup (in iCloud Drive). Sul nuovo: installa l'app, Backup → Ripristina da backup.", "On the old one: Backup → Save backup (to iCloud Drive). On the new one: install the app, Backup → Restore from backup.")}</p>
<h3>{t("La stima della paga è quella vera?", "Is the pay estimate exact?")}</h3><p>{t("No, è indicativa: la busta paga include tasse, contributi e altre voci.", "No, it is only an estimate: the payslip includes taxes, contributions and other items.")}</p>"""),
    ]
    other = ("manual.html", "English") if it else ("manuale.html", "Italiano")
    vid = f"guide/video-{L}.mp4"
    return f"""<!DOCTYPE html><html lang="{L}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'self'; style-src 'unsafe-inline'; img-src 'self' https://teo07thenewgameplayer-prog.github.io; media-src 'self' https://teo07thenewgameplayer-prog.github.io; script-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'"><meta name="referrer" content="no-referrer">
<title>{t("Timbrature – Manuale", "Timbrature – User manual")}</title><meta name="description" content="{t("Manuale e video guida dell'app Timbrature.", "Manual and video guide for the Timbrature app.")}">
<style>{CSS}</style></head><body><div class="wrap">
<div class="back"><a href="./">{t("← Torna all'app", "← Back to the app")}</a></div>
<header><a class="lang" href="{other[0]}" hreflang="{'en' if it else 'it'}">{other[1]}</a><h1>Timbrature</h1><p>{t("Manuale d'uso e video guida", "User manual and video guide")}</p></header>
<p class="install"><a class="btn" href="{APP}">{t("Installa l'app", "Install the app")}</a></p>
<div class="tip warn install">{t("Se l'app è già installata, aprila sempre dall'<b>icona sulla schermata Home</b>. Aperta da qui, nel browser, è vuota: le tue ore sono solo nell'app sulla Home e non vengono cancellate.", "If the app is already installed, always open it from the <b>Home Screen icon</b>. Opened from here in the browser it is empty: your hours are only in the Home Screen app and are not deleted.")}</div>
<h2 id="video" style="border:0;margin-top:1em">{t("Video guida (1 minuto e mezzo)", "Video guide (90 seconds)")}</h2>
<video controls playsinline preload="metadata" poster="{APP}guide/{L}-01.jpg"><source src="{APP}{vid}" type="video/mp4"></video>
<p style="text-align:center;margin-top:0"><a href="{APP}{vid}">{t("Il video non parte? Aprilo da qui", "Video not playing? Open it here")}</a></p>
<nav class="toc" aria-label="{t("Indice", "Contents")}"><b>{t("Indice", "Contents")}</b><ol>{''.join(f'<li><a href="#{i}">{h}</a></li>' for i,h,_ in secs)}</ol></nav>
{''.join(f'<h2 id="{i}">{h}</h2>{b}' for i,h,b in secs)}
<footer>{t("Timbrature è gratuita, senza pubblicità e senza account. I dati restano sul telefono.", "Timbrature is free, with no ads and no account. Your data stays on your phone.")} · <a href="https://github.com/teo07thenewgameplayer-prog/timbrature">GitHub</a></footer>
</div></body></html>"""
open("/home/claude/timbrature/manuale.html", "w").write(page("it"))
open("/home/claude/timbrature/manual.html", "w").write(page("en"))
print("ok")
