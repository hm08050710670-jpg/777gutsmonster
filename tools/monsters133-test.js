// 図鑑133体の組み込みテスト：全員の絵・戦闘・野生の出現・進化・古いセーブ
//   node tools/monsters133-test.js [出力先] [ゲームのフォルダ]
const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const OUT = process.argv[2] || '/tmp/m133'; const ROOT = path.resolve(process.argv[3] || path.join(__dirname, '..')); fs.mkdirSync(OUT, { recursive: true });
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.json': 'application/json', '.ttf': 'font/ttf', '.mp3': 'audio/mpeg', '.wav': 'audio/wav' };
const server = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), p = path.join(ROOT, u === '/' ? '/index.html' : u); fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); r.end(d); }); });
(async () => {
  await new Promise(r => server.listen(0, r)); const url = `http://localhost:${server.address().port}/`;
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true }); const page = await ctx.newPage();
  const errors = []; page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(url); await page.waitForFunction(() => typeof Mon !== 'undefined' && Mon.isReady() && Game.top()); await page.waitForTimeout(800);
  let bad = 0; const ok = (c, t, x = '') => { if (!c) bad++; console.log(c ? 'OK ' : 'NG ', t, x); };

  const r1 = await page.evaluate(async () => {
    const ids = Object.keys(DATA.MONSTERS), px = await (await fetch('assets/monsters_px.json')).json();
    const c = document.createElement('canvas'); c.width = c.height = 200; const g = c.getContext('2d', { willReadFrequently: true });
    const blank = (id, back) => { g.clearRect(0, 0, 200, 200); Mon.draw(g, id, 40, 40, 4, false, back); return !g.getImageData(0, 0, 200, 200).data.some((v, i) => i % 4 === 3 && v); };
    return { n: ids.length, noPx: ids.filter(i => !px[i] || !px[i].b), blank: ids.filter(i => blank(i, false) || blank(i, true)),
      dupName: ids.map(i => DATA.MONSTERS[i].name).filter((n, i, a) => a.indexOf(n) !== i), noMon: ids.filter(i => !Mon.has(i)),
      badStat: ids.filter(i => { const m = makeMonster(i, 50); return !(m.hp > 0 && m.atk > 0 && m.moves.length); }) };
  });
  ok(r1.n === 135, '有効なモンスター数（図鑑133＋ブブ・マントウ）', r1.n);
  for (const k of ['noPx', 'blank', 'dupName', 'noMon', 'badStat']) ok(!r1[k].length, k + ' なし', r1[k].join(','));

  const r2 = await page.evaluate(() => {   // 各マップで実際の抽選を回す
    const evolved = new Set(Object.values(DATA.MONSTERS).filter(d => d.evo).map(d => d.evo[0])), old = new Set(['kinomino', 'nyakimino', 'honeybal']), seen = {}, wrong = [];
    const push = Game.push; let got; Game.push = s => { got = s.enemy; };
    for (const m of Object.keys(DATA.MAPS)) { if (!DATA.MAPS[m].encounters) continue; seen[m] = {}; for (let i = 0; i < 4000; i++) { startWildBattle(m, () => {}); seen[m][got.id] = 1; if (evolved.has(got.id) && !old.has(got.id)) wrong.push(got.id); } }
    Game.push = push;
    const all = new Set(Object.values(seen).flatMap(o => Object.keys(o))), want = Object.values(WILD_ADD).flatMap(t => t.ids);
    return { wrong: [...new Set(wrong)], missing: want.filter(i => !all.has(i)), want: want.length, dup: want.length - new Set(want).size, per: Object.fromEntries(Object.entries(seen).map(([k, v]) => [k, Object.keys(v).length])) };
  });
  ok(!r2.wrong.length, '新しい進化後は野生に出ない', r2.wrong.join(',')); ok(!r2.missing.length && !r2.dup && r2.want === 63, '進化しない姿・進化前の63体が全員野生に出る', JSON.stringify(r2.per));

  const r2b = await page.evaluate(() => {   // バンカニはバンカーだけ：草むら・バンカーのマスに実際に着いたときの抽選で確かめる
    const push = Game.push, rnd = Math.random, out = {}; let got = null; Game.push = s => { if (s.enemy) got = s.enemy.id; };
    for (const [k, m] of Object.entries(DATA.MAPS)) { if (!m.encounters) continue;
      for (const ch of ['T', 'K']) { const y = m.rows.findIndex(r => r.includes(ch)); if (y < 0) continue; const x = m.rows[y].indexOf(ch), seen = {};
        const st = Save.newGame('T', 'm'); st.party = [makeMonster('kokegame', 10)]; Party.full(st); st.map = k; st.x = x; st.y = y; st.flags = { starter: true }; Game.state = st; const f = new FieldScene(); f.enter && f.enter();
        for (let i = 0; i < 6000; i++) { got = null; f.onArrive(); if (got) seen[got] = (seen[got] || 0) + 1; } out[k + ':' + ch] = seen; } }
    Game.push = push; return out;
  });
  const grass = Object.entries(r2b).filter(([k]) => k.endsWith(':T')), sand = Object.entries(r2b).filter(([k]) => k.endsWith(':K'));
  ok(grass.length && grass.every(([, s]) => Object.keys(s).length && !s.bankani), '草むらにバンカニは出ない', grass.map(([k, s]) => k + Object.keys(s).length).join(' '));
  ok(sand.length && sand.every(([, s]) => s.bankani), 'バンカーにはバンカニが出る', JSON.stringify(Object.fromEntries(sand)));

  const r3 = await page.evaluate(() => {   // 手に入れる道（最初の3体・野生・進化）が無い個体
    const got = new Set([...DATA.STARTERS, ...Object.values(DATA.MAPS).flatMap(m => [...(m.encounters || []), ...(m.bunker || [])].map(e => e.id))]);
    for (let i = 0; i < 5; i++) for (const g of [...got]) { const e = DATA.MONSTERS[g].evo; if (e) got.add(e[0]); }
    return Object.keys(DATA.MONSTERS).filter(i => !got.has(i));
  }); console.log('INFO 入手方法なし:', r3.join(',') || 'なし');

  ok(await page.evaluate(() => 'kawana abiko yokohama hirono akagi biwako seta hamano hirakawa mishima otaru resamu soubu takanodai narita bouso dangoru ranzan sagami totsuka fuchu wagou'.split(' ').every(i => !DATA.MONSTERS[i].evo) && DATA.MONSTERS.nidomu.type === 'じめん'), '図鑑で進化が未設定の個体は進化しない／ニドムはじめん');

  // 実際の戦闘に勝って進化する
  for (const [from, lv, to] of [['dorogamo', 15, 'numagamo'], ['binkon', 23, 'flagcon'], ['tanupon', 15, 'tanugoru'], ['hinoshishi', 13, 'shishiburn'], ['shishiburn', 27, 'shishivolke']]) {
    await page.evaluate(([f, l]) => { const st = Save.newGame('T', 'm'); st.party = [makeMonster(f, l)]; Party.full(st); st.map = 'road'; st.x = 7; st.y = 5; st.flags = { starter: true }; Game.state = st; Game.replace(new FieldScene()); Game.push(new BattleScene({ enemy: makeMonster('shibatta', 3), bg: 'fairway', onEnd: () => {} })); }, [from, lv]);
    for (let i = 0; i < 400; i++) {
      const s = await page.evaluate(() => { const t = Game.top(); if (t.constructor.name !== 'BattleScene') return 'end'; if (t.mode === 'command') { t.enemy.hp = 1; t.me.exp = 99999; t.onPuzzle({ combo: 1, total: 3, counts: {}, groups: [{ color: t.colors.small, n: 3 }] }); } return t.mode; });
      if (s === 'end' || await page.evaluate(t => Game.state.party[0].id === t, to)) break; if (s === 'stats') await page.keyboard.press('z', { delay: 80 }); await page.waitForTimeout(60);
    }
    const m = await page.evaluate(() => Game.state.party[0]); ok(m.id === to, `進化 ${from} → ${to}`, `${m.name} Lv${m.level}`);
  }
  // 古いセーブ・セーブコードがそのまま読める
  const r5 = await page.evaluate(() => { const st = Save.newGame('T', 'm'); st.party = ['morigame', 'nidomu', 'bubu'].map(i => makeMonster(i, 9)); st.box = [makeMonster('bankani', 5)]; const code = Save.encode(st); Save.store(st); const a = Save.load(), d = Save.decode(code); return [a.party.map(m => m.id + m.name).join(), d.party.length, d.box.length]; });
  ok(r5[0] === 'morigameモリガメ,nidomuニドム,bubuブブ' && r5[1] === 3 && r5[2] === 1, '今までのセーブとセーブコード', r5.join(' / '));

  // 見た目：戦闘画面と全員の一覧
  for (const [en, me] of [['hinoshishi', 'shishiburn'], ['shishiburn', 'hinoshishi'], ['abiko', 'yokohama'], ['kaledonian', 'matsuboking'], ['sodegaura', 'flagcon']]) {
    await page.evaluate(([e, m]) => { const st = Save.newGame('T', 'm'); st.party = [makeMonster(m, 10)]; Party.full(st); st.map = 'road'; Game.state = st; Game.replace(new FieldScene()); Game.push(new BattleScene({ enemy: makeMonster(e, 8), bg: 'fairway', onEnd: () => {} })); }, [en, me]);
    await page.waitForFunction(() => Game.top().mode === 'command', null, { timeout: 15000 }); await page.screenshot({ path: `${OUT}/battle_${en}.png` });
  }
  const data = await page.evaluate(() => { const ids = Object.keys(DATA.MONSTERS), c = document.createElement('canvas'); c.width = 15 * 132; c.height = 9 * 100; const g = c.getContext('2d'); g.fillStyle = '#dfe9cf'; g.fillRect(0, 0, c.width, c.height); g.fillStyle = '#000'; g.font = '12px DotGothic16'; ids.forEach((id, i) => { const x = i % 15 * 132, y = (i / 15 | 0) * 100; g.fillText(DATA.MONSTERS[id].name, x + 4, y + 12); Mon.draw(g, id, x + 2, y + 20, 3); Mon.draw(g, id, x + 68, y + 20, 3, false, true); }); return c.toDataURL(); });
  fs.writeFileSync(`${OUT}/all.png`, Buffer.from(data.split(',')[1], 'base64'));
  console.log('ERRORS:', errors.length ? errors : 'none', 'NG:', bad); await b.close(); server.close(); process.exit(bad || errors.length ? 1 : 0);
})();
