# Manuali, video, manifest e service worker: link validi e il manuale non prende mai il posto dell'app offline
from helpers import *
from playwright.sync_api import sync_playwright
import subprocess, time, os, re, shutil
ROOT = os.path.dirname(URL[7:])
with sync_playwright() as p:
    b = p.chromium.launch()
    srv = "/tmp/srvp/timbrature"; shutil.rmtree("/tmp/srvp", ignore_errors=True); shutil.copytree(ROOT, srv, ignore=shutil.ignore_patterns("tests", ".git"))
    proc = subprocess.Popen(["python3", "-m", "http.server", "8772"], cwd="/tmp/srvp", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        for f, lang in [("manuale.html", "it"), ("manual.html", "en")]:
            pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            bad = []; pg.on("response", lambda r: bad.append(r.url) if r.status >= 400 else None)
            # il manuale prende video e immagini dall'indirizzo ufficiale: qui li serve la copia locale
            pg.route("https://teo07thenewgameplayer-prog.github.io/timbrature/**", lambda r: r.fulfill(path=os.path.join(srv, r.request.url.split("/timbrature/")[1].split("?")[0])))
            pg.goto(f"http://localhost:8772/timbrature/{f}"); pg.wait_for_load_state("networkidle")
            imgs = pg.evaluate("Promise.all([...document.images].map(i=>fetch(i.src).then(r=>[i.src,r.ok&&r.headers.get('content-type').startsWith('image')])))")
            check(f"{f}: tutte le immagini esistono ({len(imgs)})", imgs and all(ok for _, ok in imgs), [s for s, ok in imgs if not ok])
            vd = pg.evaluate("(async()=>{const v=document.querySelector('video');await new Promise(r=>{if(v.readyState>=1)r();v.onloadedmetadata=r;v.onerror=r;setTimeout(r,4000)});return v.duration})()")
            check(f"{f}: video presente ({vd}s)", isinstance(vd, (int, float)) and vd == vd and vd > 30)
            check(f"{f}: niente errori o file mancanti", not errs and not bad, errs + bad)
            check(f"{f}: lingua giusta e link all'altra lingua", pg.evaluate("document.documentElement.lang") == lang and pg.locator("a.lang").count() == 1)
            check(f"{f}: niente scorrimento orizzontale", not pg.evaluate("document.documentElement.scrollWidth > innerWidth"))
            css = pg.evaluate("[...document.styleSheets].flatMap(s=>[...s.cssRules]).map(r=>r.cssText).join(' ')")
            check(f"{f}: nell'app installata c'è '← Torna all'app' (e nel browser no)", "display-mode: standalone" in css and pg.get_attribute(".back a", "href") == "./" and not pg.is_visible(".back a"))
            pg.close()
        # manifest valido
        ctx = b.new_context(viewport={"width": 390, "height": 844}, locale="it-IT"); pg = ctx.new_page()
        pg.goto("http://localhost:8772/timbrature/"); pg.wait_for_timeout(1500); pg.reload(); pg.wait_for_timeout(800)
        mf = pg.evaluate("fetch('manifest.webmanifest').then(r=>r.json())")
        check("manifest con icone esistenti", all(pg.evaluate(f"fetch('{i['src']}').then(r=>r.ok)") for i in mf["icons"]))
        # visita al manuale, poi offline: l'indirizzo dell'app deve aprire l'APP, non il manuale
        pg.goto("http://localhost:8772/timbrature/manuale.html"); pg.wait_for_timeout(500)
        ctx.set_offline(True); pg.goto("http://localhost:8772/timbrature/"); pg.wait_for_timeout(800)
        check("offline dopo il manuale si apre l'app", pg.locator("#punchBtn").count() == 1)
        ctx.close()
    finally:
        proc.terminate()
    # link al manuale dalle Info
    pg = page(b); seed(pg, {}); pg.click("#infoBtn"); pg.wait_for_timeout(50)
    check("Info: link al manuale", pg.get_attribute(".info a[href='manuale.html']", "target") == "_blank")
    pg.close(); b.close()
summary()
