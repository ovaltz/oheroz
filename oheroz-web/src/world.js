import { clamp } from './util.js';
// Mundo: sólidos, plataformas de mão única e plataformas móveis. y para baixo; a rua é y = 0.
export class World {
  constructor() { this.s = []; this.decor = []; this.front = []; this.lights = []; this.mov = []; this.b = new Map(); this.wires = []; }
  solid(x, y, w, h, o = {}) { const q = Object.assign({ x, y, w, h, one: false, vx: 0, vy: 0 }, o); this.s.push(q); return q; }
  plat(x, y, w, o = {}) { return this.solid(x, y, w, 14, { one: true, ...o }); }
  index() { this.b.clear(); for (const q of this.s) { if (q.move) { if (!this.mov.includes(q)) this.mov.push(q); continue; } for (let k = Math.floor(q.x / 400); k <= Math.floor((q.x + q.w) / 400); k++) { if (!this.b.has(k)) this.b.set(k, []); this.b.get(k).push(q); } } }
  remove(q) { this.s = this.s.filter(a => a !== q); for (const l of this.b.values()) { const i = l.indexOf(q); if (i >= 0) l.splice(i, 1); } const j = this.mov.indexOf(q); if (j >= 0) this.mov.splice(j, 1); }
  near(x0, x1) { const r = []; const a = Math.floor(x0 / 400), b = Math.floor(x1 / 400); for (let k = a; k <= b; k++) { const l = this.b.get(k); if (l) for (const q of l) if (k === a || Math.floor(q.x / 400) === k) r.push(q); } for (const q of this.mov) r.push(q); return r; }
  floorAt(x, y, d) { let r = null; for (const q of this.near(x, x)) if (x >= q.x && x <= q.x + q.w && q.y >= y && q.y <= y + d && (r === null || q.y < r)) r = q.y; return r; }
  ray(x0, y0, x1, y1) { const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 24); for (let i = 1; i < n; i++) { const x = x0 + (x1 - x0) * i / n, y = y0 + (y1 - y0) * i / n; if (this.at(x, y)) return false; } return true; }
  at(x, y) { for (const q of this.near(x, x)) if (!q.one && x > q.x && x < q.x + q.w && y > q.y && y < q.y + q.h) return q; return null; }
  // e: x (meio), y (pés), hw, h, vx, vy. Marca e.ground, e.wall, e.ceil.
  move(e, dt) {
    const near = this.near(e.x - 140, e.x + 140); let dx = e.vx * dt, dy = e.vy * dt;
    if (e.ground && e.on && (e.on.dx || e.on.dy)) { dx += e.on.dx || 0; e.y += e.on.dy || 0; }
    e.wall = 0; e.ceil = false; const was = e.ground; e.x += dx;
    for (const q of near) {
      if (q.one || e.x + e.hw <= q.x || e.x - e.hw >= q.x + q.w || e.y <= q.y + 1 || e.y - e.h >= q.y + q.h) continue;
      const top = e.y - q.y; if (top < 16 && was) { e.y = q.y; continue; }                       // degrau baixo: sobe sozinho
      if (e.x < q.x + q.w / 2 ? dx >= -1 || e.x < q.x : false) { e.x = q.x - e.hw; if (e.vx > 0) e.vx = 0; e.wall = 1; e.wq = q; }
      else { e.x = q.x + q.w + e.hw; if (e.vx < 0) e.vx = 0; e.wall = -1; e.wq = q; }
    }
    const py = e.y; e.y += dy; e.ground = false; e.on = null;
    for (const q of near) {
      if (e.x + e.hw - 3 <= q.x || e.x - e.hw + 3 >= q.x + q.w) continue;
      if (q.one) { if (e.vy >= 0 && !e.drop && py <= q.y + 6 + Math.max(0, q.dy || 0) && e.y >= q.y) this.land(e, q); continue; }
      if (e.y <= q.y || e.y - e.h >= q.y + q.h) continue;
      if (dy >= 0 && py <= q.y + 18) this.land(e, q); else if (dy < 0 && py - e.h >= q.y + q.h - 18) { e.y = q.y + q.h + e.h; e.vy = Math.max(0, e.vy); e.ceil = true; }
    }
    if (!e.ground && was && e.vy >= 0 && !e.drop) for (const q of near) if (e.x + e.hw - 3 > q.x && e.x - e.hw + 3 < q.x + q.w && q.y >= e.y - 2 && q.y - e.y < 10) { this.land(e, q); break; }  // gruda descendo degrau/plataforma
  }
  land(e, q) { if (e.ground && q.y > e.on.y) return; e.y = q.y; e.lv = e.vy; e.vy = 0; e.ground = true; e.on = q; }
  step(dt, t) { for (const q of this.mov) { const x = q.x, y = q.y; q.move(q, t, dt); q.dx = q.x - x; q.dy = q.y - y; } }
}
export const overlap = (a, b) => a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
export const body = e => ({ x: e.x - e.hw, y: e.y - e.h, w: e.hw * 2, h: e.h });
