# Calorie & Nutrition Tracker

A fast, offline, self-contained calorie, macro and weight tracker built as an installable web app (PWA). One HTML file, no frameworks, no CDNs, no accounts, no API keys. Your data never leaves your device.

**Live app:** https://blackelixer.github.io/calorie-tracker/

Designed for glanceable, low-tap use on a phone (including night shifts) and tuned for iPhone Duo / iOS Safari: safe-area insets, 16px+ inputs (no auto-zoom), add-to-home-screen meta tags, and a layout that works on both the front screen and the larger inner screen.

## Features

- **Meals** – name, date/time (defaults to now), calories, protein, fat, carbs. Unlimited entries per day. Leave calories blank and it estimates them from the macros (4/9/4).
- **Fast entry** – big numeric-keypad inputs, a **Quick add** card (calories + optional protein), and **Recent meals** for one-tap re-logging with Undo.
- **Dashboard** – today's calories ring plus protein/fat/carb progress bars against your goals; step back through previous days. **7-day** and **30-day** views with daily calorie bar chart, averages per logged day, days at/under goal, and weight change.
- **Weight** – log by date, trend chart (dots plus a smoothed trend line, inline SVG), 30d / 90d / 1y / All ranges, lb or kg.
- **History** – every meal (grouped by day, searchable) and every weight; tap any entry to edit or delete (deletes have Undo).
- **Goals & settings** – daily calorie/protein/fat/carb targets, lb/kg, Dark (default) / Match system / Light theme, and a **"new day starts at"** hour so late-night meals can count toward the previous day.
- **Backup** – export all data to JSON; import with Merge or Replace; erase-all.
- **Installable & offline** – web manifest, icons, service worker.

## Run locally (one command)

```bash
python3 -m http.server 8000
```

Run it inside this folder, then open http://localhost:8000. (Any static file server works. Opening `index.html` directly also works, but the offline/install features need http(s).) To use it on your phone from your computer, open `http://<computer-ip>:8000` on the same Wi-Fi.

## Install on a phone

- **iPhone / iOS Safari:** Share → *Add to Home Screen*.
- **Android / Samsung Internet / Chrome:** menu → *Add to Home screen* / *Install app*.

## How data is stored

Everything lives in your browser's `localStorage` under three keys: `calTrk.meals.v1`, `calTrk.weights.v1`, `calTrk.settings.v1`. Weights are stored in kilograms and converted for display. Nothing is sent anywhere.

## Backup & restore

Settings → **Export JSON** downloads `calorie-tracker-YYYY-MM-DD.json`. **Import JSON** lets you *Merge* (adds only entries you don't already have) or *Replace* (wipes first). Back up before clearing browser data and when switching phones or browsers.

## Limitations

- Data is per browser/device – no sync between devices; use export/import to move it. Clearing site data or uninstalling the home-screen app can erase it (iOS may also clear storage for sites unused for a long time) – back up regularly.
- No food database or barcode scanner: you type calories and macros yourself (recent meals help).
- No fiber/sugar/micronutrients; no reminders or notifications.
- The weight trend is a simple exponential moving average, not medical advice.
- The service worker caches the app shell; after an update, a second load may be needed to pick up the new version.

## Files

`index.html` (the whole app) · `sw.js` (offline cache) · `manifest.webmanifest` · `icons/`, `apple-touch-icon.png`, `favicon-32.png`.
