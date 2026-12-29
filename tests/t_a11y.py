# Salvataggio fallito, accessibilità, schermi, contrasti, testo grande
from helpers import *
from playwright.sync_api import sync_playwright
W = ["2026-11-16","2026-11-17","2026-11-18","2026-11-19","2026-11-20","2026-11-23","2026-11-24","2026-11-25"]
DAYS = {d: {"p": [shift(d, "07:30", "12:00"), shift(d, "13:00", "17:10")]} for d in W}
DAYS["2026-11-26"] = {"p": [shift("2026-11-26", "07:45", None)]}
def lum(c):
    f = lambda v: v/12.92 if v <= 0.03928 else ((v+0.055)/1.055)**2.4
    r, g, b = [f(x/255) for x in c]; return 0.2126*r + 0.7152*g + 0.0722*b
def cr(a, b): x, y = sorted([lum(a), lum(b)], reverse=True); return (x+0.05)/(y+0.05)
CONTRAST_JS = """()=>{const out=[];const P=s=>s.match(/[\\d.]+/g).slice(0,4).map(Number);
 const bg=el=>{while(el){const c=getComputedStyle(el).backgroundColor;const v=P(c);if(v.length<4||v[3]>0.5)return v.slice(0,3);el=el.parentElement}return [255,255,255]};
 for(const el of document.querySelectorAll('body *')){if(![...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim().replace(/[\\u{1F000}-\\u{1FFFF}\\u2600-\\u27BF\\uFE0F]/gu,'').trim()))continue;
  const r=el.getBoundingClientRect();if(!r.width||el.closest('[hidden]')||el.closest('.veil:not(.show)')||el.closest('.toast:not(.show)')||el.closest('[disabled]'))continue;
  const cs=getComputedStyle(el);const fs=parseFloat(cs.fontSize),bold=+cs.fontWeight>=700;
  out.push([el.textContent.trim().slice(0,30),P(cs.color).slice(0,3),bg(el),fs>=24||(bold&&fs>=18.66),+cs.opacity])}return out}"""
