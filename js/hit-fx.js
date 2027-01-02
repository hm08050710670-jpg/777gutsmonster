// ============================================================
// 攻撃・被弾の演出（見た目と音だけ。ダメージ計算・ターン・判定には関わらない）
//   const fx = new HitFx();
//   fx.strike('p'|'e', lv)      攻撃する側の動き（ため → 突進 → 当たった瞬間に止まる → 戻る）。戻り値＝当たるまでのコマ数
//   fx.impact('p'|'e', {...})   当たった側の反応（一瞬止まる・のけぞり・火花・画面の揺れ・打撃音）
//   fx.update()                 毎コマ1回。true の間は「ヒットストップ」なので戦闘側も止める
//   fx.pose(who) / fx.shake() / fx.drawBack() / fx.drawFront()   描画用
//   強さ lv は 0〜4（いまひとつ〜ばつぐんの強攻撃）。全体の強さは CONFIG.HIT_FX（1＝標準、0.5＝ひかえめ）
//   音は tools/hit-audio.py で合成（assets/sfx/hit_*.wav）
// ============================================================
class HitFx {
  // lv ごとの値： 止まるコマ数 / 揺れ(px) / 火花の数 / 星の大きさ / のけぞり(px) / 突進の距離(px)
  static get LV() { return { stop: [3, 4, 6, 9, 12], shake: [1, 2, 3, 4, 5], parts: [5, 9, 14, 20, 28], star: [10, 14, 18, 23, 28], knock: [3, 6, 8, 11, 14], reach: [30, 30, 38, 50, 50] }; }
  static get WIND() { return 9; }    // ため
  static get DASH() { return 6; }    // 突進
  static get BACK() { return 14; }   // 戻り
  // タイプごとの色（明るい・基本・濃い）と、かけらの動き（up=上へ流れる力、g=重さ）と形
  static get TYPE() {
    return {
      'ほのお': { c: ['#fff2a0', '#ff9a2a', '#e0341c'], g: -0.10, shape: 'flame' },
      'みず': { c: ['#e4faff', '#62bcff', '#2464d8'], g: 0.20, shape: 'drop' },
      'くさ': { c: ['#eaffa0', '#6fd64a', '#2a8a34'], g: 0.05, shape: 'leaf', slash: true },
      'じめん': { c: ['#f2dcb0', '#b98046', '#6a3f1c'], g: 0.26, shape: 'rock' },
      'でんき': { c: ['#ffffff', '#ffe83a', '#e0a000'], g: 0, shape: 'spark', bolt: true },
      'かぜ': { c: ['#ffffff', '#a4f2e6', '#3cb8ac'], g: -0.02, shape: 'leaf', slash: true },
      'ひかり': { c: ['#ffffff', '#fff0a0', '#ffc83a'], g: -0.03, shape: 'twinkle' },
      'やみ': { c: ['#e6c8ff', '#9a58d8', '#3c1c6a'], g: -0.06, shape: 'flame' },
      'ノーマル': { c: ['#ffffff', '#ffe9a8', '#e8a84a'], g: 0.14, shape: 'spark' },
    };
  }
  constructor() {
    this.power = CONFIG.HIT_FX ?? 1;
    this.calm = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);   // 端末の「視差効果を減らす」：揺れを出さない
    this.atk = null; this.hurt = null; this.stop = 0; this.stopN = 0; this.quake = null; this.parts = [];
  }
  sfx(name, vol, rate) { Sound.playSfx(name, { vol, rate, quiet: true }); }

  strike(who, lv) {
    this.atk = { who, lv, t: 0, reach: who === 'e' ? 50 : HitFx.LV.reach[lv] };
    return HitFx.WIND + HitFx.DASH;
  }
  // opt: { x, y: 当たった場所, type: 技のタイプ, lv: 0〜4, guarded }
  impact(who, opt) {
    const L = HitFx.LV, lv = Math.max(0, Math.min(4, opt.lv)), T = HitFx.TYPE[opt.type] || HitFx.TYPE['ノーマル'], g = !!opt.guarded;
    const c = g ? ['#ffffff', '#bfe0ff', '#5a96e0'] : T.c;
    this.stop = this.stopN = Math.round(L.stop[lv] * this.power);
    const dir = who === 'e' ? 1 : -1;   // のけぞる向き（相手は右上へ、自分は左下へ）
    this.hurt = { who, lv, t: 0, dir, x: Math.round(opt.x), y: Math.round(opt.y), c, guarded: g, bolt: T.bolt && !g, slash: T.slash && !g, knock: L.knock[lv] * (g ? 0.5 : 1), seed: Math.random() * 6.28 };
    const n = (who === 'p' ? 20 : 14) + lv * 3;
    this.quake = { t: n, n, a: this.calm ? 0 : L.shake[lv] * this.power * (who === 'p' ? 1.25 : 1) };
    for (let i = 0; i < L.parts[lv]; i++) {
      const a = Math.random() * 6.28, v = 0.8 + Math.random() * (1.4 + lv * 0.45), life = 16 + Math.random() * 16;
      this.parts.push({ x: opt.x, y: opt.y, vx: Math.cos(a) * v + dir * 0.7, vy: Math.sin(a) * v * 0.8 - 0.5, g: g ? 0.1 : T.g, shape: g ? 'spark' : T.shape, c: c[i % 3], s: 1 + Math.floor(Math.random() * (lv >= 2 ? 3 : 2)), t: life, n: life });
    }
    // 音：当たりの強さで3段階。くらったときは低く重い音、ガードは金属音
    if (g) this.sfx('hitGuard', .8);
    else if (who === 'p') this.sfx('hitHurt', .7 + lv * .08, lv >= 3 ? .9 : 1);
    else this.sfx(lv >= 3 ? 'hit3' : lv === 2 ? 'hit2' : 'hit1', lv === 0 ? .55 : .9);
    if (who === 'p' && !this.calm) this.jolt(g ? 'soft' : 'hard');
  }
  // くらったとき：下のパズルもいっしょに揺らして、自分が受けた感じを出す
  jolt(kind) {
    const el = document.getElementById('puzzle'); if (!el || el.hidden) return;
    el.classList.remove('hurt-hard', 'hurt-soft'); void el.offsetWidth; el.classList.add('hurt-' + kind);
    clearTimeout(this.joltT); this.joltT = setTimeout(() => el.classList.remove('hurt-' + kind), 400);
  }

  update() {
    if (this.quake && --this.quake.t <= 0) this.quake = null;
    if (this.stop > 0) { this.stop--; return true; }
    if (this.atk) {
      const a = this.atk; a.t++;
      if (a.t === HitFx.WIND) this.sfx('hitSwing', a.who === 'e' ? .5 : .35, a.who === 'e' ? .8 : 1);
      if (a.t >= HitFx.WIND + HitFx.DASH + HitFx.BACK) this.atk = null;
    }
    if (this.hurt && ++this.hurt.t >= 30) this.hurt = null;
    for (const p of this.parts) { p.t--; p.x += p.vx; p.y += p.vy; p.vy += p.g; p.vx *= 0.94; if (p.g <= 0) p.vy *= 0.95; }
    this.parts = this.parts.filter(p => p.t > 0);
    return false;
  }

  // ---- 描画 ----
  shake() {
    const q = this.quake; if (!q || !q.a) return { x: 0, y: 0 };
    const a = q.a * q.t / q.n, k = Math.floor(q.t / 2);
    return { x: Math.round((k % 2 ? a : -a) * 2) / 2, y: Math.round(((k >> 1) % 2 ? a : -a)) / 2 };
  }
  // モンスターのずれと変形（足元が基準）。white＝白く光らせる
  pose(who) {
    const r = { x: 0, y: 0, sx: 1, sy: 1, rot: 0, white: false }, a = this.atk, h = this.hurt;
    if (a && a.who === who) {
      const W = HitFx.WIND, D = HitFx.DASH, d = who === 'p' ? 1 : -1; let off, near = 0;
      if (a.t < W) { const k = Math.sin(Math.PI / 2 * a.t / W); off = -7 * k; r.sx = 1 + .07 * k; r.sy = 1 - .1 * k; }
      else if (a.t < W + D) { const k = Math.pow((a.t - W) / D, 2); off = -7 + (a.reach + 7) * k; near = k; r.sx = .96; r.sy = 1.05; }
      else { const k = 1 - Math.sin(Math.PI / 2 * (a.t - W - D) / HitFx.BACK); off = a.reach * k; near = k; }
      const z = who === 'e' ? 1 + .16 * near : 1 - .07 * near;   // 相手は手前に来ると大きく、自分は奥へ行くと少し小さく
      r.x = d * off; r.y = -d * off * .45; r.sx *= z; r.sy *= z;
    }
    if (h && h.who === who) {
      if (this.stop > 0) {   // 止まっている間：つぶれて細かく震える
        r.x += h.dir * h.knock * .4 + (this.stop % 2 ? 1 : -1) * (this.calm ? 0 : 1); r.sx *= h.guarded ? 1 : .9; r.sy *= h.guarded ? 1 : 1.06;
        r.white = this.stopN - this.stop < 4;
      } else {
        const k = h.t < 4 ? .4 + .6 * h.t / 4 : Math.pow(Math.max(0, 1 - (h.t - 4) / 18), 2);
        r.x += h.dir * h.knock * k; r.y += -h.dir * h.knock * .25 * k; r.rot = h.dir * .018 * h.knock * k; r.sy *= 1 - (h.guarded ? 0 : .07) * k;
        r.white = !h.guarded && h.t >= 5 && h.t < 8;
      }
    }
    return r;
  }
  apply(ctx, p, footX, footY) { ctx.translate(footX + p.x, footY + p.y); ctx.rotate(p.rot); ctx.scale(p.sx, p.sy); ctx.translate(-footX, -footY); }

  // 背景の上・モンスターの下：強い当たりのときだけ、背景を沈めて集中線を出す
  drawBack(ctx, W, H) {
    const h = this.hurt; if (!h || h.guarded || h.lv < 3) return;
    const k = this.stop > 0 ? 1 : Math.max(0, 1 - h.t / 12); if (k <= 0) return;
    ctx.fillStyle = `rgba(8,14,26,${.5 * k})`; ctx.fillRect(-8, -8, W + 16, H + 16);
    ctx.fillStyle = `rgba(255,255,255,${.5 * k})`;
    const f = Math.floor((this.stop > 0 ? this.stop : h.t) / 3);
    for (let i = 0; i < 22; i++) {
      const a = i / 22 * 6.283 + Math.sin(i * 7.3 + f * 2.1) * .12, r0 = 38 + (i * 37 + f * 13) % 22;
      for (let r = r0; r < 170; r += 1) { const s = r > r0 + 34 ? 2 : 1; ctx.fillRect(Math.round(h.x + Math.cos(a) * r), Math.round(h.y + Math.sin(a) * r), s, s); }
    }
  }
  // とがった星（1px のドットで塗る）
  star(ctx, cx, cy, R, r, n, rot, col) {
    ctx.fillStyle = col; const M = Math.ceil(R);
    for (let y = -M; y <= M; y++) {
      let from = null;
      for (let x = -M; x <= M + 1; x++) {
        let on = false;
        if (x <= M) { const u = ((Math.atan2(y, x) + rot) / 6.2832 * n % 1 + 1) % 1, e = Math.abs(u - .5) * 2; on = Math.hypot(x, y) <= r + (R - r) * Math.pow(e, 2.2); }
        if (on && from === null) from = x; else if (!on && from !== null) { ctx.fillRect(cx + from, cy + y, x - from, 1); from = null; }
      }
    }
  }
  line(ctx, x0, y0, x1, y1, s) { const n = Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1)); for (let i = 0; i <= n; i++) ctx.fillRect(Math.round(x0 + (x1 - x0) * i / n), Math.round(y0 + (y1 - y0) * i / n), s, s); }
  // モンスターの上：突進の風切り線、当たりの星、火花
  drawFront(ctx, W, H) {
    const a = this.atk, h = this.hurt;
    if (a && a.from && a.t >= HitFx.WIND && a.t < HitFx.WIND + HitFx.DASH + 2 && !this.stop) {
      const p = this.pose(a.who), d = a.who === 'p' ? 1 : -1;
      ctx.fillStyle = 'rgba(255,255,255,.75)';
      for (let i = -2; i <= 2; i++) { const x = a.from.x + p.x - d * (10 + (i & 1) * 6), y = a.from.y + p.y + i * 8, l = 16 + (i & 1) * 8; this.line(ctx, x, y, x - d * l, y + d * l * .45, 1); }
    }
    if (h) {
      const R = HitFx.LV.star[h.lv], age = this.stop > 0 ? 0 : h.t, k = age < 7 ? 1 - age / 7 : 0;
      if (k > 0) {
        const pop = this.stop > 0 ? Math.min(1, .55 + (this.stopN - this.stop) * .25) : 1, S = R * pop * (age ? .6 + .4 * k : 1);
        this.star(ctx, h.x, h.y, S, S * .34, 8, h.seed, h.c[2]); this.star(ctx, h.x, h.y, S * .8, S * .28, 8, h.seed, h.c[1]); this.star(ctx, h.x, h.y, S * .5, S * .22, 8, h.seed, '#ffffff');
      }
      if (age > 0 && age < 12 && h.lv >= 1) {   // 広がる輪
        const r = R * .6 + age * (2 + h.lv * .5), n = Math.ceil(r * 6.3); ctx.fillStyle = h.c[age < 6 ? 0 : 1]; ctx.globalAlpha = 1 - age / 12;
        for (let i = 0; i < n; i++) { const t = i / n * 6.283; ctx.fillRect(Math.round(h.x + Math.cos(t) * r), Math.round(h.y + Math.sin(t) * r * .8), 1, 1); } ctx.globalAlpha = 1;
      }
      if (h.slash && age < 9) {   // くさ・かぜ：ななめの斬り跡
        const len = R * 1.5, q = this.stop > 0 ? Math.min(1, (this.stopN - this.stop + 1) / 3) : 1; ctx.globalAlpha = 1 - age / 9;
        for (let j = -1; j <= 1; j++) for (let i = 0; i <= 40 * q; i++) { const u = i / 40 * 2 - 1, w = Math.round((1 - u * u) * 3); if (w < 1) continue; const x = h.x + u * len + j * 7, y = h.y - u * len * .7 + j * 8 + u * u * 5; ctx.fillStyle = h.c[1]; ctx.fillRect(Math.round(x), Math.round(y), 2, w + 1); ctx.fillStyle = '#fff'; ctx.fillRect(Math.round(x), Math.round(y), 2, Math.max(1, w - 1)); }
        ctx.globalAlpha = 1;
      }
      if (h.bolt && age < 12 && (age >> 1) % 2 === 0) {   // でんき：上から落ちる稲妻
        const s = Math.floor((this.stop + age) / 3); let x = h.x + 6, y = -4, i = 0;
        while (y < h.y) { const nx = h.x + Math.sin(s * 5.1 + i * 2.7) * 9 * (1 - y / (h.y + 20)), ny = Math.min(h.y, y + 9); ctx.fillStyle = h.c[1]; this.line(ctx, x - 1, y, nx - 1, ny, 3); ctx.fillStyle = '#fff'; this.line(ctx, x, y, nx, ny, 1); x = nx; y = ny; i++; }
      }
    }
    for (const p of this.parts) {
      const k = p.t / p.n, x = Math.round(p.x), y = Math.round(p.y), s = Math.max(1, Math.round(p.s * (k > .4 ? 1 : .6))); ctx.fillStyle = p.c;
      if (p.shape === 'flame') { const z = Math.max(1, Math.round((p.s + 2) * k)); ctx.fillRect(x - (z >> 1), y - (z >> 1), z, z); if (z > 2) ctx.fillRect(x, y - z, 1, z); }
      else if (p.shape === 'drop') { ctx.fillRect(x, y, s, s + 1); ctx.fillRect(x, y - 1, 1, 1); }
      else if (p.shape === 'leaf') { const f = Math.floor(p.t / 3) % 2; ctx.fillRect(x, y, f ? s + 2 : 2, f ? 1 : s + 1); ctx.fillRect(x + 1, y + (f ? 1 : -1), f ? s : 1, 1); }
      else if (p.shape === 'rock') { ctx.fillRect(x, y, s + 1, s + 1); }
      else if (p.shape === 'twinkle') { const z = Math.floor(p.t / 4) % 2 ? s + 1 : s; ctx.fillRect(x - z, y, z * 2 + 1, 1); ctx.fillRect(x, y - z, 1, z * 2 + 1); }
      else this.line(ctx, p.x, p.y, p.x - p.vx * 2.5, p.y - p.vy * 2.5, s > 2 ? 2 : 1);
    }
  }
  // 画面全体：強い当たりの一瞬の白、くらったときの赤いふち
  drawScreen(ctx, W, H) {
    const h = this.hurt; if (!h) return;
    if (h.lv >= 3 && !h.guarded && this.stop > 0 && this.stopN - this.stop < 2) { ctx.fillStyle = 'rgba(255,255,255,.45)'; ctx.fillRect(0, 0, W, H); }
    if (h.who === 'p' && !h.guarded) {
      const k = (this.stop > 0 ? 1 : Math.max(0, 1 - h.t / 22)) * (.45 + h.lv * .1), e = 7;
      if (k > 0) for (let i = 0; i < e; i++) { ctx.fillStyle = `rgba(214,26,26,${(k * (1 - i / e)).toFixed(3)})`; const b = i * 3; ctx.fillRect(b, b, W - b * 2, 3); ctx.fillRect(b, H - b - 3, W - b * 2, 3); ctx.fillRect(b, b + 3, 3, H - b * 2 - 6); ctx.fillRect(W - b - 3, b + 3, 3, H - b * 2 - 6); }
    }
  }
}
