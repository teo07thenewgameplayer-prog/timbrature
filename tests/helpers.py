import json, datetime as dt, os
from zoneinfo import ZoneInfo
R = ZoneInfo("Europe/Rome")
URL = "file://" + os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "index.html"))
import re as _re
VER = _re.search(r'APP_VERSION = "([\d.]+)"', open(URL[7:]).read()).group(1)
res = []
def check(n, c, i=""):
    res.append(bool(c)); print(("OK  " if c else "BUG ") + n + (("  -> " + str(i)) if i != "" else ""))
def summary(): print(f"{sum(res)}/{len(res)} ok"); return all(res)
def T(s): return dt.datetime.fromisoformat(s).replace(tzinfo=R)
def page(b, w=390, h=844, start="2026-11-26T08:00:00", theme=None, **kw):
    pg = b.new_page(viewport={"width": w, "height": h}, locale="it-IT", timezone_id="Europe/Rome", **kw)
    pg._errs = []; pg.on("pageerror", lambda e: pg._errs.append(str(e)))
    pg.clock.install(time=T(start)); pg.goto(URL)
    pg.evaluate("v=>localStorage.setItem('timbrature.ver',v)", VER)
    return pg
def seed(pg, days, settings=None):
    pg.evaluate("([d,s,v])=>{localStorage.setItem('timbrature.v1',JSON.stringify({days:d,settings:s}));localStorage.setItem('timbrature.ver',v)}",
                [days, settings or {"target": 8, "week": [8,8,8,8,8,0,0], "theme": "dark"}, VER])
    pg.reload(); pg.clock.run_for(16000)
def ms(s): return int(T(s).timestamp()*1000)
def shift(d, a, o): return {"i": ms(f"{d}T{a}:00"), "o": ms(f"{d}T{o}:00") if o else None}
def data(pg): return json.loads(pg.evaluate("localStorage.getItem('timbrature.v1')") or '{"days":{}}')
def at(pg, s): pg.clock.set_system_time(T(s)); pg.clock.run_for(16000)
def tap(pg): pg.click("#punchBtn"); pg.wait_for_timeout(30)
def hm(t): return dt.datetime.fromtimestamp(t/1000, R).strftime("%H:%M")

# NBSP: l'app usa spazi che non vanno a capo nelle durate ("8h 00m"); nei test valgono come spazi normali
try:
    from playwright.sync_api._generated import Page as _P, Locator as _L, Frame as _F
    for _cls in (_P, _F):
        _o = _cls.inner_text
        _cls.inner_text = (lambda o: lambda self, *a, **k: o(self, *a, **k).replace("\u00a0", " "))(_o)
    _o2 = _L.inner_text
    _L.inner_text = lambda self, *a, **k: _o2(self, *a, **k).replace("\u00a0", " ")
    _o3 = _P.evaluate
    _P.evaluate = lambda self, *a, **k: (lambda r: r.replace("\u00a0", " ") if isinstance(r, str) else r)(_o3(self, *a, **k))
except Exception:
    pass  # NBSP
