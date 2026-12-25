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

# Von Hand geprüft: richtiges Original trotz abweichender Schreibweise
CHECKED = {13, 34, 45, 49, 53, 63, 72, 73}
# Originale, die nur unter japanischem Namen zu finden sind: id -> (Titel, Interpret)
JP = {4: ('ムーンライト伝説', 'DALI'), 5: ('Butter-Fly', '和田光司'), 19: ('Lilium', '野間久美子'),
      27: ('冒険でしょでしょ?', '平野綾'), 44: ('狂乱 Hey Kids!!', 'THE ORAL CIGARETTES'), 47: ('カワキヲアメク', '美波'),
      59: ('晴る', 'ヨルシカ'), 66: ('W●RK', 'millennium parade'), 67: ('花になって', '緑黄色社会'), 68: ('百花繚乱', '幾田りら')}

def jnorm(t):
    return re.sub(r'[\W_]', '', unicodedata.normalize('NFKC', t).lower())

def good(sid):
    v = out.get(str(sid))
    return v is not None and (v['score'] >= 8 or sid in CHECKED)

def jp_pass(sid):
    title, artist = JP[sid]
    for country in ('JP', 'US'):
        for r in search(f'{title} {artist}', country):
            rt, ra = jnorm(r['trackName']), jnorm(r['artistName'])
            if r.get('previewUrl') and jnorm(title) in rt and (jnorm(artist) in ra or ra in ('dali', 'kojiwada', 'kumikonoma', 'ayahirano', 'minami', 'yorushika', 'ryokuoushokushakai', 'lilasikuta')):
                return {'score': 8, 'url': r['previewUrl'], 'track': r['trackName'], 'artist': r['artistName']}

for sid, title, artist, anime in songs:
    if good(sid): continue
    if sid in JP:
        out[str(sid)] = jp_pass(sid)
        out_file.write_text(json.dumps(out, ensure_ascii=False, indent=1))
        print('OK ' if out[str(sid)] else 'OHNE ', sid, title, out[str(sid)] and out[str(sid)]['artist'], flush=True)
        continue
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
