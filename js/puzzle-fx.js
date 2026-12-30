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
  let lastTick = 0, steps = 0, note = [], hideT = 0;
  let layer = null, counter = null;

  function ensure() {
    if (!layer) {
      layer = document.createElement('div'); layer.className = 'pz-fx';
      counter = document.createElement('div'); counter.className = 'pz-combo'; counter.hidden = true;
      counter.innerHTML = '<b></b><i>COMBO</i><em></em>';
    }
    if (layer.parentNode !== board) { layer.textContent = ''; layer.appendChild(counter); counter.hidden = true; board.appendChild(layer); }   // 盤面を作り直すと消えるので付け直す
  }
  // 同じアニメーションを最初からやり直す
  function replay(el, cls) { el.classList.remove(cls); void el.offsetWidth; el.classList.add(cls); }
  const levelOf = n => (n >= 8 ? 4 : n >= 6 ? 3 : n >= 4 ? 2 : 1);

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
      ensure(); clearTimeout(hideT);
      sfx('pzPop', .5); rise(n); burst(g);
      if (n < 2) { counter.hidden = true; return; }
      counter.hidden = false; counter.dataset.lv = levelOf(n); counter.classList.remove('end', 'out');
      counter.children[0].textContent = n; counter.children[2].textContent = '';
      replay(counter, 'hit');
      if (n >= 4) replay(board, 'pz-shake');
    },
    drop() { sfx('pzDrop', .45); },
    // 連鎖が終わったとき：到達したコンボ数を大きく見せてから消す
    end(n) {
      if (n < 2) return;
      ensure();
      if (n >= 3) sfx(n >= 6 ? 'pzFinish2' : 'pzFinish', .6);
      counter.children[2].textContent = n >= 8 ? 'EXCELLENT!!' : n >= 6 ? 'GREAT!!' : n >= 4 ? 'NICE!' : '';
      counter.classList.remove('hit'); replay(counter, 'end');
      hideT = setTimeout(() => { counter.classList.add('out'); hideT = setTimeout(() => { counter.hidden = true; }, 220); }, 1000);
    },
  };
};
