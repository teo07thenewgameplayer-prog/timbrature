# Timbrature – personal time clock

**Clock in and out with one tap, count your daily hours and overtime, and check them against your payslip.**
Free, no ads, no account. Your data stays on your phone. Available in **English** and **Italian**.

### ▶ [Open the app](https://teo07thenewgameplayer-prog.github.io/timbrature/)

📖 [User manual and video guide (English)](https://teo07thenewgameplayer-prog.github.io/timbrature/manual.html) · [Manuale e video guida (Italiano)](https://teo07thenewgameplayer-prog.github.io/timbrature/manuale.html)

🎬 Videos: [English](https://teo07thenewgameplayer-prog.github.io/timbrature/guide/video-en.mp4) · [Italiano](https://teo07thenewgameplayer-prog.github.io/timbrature/guide/video-it.mp4)

<p align="center">
  <img src="guide/en-01.jpg" width="230" alt="Clock-in screen">
  <img src="guide/en-04.jpg" width="230" alt="History with monthly chart">
  <img src="guide/en-07.jpg" width="230" alt="Export any month to Excel">
</p>

## Install it on your phone (download)

Timbrature is a web app: you install it from the link above, with no App Store.

- **iPhone:** open the link in **Safari** → tap **Share** → **Add to Home Screen** → **Add**. Always open it from the new icon.
- **Android:** open the link in **Chrome** → menu **⋮** → **Install app**.

It works **offline** after the first visit, and updates itself: when a new version is out, a banner with an **Update** button appears.

## Features

- **One big button** to clock in and out, with a one-minute confirmation and **Undo** for accidental taps.
- **Lunch breaks**: clock out and back in, the hours add up on the same day.
- **Overtime and balance** against your weekly schedule (different hours per day, rest days, public holidays).
- **"Still at work?"** reminder based on when you usually leave, and a warning for forgotten clock-outs.
- **Expected finish time**, including your usual lunch break.
- **History** with a monthly chart; edit, delete or add shifts by hand (with breaks).
- **Holiday, sick leave, time off** for single days or whole periods.
- **Site** of the day and **own car** with km and refund.
- **Export any month to Excel** (.xlsx, three sheets: punches, days, totals) or **print / save as PDF**.
- **Year summary** month by month, also as Excel.
- **Gross pay estimate** with overtime, night and Sunday/holiday premiums.
- **Decimal hours** (8.50) like on payslips, rounding like a company badge, currency (€, CHF, £, $), Italian holidays on/off, local holiday.
- **Your data is safe**: stored only on the phone, monthly backup reminder (save to iCloud Drive / Files), automatic daily safety copies (last 3) and a copy before every restore. Updates never touch your data.
- Dark/light theme, large text, VoiceOver support.

## Privacy

There is no server and no tracking. Everything is saved in the browser storage of your phone. Only you can see it.

## For developers

A single `index.html` (no build step), a small service worker (`sw.js`) for offline use and `version.json` for update checks. Automated tests (Python + Playwright) are in [`tests/`](tests):

```bash
pip install playwright openpyxl && playwright install chromium
cd tests && for f in t_*.py; do python3 "$f"; done
```

---

### In italiano

App per **timbrare entrata e uscita**, contare ore e straordinari e controllarli con la busta paga. Gratis, senza pubblicità e senza account; i dati restano sul telefono.
**Installazione su iPhone:** apri [il link](https://teo07thenewgameplayer-prog.github.io/timbrature/) con Safari → Condividi → **Aggiungi alla schermata Home**. Tutte le istruzioni nel [manuale](https://teo07thenewgameplayer-prog.github.io/timbrature/manuale.html).
