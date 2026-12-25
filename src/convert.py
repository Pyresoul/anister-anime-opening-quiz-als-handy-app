import json, re, pathlib
s = pathlib.Path('src/original.html').read_text()
def rep(old, new, count=1):
    global s
    assert s.count(old) >= 1, old
    s = s.replace(old, new, count)

# 1. Alles lokal statt CDN, iOS-Metadaten
a = s.index('  <!-- Tailwind CSS via CDN -->'); b = s.index('  <style>')
s = s[:a] + '''  <meta name="theme-color" content="#07080d" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
  <meta name="apple-mobile-web-app-title" content="AniSter" />
  <link rel="manifest" href="manifest.webmanifest" />
  <link rel="apple-touch-icon" href="icon-180.png" />
  <link rel="stylesheet" href="app.css" />
  <script src="vendor/html5-qrcode.min.js" defer></script>

''' + s[b:]
rep('width=device-width, initial-scale=1.0', 'width=device-width, initial-scale=1.0, viewport-fit=cover')

# 2. Notch / Home-Balken, kein Auto-Zoom in Feldern
rep('  </style>', '''
    header { padding-top: env(safe-area-inset-top); }
    body { padding: 0 env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left); -webkit-tap-highlight-color: transparent; }
    #toast-container { top: calc(1rem + env(safe-area-inset-top)); }
    button { touch-action: manipulation; }
    @media (max-width: 639px) { input[type="text"], select { font-size: 16px !important; } }
  </style>''')

# iOS liefert Audio ohne CORS zuverlässiger
rep(' crossorigin="anonymous"></audio>', '></audio>')

# 3. Spielstand
rep('''    // Toast Notification''', '''    const SAVE_KEY = 'anister-state';
    const byId = (id) => ANIME_SONGS.find(s => s.id === id);

    function saveGame() {
      try {
        localStorage.setItem(SAVE_KEY, JSON.stringify({
          ...gameState,
          currentCard: gameState.currentCard.id,
          deck: gameState.deck.map(s => s.id),
          players: gameState.players.map(p => ({ ...p, timeline: p.timeline.map(s => s.id) }))
        }));
      } catch (e) {}
    }

    function clearSavedGame() {
      try { localStorage.removeItem(SAVE_KEY); } catch (e) {}
    }

    function restoreGame() {
      try {
        const saved = JSON.parse(localStorage.getItem(SAVE_KEY));
        if (!saved) return;
        const state = {
          ...saved,
          currentCard: byId(saved.currentCard),
          deck: saved.deck.map(byId),
          players: saved.players.map(p => ({ ...p, timeline: p.timeline.map(byId) }))
        };
        const songs = [state.currentCard, ...state.deck, ...state.players.flatMap(p => p.timeline)];
        if (!state.players[state.currentPlayerIdx] || songs.some(s => !s)) throw new Error('ungültig');
        gameState = state;
        const { hasPlacedThisTurn, bonusClaimedThisTurn, lastCorrect } = state;
        $('setup-view').classList.add('hidden');
        $('game-view').classList.remove('hidden');
        presentCurrentCard();
        if (hasPlacedThisTurn) {
          gameState.hasPlacedThisTurn = true;
          gameState.bonusClaimedThisTurn = bonusClaimedThisTurn;
          showReveal(gameState.currentCard, lastCorrect);
          if (bonusClaimedThisTurn) markBonusClaimed();
          saveGame();
        }
      } catch (e) {
        clearSavedGame();
      }
    }

    // Toast Notification''')
rep('''      stopAndResetAudio();
      $('game-view').classList.add('hidden');
      $('winner-view').classList.add('hidden');
      $('setup-view')''', '''      stopAndResetAudio();
      clearSavedGame();
      $('game-view').classList.add('hidden');
      $('winner-view').classList.add('hidden');
      $('setup-view')''')
rep('''      renderTimeline();
      loadAudioPreview(card);''', '''      renderTimeline();
      loadAudioPreview(card);
      saveGame();''')

# Auflösung in eigene Funktion, damit sie wiederhergestellt werden kann
rep('''      const meta = CATEGORY_META[card.category] || CATEGORY_META.modern;
      const back = $('active-card-back');''', '''      gameState.lastCorrect = isCorrect;
      showToast(isCorrect ? `Richtig! ${card.anime} (${card.year})` : `Knapp daneben – es war ${card.year}.`, isCorrect ? 'success' : 'error');
      showReveal(card, isCorrect);
      saveGame();
    }

    function showReveal(card, isCorrect) {
      const meta = CATEGORY_META[card.category] || CATEGORY_META.modern;
      const back = $('active-card-back');''')
s = re.sub(r"\n        showToast\(`(Richtig!|Knapp daneben)[^\n]*`, '(success|error)'\);(?=\n      \})", '', s)
s = re.sub(r"\n        showToast\(`Richtig![^\n]*\n      \} else", "\n      } else", s)

rep('''      const btn = $('bonus-btn');
      btn.disabled = true;''', '''      markBonusClaimed();
      renderScoreboard();
      saveGame();
      showToast('+1 Bonus-Token!', 'success');
    }

    function markBonusClaimed() {
      const btn = $('bonus-btn');
      btn.disabled = true;''')
rep('''cursor-not-allowed';
      renderScoreboard();
      showToast('+1 Bonus-Token!', 'success');''', '''cursor-not-allowed';''')
rep('''      stopAndResetAudio();
      $('game-view').classList.add('hidden');
      $('winner-view').classList.remove('hidden');''', '''      stopAndResetAudio();
      clearSavedGame();
      $('game-view').classList.add('hidden');
      $('winner-view').classList.remove('hidden');''')

# iOS ignoriert die Lautstärke per Skript -> Regler dort ausblenden; SW + Restore
rep('''      } catch (initErr) {''', '''        if (/iPhone|iPad|iPod/.test(navigator.userAgent)) $('audio-volume').parentElement.hidden = true;
        restoreGame();
        if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
      } catch (initErr) {''')
# Hörproben vorab eingebaut: iPhones bekommen von der iTunes-Suche 403 bzw. eine musics://-Umleitung
GEPRUEFT = {13, 34, 45, 49, 53, 63, 72, 73, 87, 98}  # richtiges Original, andere Schreibweise
REMIXE = {97, 102}  # nur als Remix gefunden -> lieber keine Vorschau
previews = {int(k): v['url'] for k, v in json.loads(pathlib.Path('src/previews.json').read_text()).items() if v and int(k) not in REMIXE and (v['score'] >= 8 or int(k) in GEPRUEFT)}
a = s.index('      status.textContent = \'🔍 Lade Hörprobe...\';'); b = s.index('    function togglePlayPause()')
s = s[:a] + '''      const url = PREVIEWS[song.id];
      if (!url) {
        status.textContent = '⚠️ Keine Vorschau gefunden – nutze Spotify!';
        return;
      }
      audio.src = url;
      audio.volume = parseFloat(($('audio-volume') && $('audio-volume').value) || '0.8');
      status.textContent = '🎵 Bereit – klicke auf Abspielen!';
    }

''' + s[b:]
rep('    async function loadAudioPreview(song) {', '    function loadAudioPreview(song) {')
rep('    const ANIME_SONGS = RAW_SONGS', '    const PREVIEWS = ' + json.dumps(previews, separators=(',', ':')) + ';\n\n    const ANIME_SONGS = RAW_SONGS')

# .hidden reicht nicht: die Klasse "flex" überstimmt das Attribut
rep("$('audio-volume').parentElement.hidden = true;", "$('audio-volume').parentElement.style.display = 'none';")

pathlib.Path('app/index.html').write_text(s)
