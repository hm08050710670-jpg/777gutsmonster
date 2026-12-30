// ============================================================
// BGM（Web Audio API：ループ再生・切替時のフェード・iOSのアンロック対応）
//   Sound.play('town') / Sound.stop() / Sound.setEnabled(bool)
//   トラック定義は DATA.BGM（data.js）
// ============================================================
const Sound = (() => {
  let ctx = null, gain = null;
  let buffers = {};        // name -> AudioBuffer
  let loading = {};        // name -> Promise
  let current = null;      // { name, src, gain }
  let wanted = null;       // アンロック前に要求された曲
  let enabled = true;
  let unlocked = false;
  const FADE = 0.4;

  function readEnabled() {
    const st = Game.state;
    return st && st.settings ? st.settings.bgm !== false : enabled;
  }

  // iOS: 最初のタップ/キー操作の中で AudioContext を作る
  function unlock() {
    if (unlocked) { if (ctx && ctx.state === 'suspended') ctx.resume(); return; }
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      ctx = new AC();
      gain = ctx.createGain(); gain.gain.value = 0.7; gain.connect(ctx.destination);
      unlocked = true;
      ctx.resume();
      // 全曲・効果音を先読み
      Object.keys(DATA.BGM || {}).forEach(load);
      Object.keys(DATA.SFX || {}).forEach(loadSfx);
      if (wanted) { const w = wanted; wanted = null; play(w); }
    } catch (e) { console.warn('AudioContext 作成失敗', e); }
  }
  function installUnlock() {
    const h = () => { unlock(); };
    ['pointerdown', 'touchend', 'keydown'].forEach(ev => document.addEventListener(ev, h, { passive: true }));
  }

  // data: URI でも通常URLでも読み込める
  async function fetchBytes(url) {
    if (url.startsWith('data:')) {
      const b64 = url.slice(url.indexOf(',') + 1);
      const bin = atob(b64); const arr = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
      return arr.buffer;
    }
    const r = await fetch(url); return await r.arrayBuffer();
  }
  function load(name) {
    if (buffers[name] || loading[name] || !ctx) return loading[name];
    const url = DATA.BGM[name]; if (!url) return null;
    loading[name] = fetchBytes(url)
      .then(bytes => new Promise((res, rej) => ctx.decodeAudioData(bytes, res, rej)))
      .then(buf => { buffers[name] = buf; if (current && current.name === name && !current.src) start(name); })
      .catch(e => { console.warn('BGM 読込失敗', name, e); delete loading[name]; });
    return loading[name];
  }

  // ---- 効果音：一度だけ鳴らす。戻り値は { start: 音声時計での開始時刻, duration: 秒 }。鳴らせないときは null（ミュート・未アンロック・未読込）----
  let sfxBuf = {}, sfxLoading = {}, sfxErr = {}, lastSfx = '-';   // sfxErr/lastSfx は設定画面の診断表示用
  function loadSfx(name) {
    if (sfxBuf[name] || sfxLoading[name] || !ctx) return sfxLoading[name];
    const url = (DATA.SFX || {})[name]; if (!url) return null;
    sfxLoading[name] = fetchBytes(url)
      .then(bytes => new Promise((res, rej) => ctx.decodeAudioData(bytes, res, rej)))
      .then(buf => { sfxBuf[name] = buf; delete sfxErr[name]; })
      .catch(e => { console.warn('SFX 読込失敗', name, e); sfxErr[name] = String(e && (e.message || e.name || e)).slice(0, 24); delete sfxLoading[name]; });
    return sfxLoading[name];
  }
  //   opt（省略可）：{ vol: 音量の倍率, rate: 再生速度＝音程, quiet: true なら診断表示を書き換えない }
  function playSfx(name, opt) {
    const o = opt || {}, prev = lastSfx, r = playSfxRaw(name, o);
    if (o.quiet) lastSfx = prev;
    return r;
  }
  function playSfxRaw(name, o) {
    if (!readEnabled()) { lastSfx = 'off'; return null; }
    if (!unlocked || !ctx) { lastSfx = 'locked'; return null; }
    const buf = sfxBuf[name]; if (!buf) { loadSfx(name); lastSfx = sfxErr[name] ? 'err:' + sfxErr[name] : 'loading'; return null; }   // 間に合わなければ今回は鳴らさない（次回から鳴る）
    if (ctx.state !== 'running') ctx.resume();
    lastSfx = `ok ${ctx.state}`;
    const g = ctx.createGain(); g.gain.value = (CONFIG.SFX_VOLUME || 1) * (o.vol || 1); g.connect(gain);
    const src = ctx.createBufferSource(); src.buffer = buf; src.loop = false; src.playbackRate.value = o.rate || 1; src.connect(g);
    const start = ctx.currentTime; src.start(start);
    if (!o.quiet) src.onended = () => { lastSfx += ` end${(ctx.currentTime - start).toFixed(1)}s`; };   // 診断：実際に鳴り終わった（または止められた）時刻
    return { start, duration: buf.duration / (o.rate || 1), stop: fade => { try { if (fade) { const t = ctx.currentTime; g.gain.setValueAtTime(g.gain.value, t); g.gain.linearRampToValueAtTime(0, t + fade); src.stop(t + fade); } else src.stop(); } catch (e) {} } };
  }
  const now = () => (ctx ? ctx.currentTime : 0);
  // 診断（設定画面に小さく出す）：音声の状態 / 効果音の読込数 / 最後の効果音の結果
  const diag = () => `おと:${ctx ? ctx.state : 'なし'} SFX:${Object.keys(sfxBuf).length}/${Object.keys(DATA.SFX || {}).length}${Object.keys(sfxErr).length ? ' err' : ''} さいご:${lastSfx}`;

  function start(name) {
    const buf = buffers[name]; if (!buf || !ctx) return;
    const g = ctx.createGain(); g.gain.setValueAtTime(0, ctx.currentTime);
    g.gain.linearRampToValueAtTime(1, ctx.currentTime + FADE); g.connect(gain);
    const src = ctx.createBufferSource(); src.buffer = buf; src.loop = true; src.connect(g); src.start();
    current.src = src; current.gain = g;
  }
  function fadeOut(cur) {
    if (!cur || !cur.src) return;
    const t = ctx.currentTime;
    cur.gain.gain.cancelScheduledValues(t); cur.gain.gain.setValueAtTime(cur.gain.gain.value, t);
    cur.gain.gain.linearRampToValueAtTime(0, t + FADE);
    const s = cur.src; setTimeout(() => { try { s.stop(); } catch (e) {} }, FADE * 1000 + 50);
  }

  function play(name) {
    if (!name) { stop(); return; }
    if (!readEnabled()) { wanted = name; return; }
    if (!unlocked) { wanted = name; return; }
    if (current && current.name === name) return;
    if (current) fadeOut(current);
    current = { name, src: null, gain: null };
    if (buffers[name]) start(name); else load(name);
  }
  function stop() {
    wanted = null;
    if (current) { fadeOut(current); current = null; }
  }
  // 効果音を聞かせたいあいだだけ BGM を小さくして、sec 秒後に元へ戻す（曲は止めない）
  function duck(sec, level = 0.25) {
    if (!current || !current.src) return;
    const p = current.gain.gain, t = ctx.currentTime;
    p.cancelScheduledValues(t); p.setValueAtTime(p.value, t);
    p.linearRampToValueAtTime(level, t + 0.12);
    p.setValueAtTime(level, t + Math.max(0.12, sec)); p.linearRampToValueAtTime(1, t + Math.max(0.12, sec) + FADE);
  }
  function setEnabled(v) {
    enabled = v;
    if (!v) { const keep = current ? current.name : wanted; stop(); wanted = keep; }
    else if (wanted) { const w = wanted; wanted = null; play(w); }
  }
  const currentName = () => (current ? current.name : null);
  const status = () => ({ unlocked, ctx: ctx ? ctx.state : null, current: currentName(), wanted, loaded: Object.keys(buffers) });

  return { installUnlock, unlock, play, stop, setEnabled, currentName, status, playSfx, duck, now, diag };
})();