with sync_playwright() as p:
    b = p.chromium.launch()
    # --- salvataggio fallito ---
    pg = page(b, start="2026-11-26T07:30:00"); seed(pg, {})
    pg.evaluate("()=>{Storage.prototype._set=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='timbrature.v1')throw new Error('QuotaExceeded');return this._set(k,v)}}")
    tap(pg)
    check("salvataggio fallito: avviso rosso", pg.is_visible("#saveErr") and "NON salvata" in pg.inner_text("#saveErr"))
    check("salvataggio fallito: nessuna conferma e nessun turno", not pg.is_visible("#confirm") and "in sospeso" in pg.inner_text("#statusTxt") and not pg.is_visible("#saveRetry") and not pg.evaluate("document.getElementById('toast').classList.contains('show')"))
    pg.evaluate("()=>{Storage.prototype.setItem=Storage.prototype._set}")
    pg.click("#punchBtn"); pg.wait_for_timeout(30)
    check("Riprova: avviso sparisce quando si può salvare", not pg.is_visible("#saveErr"))
    pg.evaluate("()=>{Storage.prototype._set=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='timbrature.v1')throw new Error('Q');return this._set(k,v)}}")
    pg.click("#addBtn"); pg.fill("#fDate", "2026-11-25"); pg.fill("#fIn", "08:00"); pg.fill("#fOut", "16:00"); pg.fill("#fPs", ""); pg.fill("#fPe", ""); pg.click("#fSave"); pg.wait_for_timeout(30)
    check("finestra: errore di salvataggio mostrato, finestra resta aperta", pg.is_visible("#fSave") and "Non salvato" in pg.inner_text("#fErr"))
    pg.evaluate("()=>{Storage.prototype.setItem=Storage.prototype._set}"); pg.keyboard.press("Escape")
    pg.close()
    # --- finestre accessibili ---
    pg = page(b, start="2026-11-26T15:30:00"); seed(pg, DAYS)
    for name, sel in [("Aggiungi", "#addBtn"), ("Impostazioni", "#settingsBtn"), ("Esporta", "#exportBtn"), ("Backup", "#backupBtn"), ("Info", "#infoBtn")]:
        pg.focus(sel); pg.keyboard.press("Enter"); pg.wait_for_timeout(80)
        inside = pg.evaluate("document.getElementById('sheet').contains(document.activeElement)")
        role = pg.get_attribute("#sheet", "role"); lab = pg.evaluate("document.getElementById(document.getElementById('sheet').getAttribute('aria-labelledby'))?.textContent||''")
        out = 0
        for _ in range(25):
            pg.keyboard.press("Tab")
            if not pg.evaluate("document.getElementById('sheet').contains(document.activeElement)"): out += 1
        unl = pg.evaluate("[...document.querySelectorAll('#sheet input:not([type=file]), #sheet textarea')].filter(i=>!i.labels.length&&!i.getAttribute('aria-label')).length")
        pg.keyboard.press("Escape"); pg.wait_for_timeout(50)
        closed = not pg.evaluate("document.getElementById('veil').classList.contains('show')")
        back = pg.evaluate(f"document.activeElement===document.querySelector('{sel}')")
        check(f"{name}: dialog con titolo, focus dentro, intrappolato, campi etichettati, Esc chiude, focus torna", role == "dialog" and lab and inside and out == 0 and unl == 0 and closed and back, (role, lab[:20], inside, out, unl, closed, back))
    pg.click("#settingsBtn")
    pr = pg.evaluate("[...document.querySelectorAll('#sheet .seg button, #sheet .sw')].every(b=>b.getAttribute('aria-pressed')!==null)")
    names = pg.evaluate("[...document.querySelectorAll('#sheet .sw')].map(b=>b.getAttribute('aria-label'))")
    check("segmenti e colori con stato premuto e nomi diversi", pr and len(set(names)) == 6, names)
    pg.click("#sCancel")
    hdr = pg.evaluate("document.querySelector('[data-toggle]').tagName"); 
    check("giorni dello storico sono pulsanti con aria-expanded", hdr == "BUTTON" and pg.get_attribute("[data-toggle]", "aria-expanded") in ("true", "false"))
    check("messaggi annunciati (role=status)", pg.get_attribute("#toast", "role") == "status")
    check("struttura: main + barra di avanzamento", pg.evaluate("!!document.querySelector('main') && document.getElementById('todayBarWrap').getAttribute('role')==='progressbar'"))
    check("riduzione movimento nel CSS", "prefers-reduced-motion" in open("../index.html").read())
    # --- bersagli tattili ---
    pg.click("[data-toggle='2026-11-25']")
    small = pg.evaluate("""()=>[...document.querySelectorAll('button,input,label.btn')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('.veil')&&!e.closest('.toast')&&!e.classList.contains('cb')&&(r.height<44||r.width<44)}).map(e=>(e.id||e.className)+' '+Math.round(e.getBoundingClientRect().width)+'x'+Math.round(e.getBoundingClientRect().height))""")
    check("pulsanti della schermata ≥ 44 px", not small, small)
    pg.close()
    # --- schermi piccoli e testo grande ---
    for w, ts in [(320, 0), (320, 2), (390, 2), (375, 1)]:
        pg = page(b, w=w, h=700, start="2026-11-26T15:30:00")
        days = dict(DAYS); seed(pg, days, {"target": 8, "week": [8,8,8,8,8,0,0], "textSize": ts, "pay": 11})
        ov = pg.evaluate("document.documentElement.scrollWidth - innerWidth")
        clipped = pg.evaluate("[...document.querySelectorAll('.stat .v, #payTot, .tool')].filter(e=>{const r=e.getBoundingClientRect();return r.right>innerWidth+1}).map(e=>e.id||e.className)")
        fs = pg.evaluate("parseFloat(getComputedStyle(document.querySelector('.row .t')||document.querySelector('#statusTxt')).fontSize)")
        check(f"{w}px testo {['normale','grande','molto grande'][ts]}: niente fuori schermo", ov <= 0 and not clipped, (ov, clipped, fs))
        pg.close()
    pg = page(b, w=390, start="2026-11-26T15:30:00"); seed(pg, DAYS, {"target": 8, "week": [8,8,8,8,8,0,0], "textSize": 2})
    check("testo molto grande ingrandisce davvero (stato ≥ 19px)", pg.evaluate("parseFloat(getComputedStyle(document.getElementById('statusTxt')).fontSize)") >= 19.5)
    pg.close()
    # --- contrasti: tutti i colori, entrambi i temi ---
    worst = []
    for theme in ["dark", "light"]:
        for color in ["#5b8cff", "#2fbf71", "#9b6bff", "#ff8a3d", "#ff5c8a", "#22b8cf"]:
            pg = page(b, start="2026-11-26T15:30:00")
            seed(pg, DAYS, {"target": 8, "week": [8,8,8,8,8,0,0], "theme": theme, "color": color, "pay": 11})
            pg.evaluate("localStorage.setItem('timbrature.backup','1')"); pg.reload(); pg.clock.run_for(16000)
            for t, c, bgc, large, op in pg.evaluate(CONTRAST_JS):
                need = 3 if large else 4.5
                r = cr(tuple(c), tuple(bgc))
                if r < need: worst.append((theme, color, t, round(r, 2)))
            pg.close()
    check("contrasto testi ≥ 4,5 (≥ 3 per testi grandi) con tutti i colori e temi", not worst, worst[:8])
    b.close()
summary()
