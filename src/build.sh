#!/bin/sh
# Baut app/ aus src/original.html neu. Aufruf aus dem Projektordner.
set -e
mkdir -p app/vendor app/fonts
python3 src/convert.py
cp node_modules/html5-qrcode/html5-qrcode.min.js app/vendor/
python3 - <<'PY'
import shutil, pathlib
from PIL import Image, ImageDraw
css = '@tailwind base;\n@tailwind components;\n@tailwind utilities;\n'
faces = ''
for fam, slug, weights in [('Inter','inter',[400,500,600,700,800]), ('Space Grotesk','space-grotesk',[600,700])]:
    for w in weights:
        f = f'{slug}-latin-{w}-normal.woff2'
        shutil.copy(f'node_modules/@fontsource/{slug}/files/{f}', 'app/fonts/' + f)
        faces += f"@font-face{{font-family:'{fam}';font-weight:{w};font-display:swap;src:url(fonts/{f}) format('woff2')}}\n"
pathlib.Path('src/tailwind.css').write_text(faces + css)
# Icon: Schallplatte mit Neon-Label (4x gezeichnet, dann verkleinert)
S = 2048
im = Image.new('RGB', (S, S), '#07080d'); d = ImageDraw.Draw(im)
def circle(r, **kw): d.ellipse([S/2-r, S/2-r, S/2+r, S/2+r], **kw)
circle(800, fill='#141927', outline='#00f0ff', width=36)
for r in (690, 590, 490): circle(r, outline='#3a425c', width=14)
circle(370, fill='#ff2e93'); circle(250, fill='#a855f7'); circle(70, fill='#07080d')
for n in (180, 192, 512): im.resize((n, n), Image.LANCZOS).save(f'app/icon-{n}.png')
PY
cat > src/tailwind.config.js <<'JS'
module.exports = { darkMode: 'class', content: ['app/index.html'], theme: { extend: {
  fontFamily: { sans: ['Inter', 'sans-serif'], display: ['Space Grotesk', 'sans-serif'] },
  colors: { obsidian: { 950: '#07080d', 900: '#0e111a', 800: '#161b29' },
    neon: { cyan: '#00f0ff', pink: '#ff2e93', purple: '#a855f7', amber: '#ffb800', green: '#22c55e' } } } } };
JS
npx tailwindcss -c src/tailwind.config.js -i src/tailwind.css -o app/app.css --minify
cat > app/manifest.webmanifest <<'JSON'
{ "name": "AniSter – Anime Opening Quiz", "short_name": "AniSter", "start_url": "./", "scope": "./",
  "display": "standalone", "background_color": "#07080d", "theme_color": "#07080d",
  "icons": [ { "src": "icon-192.png", "sizes": "192x192", "type": "image/png" },
             { "src": "icon-512.png", "sizes": "512x512", "type": "image/png" } ] }
JSON
VERSION=$(cd app && find . -type f ! -name sw.js | sort | xargs cat | sha1sum | cut -c1-10)
FILES=$(cd app && find . -type f ! -name sw.js | sort | sed 's|^\./||;s|.*|"&"|' | paste -sd,)
cat > app/sw.js <<JS
const CACHE = 'anister-$VERSION';
const FILES = ["./",$FILES];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(n => n !== CACHE).map(n => caches.delete(n)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  if (new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.match(e.request, { ignoreSearch: true }).then(hit => hit || fetch(e.request)));
});
JS
