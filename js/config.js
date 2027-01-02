// ============================================================
// 基本設定
// ============================================================
const CONFIG = {
  W: 192,            // フィールド内部解像度（12マス）
  H: 208,            // 13マス
  TILE: 16,
  FPS: 60,
  WALK_FRAMES: 16,   // 1歩のコマ数（16＝1コマ1px。速いと画面のスクロールがにじんで見える）
  TEXT_SPEED: 2,
  ENCOUNTER_RATE: 12,
  SFX_VOLUME: 0.8,   // 効果音（遭遇ジングルなど）の音量。BGM（Sound の gain 0.7）に対する相対値
  HIT_FX: 1,         // 攻撃・被弾の演出の強さ（1＝標準、0.5＝ひかえめ、1.5＝強め）。js/hit-fx.js
  COMBO_WAIT: 220,   // パズル：1コンボごとの間（ms）。上がっていく音と数字が1つずつ伝わる長さ（以前は150）
  ENCOUNTER_KIND: 'danger',   // 通常の草むら遭遇で使う演出・ジングル：'danger'＝49番（予兆つき）／'wild'＝16番。出現表の項目に danger:true / kind:'wild' があればそちら優先
  DANGER_ENCOUNTER_SEC: 3.65,   // 危険遭遇演出の長さ（音源が使えないときの既定値）
  ENCOUNTER_SEC: 2.4,   // 遭遇演出の長さ（音源が使えないときの既定値。音源があるときは実際の長さを使う）
  GRACE_STEPS: 4,    // 戦闘直後はこの歩数だけ遭遇しない
  SAVE_KEY: 'guts-monsters-save-v1',
  FONT: 'DotGothic16',
  FONT_FILE: 'assets/fonts/DotGothic16-Regular.ttf',
  PARTY_MAX: 5,       // なかまの最大数
  PARTY_BACK_SIZE: 1,   // 自分（後ろ姿）の大きさの倍率（1匹で戦うので相手と同じ比率）
  PARTY_CLIP: 10,     // 味方の足元を隠す量（px）
  PARTY_MARGIN_R: 6,  // 味方の列の右端の余白（px）
  TEXT_BOLD: 0.33,   // 文字の太さ（0=そのまま、0.33≒1.7倍、0.5≒2倍）
  RENDER_SCALE: 2,   // 内部描画を2倍解像度にして文字を読みやすくする
  // パズルのピース画像（ガラス素材 29点。assets/balls/ に 256px で配置）。読み込めなかった色だけ従来の CSS ボールで表示
  BALL_IMAGES: {
    f1: 'assets/balls/f1.png', f2: 'assets/balls/f2.png', f3: 'assets/balls/f3.png',
    w1: 'assets/balls/w1.png', w2: 'assets/balls/w2.png', w3: 'assets/balls/w3.png',
    g1: 'assets/balls/g1.png', g2: 'assets/balls/g2.png', g3: 'assets/balls/g3.png',
    e1: 'assets/balls/e1.png', e2: 'assets/balls/e2.png', e3: 'assets/balls/e3.png',
    t1: 'assets/balls/t1.png', t2: 'assets/balls/t2.png', t3: 'assets/balls/t3.png',
    a1: 'assets/balls/a1.png', a2: 'assets/balls/a2.png', a3: 'assets/balls/a3.png',
    l1: 'assets/balls/l1.png', l2: 'assets/balls/l2.png', l3: 'assets/balls/l3.png',
    d1: 'assets/balls/d1.png', d2: 'assets/balls/d2.png', d3: 'assets/balls/d3.png',
    n1: 'assets/balls/n1.png', n2: 'assets/balls/n2.png', n3: 'assets/balls/n3.png',
    white: 'assets/balls/white.png', pink: 'assets/balls/pink.png',
  },
  // 技メーター（B案）のリング色。ボールと同じキー。リングは js/meter.js の glassMeter で描く（素材の rings/*.png と同じ画素）
  SKILL_RING_COLORS: {
    g1: '#edff00', g2: '#00ee86', g3: '#49ff18', white: '#e3f0ff', pink: '#ff448c',
    f1: '#ffd93a', f2: '#ff7f1f', f3: '#d8231a', w1: '#8fe3ff', w2: '#3a98f0', w3: '#1a46b8',
    e1: '#e6caa0', e2: '#a8652c', e3: '#5e2f12', t1: '#fff39a', t2: '#ffd21f', t3: '#8a3fd8',
    a1: '#bdf6f0', a2: '#3fd0c6', a3: '#0f7f80', l1: '#fff1b8', l2: '#ffcf4d', l3: '#d08a00',
    d1: '#cdb9ea', d2: '#6c4ca0', d3: '#2a1a4a', n1: '#e0e0e0', n2: '#9a9a9a', n3: '#555555',
  },
  TITLE: 'GUTS MONSTERS',
  TAGLINE: 'A LITTLE STEP, A BIG ADVENTURE.',
};

// UI配色（会話窓：アイボリー地・深緑枠）
const THEME = {
  ivory: '#f6f0dc',
  ivory2: '#ebe3c8',
  green: '#2f5d3a',
  greenDark: '#1d3d26',
  text: '#1b2418',
  textDim: '#7c8a72',
  hpHigh: '#4caf50', hpMid: '#e5b83c', hpLow: '#d9534f',
  shadow: 'rgba(0,0,0,0.25)',
};
