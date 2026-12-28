# Crea le immagini del manuale (guide/<lingua>-NN.jpg) e i video guida (guide/video-<lingua>.mp4)
# Uso: python3 make_guide.py   (serve ffmpeg)
import os, sys, json, subprocess, shutil, textwrap
sys.path.insert(0, os.path.dirname(__file__))
from helpers import URL, VER, T, shift, ms
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.join(os.path.dirname(URL[7:]), "guide")
TMP = "/tmp/guide_build"; shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP); os.makedirs(OUT, exist_ok=True)
W = ["2026-12-01","2026-12-02","2026-12-03","2026-12-04","2026-12-07","2026-12-09","2026-12-10","2026-12-11","2026-12-14","2026-12-15","2026-12-16","2026-12-17","2026-12-18","2026-12-21","2026-12-22","2026-12-23"]
def days():
    d = {k: {"p": [shift(k, "07:30", "12:00"), shift(k, "12:45", "16:20")]} for k in W}
    d["2026-12-04"]["p"][1] = shift("2026-12-04", "12:45", "18:10")
    d["2026-12-11"]["p"][1] = shift("2026-12-11", "12:45", "17:35")
    for k in ["2026-12-01", "2026-12-02", "2026-12-03", "2026-12-21", "2026-12-22"]: d[k]["s"] = "Via Roma 12, Bergamo"
    for k in ["2026-12-14", "2026-12-15", "2026-12-16"]: d[k]["s"] = "Cantiere Ospedale Est"
    d["2026-12-15"]["car"] = True; d["2026-12-15"]["km"] = 36
    d["2026-12-08"] = {"p": [], "t": "festivo", "h": 0} if False else d.get("2026-12-08", {"p": []})
    d["2026-12-24"] = {"p": [], "t": "ferie", "h": 8}
    for m in ["07", "08", "09", "10", "11"]:
        for dd in ["03", "04", "05", "06", "07", "10", "11", "12", "13", "14", "17", "18", "19", "20", "21", "24", "25", "26", "27", "28"]:
            k = f"2026-{m}-{dd}"
            import datetime
            if datetime.date(2026, int(m), int(dd)).weekday() < 5: d[k] = {"p": [shift(k, "07:30", "12:00"), shift(k, "12:45", "16:30" if dd != "12" else "18:00")]}
    d["2026-08-10"] = {"p": [], "t": "ferie", "h": 8}; d["2026-08-11"] = {"p": [], "t": "ferie", "h": 8}
    return {k: v for k, v in d.items() if v.get("p") or v.get("t")}
SET = {"target": 8, "week": [8, 8, 8, 8, 8, 0, 0], "pay": 11.5, "theme": "dark", "kmRate": 0.3}

