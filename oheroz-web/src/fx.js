import { rnd, pick, lerp, clamp } from './util.js';
// Partículas, marcas de impacto, fantasmas do dash, chuva e números.
export class FX {
  constructor() { this.p = []; this.g = []; this.a = []; this.ring = []; this.txt = []; }
  add(o) { if (this.p.length < 900) this.p.push(Object.assign({ x: 0, y: 0, vx: 0, vy: 0, g: 0, dr: 0, t: 0, l: .5, s: 8, s1: 0, c: [1, 1, 1], a: 1, sp: 'dot', e: 0, rot: 0, vr: 0, add: false }, o)); }
  sparks(x, y, n, c = [.4, .85, 1], v = 420) { for (let i = 0; i < n; i++) { const a = rnd(6.28), k = rnd(.25, 1) * v; this.add({ x, y, vx: Math.cos(a) * k, vy: Math.sin(a) * k - 60, g: 700, dr: 2.2, l: rnd(.2, .5), s: rnd(3, 7), c, e: 1, add: true, streak: 1 }); } }
  dust(x, y, n, dir = 0, c = [.62, .52, .6]) { for (let i = 0; i < n; i++) this.add({ x: x + rnd(-12, 12), y: y - rnd(2, 8), vx: dir * rnd(20, 130) + rnd(-50, 50), vy: rnd(-70, -8), dr: 3.2, l: rnd(.3, .65), s: rnd(14, 26), s1: rnd(34, 58), c, a: .42, sp: 'smoke', rot: rnd(6), vr: rnd(-2, 2) }); }
  smoke(x, y, n, c = [.2, .16, .24], sp = 50) { for (let i = 0; i < n; i++) this.add({ x: x + rnd(-sp, sp), y: y + rnd(-sp, sp), vx: rnd(-60, 60), vy: rnd(-110, -20), dr: 1.4, l: rnd(.6, 1.3), s: rnd(30, 60), s1: rnd(80, 150), c, a: .75, sp: 'smoke', rot: rnd(6), vr: rnd(-1, 1) }); }
  fire(x, y, n, sp = 24) { for (let i = 0; i < n; i++) this.add({ x: x + rnd(-sp, sp), y: y + rnd(-sp, sp), vx: rnd(-90, 90), vy: rnd(-160, -10), dr: 1.8, l: rnd(.25, .6), s: rnd(40, 80), s1: 8, c: pick([[1, .72, .25], [1, .42, .12], [1, .9, .55]]), a: .9, sp: 'glow', e: 1, add: true }); }
  debris(x, y, n, c = [.4, .3, .3], v = 380) { for (let i = 0; i < n; i++) this.add({ x: x + rnd(-20, 20), y: y + rnd(-20, 20), vx: rnd(-v, v), vy: rnd(-v * 1.3, -40), g: 1500, l: rnd(.6, 1.2), s: rnd(6, 16), s1: 4, c: c.map(k => k * rnd(.7, 1.2)), sp: 'px', rot: rnd(6), vr: rnd(-14, 14), box: 1 }); }
  explode(x, y, k = 1) { this.fire(x, y, 16 * k | 0, 34 * k); this.smoke(x, y - 10, 8 * k | 0, [.16, .12, .18], 36 * k); this.sparks(x, y, 22 * k | 0, [1, .72, .3], 620 * k); this.shock(x, y, 190 * k, [1, .75, .4]); }
  shock(x, y, r, c = [.6, .9, 1], l = .32) { this.ring.push({ x, y, r, c, t: 0, l }); }
  anim(names, x, y, o = {}) { this.a.push(Object.assign({ n: names, x, y, t: 0, l: .2, s: 1, rot: 0, flip: false, e: 1, a: 1 }, o)); }
  hit(x, y, k = 1, c) { this.anim(['fx_hit0', 'fx_hit1', 'fx_hit2'], x, y, { l: .2, s: .62 * k, rot: rnd(6) }); this.sparks(x, y, 8 + 8 * k | 0, c); this.add({ x, y, l: .14, s: 170 * k, s1: 40, c: [.4, .7, 1], a: .38, sp: 'glow', e: 1, add: true }); }
  ghost(name, x, y, o, c = [.25, .65, 1], l = .28) { this.g.push({ name, x, y, o: { ...o, add: c, c: [.1, .1, .1], e: 1, rim: 0 }, t: 0, l }); }
  text(s, x, y, c = '#fff') { this.txt.push({ s, x, y, t: 0, l: 1.1, c }); }
  step(dt, W) {
    for (const L of [this.p, this.g, this.a, this.ring, this.txt]) { let j = 0; for (let i = 0; i < L.length; i++) { const q = L[i]; q.t += dt; if (q.t < q.l) L[j++] = q; } L.length = j; }
    for (const q of this.p) { q.vy += q.g * dt; const d = Math.exp(-q.dr * dt); q.vx *= d; q.vy *= d; q.x += q.vx * dt; q.y += q.vy * dt; q.rot += q.vr * dt; if (q.box && q.vy > 0 && W) { const f = W.floorAt(q.x, q.y - 14, 20); if (f !== null) { q.y = f; q.vy *= -.35; q.vx *= .6; q.vr *= .5; } } }
    for (const q of this.a) { if (q.vx) q.x += q.vx * dt; if (q.vy) q.y += q.vy * dt; }
  }
  drawBack(G) { for (const q of this.g) G.sp(q.name, q.x, q.y, { ...q.o, a: .5 * (1 - q.t / q.l) }); }
  draw(G) {
    for (const q of this.p) {
      const k = q.t / q.l, s = lerp(q.s, q.s1, k), a = q.a * (k > .5 ? (1 - k) * 2 : 1);
      if (q.streak) { G.line(q.x, q.y, q.x - q.vx * .035, q.y - q.vy * .035, Math.max(1, s * .6), q.c, a, 1, true); continue; }
      const b = q.sp === 'dot' ? 16 : q.sp === 'px' ? 8 : 64; G.sp(q.sp, q.x, q.y, { sx: s / b, sy: s / b, c: q.c, a, e: q.e, blend: q.add, rot: q.rot });
    }
    for (const q of this.a) { const k = q.t / q.l, i = Math.min(q.n.length - 1, k * q.n.length | 0); G.sp(q.n[i], q.x, q.y, { sx: q.s * (q.sx || 1), sy: q.s * (q.sy || 1), rot: q.rot, flip: q.flip, e: q.e, a: q.a * (k > .7 ? (1 - k) / .3 : 1), blend: q.blend, c: q.c }); }
    for (const q of this.ring) { const k = 1 - (1 - q.t / q.l) ** 3, r = q.r * k, w = 10 * (1 - k) + 1, n = 28; for (let i = 0; i < n; i++) { const a = i / n * 6.283, b = (i + 1) / n * 6.283; G.line(q.x + Math.cos(a) * r, q.y + Math.sin(a) * r * .8, q.x + Math.cos(b) * r, q.y + Math.sin(b) * r * .8, w, q.c, 1 - k, 1, true); } }
  }
  lights(L) { for (const q of this.p) if (q.sp === 'glow' && q.s > 30) L.push({ x: q.x, y: q.y, r: q.s * 3.4, c: q.c, i: .55 * (1 - q.t / q.l) }); for (const q of this.a) if (q.e) L.push({ x: q.x, y: q.y, r: 240 * q.s + 60, c: q.lc || [.4, .75, 1], i: .8 * (1 - q.t / q.l) }); }
}
