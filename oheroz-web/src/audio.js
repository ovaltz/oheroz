import { rnd, clamp } from './util.js';
export class Audio2 {
  constructor() { this.b = {}; this.vm = .7; this.vs = .8; this.last = {}; }
  init() {
    if (this.c) { if (this.c.state !== 'running') this.c.resume(); return; }
    const c = this.c = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' });
    this.out = c.createDynamicsCompressor(); this.out.threshold.value = -12; this.out.ratio.value = 5; this.out.connect(c.destination);
    this.mf = c.createBiquadFilter(); this.mf.type = 'lowpass'; this.mf.frequency.value = 20000; this.mg = c.createGain(); this.mg.gain.value = this.vm; this.mf.connect(this.mg).connect(this.out);
    this.sg = c.createGain(); this.sg.gain.value = this.vs; this.sg.connect(this.out);
    const n = c.sampleRate * 1.6 | 0, ir = c.createBuffer(2, n, c.sampleRate);          // eco da galeria
    for (let k = 0; k < 2; k++) { const d = ir.getChannelData(k); for (let i = 0; i < n; i++) d[i] = rnd(-1, 1) * (1 - i / n) ** 3; }
    this.rv = c.createConvolver(); this.rv.buffer = ir; this.rg = c.createGain(); this.rg.gain.value = 0; this.sg.connect(this.rv).connect(this.rg).connect(this.out);
    for (const [k, v] of Object.entries(this.raw || {})) c.decodeAudioData(v.slice(0), b => { this.b[k] = b; if (this.want === k) { const w = this.want; this.want = null; this.music(w); } }, () => {});
  }
  volumes(m, s) { this.vm = m; this.vs = s; if (this.c) { this.mg.gain.setTargetAtTime(m, this.c.currentTime, .05); this.sg.gain.setTargetAtTime(s, this.c.currentTime, .05); } }
  muffle(on) { if (this.c) this.mf.frequency.setTargetAtTime(on ? 520 : 20000, this.c.currentTime, .12); }
  echo(v) { if (this.c) this.rg.gain.setTargetAtTime(v, this.c.currentTime, .3); }
  sfx(n, o = {}) {
    const c = this.c, b = this.b[n]; if (!b) return; const t = c.currentTime; if (t - (this.last[n] || 0) < .03) return; this.last[n] = t;
    const s = c.createBufferSource(); s.buffer = b; s.playbackRate.value = (o.rate || 1) * rnd(.96, 1.04); const g = c.createGain(); g.gain.value = o.vol ?? 1;
    const p = c.createStereoPanner ? c.createStereoPanner() : null; s.connect(g); if (p) { p.pan.value = clamp(o.pan || 0, -.8, .8); g.connect(p).connect(this.sg); } else g.connect(this.sg); s.start();
  }
  music(n, fade = .8) {
    if (this.want === n) return; this.want = n; const c = this.c; if (!c) return; const t = c.currentTime;
    if (this.m) { this.m.g.gain.setTargetAtTime(0, t, fade / 3); this.m.s.stop(t + fade * 2); this.m = null; }
    const b = this.b[n]; if (!b) return; const L = this.loops[n]; const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.loop = true;
    if (L) { s.loopStart = L[0]; s.loopEnd = L[1]; } g.gain.value = 0; g.gain.setTargetAtTime(1, t, fade / 4); s.connect(g).connect(this.mf); s.start(t); this.m = { s, g };
  }
}