def shots(L):
    files = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--lang=" + ("it-IT" if L == "it" else "en-GB")])
        def pg_at(t, extra_days=None, sett=None):
            pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="it-IT" if L == "it" else "en-GB", timezone_id="Europe/Rome")
            pg.clock.install(time=T(t)); pg.goto(URL)
            d = days(); d.update(extra_days or {})
            s = dict(SET, lang=L); s.update(sett or {})
            pg.evaluate("([d,s,v])=>{localStorage.setItem('timbrature.v1',JSON.stringify({days:d,settings:s}));localStorage.setItem('timbrature.ver',v);localStorage.setItem('timbrature.safariOk','1');localStorage.setItem('timbrature.backup',String(Date.now()))}", [d, s, VER])
            pg.reload(); pg.clock.run_for(16000); return pg
        def snap(pg, n):
            f = f"{TMP}/{L}-{n}.png"; pg.screenshot(path=f); files[n] = f
        # 01 fuori servizio
        pg = pg_at("2026-12-28T07:12:00"); snap(pg, "01"); pg.close()
        # 02 in servizio
        pg = pg_at("2026-12-28T10:05:00", {"2026-12-28": {"p": [shift("2026-12-28", "07:30", None)]}}); snap(pg, "02")
        # 02b appena timbrato (conferma)
        pg.close()
        pg = pg_at("2026-12-28T07:29:40"); pg.clock.set_system_time(T("2026-12-28T07:30:05")); pg.click("#punchBtn"); pg.clock.run_for(1300); snap(pg, "10"); pg.close()
        # 03 ancora al lavoro
        pg = pg_at("2026-12-28T17:20:00", {"2026-12-28": {"p": [shift("2026-12-28", "07:30", "12:00"), shift("2026-12-28", "12:45", None)]}}); snap(pg, "03"); pg.close()
        # 04 storico
        pg = pg_at("2026-12-28T07:12:00")
        pg.evaluate("()=>{document.getElementById('hStorico').scrollIntoView({block:'start'});window.scrollBy(0,-10)}"); pg.wait_for_timeout(100); snap(pg, "04")
        # 05 aggiungi
        pg.evaluate("()=>window.scrollTo(0,0)"); pg.click("#addBtn"); pg.wait_for_timeout(100)
        pg.fill("#fIn", "07:30"); pg.fill("#fOut", "16:30"); pg.fill("#fPs", "12:00"); pg.fill("#fPe", "13:00"); snap(pg, "05"); pg.keyboard.press("Escape"); pg.wait_for_timeout(50)
        # 06 cantiere
        pg.click("[data-toggle='2026-12-23']"); pg.wait_for_timeout(50); pg.click("[data-site='2026-12-23']"); pg.wait_for_timeout(100); snap(pg, "06"); pg.keyboard.press("Escape"); pg.wait_for_timeout(50)
        # 07 esporta
        pg.click("#exportBtn"); pg.wait_for_timeout(100); pg.click("[data-xm='2026-11']"); pg.wait_for_timeout(80); snap(pg, "07"); pg.keyboard.press("Escape"); pg.wait_for_timeout(50)
        # 08 anno
        pg.click("#yearBtn"); pg.wait_for_timeout(100); snap(pg, "08"); pg.keyboard.press("Escape"); pg.wait_for_timeout(50)
        # 09 impostazioni
        pg.click("#settingsBtn"); pg.wait_for_timeout(100); snap(pg, "09"); pg.keyboard.press("Escape"); pg.wait_for_timeout(50)
        # 11 backup
        pg.click("#backupBtn"); pg.wait_for_timeout(100); snap(pg, "11"); pg.close()
        b.close()
    for n, f in files.items():
        if n in [f"{i:02d}" for i in range(1, 10)]:
            Image.open(f).convert("RGB").save(f"{OUT}/{L}-{n}.jpg", quality=86, optimize=True)
    return files

