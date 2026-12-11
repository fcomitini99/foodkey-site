# NutritionKeys site

Static, tracker-free website for the NutritionKeys Android app (package `app.foodkey`).
Pages: language landing pages (EN FR IT ES DE PT PL), one article per nutrient, one page per studied food pairing, hazardous substances, plus the legal pages (`privacy/`, `terms/`) which must keep their URLs (the privacy URL is declared in Google Play).

All text comes from the app's own content (`content/*.json` in fcomitini99/NutriKeys). Regenerate after content changes:

    git clone --depth 1 -b skeleton https://github.com/fcomitini99/NutriKeys /tmp/nk
    python3 tools/build_site.py /tmp/nk .

Set `PLAY_LIVE = True` in `tools/build_site.py` once the app is public on Google Play. No cookies, no JavaScript, no external requests.
