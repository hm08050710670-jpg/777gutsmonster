// ============================================================
// パズルの気持ちよさ：操作音・コンボごとに高くなる音・コンボ数の表示（見た目と音だけ。判定・チャージ・ダメージには関わらない）
//   const fx = PuzzleFx(boardEl);  fx.grab() / fx.tick() / fx.match(group, n) / fx.drop() / fx.end(n)
//   音は tools/puzzle-audio.py で合成（assets/sfx/pz_*.wav）
// ============================================================
const PuzzleFx = board => {
  // コンボごとに1段ずつ上がる音階（ト長調のドレミファソラシ＝半音の数）。野生戦・ライバル戦のBGMと同じ調なのでぶつからない
  const SCALE = [0, 2, 4, 5, 7, 9, 11], TOP = 21;   // 3オクターブぶん。21コンボ以降は一番上の音のまま
  const WALK = [0, 2, 4, 7, 9, 7, 4, 2];   // 動かす音のゆらぎ
  const rate = semi => Math.pow(2, semi / 12);
  const sfx = (name, vol, r) => Sound.playSfx(name, { vol, rate: r, quiet: true });
  let lastTick = 0, steps = 0, note = [];
  let layer = null, cv = null, labels = [], ended = 0, raf = 0;
  if (document.fonts) document.fonts.load('40px PzCombo', 'Combo 8').catch(() => {});

  function ensure() {
    if (!layer) {
      layer = document.createElement('div'); layer.className = 'pz-fx';
      cv = document.createElement('canvas'); cv.className = 'pz-combo';
    }
    if (layer.parentNode !== board) { layer.textContent = ''; layer.appendChild(cv); labels = []; ended = 0; board.appendChild(layer); }   // 盤面を作り直すと消えるので付け直す
  }
  // 同じアニメーションを最初からやり直す
  function replay(el, cls) { el.classList.remove(cls); void el.offsetWidth; el.classList.add(cls); }

  // ---- コンボ数の文字：消えた場所に大きく出て、つぎのコンボが来ると小さくなってその場に残る ----
  //   端末によって文字の縁取りの出方が変わらないよう、CSS ではなく canvas に描く
  const BIG = .17, SMALL = .062, SHOW = 1000, OUT = 220;   // 文字の大きさ（盤面の幅に対する比）、最後に見せる時間・消える時間（ms）
  // 色は1コンボごとに変わる：2 白、3 水色、4 黄色、5 オレンジ、6 赤、7以上 レインボー。[上, 中, 下] で上を明るくしてつやを出す
  const COLORS = [['#ffffff', '#ffffff', '#dff1ff'], ['#ffffff', '#7fecff', '#1fc0ff'], ['#ffffd0', '#fff02e', '#ffc400'], ['#fff0a0', '#ffac1f', '#ff6a00'], ['#ffc0a0', '#ff4030', '#ea0f1e']];
  const RAINBOW = ['#3fd6ff', '#4dffb0', '#e4ff3a', '#ffd21f', '#ff8a2e', '#ff4d9a'];
  function paint(g, n, x, w, base, z) {   // x = 文字の左端、w = 全体の幅、base = 文字の下端
    const c = COLORS[n - 2], p = c ? g.createLinearGradient(0, base - z * 1.2, 0, base) : g.createLinearGradient(x, 0, x + w, 0);
    if (c) { p.addColorStop(.08, c[0]); p.addColorStop(.5, c[1]); p.addColorStop(1, c[2]); } else RAINBOW.forEach((v, i) => p.addColorStop(i / 5, v));
    return p;
  }
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const font = z => `${z}px PzCombo, Arial Narrow, Arial, sans-serif`;
  // 1文字ずつ少し間をあけて並べる（縁取りで字がくっつかないように）。戻り値 w = 全体の幅
  function layout(g, n, z) {
    const out = []; let x = 0;
    for (const [t, s] of [['Combo', z], [String(n), z * 1.3]]) { g.font = font(s); for (const c of t) { out.push([c, x, s]); x += g.measureText(c).width + z * .045; } x += z * .16; }
    return { out, w: x - z * .205 };
  }
  function word(g, n, x, y, z, alpha) {   // (x, y) を中心に「Combo 8」
    const { out, w } = layout(g, n, z), base = y + z * .52;
    g.globalAlpha = alpha; g.lineJoin = 'round'; g.textAlign = 'left'; g.textBaseline = 'alphabetic';
    g.strokeStyle = '#0a0f0a'; g.lineWidth = z * .26; for (const [c, px, s] of out) { g.font = font(s); g.strokeText(c, x - w / 2 + px, base); }
    g.fillStyle = paint(g, n, x - w / 2, w, base, z); for (const [c, px, s] of out) { g.font = font(s); g.fillText(c, x - w / 2 + px, base); }
  }
  function draw() {
    raf = 0; const W = board.clientWidth, H = board.clientHeight, d = Math.min(3, window.devicePixelRatio || 1), t = performance.now(), g = cv.getContext('2d');
    if (cv.width !== Math.round(W * d) || cv.height !== Math.round(H * d)) { cv.width = Math.round(W * d); cv.height = Math.round(H * d); }
    g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, W, H);
    const e = ended ? t - ended : -1;
    if (!labels.length || e > SHOW + OUT) { labels = []; ended = 0; g.globalAlpha = 1; return; }
    cv.style.opacity = e > SHOW ? 1 - (e - SHOW) / OUT : 1;   // 最後は全体をすっと消す
    const top = labels[labels.length - 1];
    for (const l of labels) {
      let z, x, y, a = 1;
      const fit = (z, x, y) => { const w = layout(g, l.n, z).w / 2 + z * .15, h = z * .8; return [clamp(x, w, W - w), clamp(y, h, H - h)]; };   // 盤面からはみ出さない
      if (l !== top) {   // 前のコンボ：小さくなって残る
        const p = clamp((t - l.shrunk) / 110, 0, 1); z = W * (BIG + (SMALL - BIG) * p); [x, y] = fit(z, l.x * W, l.y * H);
        if (e >= 0) a = 1 - clamp(e / 160, 0, 1);
      } else {
        const p = clamp((t - l.born) / 130, 0, 1), q = e < 0 ? 0 : clamp(e / 180, 0, 1), k = 1 - (1 - q) ** 3;
        z = W * BIG * (1 + .4 * (1 - p) ** 2) * (1 + .22 * k); [x, y] = fit(z, l.x * W, l.y * H);
        x += (W / 2 - x) * k; y += (H / 2 - y) * k;   // 最後は真ん中へ
      }
      if (a > 0) word(g, l.n, x, y, z, a);
    }
    g.globalAlpha = 1; raf = requestAnimationFrame(draw);
  }
  function show(g, n) {
    const t = performance.now(); if (ended) { labels = []; ended = 0; }
    let x = 0, y = 0; for (const [r, c] of g.cells) { x += (c + .5) / 6; y += (r + .5) / 5; } x /= g.cells.length; y /= g.cells.length;
    // 小さく残っている文字と重なるときは、下（いっぱいなら上）へずらす
    for (let i = 0, dir = 1; i < 12 && labels.some(l => Math.abs(l.x - x) < .2 && Math.abs(l.y - y) < .095); i++) { y += .1 * dir; if (y > .93) { dir = -1; y = .93 - .1; } }
    if (labels.length) labels[labels.length - 1].shrunk = t;
    labels.push({ n, x, y: Math.max(.07, y), born: t, shrunk: 0 });
    if (!raf) raf = requestAnimationFrame(draw);
  }

  function burst(g) {
    const cell = board.clientWidth / 6, col = (CONFIG.SKILL_RING_COLORS || {})[g.color] || '#fff';
    for (const [r, c] of g.cells) {
      const d = document.createElement('div'); d.className = 'pz-burst';
      d.style.cssText = `left:${c * cell}px;top:${r * cell}px;width:${cell}px;height:${cell}px;--c:${col}`;
      layer.appendChild(d); setTimeout(() => d.remove(), 460);
    }
  }
  // n コンボ目の音：1段ずつ高く、少しずつ大きく。4コンボからは3度上の音も重ねて華やかにする
  function ring(step, vol) { return sfx('pzNote' + (Math.floor(step / 7) + 1), vol, rate(SCALE[step % 7])); }
  function rise(n) {
    note.forEach(x => x && x.stop(.1));   // 前の音を短く消して、上がったことがはっきり聞こえるようにする
    const step = Math.min(n, TOP) - 1;
    note = [ring(step, Math.min(1, .7 + n * .04))];
    if (n >= 4 && step + 2 < TOP) note.push(ring(step + 2, .35));
  }
  return {
    grab() { steps = 0; sfx('pzGrab', .5); },
    tick() {
      const t = performance.now(); if (t - lastTick < 28) return; lastTick = t;   // 速く動かしても音が団子にならないように
      sfx('pzTick', .55, rate(WALK[steps++ % WALK.length] / 2));
    },
    match(g, n) {
      ensure(); sfx('pzPop', .5); rise(n); burst(g);
      if (n < 2) { labels = []; ended = 0; return; }
      show(g, n);
      if (n >= 4) replay(board, 'pz-shake');
    },
    drop() { sfx('pzDrop', .45); },
    // 連鎖が終わったとき：到達したコンボ数を大きく見せてから消す
    end(n) {
      if (n < 2) return;
      ensure();
      if (n >= 3) sfx(n >= 6 ? 'pzFinish2' : 'pzFinish', .6);
      ended = performance.now(); if (!raf) raf = requestAnimationFrame(draw);
    },
    get state() { return { n: labels.length ? labels[labels.length - 1].n : 0, small: Math.max(0, labels.length - 1), ended: !!ended }; },   // 確認用
  };
};
