# Rytm – hemsidan (rytmstudio.se)

Statisk hemsida på svenska och engelska. Allt som publiceras ligger färdigbyggt i repots rot
(`index.html`, `appen.html` …, `en/`, `assets/`). Netlify publicerar roten utan byggsteg.

## Ändra något

1. Ändra texten i `src/pages/` (svenska) och `src-en/pages/` (engelska). Kunskapsartiklarna ligger i
   `src/kunskap/` och `src-en/kunskap/`, juridiken i `src/legal/` och `src-en/legal/`.
2. Bygg om: `python3 build.py && python3 build_en.py`
3. Lägg in ändringen (commit) och slå ihop till `main`. Då går den live.

Ändra inte de färdiga `.html`-filerna i roten eller i `en/` för hand, de skrivs över vid nästa bygge.

## Innehåll

- `build.py`, `build_en.py` – sätter ihop sidorna med gemensam meny, sidfot och sökmotordata.
- `assets/site.css`, `assets/site.js` – utseende och rörelse.
- `assets/app/`, `assets/app-en/` – skärmbilder ur appen, på svenska och engelska.
- `sitemap.xml`, `robots.txt`, `llms.txt` – skrivs av byggskripten.

Knappen "Öppna appen" leder till https://app.rytmstudio.se.
