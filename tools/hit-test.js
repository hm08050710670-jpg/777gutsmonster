// 攻撃・被弾の演出テスト：node tools/hit-test.js [出力フォルダ] [index.html の場所]
//   FILM=1 なら検証のかわりに動画用の連番画像（30コマ/秒）を撮る
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const OUT = process.argv[2] || '/tmp/hit-shots', ROOT = path.resolve(process.argv[3] || path.join(__dirname, '..')), FILM = process.env.FILM; fs.mkdirSync(OUT, { recursive: true });
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.png': 'image/png', '.webp': 'image/webp', '.json': 'application/json' };
const server = http.createServer((q, r) => { const p = path.join(ROOT, q.url === '/' ? 'index.html' : decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); r.end(d); }); });
let bad = 0;
const setup = ([me, en, mute]) => {
  const s = Save.newGame('テスト', 'm'); s.party = [makeMonster(me, 10)]; Party.full(s); if (mute) s.settings.bgm = false; Game.state = s;
  window.log = window.log || []; if (!window.hooked) { window.hooked = 1; const f = Sound.playSfx; Sound.playSfx = (a, o) => { const r = f(a, o); log.push({ t: performance.now(), a, ok: !!r, vol: (o && o.vol) || 1, rate: (o && o.rate) || 1 }); return r; }; }
  const e = makeMonster(en, 10); e.hp = e.maxHp = 200; e.atk = 40; s.party[0].hp = s.party[0].maxHp = 90; Game.replace(new TitleScene()); Game.push(new BattleScene({ enemy: e }));
};
// 色の役割で盤面を消したことにする
const fire = (...g) => { const b = Game.top(); b.onPuzzle({ combo: g.length, groups: g.map(([k, n]) => ({ color: b.colors[k], n })) }); };
(async () => {
  await new Promise(r => server.listen(0, r)); const url = `http://localhost:${server.address().port}/`;
  const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  if (FILM) {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }), page = await ctx.newPage();
    await page.clock.install(); await page.goto(url); for (let i = 0; i < 40; i++) { await page.clock.runFor(50); await page.waitForTimeout(25); }
    await page.evaluate(() => { let s = 11; Math.random = () => (s = (s * 16807) % 2147483647) / 2147483647; }); let n = 0;
    await page.evaluate(() => { window.log = []; window.F = 0; window.hooked = 1; const f = Sound.playSfx; Sound.playSfx = (a, o) => { log.push({ f: window.F, a, vol: (o && o.vol) || 1, rate: (o && o.rate) || 1 }); return f(a, o); }; });
    const shot = async k => { for (let i = 0; i < k; i++) {
      await page.clock.runFor(33.4); await page.evaluate(f => { window.F = f; document.getAnimations().forEach(a => { if (a.playState === 'running') { a.pause(); a.currentTime = 0; } else if (a.playState === 'paused') { a.currentTime += 33.4; if (a.currentTime >= a.effect.getComputedTiming().endTime) a.finish(); } }); }, n + 1);
      await page.screenshot({ path: `${OUT}/${String(n++).padStart(4, '0')}.png`, scale: 'css' }); } };
    const cmd = async () => { for (let i = 0; i < 200 && !(await page.evaluate(() => Game.top().mode === 'command')); i++) await page.clock.runFor(33.4); };
    const scene = async (me, en, acts) => { await page.evaluate(setup, [me, en]); await cmd(); await page.evaluate(() => { Game.top().count = 9; }); await shot(6);
      for (const [g, len, c] of acts) { await page.evaluate(([c]) => { const b = Game.top(); b.count = c || 9; }, [c]); await page.evaluate(`(${fire})(...${JSON.stringify(g)})`); await shot(len); await cmd(); } };
    await scene('hinoshishi', 'kokegame', [[[['small', 3]], 32], [[['mid', 5]], 38], [[['strong', 5], ['strong', 5]], 50], [[], 46, 1], [[['guard', 4]], 62, 1]]);
    await scene('amepiyo', 'hinoshishi', [[[['strong', 5], ['strong', 5]], 50]]);
    fs.writeFileSync(`${OUT}/log.json`, JSON.stringify(await page.evaluate(() => log))); console.log('frames', n); await browser.close(); server.close(); return;
  }
  await Promise.all([{ n: '390', w: 390, h: 844 }, { n: '320', w: 320, h: 568 }, { n: '430', w: 430, h: 932 }, { n: 'mute', w: 390, h: 844, mute: 1 }, { n: 'nosfx', w: 390, h: 844, nosfx: 1 }, { n: 'calm', w: 390, h: 844, calm: 1 }].map(async c => {
    const ok = (v, m) => { if (!v) bad++; console.log(`[${c.n}]${v ? ' ok ' : ' NG '}${m}`); };
    const ctx = await browser.newContext({ viewport: { width: c.w, height: c.h }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, reducedMotion: c.calm ? 'reduce' : 'no-preference' }), page = await ctx.newPage(), errs = [];
    page.on('pageerror', e => errs.push(e.message)); if (c.nosfx) await page.route(/hit_/, r => r.abort());
    await page.goto(url); await page.waitForTimeout(700); await page.touchscreen.tap(c.w / 2, c.h / 4); await page.waitForTimeout(1200);
    await page.evaluate(setup, ['hinoshishi', 'kokegame', c.mute]);
    const cmd = async () => { const t = Date.now(); while (Date.now() - t < 15000) { if (await page.evaluate(() => Game.top().mode === 'command')) return Date.now() - t; await page.waitForTimeout(30); } return -1; };
    const go = async (g, count) => { await page.evaluate(k => { Game.top().count = k; log.length = 0; window.hp = [Game.top().me.hp, Game.top().enemy.hp]; }, count); await page.evaluate(`(${fire})(...${JSON.stringify(g)})`); return cmd(); };
    const st = () => page.evaluate(() => ({ log: log.map(x => x.a), heard: log.filter(x => x.a.startsWith('hit')).every(x => x.ok), dMe: hp[0] - Game.top().me.hp, dEn: hp[1] - Game.top().enemy.hp }));
    await cmd(); let t, r;
    for (const [name, g, snd] of [['小攻撃', [['small', 3]], 'hit2'], ['中攻撃', [['mid', 5]], 'hit3'], ['強攻撃', [['strong', 5], ['strong', 5]], 'hit3']]) {   // ほのお→くさ＝ばつぐん（1段強い）
      t = await go(g, 9); r = await st(); ok(t > 0 && r.dEn > 0 && r.dMe === 0 && r.log.filter(a => a === snd).length === 1, `${name}：${snd} 1回・ダメージ${r.dEn}・${t}ms で操作に戻る`);
    }
    if (!c.mute && !c.nosfx) ok(r.heard, '打撃音が鳴っている');
    t = await go([], 1); r = await st(); ok(t > 0 && r.dMe > 0 && r.log.filter(a => a === 'hitHurt').length === 1, `被弾：ダメージ${r.dMe}・${t}ms で操作に戻る`);
    await page.waitForTimeout(450); ok(await page.evaluate(() => !document.getElementById('puzzle').className.includes('hurt')), '被弾の揺れが残らない');
    t = await go([['guard', 4]], 1); r = await st(); ok(t > 0 && r.log.includes('hitGuard') && !r.log.includes('hitHurt'), `ガード：金属音・ダメージ${r.dMe}`);
    if (c.n === '390') {
      for (const type of await page.evaluate(() => Object.keys(HitFx.TYPE))) {   // 全タイプの当たり
        await page.evaluate(ty => { const b = Game.top(), e = b.enemyBox(); b.fx.impact('e', { x: e.cx - 6, y: e.cy + 4, type: ty, lv: 3 }); }, type); await page.waitForTimeout(190); await (await page.$('#screen-wrap')).screenshot({ path: `${OUT}/type_${Object.keys(await page.evaluate(() => HitFx.TYPE)).indexOf(type)}.png` }); await page.waitForTimeout(700);
      }
      await page.evaluate(() => { Game.top().enemy.hp = 1; }); await page.evaluate(`(${fire})(['small',3])`); for (let i = 0; i < 120 && await page.evaluate(() => Game.top() instanceof BattleScene); i++) await page.waitForTimeout(100);
      ok(await page.evaluate(() => !(Game.top() instanceof BattleScene)), 'とどめ → 戦闘終了まで進む');
      await page.evaluate(setup, ['hinoshishi', 'kokegame']); await cmd(); await page.evaluate(() => { Game.top().me.hp = 1; }); await page.evaluate(() => { Game.top().count = 1; }); await page.evaluate(`(${fire})()`); for (let i = 0; i < 120 && await page.evaluate(() => Game.top() instanceof BattleScene); i++) await page.waitForTimeout(100);
      ok(await page.evaluate(() => !(Game.top() instanceof BattleScene)), '自分が倒れる → 戦闘終了まで進む');
    }
    ok(!errs.length, 'エラーなし ' + errs.join(' / ')); await ctx.close();
  }));
  await browser.close(); server.close(); console.log(bad ? `NG ${bad}件` : 'ALL OK'); process.exit(bad ? 1 : 0);
})();
