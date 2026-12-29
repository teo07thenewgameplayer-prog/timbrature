# App aperta da raw.githack.com: avviso per spostare i dati con il backup (i dati restano dove sono)
from helpers import *
from playwright.sync_api import sync_playwright
import os
ROOT = os.path.dirname(URL[7:])
with sync_playwright() as p:
    b = p.chromium.launch()
    for host, show in [("raw.githack.com", True), ("teo07thenewgameplayer-prog.github.io", False)]:
        ctx = b.new_context(viewport={"width": 390, "height": 844}, locale="it-IT", service_workers="block")
        ctx.route(f"https://{host}/**", lambda r: r.fulfill(path=os.path.join(ROOT, "index.html" if r.request.url.endswith("/") or "index" in r.request.url else r.request.url.split("/")[-1].split("?")[0]), headers={"content-type": "text/html" if r.request.url.endswith(("/", ".html")) else "application/json"}))
        pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        url = f"https://{host}/teo07thenewgameplayer-prog/timbrature/main/index.html" if "githack" in host else f"https://{host}/timbrature/"
        pg.goto(url); pg.evaluate("localStorage.setItem('timbrature.v1', JSON.stringify({days:{'2026-11-20':{p:[{i:1795680000000,o:1795708800000}]}},settings:{target:8}}))"); pg.reload(); pg.wait_for_timeout(400)
        check(f"{host}: avviso di spostamento {'visibile' if show else 'nascosto'}", pg.is_visible("#moveCard") == show)
        if show:
            check("link all'indirizzo ufficiale in una nuova finestra", pg.get_attribute("#moveGo", "href").startswith("https://teo07thenewgameplayer-prog.github.io/timbrature") and pg.get_attribute("#moveGo", "target") == "_blank")
            pg.evaluate("()=>{window.__f=null;navigator.canShare=()=>true;navigator.share=async o=>{window.__f=o.files[0].name}}")
            pg.click("#moveBk"); pg.wait_for_timeout(200)
            check("Salva backup crea il file", (pg.evaluate("window.__f") or "").startswith("timbrature-backup"))
            check("i dati restano qui (niente viene cancellato)", "2026-11-20" in pg.evaluate("localStorage.getItem('timbrature.v1')"))
        check(f"{host}: nessun errore JS", not errs, errs)
        ctx.close()
    pg = b.new_page(); pg.goto("file://" + os.path.join(ROOT, "manuale.html"))
    check("manuale: video dall'indirizzo ufficiale + link di riserva", "github.io/timbrature/guide/video-it.mp4" in pg.get_attribute("video source", "src") and pg.locator("a[href$='video-it.mp4']").count() == 1)
    check("manuale: spiega che i dati sono nell'icona sulla Home", "icona sulla schermata Home" in pg.inner_text("body"))
    b.close()
summary()
