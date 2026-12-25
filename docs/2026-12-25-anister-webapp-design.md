# AniSter als Web-App fürs iPhone

**Ziel:** Die vorhandene HTML-Datei wird zu einer installierbaren Web-App (Safari > Teilen > Zum Home-Bildschirm).
Annahme: gespielt wird in einer Runde auf einem iPhone.

**Umfang**
- Aussehen und Spielregeln bleiben unverändert.
- Design, Schriften und Scanner-Bibliothek werden fest eingebaut statt aus dem Internet geladen.
- Laufender Spielstand wird gespeichert und nach Neuladen fortgesetzt.
- Icon, Manifest, Vollbild, sichere Ränder (Notch), Service Worker.
- Hörproben brauchen weiterhin Internet.

**Nicht-Ziele:** App Store, Android-APK, neue Spielfunktionen.

**Wege**
- Installierbare Web-App (gewählt): läuft auf dem iPhone ohne Entwicklerkonto; braucht HTTPS-Hosting.
- Native App: braucht Mac, Xcode und Apple-Konto.
- HTML-Datei direkt öffnen: keine echte App, Kamera nicht nutzbar.

**Hosting:** statischer Ordner; Vorschlag GitHub Pages (öffentlich erreichbar, erst nach Zustimmung).
