const { chromium, devices } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), assert = require('assert');
const root = path.join(__dirname, '..', 'app');
const types = { '.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.png':'image/png', '.woff2':'font/woff2', '.webmanifest':'application/manifest+json' };
const server = http.createServer((q, r) => {
  let p = q.url.split('?')[0]; if (p.endsWith('/')) p += 'index.html';
  fs.readFile(path.join(root, p), (e, d) => { if (e) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' }); r.end(d); });
});
(async () => {
  await new Promise(ok => server.listen(8123, ok));
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ ...devices['iPhone 13'] });
  const page = await ctx.newPage();
  const errors = [], external = [];
  page.on('pageerror', e => errors.push(e.message));
  await ctx.route(u => !u.href.startsWith('http://localhost:8123'), r => { external.push(r.request().url()); r.abort(); });
  await ctx.addInitScript(() => { Math.random = () => 0; }); // feste Kartenfolge (#104 zuerst)
  await page.goto('http://localhost:8123/');
  assert.deepStrictEqual(external, [], 'Start darf nichts von außen laden');
  assert.strictEqual(await page.evaluate(() => typeof Html5Qrcode), 'function');
  assert.ok(await page.evaluate(() => document.fonts.load('800 16px Inter').then(f => f.length > 0)), 'Schrift lokal');
  const overflow = () => page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  assert.ok(await overflow() <= 0, 'kein seitliches Scrollen (Start)');
  await page.screenshot({ path: (process.env.SHOTS || require('os').tmpdir()) + '/start.png' });
  await page.fill('#player-name-0', 'Mia');
  await page.click('#start-game-btn');
  // iPhone: Hörprobe ohne iTunes-Suche (Apple weist iPhones dort ab)
  assert.match(await page.getAttribute('#hidden-audio-player', 'src') || '', /^https:\/\/audio-ssl\.itunes\.apple\.com\//, 'Hörprobe eingebaut');
  assert.ok(!external.some(u => u.includes('/search?')), 'keine Suche zur Laufzeit');
  assert.ok(await page.locator('#audio-volume').isHidden(), 'Lautstärkeregler auf iPhone ausgeblendet');
  await page.locator('#timeline-container button').first().click();
  const snap = () => page.evaluate(() => ({ name: active_name(), id: document.querySelector('#active-card-id').textContent,
    flipped: document.querySelector('#active-flip-card').classList.contains('is-flipped'),
    badge: document.querySelector('#active-flip-card').classList.contains('is-flipped') ? document.querySelector('#reveal-status-badge').textContent : null, progress: document.querySelector('#active-player-progress').textContent }));
  await page.addInitScript(() => { window.active_name = () => document.querySelector('#active-player-name').textContent; });
  await page.evaluate(() => { window.active_name = () => document.querySelector('#active-player-name').textContent; });
  await page.click('#bonus-btn');
  const before = await snap();
  await page.reload();
  assert.deepStrictEqual(await snap(), before, 'Auflösung nach Neuladen wiederhergestellt');
  assert.ok(await page.locator('#bonus-btn').isDisabled(), 'Bonus nicht doppelt');
  assert.ok(await overflow() <= 0, 'kein seitliches Scrollen (Spiel)');
  await page.waitForTimeout(900);
  await page.screenshot({ path: (process.env.SHOTS || require('os').tmpdir()) + '/spiel.png' });
  await page.click('#next-turn-btn');
  const second = await snap();
  await page.evaluate(() => navigator.serviceWorker.ready);
  await ctx.setOffline(true);
  await page.reload();
  assert.deepStrictEqual(await snap(), second, 'offline und Spielstand');
  await page.click('#restart-game-btn');
  await page.reload();
  assert.ok(await page.locator('#setup-view').isVisible(), 'Neu löscht Spielstand');
  await page.evaluate(() => localStorage.setItem('anister-state', '{kaputt'));
  await page.reload();
  assert.ok(await page.locator('#setup-view').isVisible(), 'kaputter Spielstand wird ignoriert');
  assert.deepStrictEqual(errors, []);
  console.log('ALLES OK');
  await browser.close(); server.close();
})().catch(e => { console.error(e.message); process.exit(1); });
