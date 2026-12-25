# anister-anime-opening-quiz-als-handy-app
AniSter als installierbare Web-App fürs iPhone.

```sh
npm ci
sh src/build.sh      # erzeugt app/ (Bildgenerierung braucht Python mit Pillow)
node tests/app.test.js   # braucht Playwright mit Chromium
```

Den Ordner `app/` per HTTPS bereitstellen, in Safari öffnen, dann Teilen → Zum Home-Bildschirm.
