# Sicurezza: testi pericolosi (XSS) in note/cantiere/nome, backup manomessi, niente richieste verso altri siti, CSP, iframe
from helpers import *
from playwright.sync_api import sync_playwright
import io, base64, json, os, re, tempfile
PAY = '"><img src=x onerror="window.__xss=1">\'<svg onload=window.__xss=2><script>window.__xss=3</script>'
OPEN = "()=>document.querySelectorAll('#sheet details').forEach(d=>d.open=true)"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = page(b, start="2026-11-26T10:00:00")
    ext = []; pg.on("request", lambda r: ext.append(r.url) if not r.url.startswith(("file:", "data:", "blob:", "about:")) else None)
    d = {"2026-11-24": {"p": [shift("2026-11-24", "08:00", "16:00")], "n": PAY, "s": PAY[:60], "car": True, "km": 10},
         "2026-11-25": {"p": [], "t": "ferie", "h": 8, "n": PAY}}
    seed(pg, d, {"target": 8, "week": [8,8,8,8,8,0,0], "name": PAY[:40], "person": PAY[:60], "pay": 10})
    pg.click("[data-toggle='2026-11-24']"); pg.wait_for_timeout(30)
    for sel in ["[data-note='2026-11-24']", "[data-site='2026-11-24']", "#settingsBtn", "#exportBtn", "#yearBtn", "#backupBtn", "#infoBtn"]:
        pg.click(sel); pg.wait_for_timeout(60); pg.evaluate(OPEN); pg.keyboard.press("Escape"); pg.wait_for_timeout(30)
    pg.evaluate("()=>{window.print=()=>{}}"); pg.click("#exportBtn"); pg.click("#xPrint"); pg.clock.run_for(500)
    pg.evaluate("()=>{window.__f=null;navigator.canShare=()=>true;navigator.share=async o=>{window.__f=o.files[0].name}}")
    pg.click("#exportBtn"); pg.click("#xXlsx"); pg.wait_for_timeout(200); pg.keyboard.press("Escape")
    check("XSS: testi con codice in note, cantiere, nome e PDF non vengono mai eseguiti", pg.evaluate("window.__xss") is None)
    check("XSS: nessun elemento <img>/<svg>/<script> creato dai dati", pg.evaluate("document.querySelectorAll('img[src=x],svg[onload],#history script,#printArea script').length") == 0)
    check("il testo resta leggibile così com'è (escape)", "<img" in pg.inner_text("#history") or "&quot;" not in pg.inner_text("#history"))
    check("nessuna richiesta verso altri siti (privacy)", not ext, ext[:3])
    csp = pg.evaluate("document.querySelector('meta[http-equiv=Content-Security-Policy]')?.content || ''")
    check("CSP presente: niente plugin, niente invii a siti esterni", "object-src 'none'" in csp and "connect-src 'self'" in csp and "form-action 'none'" in csp)
    check("nessun errore JS", not pg._errs, pg._errs)
    # backup manomesso: chiavi strane, __proto__, campi enormi, tipi sbagliati
    evil = {"app": "timbrature", "v": 1, "days": {"__proto__": {"polluted": 1}, "constructor": {"p": []}, "2026-11-20": {"p": [{"i": "x"}, {"i": 1, "o": "y"}], "n": 12, "s": {"a": 1}, "t": "hack", "h": 999},
             "2026-11-21": {"p": [{"i": ms("2026-11-21T08:00:00"), "o": ms("2026-11-21T16:00:00")}], "n": "x" * 5000, "s": PAY}, "<script>": {"p": []}},
            "settings": {"__proto__": {"polluted": 2}, "color": "red;background:url(http://evil)", "theme": "<b>", "lang": "xx", "week": ["a"], "pay": 1e9, "name": PAY, "cur": "BTC", "patron": "99-99"}}
    f = os.path.join(tempfile.mkdtemp(), "evil.json"); open(f, "w").write(json.dumps(evil))
    pg.click("#backupBtn"); pg.wait_for_timeout(50); pg.set_input_files("#bFile", f); pg.wait_for_timeout(100)
    pg.click("#bOk"); pg.wait_for_timeout(100)
    dd = data(pg)
    check("backup manomesso: tenuti solo i giorni validi", sorted(dd["days"]) == ["2026-11-21"], sorted(dd["days"]))
    check("backup manomesso: nota tagliata e campi strani scartati", len(dd["days"]["2026-11-21"].get("n", "")) <= 300)
    check("backup manomesso: impostazioni pericolose ignorate", dd["settings"].get("color") != evil["settings"]["color"] and dd["settings"].get("cur") != "BTC" and dd["settings"].get("pay") != 1e9 and dd["settings"].get("lang") != "xx")
    check("niente 'prototype pollution'", pg.evaluate("({}).polluted === undefined && Object.prototype.polluted === undefined"))
    check("XSS dopo il ripristino: niente eseguito", pg.evaluate("window.__xss") is None)
    # dati locali manomessi direttamente
    pg.evaluate("v=>localStorage.setItem('timbrature.v1', v)", json.dumps(evil)); pg.reload(); pg.clock.run_for(16000)
    check("dati locali manomessi: l'app si apre e non esegue niente", pg.locator("#punchBtn").count() == 1 and pg.evaluate("window.__xss") is None)
    check("nessun errore JS (dati manomessi)", not pg._errs, pg._errs)
    pg.close()
    # dentro un iframe di un altro sito: l'app non si mostra
    pg = b.new_page(); fr = os.path.join(tempfile.mkdtemp(), "frame.html")
    open(fr, "w").write(f'<iframe src="{URL}" width="390" height="600"></iframe>')
    pg.goto("file://" + fr); pg.wait_for_timeout(600)
    fram = pg.frames[1]
    check("dentro un iframe l'app non si apre (anti clickjacking)", fram.locator("#punchBtn").count() == 0)
    pg.close()
    # file del sito: nessun segreto o chiave nel codice pubblicato
    root = os.path.dirname(URL[7:])
    bad = []
    for fn in ["index.html", "sw.js", "manifest.webmanifest", "version.json", "manuale.html", "manual.html", "README.md"]:
        txt = open(os.path.join(root, fn), encoding="utf-8").read()
        for pat in [r"gh[pousr]_[A-Za-z0-9]{20,}", r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY", r"(?i)api[_-]?key\s*[:=]\s*['\"][A-Za-z0-9]{12,}", r"(?i)password\s*[:=]\s*['\"][^'\"]{4,}"]:
            if re.search(pat, txt): bad.append((fn, pat))
    check("nessun segreto (token, chiavi, password) nei file pubblicati", not bad, bad)
    b.close()
summary()
