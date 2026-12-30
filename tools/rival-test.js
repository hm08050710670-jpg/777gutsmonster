// ノブオ戦の始まり方テスト：node tools/rival-test.js [出力フォルダ] [index.html の場所（省略＝リポジトリ直下）]
//   「！」→ 登場曲 → 会話 → ジングルと赤青の帯 → 戦闘BGM。iPhone 相当3サイズ＋BGM OFF＋音源なし、野生遭遇が変わっていないことも見る
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(process.argv[3] || path.join(__dirname, '..')), OUT = process.argv[2] || '/tmp/rival-shots'; fs.mkdirSync(OUT, { recursive: true });
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.png': 'image/png', '.webp': 'image/webp', '.json': 'application/json' };
const server = http.createServer((q, r) => { const p = path.join(ROOT, q.url === '/' ? 'index.html' : decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); r.end(d); }); });
let bad = 0; const ok = (c, m) => { if (!c) bad++; console.log((c ? '  ok ' : '  NG ') + m); };
(async () => {
  await new Promise(r => server.listen(0, r)); const url = `http://localhost:${server.address().port}/`;
  const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  for (const c of [{ n: '390', w: 390, h: 844 }, { n: '320', w: 320, h: 568 }, { n: '430', w: 430, h: 932 }, { n: 'mute', w: 390, h: 844, mute: 1 }, { n: 'nosfx', w: 390, h: 844, nosfx: 1 }]) {
    console.log(`[${c.n}]`);
    const ctx = await browser.newContext({ viewport: { width: c.w, height: c.h }, isMobile: true, hasTouch: true }), page = await ctx.newPage(), errs = [];
    page.on('pageerror', e => errs.push(e.message));
    if (c.nosfx) await page.route('**/rival_encounter.wav', r => r.abort());
    await page.goto(url); await page.waitForTimeout(700); await page.touchscreen.tap(c.w / 2, c.h / 4); await page.waitForTimeout(1200);
    await page.evaluate(m => {
      const s = Save.newGame('テスト', 'm'); s.party = [makeMonster('kokegame', 5)]; Party.full(s); s.map = 'town'; s.x = 13; s.y = 3; s.dir = 'up'; s.flags = { labIntro: true, starter: true, starterId: 'kokegame', device: true }; if (m) s.settings.bgm = false;
      Game.state = s; window.log = []; const t0 = performance.now(), T = () => +((performance.now() - t0) / 1000).toFixed(2);
      for (const k of ['play', 'playSfx', 'stop']) { const f = Sound[k]; Sound[k] = a => { const r = f(a); log.push([T(), k, a || '', k === 'playSfx' ? !!r : '']); return r; }; }
      const push = Game.push; Game.push = x => { log.push([T(), 'push', x.constructor.name]); return push(x); };
      Game.replace(new FieldScene());
    }, c.mute);
    const top = () => page.evaluate(() => Game.top().constructor.name), shot = n => page.screenshot({ path: `${OUT}/${c.n}_${n}.png` });
    const hold = async key => { const b = await page.locator(`.pbtn[data-key="${key}"]`).boundingBox(); const cdp = await ctx.newCDPSession(page); await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: b.x + b.width / 2, y: b.y + b.height / 2 }] }); await page.waitForTimeout(50); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await page.waitForTimeout(60); };
    for (let i = 0; i < 6 && !(await page.evaluate(() => !!Game.top().emote || Game.top().constructor.name !== 'FieldScene')); i++) { await hold('up'); await page.waitForTimeout(150); }
    const noteHidden = () => page.evaluate(() => document.getElementById('note').hidden);
    await shot('1_emote'); ok(await noteHidden(), '登場の場面は ADVENTURE NOTE を隠す（主人公が見切れない）'); ok(await page.evaluate(() => !!Game.top().emote), '「！」が出る');
    ok((await page.evaluate(() => Sound.status()))[c.mute ? 'wanted' : 'current'] === 'rivalMeet', '登場曲に切り替わる');
    let said = 0; for (let i = 0; i < 150 && (await top()) !== 'EncounterScene'; i++) { if ((await top()) === 'DialogScene') { if (!said++) { await page.waitForTimeout(400); await shot('2_talk'); } await hold('a'); } else await page.waitForTimeout(40); }
    for (const [n, t] of [['3_pulse', .45], ['4_flash', 1.1], ['5_rush', 1.95], ['6_clash', 2.18], ['7_open', 2.68], ['8_land', 2.95]]) { await page.waitForFunction(t => { const s = Game.top(); return s.enc && s.enc.elapsed() >= t; }, t); await shot(n); }
    await page.waitForFunction(() => Game.top().constructor.name === 'BattleScene' && !Game.top().enc); await page.waitForTimeout(200); await shot('9_battle');
    await page.waitForFunction(() => Game.top().mode === 'command', null, { timeout: 20000 }); await shot('10_command');
    const log = await page.evaluate(() => log), cnt = (k, a) => log.filter(e => e[1] === k && e[2] === a).length;
    ok(cnt('playSfx', 'rivalEncounter') === 1 && cnt('push', 'BattleScene') === 1, 'ジングル1回・戦闘1回');
    ok(log.find(e => e[2] === 'rivalEncounter')[3] === !(c.mute || c.nosfx), 'ジングルの再生結果が条件どおり');
    ok(cnt('play', 'rival') === 1 && cnt('play', 'wild') === 0, '戦闘BGMはライバル曲だけ');
    ok(await page.evaluate(() => Game.top().trainer && Game.top().trainer.name === 'ノブオ'), 'トレーナー戦（ノブオ）のまま');
    await page.evaluate(() => { Game.top().enemy.hp = 1; Game.top().onPuzzle({ groups: [{ color: Game.top().colors.small, n: 9 }] }); });
    for (let i = 0; i < 400; i++) { const s = await page.evaluate(() => [Game.top().constructor.name, !!Game.top().actor, !!Game.state.flags.rival1, Game.top().mode]); if (s[0] === 'FieldScene' && !s[1] && s[2]) break; if (s[0] === 'DialogScene') await hold('a'); else if (s[3] === 'command') await page.evaluate(() => Game.top().onPuzzle({ groups: [{ color: Game.top().colors.small, n: 9 }] })); else if (s[0] === 'BattleScene') await page.touchscreen.tap(c.w / 2, 60); await page.waitForTimeout(60); }
    ok(await page.evaluate(() => Game.top().constructor.name === 'FieldScene' && !Game.top().actor && Game.state.flags.rival1), '勝利後、ノブオが去って操作に戻る');
    ok((await page.evaluate(() => Sound.status()))[c.mute ? 'wanted' : 'current'] === 'town', '町の曲に戻る');
    ok(await noteHidden(), 'ノブオが去った直後も主人公が隠れない'); await shot('11_after');
    await hold('down'); await page.waitForTimeout(500); await hold('down'); await page.waitForTimeout(500); ok(!(await noteHidden()), '上端を離れると NOTE が戻る');
    if (c.n === '390') {
      await page.evaluate(() => { log.length = 0; startWildBattle('road', () => {}, [{ id: 'kokegame', level: [3, 3], weight: 1 }]); });
      await page.waitForFunction(() => Game.top().enc && Game.top().enc.elapsed() > 1.9); await shot('wild_rush');
      await page.waitForFunction(() => Game.top().mode === 'command', null, { timeout: 20000 });
      const w = await page.evaluate(() => [log.map(e => e[2]).join(), Game.top().trainer]); ok(/danger/.test(w[0]) && /wild/.test(w[0]) && !/rival/.test(w[0]) && !w[1], '野生遭遇は49番と野生戦BGMのまま');
    }
    ok(!errs.length, 'エラーなし ' + errs.join()); await ctx.close();
  }
  await browser.close(); server.close(); console.log(bad ? `NG: ${bad}` : 'ALL OK'); process.exit(bad ? 1 : 0);
})();
