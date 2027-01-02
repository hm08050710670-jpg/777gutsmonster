// パズルの音・コンボ表示テスト：node tools/combo-test.js [出力フォルダ] [index.html の場所]
//   実際にタッチでボールを動かし、操作音→コンボごとに高くなる音→しめの音と、コンボ数の表示を見る（3サイズ＋BGM OFF＋音源なし）
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(process.argv[3] || path.join(__dirname, '..')), ONLY = process.env.ONLY, OUT = process.argv[2] || '/tmp/combo-shots'; fs.mkdirSync(OUT, { recursive: true });
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.png': 'image/png', '.webp': 'image/webp', '.json': 'application/json' };
const server = http.createServer((q, r) => { const p = path.join(ROOT, q.url === '/' ? 'index.html' : decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); r.end(d); }); });
let bad = 0; const ok = (c, m) => { if (!c) bad++; console.log((c ? '  ok ' : '  NG ') + m); };
// 盤面を並べ替える（s=小 m=中 l=強 g=ガード h=かいふく）
const BOARD = { six: ['ssshhh', 'gggmmm', 'lllsss', 'mhgslh', 'hmsglm'], two: ['ssshhh', 'gmglml', 'mslhsg', 'lhgsmh', 'hmslgs'], one: ['sssmhl', 'gmglml', 'mslhsg', 'lhgsmh', 'hmslgs'], zero: ['ssmmhl', 'gmglml', 'mslhsg', 'lhgsmh', 'hmslgs'] };
(async () => {
  await new Promise(r => server.listen(0, r)); const url = `http://localhost:${server.address().port}/`;
  const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  for (const c of [{ n: '390', w: 390, h: 844 }, { n: '320', w: 320, h: 568 }, { n: '430', w: 430, h: 932 }, { n: 'mute', w: 390, h: 844, mute: 1 }, { n: 'nosfx', w: 390, h: 844, nosfx: 1 }].filter(c => !ONLY || c.n === ONLY)) {
    console.log(`[${c.n}]`);
    const ctx = await browser.newContext({ viewport: { width: c.w, height: c.h }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }), page = await ctx.newPage(), errs = [];
    page.on('pageerror', e => errs.push(e.message));
    if (c.nosfx) await page.route(/pz_/, r => r.abort());
    await page.goto(url); await page.waitForTimeout(700); await page.touchscreen.tap(c.w / 2, c.h / 4); await page.waitForTimeout(1500);
    await page.evaluate(m => {
      const s = Save.newGame('テスト', 'm'); s.party = [makeMonster('hinoshishi', 7)]; Party.full(s); if (m) s.settings.bgm = false; Game.state = s;
      window.log = []; const f = Sound.playSfx; Sound.playSfx = (a, o) => { const r = f(a, o); log.push({ t: Date.now(), a, rate: (o && o.rate) || 1, vol: (o && o.vol) || 1, ok: !!r }); return r; };
      const g = PazugoruPuzzle.mount; PazugoruPuzzle.mount = (e, o) => (window.pz = g(e, o)); 
      const op = BattleScene.prototype.onPuzzle; BattleScene.prototype.onPuzzle = function (r) { window.last = { r, mode: this.mode }; op.call(this, r); };
      const en = makeMonster('bubu', 5); en.hp = en.maxHp = 999; Game.replace(new BattleScene({ enemy: en }));
    }, c.mute);
    const cdp = await ctx.newCDPSession(page), touch = (type, x, y) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] });
    const cmd = async () => { for (let i = 0; i < 200; i++) { if (await page.evaluate(() => Game.top().mode === 'command' && !Puzzle.busy)) return true; await page.touchscreen.tap(c.w / 2, 40); await page.waitForTimeout(80); } return false; };
    // 盤面を作って、右下のボールを左右に動かして元に戻す（seed 固定なので落ちてくる色も毎回同じ）
    const play = async name => {
      await cmd(); await page.waitForTimeout(150);
      await page.evaluate(rows => { let s = 5; Math.random = () => (s = (s * 16807) % 2147483647) / 2147483647; const k = Game.top().colors, m = { s: k.small, m: k.mid, l: k.strong, g: k.guard, h: k.heal };
        Game.top().me.hp = Game.top().me.maxHp; Game.top().count = 3; log.length = 0; window.last = null;
        rows.forEach((row, r) => [...row].forEach((ch, x) => { const b = pz.grid[r][x]; b.el.className = 'pz-ball ' + m[ch]; b.color = m[ch]; b.el.style.backgroundImage = `url("${CONFIG.BALL_IMAGES[m[ch]]}")`; })); }, BOARD[name]);
      const b = await page.locator('#pz-board').boundingBox(), q = b.width / 6, y = b.y + q * 4.5, X = i => b.x + q * (i + .5);
      await touch('touchStart', X(5), y); for (const i of [4, 3, 4, 5]) { await touch('touchMove', X(i), y); await page.waitForTimeout(90); } await touch('touchEnd');
    };
    // 表示中のコンボ数・小さく残っている数・盤面の端で文字が切れていないか（canvas のいちばん外側に色がない）
    const label = () => page.evaluate(() => { const f = Puzzle.fx && Puzzle.fx.state, e = document.querySelector('.pz-combo'); if (!f || !f.n || !e || !e.width) return ''; const g = e.getContext('2d'), w = e.width, h = e.height, em = (x, y, a, b) => g.getImageData(x, y, a, b).data.every((v, i) => i % 4 !== 3 || !v); return { n: f.n, small: f.small, inside: em(0, 0, w, 1) && em(0, h - 1, w, 1) && em(0, 0, 1, h) && em(w - 1, 0, 1, h) }; });
    const run = async (name, shots) => {
      await play(name); let seen = [];
      for (let i = 0; i < 400; i++) { const l = await label(); if (l) { if (!seen.includes(l.n)) { seen.push(l.n); if (shots && (l.n >= 2 && l.n <= 8)) { await page.waitForTimeout(150); await page.screenshot({ path: `${OUT}/${c.n}_${l.n}.png` }); } } } if (await page.evaluate(() => !!window.last)) break; await page.waitForTimeout(15); }
      await page.waitForTimeout(330); const end = await label(); if (shots) await page.screenshot({ path: `${OUT}/${c.n}_end.png` });
      const r = await page.evaluate(() => ({ log, last })); r.seen = seen; r.end = end; r.cnt = a => r.log.filter(e => e.a === a).length; r.combo = r.last && r.last.r.combo; return r;
    };
    let r = await run('six', true); const on = !(c.mute || c.nosfx);
    console.log('   コンボ', r.combo, '表示', r.seen.join(','), JSON.stringify(r.end), '音', r.log.map(e => e.a.replace('pz', '') + (e.rate !== 1 ? '@' + e.rate.toFixed(2) : '')).join(' '));
    ok(r.combo >= 6 && r.last.mode === 'command', '6コンボ以上がそのまま戦闘に渡る');
    ok(r.cnt('pzGrab') === 1 && r.cnt('pzTick') === 4, 'つかむ音1回・動かす音4回');
    ok(r.cnt('pzPop') === r.combo, '消える音がコンボ数と同じ回数');
    const pitch = r.log.filter(e => /^pzNote/.test(e.a) && e.vol > .5).map(e => +(12 * (+e.a.slice(6) - 1) + 12 * Math.log2(e.rate)).toFixed(1));
    ok(pitch.length === r.combo && pitch.every((p, i) => !i || p > pitch[i - 1]), 'コンボごとに必ず高くなる（半音）：' + pitch.join(' '));
    ok(r.cnt('pzFinish2') === 1, 'しめの音（大）');
    ok(r.log.filter(e => e.a.startsWith('pz')).every(e => e.ok === on), on ? '全部の音が実際に再生された' : '音なしでも止まらない');
    ok(r.end && r.end.n === r.combo && r.end.small === r.combo - 2 && r.end.inside, '到達コンボ数を表示・盤面からはみ出さない');
    await page.waitForTimeout(1100); ok(!(await label()), '表示が消える');
    if (c.n === '390') {
      r = await run('two'); ok(r.combo === 2 && r.cnt('pzNote1') === 2 && r.cnt('pzFinish') === 0 && r.end.n === 2, '2コンボ'); await page.waitForTimeout(1200);
      r = await run('one'); ok(r.combo === 1 && !r.seen.length && r.cnt('pzPop') === 1 && r.cnt('pzNote1') === 1, '1回だけなら数字は出ない');
      ok(await cmd(), 'つぎの操作に戻る');
      await play('zero'); await page.waitForTimeout(700); ok(await page.evaluate(() => last && last.r.combo === 0 && !log.some(e => /pzPop|pzNote|pzFinish/.test(e.a)) && !Puzzle.busy) && !(await label()), 'そろわないときは操作音だけ');
      // そろわなくても1ターン進む（3→2→1→相手の攻撃→3）
      const st = () => page.evaluate(() => ({ count: Game.top().count, hp: Game.top().me.hp, max: Game.top().me.maxHp, ch: JSON.stringify(Game.top().charges) }));
      await cmd(); let t = await st(); const ch0 = t.ch; ok(t.count === 2 && t.hp === t.max, 'そろわなくても あと3→2');
      const again = async n => { await play('zero'); await page.evaluate(n => { Game.top().count = n; }, n); await page.waitForTimeout(400); await cmd(); return st(); };
      t = await again(2); ok(t.count === 1 && t.hp === t.max, 'あと2→1');
      t = await again(1); ok(t.count === 3 && t.hp < t.max, `あと1で そろわないと相手が攻撃して3に戻る（HP ${t.hp}/${t.max}）`);
      ok(t.ch === ch0, '技のチャージは増えない');
      // つかんだだけ（動かさない）ならターンは減らない
      const b = await page.locator('#pz-board').boundingBox(), q = b.width / 6; await touch('touchStart', b.x + q / 2, b.y + q / 2); await page.waitForTimeout(120); await touch('touchEnd'); await page.waitForTimeout(500);
      ok((await st()).count === 3, 'つかんで離しただけなら減らない');
      ok(await page.evaluate(() => { const s = Sound.diag(); return !/err/.test(s); }), '音源の読込エラーなし：' + await page.evaluate(() => Sound.diag()));
    }
    ok(!errs.length, 'エラーなし ' + errs.join(' / '));
    await ctx.close();
  }
  await browser.close(); server.close(); console.log(bad ? `NG ${bad}件` : 'ALL OK'); process.exit(bad ? 1 : 0);
})();
