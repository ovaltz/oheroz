// Teclado, controle e toque viram as mesmas ações.
const KEYS = { ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down',
  Space: 'jump', KeyK: 'jump', KeyZ: 'jump', KeyJ: 'attack', KeyX: 'attack', KeyL: 'dash', KeyC: 'dash', ShiftLeft: 'dash', ShiftRight: 'dash',
  KeyQ: 'dance', KeyE: 'up', Escape: 'pause', KeyP: 'pause', Enter: 'ok', KeyM: 'map', Tab: 'map' };
const PAD = { 0: 'jump', 1: 'dash', 2: 'attack', 3: 'dance', 5: 'dash', 7: 'dash', 8: 'map', 9: 'pause', 12: 'up', 13: 'down', 14: 'left', 15: 'right' };
export class Input {
  constructor() {
    this.k = {}; this.t = {}; this.q = {}; this.p = {}; this.now = {}; this.old = {}; this.buf = {}; this.mode = 'teclado'; this.onmode = () => {};
    addEventListener('keydown', e => { const a = KEYS[e.code]; if (a) { this.k[a] = 1; e.preventDefault(); if (!e.repeat) { this.q[a] = 1; this.setMode('teclado'); } } });
    addEventListener('keyup', e => { const a = KEYS[e.code]; if (a) this.k[a] = 0; });
    addEventListener('blur', () => { this.k = {}; this.t = {}; });
  }
  setMode(m) { if (m !== this.mode) { this.mode = m; this.onmode(m); } }
  poll() {
    const p = {}; const gp = navigator.getGamepads ? [...navigator.getGamepads()].find(g => g && g.connected && g.buttons.length > 8) : null; let used = false;
    if (gp) {
      gp.buttons.forEach((b, i) => { if (b.pressed && PAD[i]) { p[PAD[i]] = 1; used = true; } });
      const [x, y] = gp.axes; if (x < -.4) p.left = 1; if (x > .4) p.right = 1; if (y < -.55) p.up = 1; if (y > .55) p.down = 1; if (Math.abs(x) > .4 || Math.abs(y) > .55) used = true;
      if (used) this.setMode('controle');
    }
    this.p = p; this.pad = gp;
    // q: toques tao rapidos que comecam e acabam entre dois quadros
    const q = this.q; this.q = {};
    // guarda apertos entre um passo e outro da simulação
    for (const a of ACTS) { const d = !!(this.k[a] || this.t[a] || p[a] || q[a]); if (d && !this.raw?.[a]) this.buf[a] = 1; (this.raw ||= {})[a] = d; }
  }
  step() { this.old = this.now; this.now = {}; for (const a of ACTS) this.now[a] = this.raw?.[a] || !!this.buf[a]; this.hitb = this.buf; this.buf = {}; }
  down(a) { return this.now[a]; }
  hit(a) { return this.hitb?.[a] || (this.now[a] && !this.old[a]); }
  up(a) { return !this.now[a] && this.old[a]; }
  get ax() { return (this.now.right ? 1 : 0) - (this.now.left ? 1 : 0); }
  rumble(s, l, ms) { try { this.pad?.vibrationActuator?.playEffect('dual-rumble', { duration: ms, strongMagnitude: s, weakMagnitude: l }); } catch {} if (this.mode === 'toque') navigator.vibrate?.(Math.min(40, ms * .3)); }
}
const ACTS = ['left', 'right', 'up', 'down', 'jump', 'attack', 'dash', 'dance', 'pause', 'ok', 'map'];
export const LABEL = {
  teclado: { move: '← →', jump: 'Espaço', attack: 'J', dash: 'L', up: '↑', down: '↓', dance: 'Q', map: 'M', pause: 'Esc' },
  controle: { move: 'direcional', jump: 'A', attack: 'X', dash: 'RB', up: '↑', down: '↓', dance: 'Y', map: 'Select', pause: 'Start' },
  toque: { move: '◀ ▶', jump: 'PULO', attack: 'SOCO', dash: 'DASH', up: '▲', down: '▼', dance: '♪', map: 'MAPA', pause: 'Ⅱ' },
};
