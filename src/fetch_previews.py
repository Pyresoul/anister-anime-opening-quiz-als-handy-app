# Sucht die iTunes-Hörproben einmalig vorab (iPhones dürfen die Suche nicht selbst aufrufen).
# Aufruf aus dem Projektordner: python3 src/fetch_previews.py
import json, re, time, unicodedata, urllib.parse, urllib.request, pathlib

def norm(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]', '', t)

songs = [(int(i), json.loads(f'"{t}"'), a, n) for i, t, a, n in re.findall(
    r'\{ id: (\d+), title: "((?:[^"\\]|\\.)*)", artist: "([^"]*)", anime: "([^"]*)"',
    pathlib.Path('src/original.html').read_text())]
out_file = pathlib.Path('src/previews.json')
out = json.loads(out_file.read_text()) if out_file.exists() else {}

def search(term, country):
    url = 'https://itunes.apple.com/search?' + urllib.parse.urlencode({'term': term, 'media': 'music', 'entity': 'song', 'limit': 25, 'country': country})
    for wait in (60, 90, 120, 180, 300, 300, 300, None):
        time.sleep(4.5)
        try:
            return json.load(urllib.request.urlopen(url, timeout=20))['results']
        except Exception as e:
            if wait is None: raise
            print('  warte', wait, e, flush=True); time.sleep(wait)

for sid, title, artist, anime in songs:
    if str(sid) in out: continue
    best = None
    for term, country in [(f'{title} {artist}', 'US'), (f'{title} {artist}', 'JP'), (title, 'US'), (f'{title} {anime}', 'US')]:
        for r in search(term, country):
            if not r.get('previewUrl'): continue
            t, a, rt, ra = norm(title), norm(artist), norm(r['trackName']), norm(r['artistName'])
            title_ok = bool(t) and (rt == t or rt.startswith(t))
            artist_ok = bool(a and ra) and (a in ra or ra in a)
            cover = re.search(r'karaoke|cover|instrumental|piano|orgel|music box|tribute|8.?bit|lofi|lo-fi', f"{r['trackName']} {r['artistName']} {r.get('collectionName','')}", re.I)
            score = 4 * title_ok + 4 * artist_ok - 3 * bool(cover)
            if score > 0 and (best is None or score > best['score']):
                best = {'score': score, 'url': r['previewUrl'], 'track': r['trackName'], 'artist': r['artistName']}
        if best and best['score'] >= 8: break
    out[str(sid)] = best
    out_file.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    flag = 'OK ' if best and best['score'] >= 8 else 'PRÜFEN '
    print(flag, sid, title, '/', artist, '->', best and f"{best['track']} / {best['artist']} ({best['score']})", flush=True)
print('FERTIG')
