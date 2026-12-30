// ============================================================
// パズルの気持ちよさ：操作音・消える音・コンボボイス・コンボ数の表示（見た目と音だけ。判定・チャージ・ダメージには関わらない）
//   const fx = PuzzleFx(boardEl);  fx.grab() / fx.tick() / fx.match(group, n) / fx.drop() / fx.end(n)
//   音は tools/puzzle-audio.py で合成（assets/sfx/pz_*.wav, assets/sfx/combo/）
// ============================================================
const PuzzleFx = board => {
  // コンボごとに上がる音階（半音）。ト長調の5音なので、野生戦・ライバル戦のBGMとぶつからない
  const SCALE = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21];
  const WALK = [0, 2, 4, 7, 9, 7, 4, 2];   // 動かす音のゆらぎ
  const rate = semi => Math.pow(2, semi / 12);
  const sfx = (name, vol, r) => Sound.playSfx(name, { vol, rate: r, quiet: true });
  let lastTick = 0, steps = 0, voice = null, hideT = 0;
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
  function say(n) {
    if (voice) voice.stop(.03);   // 前の声を短く切って、つぎの数を言う
    voice = n >= 2 ? sfx('combo' + Math.min(n, 20), 1.15) : null;
  }
  return {
    grab() { steps = 0; sfx('pzGrab', .5); },
    tick() {
      const t = performance.now(); if (t - lastTick < 28) return; lastTick = t;   // 速く動かしても音が団子にならないように
      sfx('pzTick', .55, rate(WALK[steps++ % WALK.length] / 2));
    },
    match(g, n) {
      ensure(); clearTimeout(hideT);
      sfx('pzMatch', .75, rate(n <= SCALE.length ? SCALE[n - 1] : 24));
      say(n); burst(g);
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
