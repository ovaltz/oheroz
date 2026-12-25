import { clamp, lerp, damp, rnd, sign, ease } from './util.js';
import { overlap, body } from './world.js';
// Coisas do mapa: itens, baú, totem, gatos, porta, placas e personagens.
export class Item {
  constructor(g, x, y, k, o = {}) { Object.assign(this, { g, x, y, k, t: rnd(6), vx: 0, vy: 0, hw: 14, h: 28, ground: false }, o); }
  update(dt) {
    const g = this.g, p = g.player; this.t += dt; if (this.fall) { this.vy += 1500 * dt; this.vx = damp(this.vx, 0, 2, dt); g.world.move(this, dt); this.life -= dt; if (this.life < 0) this.dead = true; }
    const d = Math.hypot(p.x - this.x, p.y - 55 - (this.y - 14)); if (this.k === 'cup' && d < 120 && p.st !== 'dead') { this.x = damp(this.x, p.x, 9, dt); this.y = damp(this.y, p.y - 40, 9, dt); }
    if (d < 58 && p.st !== 'dead' && this.t > .2) { this.dead = true; g.collect(this); }
  }
  light(L) { const c = { cup: [1, .8, .4], heart: [1, .35, .4], letter: [1, .85, .3], choco: [1, .7, .5], shake: [.7, .85, 1] }[this.k] || [1, 1, 1]; L.push({ x: this.x, y: this.y - 16, r: 110, c, i: .55 }); }
  draw(G) { const y = this.y - (this.fall ? 0 : 6 + Math.sin(this.t * 2.6) * 6); if (this.fall && this.life < 2 && (this.life * 12 | 0) % 2) return;
    if (this.k === 'cup') G.sp('it_cup', this.x, y, { sx: .52 * Math.cos(Math.sin(this.t * 2.2) * .7), sy: .52, e: .35 }); else if (this.k === 'letter') { this.g.letter(G, this.x, y, 1, this.t); } else { const m = { heart: ['it_heart', 1], choco: ['it_choco', .62], shake: ['it_shake', .72] }[this.k]; G.sp(m[0], this.x, y, { sx: m[1], sy: m[1], e: .3, rot: Math.sin(this.t * 2) * .06 }); } }
}
export class Chest {
  constructor(g, x, y, id, give) { Object.assign(this, { g, x, y, id, give, t: 0, open: !!g.save.got[id], use: 'abrir' }); }
  update(dt) { this.t += dt; const p = this.g.player; if (!this.open && Math.abs(p.x - this.x) < 74 && Math.abs(p.y - this.y) < 50 && p.ground) this.g.near = this; }
  act() { this.g.openChest(this); }
  light(L) { L.push({ x: this.x, y: this.y - 50, r: this.open ? 260 : 130, c: [.35, .9, 1], i: this.open ? .9 : .4 + .15 * Math.sin(this.t * 3) }); }
  draw(G) { const k = this.open && this.t < .4 ? 1 + .25 * Math.sin(this.t / .4 * 3.14) : 1; G.sp(this.open ? 'chest1' : 'chest0', this.x, this.y + 3, { sx: k, sy: 2 - k, rim: .5, e: this.open ? .3 : 0 }); }
}
export class Totem {
  constructor(g, x, y, id, name) { Object.assign(this, { g, x, y, id, name, t: 0 }); }
  get on() { return this.g.save.cp === this.id; }
  update(dt) { this.t += dt; const g = this.g, p = g.player; if (!this.on && Math.abs(p.x - this.x) < 60 && Math.abs(p.y - this.y) < 130 && p.st !== 'dead') { g.save.cp = this.id; g.save.seen[this.id] = 1; this.t = 0; p.hp = p.max; g.ui.hud(); g.store(); g.audio.sfx('checkpoint'); g.ui.toast('Ponto salvo: ' + this.name); g.fx.shock(this.x, this.y - 80, 150, [.4, 1, .5]); g.fx.sparks(this.x, this.y - 80, 20, [.4, 1, .5], 300); } }
  light(L) { L.push({ x: this.x, y: this.y - 82, r: this.on ? 220 : 90, c: this.on ? [.35, 1, .45] : [1, .35, .25], i: this.on ? .9 : .35 }); }
  draw(G) { G.sp(this.on ? 'totem1' : 'totem0', this.x, this.y + 4, { rim: .6, e: this.on ? .35 : 0 }); }
}
export class Cat {
  constructor(g, x, y, c, id) { Object.assign(this, { g, x, y, px: x, py: y, vx: 0, vy: 0, hw: 14, h: 34, c, id, t: rnd(5), st: g.save.got[id] ? 'gone' : 'sit', face: rnd() < .5 ? -1 : 1, ph: 0 }); if (this.st === 'gone') this.dead = true; }
  update(dt) {
    const g = this.g, p = g.player; this.px = this.x; this.py = this.y; this.t += dt; const d = Math.hypot(p.x - this.x, p.y - this.y); if (this.st === 'sit' && d < 80 && p.st !== 'dead') { this.st = 'run'; this.t = 0; this.face = sign(this.x - p.x); this.vy = -480; g.save.got[this.id] = 1; g.store(); g.audio.sfx('gato_miau'); g.collect({ k: 'cat', c: this.c, x: this.x, y: this.y }); }
    if (this.st === 'run') { this.vx = this.face * 520; this.vy += 2000 * dt; const w = this.wall; g.world.move(this, dt); if (this.wall && this.ground) this.vy = -900; this.ph += dt * 13; if (this.t > 2.6) this.dead = true; }
  }
  draw(G, a) { const x = lerp(this.px, this.x, a), y = lerp(this.py, this.y, a); if (this.st === 'sit') G.sp('cat_' + this.c + '_sit', x, y + 2, { flip: this.g.player.x < x, breath: Math.sin(this.t * 2.4) * 1.6, rim: .8 }); else G.sp('cat_' + this.c + '_r' + (this.ph | 0) % 3, x, y + 2, { flip: this.face < 0, rim: .8, a: Math.min(1, (2.6 - this.t) * 2) }); }
}
export class Sign { constructor(g, x, y, w, h, fn, once) { Object.assign(this, { g, x, y, w, h, fn, once, in: false }); } update() { const b = this.g.player.box(), on = overlap(this, b); if (on && !this.in && this.g.player.st !== 'dead') { this.fn(this.g, true); if (this.once) this.dead = true; } else if (!on && this.in) this.fn(this.g, false); this.in = on; } draw() {} }
export class Npc {
  constructor(g, x, y, f, lines, o = {}) { Object.assign(this, { g, x, y, f, lines, t: rnd(4), i: 0, use: 'conversar', sc: 1 }, o); }
  update(dt) { this.t += dt; const p = this.g.player; if (this.lines && Math.abs(p.x - this.x) < 80 && Math.abs(p.y - this.y) < 60 && p.ground) this.g.near = this; }
  act() { const L = this.lines[Math.min(this.i++, this.lines.length - 1)]; this.g.talk(L); }
  draw(G) { G.sp(this.f, this.x, this.y + 2, { flip: this.flip ?? this.g.player.x < this.x, sx: this.sc, sy: this.sc, breath: Math.sin(this.t * 2.6) * 2, rim: .8, c: this.c }); }
}
// ator de cena (sem física): posição, quadro e efeitos controlados pelo roteiro
export class Actor { constructor(f, x, y, o = {}) { Object.assign(this, { f, x, y, t: 0, o: { rim: .9 }, seq: null, fps: 8, vis: true }, o); } update(dt) { this.t += dt; } draw(G) { if (!this.vis) return; const f = this.seq ? this.seq[(this.t * this.fps | 0) % this.seq.length] : this.f; G.sp(f, this.x, this.y, { breath: this.br ? Math.sin(this.t * 3) * 2 : 0, ...this.o }); } }
