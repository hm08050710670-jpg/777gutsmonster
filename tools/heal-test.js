// 受付の回復テスト：node tools/heal-test.js [出力フォルダ] [index.html の場所] [ケース名,…]
//   話しかける → 回復音と「・・・」（約1.9秒・操作不可）→ 全回復 → 操作に戻る。3か所の受付、BGM OFF、音源なし、なかま0匹
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(process.argv[3] || path.join(__dirname, '..')), OUT = process.argv[2] || '/tmp/heal-shots'; fs.mkdirSync(OUT, { recursive: true });
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.png': 'image/png', '.webp': 'image/webp', '.json': 'application/json' };
const server = http.createServer((q, r) => { const p = path.join(ROOT, q.url === '/' ? 'index.html' : decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); r.end(d); }); });
let bad = 0; const ok = (c, m) => { if (!c) bad++; console.log((c ? '  ok ' : '  NG ') + m); };
(async () => {
  await new Promise(r => server.listen(0, r)); const url = `http://localhost:${server.address().port}/`;
  const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  for (const c of [{ n: '390', w: 390, h: 844, map: 'heal' }, { n: '320', w: 320, h: 568, map: 'heal2' }, { n: '430_club', w: 430, h: 932, club: 1 }, { n: 'mute', w: 390, h: 844, map: 'heal', mute: 1 }, { n: 'nosfx', w: 390, h: 844, map: 'heal', nosfx: 1 }, { n: 'empty', w: 390, h: 844, map: 'heal', empty: 1 }].filter(c => !process.argv[4] || process.argv[4].split(',').includes(c.n))) {
    console.log(`[${c.n}]`);
    const ctx = await browser.newContext({ viewport: { width: c.w, height: c.h }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 }), page = await ctx.newPage(), errs = [];
    page.on('pageerror', e => errs.push(e.message));
    if (c.nosfx) await page.route('**/heal.wav*', r => r.abort());
    await page.goto(url); await page.waitForTimeout(700); await page.touchscreen.tap(c.w / 2, c.h / 4); await page.waitForTimeout(1200);
    const found = await page.evaluate(c => {
      const map = c.map || Object.keys(DATA.MAPS).find(k => !/^heal/.test(k) && DATA.MAPS[k].events.some(e => e.heal)), ev = DATA.MAPS[map].events.find(e => e.heal);
      const s = Save.newGame('テスト', 'm'); s.party = c.empty ? [] : [makeMonster('kokegame', 7), makeMonster('hinoshishi', 6)]; s.party.forEach(m => { m.hp = 1; });
      s.map = map; s.x = ev.x; s.dir = 'up'; s.y = DATA.MAPS[map].rows[ev.y + 1][ev.x] === 'C' ? ev.y + 2 : ev.y + 1; s.flags = { labIntro: true, starter: true, rival1: true }; if (c.mute) s.settings.bgm = false;
      Game.state = s; window.log = []; const f = Sound.playSfx; Sound.playSfx = a => { const r = f(a); log.push([a, !!r]); return r; };
      Game.replace(new FieldScene()); return map;
    }, c);
    await page.waitForTimeout(600);
    const top = () => page.evaluate(() => Game.top().constructor.name), hps = () => page.evaluate(() => Game.state.party.map(m => m.hp + '/' + m.maxHp).join());
    const press = async key => { const b = await page.locator(`.pbtn[data-key="${key}"]`).boundingBox(); const cdp = await ctx.newCDPSession(page); await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: b.x + b.width / 2, y: b.y + b.height / 2 }] }); await page.waitForTimeout(50); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await page.waitForTimeout(60); };
    await press('a'); ok(await top() === 'DialogScene', `${found}：受付に話しかけられる`);
    const full = () => page.waitForFunction(() => { const d = Game.top(); return d.chars >= d.pageTotal(); });
    await full(); while (!(await page.evaluate(() => Game.top().isLastPage()))) { await press('a'); await full(); }   // 2ページのせりふもある
    await page.evaluate(() => { window.T = {}; const loop = () => { const n = Game.top().constructor.name; if (n === 'HealScene' && !T.a) T.a = performance.now(); if (T.a && n !== 'HealScene') { T.b = performance.now(); return; } requestAnimationFrame(loop); }; loop(); });
    await press('a');
    if (c.empty) { ok(await top() === 'DialogScene' && !(await page.evaluate(() => log.length)), 'なかま0匹：待たずに従来のせりふ・音なし'); }
    else {
      ok(await top() === 'HealScene' && /^1\/.*,1\//.test(await hps()), '回復中になる（HPはまだ）');
      for (const k of ['a', 'b', 'left', 'start']) await press(k);
      ok(await top() === 'HealScene', '連打しても飛ばない・動かない'); await page.waitForTimeout(150); await page.screenshot({ path: `${OUT}/${c.n}_healing.png` });
      await page.waitForFunction(() => T.b); const sec = await page.evaluate(() => (T.b - T.a) / 1000);
      ok(sec > 1.75 && sec < 2.2, `長さ ${sec.toFixed(2)}秒`);
      ok((await hps()).split(',').every(s => s.split('/')[0] === s.split('/')[1]), '2匹とも全回復 ' + await hps());
      ok(JSON.stringify(await page.evaluate(() => log)) === JSON.stringify([['heal', !(c.mute || c.nosfx)]]), '回復音は1回・再生結果が条件どおり');
      await page.waitForFunction(() => { const d = Game.top(); return d.chars >= d.pageTotal(); }); await page.screenshot({ path: `${OUT}/${c.n}_done.png` });
    }
    await page.waitForFunction(() => { const d = Game.top(); return d.chars >= d.pageTotal(); }); await press('a'); ok(await top() === 'FieldScene', '操作に戻る');
    const s = await page.evaluate(() => Sound.status()); ok((c.mute ? s.wanted : s.current) === (await page.evaluate(() => Game.top().map.bgm)), '場所の曲はそのまま');
    ok(!errs.length, 'エラーなし ' + errs.join()); await ctx.close();
  }
  await browser.close(); server.close(); console.log(bad ? `NG: ${bad}` : 'ALL OK'); process.exit(bad ? 1 : 0);
})();