CAP = {
 "it": [("intro", "Timbrature", "L'app per timbrare e controllare le ore di lavoro"),
        ("01", "Un solo pulsante", "Tocca Timbra entrata quando inizi a lavorare"),
        ("10", "Conferma e Annulla", "Tocco sbagliato? C'è Annulla, anche accanto alla conferma"),
        ("02", "Mentre lavori", "Vedi quanto manca e l'uscita prevista, con la pausa pranzo"),
        ("03", "Hai dimenticato l'uscita?", "L'app se ne accorge e la registri con un tocco"),
        ("04", "Storico e grafico", "Ogni giorno del mese; verde = straordinario"),
        ("05", "Aggiungi a mano", "Un turno dimenticato, anche con la pausa"),
        ("06", "Cantiere del giorno", "Quelli usati di recente si scelgono con un tocco"),
        ("07", "Esporta qualsiasi mese", "In Excel o PDF, per controllare la busta paga"),
        ("08", "Riepilogo dell'anno", "Ore, straordinari, ferie e malattia mese per mese"),
        ("09", "Impostazioni", "Lingua, orario, ore decimali, paga e altro"),
        ("11", "I tuoi dati sono al sicuro", "Restano sul telefono; backup e copie automatiche"),
        ("outro", "Tutto qui!", "Manuale completo: link nelle Info dell'app")],
 "en": [("intro", "Timbrature", "The app to clock in and check your working hours"),
        ("01", "One button", "Tap Clock in when you start work"),
        ("10", "Confirmation and Undo", "Tapped by mistake? Undo is right there"),
        ("02", "While you work", "See what's left and your expected finish, with lunch break"),
        ("03", "Forgot to clock out?", "The app notices and you fix it with one tap"),
        ("04", "History and chart", "Every day of the month; green = overtime"),
        ("05", "Add by hand", "A forgotten shift, with a break too"),
        ("06", "Site of the day", "Recent sites are one tap away"),
        ("07", "Export any month", "To Excel or PDF, to check your payslip"),
        ("08", "Year summary", "Hours, overtime, leave and sick days by month"),
        ("09", "Settings", "Language, schedule, decimal hours, pay and more"),
        ("11", "Your data is safe", "It stays on your phone; backups and automatic copies"),
        ("outro", "That's it!", "Full manual: link in the app's Help")],
}
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def frame(title, sub, shot, path):
    W_, H_ = 1080, 1920
    im = Image.new("RGB", (W_, H_), (15, 17, 21)); dr = ImageDraw.Draw(im)
    ft, fs = ImageFont.truetype(FB, 68), ImageFont.truetype(FR, 40)
    if shot is None:
        logo = Image.open(os.path.join(os.path.dirname(URL[7:]), "icon-512.png")).convert("RGBA").resize((300, 300))
        im.paste(logo, ((W_ - 300) // 2, 560), logo)
        y = 920
        for line in textwrap.wrap(title, 22): w = dr.textlength(line, font=ImageFont.truetype(FB, 96)); dr.text(((W_ - w) / 2, y), line, font=ImageFont.truetype(FB, 96), fill=(242, 244, 248)); y += 120
        for line in textwrap.wrap(sub, 34): w = dr.textlength(line, font=fs); dr.text(((W_ - w) / 2, y + 20), line, font=fs, fill=(170, 178, 195)); y += 56
    else:
        y = 70
        for line in textwrap.wrap(title, 26): w = dr.textlength(line, font=ft); dr.text(((W_ - w) / 2, y), line, font=ft, fill=(242, 244, 248)); y += 84
        for line in textwrap.wrap(sub, 40): w = dr.textlength(line, font=fs); dr.text(((W_ - w) / 2, y + 8), line, font=fs, fill=(170, 178, 195)); y += 52
        top = y + 50
        s = Image.open(shot).convert("RGB"); h = H_ - top - 60; w = int(s.width * h / s.height)
        s = s.resize((w, h), Image.LANCZOS)
        mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w, h), 48, fill=255)
        x = (W_ - w) // 2
        dr.rounded_rectangle((x - 8, top - 8, x + w + 8, top + h + 8), 56, fill=(58, 64, 78))
        im.paste(s, (x, top), mask)
    im.save(path, quality=92)

def video(L, files):
    parts = []
    for i, (n, title, sub) in enumerate(CAP[L]):
        jp = f"{TMP}/{L}-f{i:02d}.jpg"; frame(title, sub, None if n in ("intro", "outro") else files[n], jp)
        dur = 3.6 if n in ("intro", "outro") else 5.2
        out = f"{TMP}/{L}-s{i:02d}.tmp.mp4"
        vf = f"format=yuv420p,loop=-1:1,trim=duration={dur},fade=t=in:st=0:d=0.35,fade=t=out:st={dur - 0.35}:d=0.35"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", jp, "-vf", vf, "-r", "30", "-c:v", "libx264", "-crf", "24", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], check=True)
        os.rename(out, out.replace(".tmp.mp4", ".mp4")); parts.append(out.replace(".tmp.mp4", ".mp4"))
    lst = f"{TMP}/{L}-list.txt"; open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
    final = f"{OUT}/video-{L}.tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", final], check=True)
    os.rename(final, f"{OUT}/video-{L}.mp4")

if __name__ == "__main__":
    langs = [a for a in sys.argv[1:] if not a.startswith("--")] or ["it", "en"]
    for L in langs:
        f = shots(L)
        if "--no-video" not in sys.argv: video(L, f)
        print(L, "ok")
