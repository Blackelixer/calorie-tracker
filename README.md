# Calorie & Nutrition Tracker

A fast, offline, self-contained calorie, macro and weight tracker built as an installable web app (PWA). One HTML file, no frameworks, no CDNs, no accounts, no API keys. Your data never leaves your device.

**Live app:** https://blackelixer.github.io/calorie-tracker/

Designed for glanceable, low-tap use on a phone (including night shifts) and tuned for iPhone Duo / iOS Safari: safe-area insets, 16px+ inputs (no auto-zoom), add-to-home-screen meta tags, and a layout that works on both the front screen and the larger inner screen.

## Features

- **Meals** – name, date/time (defaults to now), calories, protein, fat, carbs. Unlimited entries per day. Leave calories blank and it estimates them from the macros (4/9/4).
- **Food search (offline)** – type in the Add tab to search ~5,000 common foods from the USDA FoodData Central SR Legacy database. Works with no signal. Typo-tolerant ("bannana", "chiken brest"), plural-aware, common foods first. Pick a food, choose a portion ("1 large", "1 cup", "1 slice"), grams or ounces, set the amount, and calories/protein/fat/carbs fill in. **Log it now** saves in one tap, or **Edit first** drops the numbers into the meal form so you can adjust them.
- **Camera barcode scanning** – tap the camera button next to the search box or the barcode field. A full-screen view opens with the rear camera, a guide box, a flashlight toggle (only if the device reports torch support) and Cancel / *Type the number instead*. Hold the barcode roughly inside the guide; it reads EAN-13, UPC-A, UPC-E and EAN-8 (also when rotated). After the same code is read twice in a row it vibrates (where supported; iOS Safari has no vibration API), closes the camera and runs the normal Open Food Facts barcode lookup. If a scanned UPC-E code isn't found, the lookup also tries its expanded UPC-A / EAN-13 form. The camera is always stopped when the scanner closes, including when the app goes to the background. If camera permission is denied, no camera exists, the page isn't on HTTPS, or the reader can't load, a plain message appears and the barcode field is focused so you can type the number. The decoder (`vendor/`, about 1 MB) is fetched only when the scanner is first opened and is cached by the service worker, so scanning also works offline afterwards (the product lookup itself still needs a connection).
- **Packaged and brand foods (online)** – when you have a connection, the same search box also queries Open Food Facts (text search), shows the brand, and supports per-100 g and per-serving values. There's also a **barcode field**: type the number printed under the barcode and it looks the product up. You can also scan it with the camera (see above). No signal, a slow response, an overloaded server or a product with no nutrition data all show a friendly message and never block the offline results.
- **Workouts** – log a workout name, date/time, optional duration and the calories burned (you type them in). Recent workouts re-log in one tap. An optional list of 20 common activities with rough MET values estimates calories from your duration and latest logged weight (or an assumed 75 kg / 165 lb if you haven't logged one); the number is always editable and is never forced.
- **Net calories** – the Today ring and goal use **net = eaten − burned**; eaten and burned are shown separately next to it. 7/30-day views show average eaten, burned and net, and the chart plots net per day.
- **Fast entry** – big numeric-keypad inputs, a **Quick add** card (calories + optional protein), and **Recent meals** for one-tap re-logging with Undo.
- **Dashboard** – today's calories ring plus protein/fat/carb progress bars against your goals; step back through previous days. **7-day** and **30-day** views with daily calorie bar chart, averages per logged day, days at/under goal, and weight change.
- **Weight** – log by date, trend chart (dots plus a smoothed trend line, inline SVG), 30d / 90d / 1y / All ranges, lb or kg.
- **History** – every meal (grouped by day, searchable), workout and weight; tap any entry to edit or delete (deletes have Undo).
- **Goals & settings** – daily calorie/protein/fat/carb targets, lb/kg, Dark (default) / Match system / Light theme, and a **"new day starts at"** hour so late-night meals can count toward the previous day.
- **Backup** – export all data (meals, workouts, weights, settings) to JSON; import with Merge or Replace; erase-all.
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

Everything lives in your browser's `localStorage` under four keys: `calTrk.meals.v1`, `calTrk.workouts.v1`, `calTrk.weights.v1`, `calTrk.settings.v1`. Meals logged from a search remember where the numbers came from (`usda` or `off`). The food database (`foods.json`) is a static file cached by the service worker; nothing you search for is stored or sent anywhere except the text/barcode you type into the Open Food Facts lookup. Weights are stored in kilograms and converted for display. Nothing is sent anywhere.

## Backup & restore

Settings → **Export JSON** downloads `calorie-tracker-YYYY-MM-DD.json`. **Import JSON** lets you *Merge* (adds only entries you don't already have) or *Replace* (wipes first). Back up before clearing browser data and when switching phones or browsers.

## Data sources & attribution

- **Offline foods:** [USDA FoodData Central](https://fdc.nal.usda.gov/) – *SR Legacy* (April 2018 release), U.S. Department of Agriculture, Agricultural Research Service. Public domain (CC0 1.0). `foods.json` is a trimmed copy: about 5,060 foods (baby foods and regional/game items removed, very similar cuts pruned), with per-100 g calories, protein, fat and carbs plus common household portions; a few dozen staples are ranked first. It was generated from the official bulk CSV (the build script is in `tools/build_foods.py`); names are USDA's own, so they can be long ("Chicken, broilers or fryers, breast, meat only, cooked, roasted").
- **Packaged foods:** [Open Food Facts](https://world.openfoodfacts.org/) – a free, community-built food database, used through its public API (search-a-licious text search and the v2 product/barcode endpoint, no key). Data is © Open Food Facts contributors, available under the [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/1-0/). Results are labelled "Open Food Facts" with the brand shown. This app is not affiliated with or endorsed by USDA or Open Food Facts.
- **Barcode decoder:** [zxing-wasm](https://github.com/Sec-ant/zxing-wasm) 2.2.0 (MIT License, © Ze-Zheng Wu), a WebAssembly build of [ZXing-C++](https://github.com/zxing-cpp/zxing-cpp) (Apache License 2.0). Vendored in `vendor/` (`zxing-wasm.js`, `zxing_reader.wasm`, license texts alongside); it is configured to load its `.wasm` from this site only, never from a CDN.
- **Workout MET values** are rounded figures in the spirit of the *Compendium of Physical Activities*; they are rough estimates only.

## Limitations

- Data is per browser/device – no sync between devices; use export/import to move it. Clearing site data or uninstalling the home-screen app can erase it (iOS may also clear storage for sites unused for a long time) – back up regularly.
- Offline food data is USDA SR Legacy (2018): generic and some fast-food items, mostly US foods and wording; it has no modern branded products (that's what the online lookup is for), and the list is trimmed, so a rarer item may be missing – enter it by hand.
- Online lookup needs a connection and depends on Open Food Facts being up and not rate-limiting; its data is crowd-sourced and can be missing, partial or wrong (always sanity-check labels), and results are mostly in the product's own language. Barcodes can be scanned with the camera or typed.
- Portion sizes come from USDA household measures and Open Food Facts serving sizes when available; otherwise use grams or ounces.
- Calorie estimates for workouts are MET-based guesses, not measurements.
- No fiber/sugar/micronutrients; no reminders or notifications.
- The weight trend is a simple exponential moving average, not medical advice.
- The service worker caches the app shell; after an update, a second load may be needed to pick up the new version.

## Files

`index.html` (the whole app) · `vendor/` (barcode decoder, lazy-loaded) · `foods.json` (offline USDA food list) · `sw.js` (offline cache) · `manifest.webmanifest` · `icons/`, `apple-touch-icon.png`, `favicon-32.png`.
