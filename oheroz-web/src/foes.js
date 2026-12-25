import { clamp, lerp, approach, damp, rnd, sign, pick, ease } from './util.js';
import { overlap, body } from './world.js';

class Foe {
  constructor(g, x, y, o) { Object.assign(this, { g, x, y, hx: x, hy: y, px: x, py: y, vx: 0, vy: 0, hw: 22, h: 104, face: -1, st: 'idle', t: rnd(1), hp: 3, sq: 1, sv: 0, fl: 0, ground: false, dead: false, dmg: 1, rate: 1, foe: true, sc: 1 }, o); this.max = this.hp; }
  set(s) { this.st = s; this.t = 0; }
  spring(dt) { this.sv += ((1 - this.sq) * 460 - this.sv * 20) * dt; this.sq += this.sv * dt; this.fl -= dt; }
  touch() { const p = this.g.player; if (p.st !== 'dead' && overlap(body(this), p.box())) p.hurt(this.dmg, sign(p.x - this.x)); }
  onHit(h) {
    if (this.dead || this.st === 'ko') return false; const g = this.g; this.hp -= h.d; this.fl = .1; this.sq = 1.25; const hv = this.heavy && !h.big ? .25 : 1;
    this.vx = h.kx * hv; this.vy = h.ky * hv; this.ground = false; this.face = -sign(h.kx) || this.face; g.stop(h.big ? .085 : .05); g.shake(h.big ? 8 : 4, .14); g.audio.sfx('acerta_inimigo', { rate: h.big ? .85 : 1, pan: g.pan(this.x) });
    if (this.hp <= 0) this.kill(h); else if (hv === 1 && !this.boss) this.set('hurt'); g.alert(this); return true;
  }
  kill(h) { const g = this.g; this.set('ko'); this.vx = (h?.kx || 0) * 1.25 + rnd(-40, 40); this.vy = Math.min(h?.ky || 0, -300) - 120; this.g.kills++; g.audio.sfx('inimigo_derrotado', { pan: g.pan(this.x) }); g.drop(this.x, this.y - 50, this.loot); }
  sees(d = 460, v = 150) { const p = this.g.player; return p.st !== 'dead' && Math.abs(p.x - this.x) < d && Math.abs(p.y - this.y) < v; }
  mark() { this.g.fx.anim(['ic_excl'], this.x, this.y - this.h * this.sc - 34, { l: .5, s: .8, vy: -30, lc: [1, .8, .3] }); }
}

export class Minion extends Foe {
  constructor(g, x, y, o = {}) { super(g, x, y, { hp: o.big ? 9 : 3, sc: o.big ? 1.42 : rnd(.94, 1.04), heavy: o.big, dmg: o.big ? 2 : 1, tint: o.big ? [1, .82, .78] : [1, 1, 1], ...o }); this.hw *= this.sc; this.h *= this.sc; this.set('walk'); this.cd = rnd(.4, 1.4); }
  update(dt) {
    const g = this.g, p = g.player, W = g.world; this.px = this.x; this.py = this.y; this.t += dt; this.cd -= dt; this.spring(dt); const dx = p.x - this.x, d = Math.abs(dx);
    if (this.st === 'ko') { this.vy += 2300 * dt; this.vx = damp(this.vx, 0, this.ground ? 6 : .6, dt); const w = this.ground; W.move(this, dt); if (this.ground && !w && this.t < 1) { g.fx.dust(this.x, this.y, 6); if (this.lv > 300) { this.vy = -this.lv * .3; this.ground = false; } } if (this.t > 1.25) { this.dead = true; g.fx.smoke(this.x, this.y - 24, 7, [.5, .4, .55], 20); } return; }
    if (this.st === 'hurt') { this.vy += 2300 * dt; this.vx = damp(this.vx, 0, this.ground ? 8 : 1.2, dt); W.move(this, dt); if (this.t > .34 && this.ground) { this.set(this.sees() ? 'run' : 'walk'); this.cd = .25; } return; }
    this.vy += 2300 * dt;
    if (this.st === 'walk') {
      const s = 70 * this.rate; this.vx = this.face * s; const edge = this.ground && W.floorAt(this.x + this.face * 34, this.y - 6, 40) === null;
      if (this.wall === this.face || edge || Math.abs(this.x - this.hx) > (this.rng || 190)) { this.face = edge || this.wall ? -this.face : sign(this.hx - this.x); this.x += this.face * 2; }
      if (this.sees() && sign(dx) === this.face || this.sees(170)) { this.set('spot'); this.vx = 0; this.face = sign(dx); this.mark(); g.audio.sfx('texto_bipe', { rate: .6, vol: .5 }); }
    } else if (this.st === 'spot') { this.vx = 0; if (this.t > .38) this.set('run'); }
    else if (this.st === 'run') {
      this.face = sign(dx); const lim = this.big && d > 190 && d < 380 && this.cd <= 0; const edge = this.ground && W.floorAt(this.x + this.face * 40, this.y - 6, 60) === null; this.vx = approach(this.vx, edge ? 0 : this.face * (this.big ? 150 : 215) * this.rate, 1400 * dt);
      if (lim && this.ground) { this.set('jup'); this.vx = 0; } else if (d < 92 * this.sc && Math.abs(p.y - this.y) < 120 && this.cd <= 0) { this.set('wind'); this.vx = 0; } else if (!this.sees(720, 320) && this.t > 1) { this.set('walk'); this.hx = this.x; }
      if (this.wall === this.face && this.ground && p.y < this.y - 30) this.vy = -760;
    } else if (this.st === 'wind') { this.vx = damp(this.vx, 0, 12, dt); if (this.t > (this.big ? .5 : .34)) { this.set('kick'); this.vx = this.face * 330; g.audio.sfx('rasteira', { rate: .8, pan: g.pan(this.x) }); this.kh = false; } }
    else if (this.st === 'kick') { this.vx = damp(this.vx, 0, 7, dt); if (!this.kh && this.t < .16 && overlap({ x: this.x + (this.face > 0 ? 0 : -84 * this.sc), y: this.y - 84 * this.sc, w: 84 * this.sc, h: 62 * this.sc }, p.box())) { this.kh = p.hurt(this.dmg, this.face); } if (this.t > .42) { this.set('run'); this.cd = rnd(.7, 1.3); } }
    else if (this.st === 'jup') { if (this.t > .45) { this.set('jump'); this.vy = -940; this.vx = clamp(dx * 1.25, -420, 420); this.ground = false; g.audio.sfx('pulo', { rate: .6 }); } }
    else if (this.st === 'jump') { if (this.vy > 0) this.vy += 1600 * dt; if (this.ground) { this.vx = 0; this.set('land'); g.shake(9, .22); g.audio.sfx('explosao', { vol: .5, rate: 1.4 }); g.fx.dust(this.x - 30, this.y, 9, -1); g.fx.dust(this.x + 30, this.y, 9, 1); for (const s of [-1, 1]) g.shots.push({ kind: 'wave', x: this.x + s * 50, y: this.y, vx: s * 330, vy: 0, r: 24, d: 1, t: 0, life: 1, face: s }); } }
    else if (this.st === 'land') { if (this.t > .6) { this.set('run'); this.cd = rnd(1.4, 2.4); } }
    W.move(this, dt); if (this.st !== 'spot') this.touch(); this.stepA = (this.stepA || 0) + Math.abs(this.vx) * dt / 44;
  }
  draw(G, a) {
    let x = lerp(this.px, this.x, a), y = lerp(this.py, this.y, a); const s = this.sc, o = { flip: this.face < 0, sx: s * this.sq, sy: s * (2 - this.sq), rim: .8, c: this.tint, skew: 0 }; if (this.fl > 0) { o.add = [.5, .5, .5]; o.e = .7; } const t = this.t; let f = 'mn_idle';
    switch (this.st) {
      case 'walk': f = ['mn_w0', 'mn_w1', 'mn_w2', 'mn_w1'][(this.stepA | 0) % 4]; o.skew = .03; break; case 'spot': f = 'mn_rage'; y -= Math.sin(Math.min(1, t / .3) * Math.PI) * 22; break; case 'run': f = ['mn_run', 'mn_w1', 'mn_run', 'mn_w2'][(this.stepA * .8 | 0) % 4]; o.skew = .1; y -= Math.abs(Math.sin(this.stepA * 2.5)) * 5; break;
      case 'wind': f = 'mn_stomp'; o.skew = -.14 * ease.out(Math.min(1, t / .25)); x += Math.sin(t * 70) * 1.5; if (t > .15) o.add = [.35 * Math.abs(Math.sin(t * 22)), .05, 0]; break; case 'kick': f = 'mn_kick'; o.skew = .08; break; case 'jup': f = 'mn_stomp'; o.sy *= .86; o.sx *= 1.1; o.add = [.3 * Math.abs(Math.sin(t * 20)), 0, 0]; break; case 'jump': f = 'mn_rage'; break; case 'land': f = 'mn_stomp'; o.sy *= .85 + .15 * Math.min(1, t * 3); break;
      case 'hurt': f = 'mn_hurt'; break; case 'ko': if (this.ground) { f = 'mn_ko'; o.a = t > .85 ? (t * 20 | 0) % 2 ? .25 : 1 : 1; } else { f = 'mn_fly'; o.rot = -this.face * t * 9; y -= 50 * s; } break; default: o.breath = Math.sin(t * 4) * 2;
    }
    G.sp(f, x, y, o); if (this.big && this.hp > 0 && this.hp < this.max) this.bar(G, x, y - this.h - 34);
  }
  bar(G, x, y) { G.rect(x - 34, y, 68, 7, [.05, .04, .1], .9, 1); G.rect(x - 32, y + 2, 64 * this.hp / this.max, 3, [1, .3, .25], 1, 1); }
}

export class Drone extends Foe {
  constructor(g, x, y, o = {}) { super(g, x, y, { hp: 2, hw: 44, h: 60, sc: .5, ...o }); this.cd = rnd(1, 2); this.ph = rnd(6); }
  update(dt) {
    const g = this.g, p = g.player; this.px = this.x; this.py = this.y; this.t += dt; this.cd -= dt; this.ph += dt; this.spring(dt);
    if (this.st === 'ko') { this.vy += 1100 * dt; this.x += this.vx * dt; this.y += this.vy * dt; if (Math.random() < dt * 30) g.fx.smoke(this.x, this.y - 20, 1, [.2, .16, .2], 8); const f = g.world.floorAt(this.x, this.y - 30, 60); if (f !== null && this.t > .1 || this.t > 2) { this.dead = true; g.fx.explode(this.x, this.y - 20, .9); g.shake(8, .25); g.audio.sfx('explosao', { vol: .8, pan: g.pan(this.x) }); g.hitArea({ x: this.x - 90, y: this.y - 100, w: 180, h: 130 }, { d: 2, kx: 0, ky: -320, big: 1 }); } return; }
    let tx = this.hx + Math.sin(this.ph * .7) * 120, ty = this.hy + Math.sin(this.ph * 1.6) * 14; const see = this.sees(560, 460) && p.y > this.y - 40;
    if (this.st === 'bomb') { tx = this.x; if (this.t > .55 && !this.dn) { this.dn = 1; g.shots.push({ kind: 'bomb', x: this.x, y: this.y + 14, vx: 0, vy: 60, r: 16, d: 1, t: 0, life: 4 }); g.audio.sfx('bola_joga', { rate: .8, pan: g.pan(this.x) }); this.vy = -120; } if (this.t > .9) { this.set('fly'); this.cd = rnd(1.6, 2.6); } }
    else if (this.st === 'hurt') { if (this.t > .3) this.set('fly'); tx = this.x; ty = this.y; }
    else if (see) { tx = clamp(p.x, this.hx - 520, this.hx + 520); ty = Math.min(this.hy, p.y - 230) + Math.sin(this.ph * 2) * 10; if (Math.abs(p.x - this.x) < 46 && this.cd <= 0) { this.set('bomb'); this.dn = 0; g.audio.sfx('ufo_tiro', { vol: .4, rate: 1.4, pan: g.pan(this.x) }); } }
    this.vx = damp(this.vx, clamp((tx - this.x) * 2.2, -230, 230), 3.4, dt); this.vy = damp(this.vy, clamp((ty - this.y) * 2.4, -200, 200), 3.4, dt); this.x += this.vx * dt; this.y += this.vy * dt; this.touch();
  }
  light(L) { if (this.st === 'ko') return; L.push({ x: this.x, y: this.y - 20, r: 170, c: [.6, .7, 1], i: .5 }); if (this.st === 'bomb') L.push({ x: this.x, y: this.y, r: 380, cone: 70, c: [1, .4, .3], i: .9 }); }
  draw(G, a) { const x = lerp(this.px, this.x, a), y = lerp(this.py, this.y, a) - 28, o = { sx: this.sc * this.sq, sy: this.sc * (2 - this.sq), rot: this.vx * .0011, rim: .7, e: 1.5 }; if (this.fl > 0) { o.add = [.5, .5, .5]; o.e = .7; } G.sp(this.st === 'ko' ? 'ufo_ko' : (this.ph * 5 | 0) % 2 ? 'ufo0' : 'ufo2', x, y, o); }
}

export class Alien extends Foe {
  constructor(g, x, y, o = {}) { super(g, x, y, { hp: 3, sc: .74, h: 92, hw: 20, ...o }); this.cd = rnd(.8, 1.8); this.set('walk'); }
  update(dt) {
    const g = this.g, p = g.player, W = g.world; this.px = this.x; this.py = this.y; this.t += dt; this.cd -= dt; this.spring(dt); const dx = p.x - this.x, d = Math.abs(dx); this.vy += 2300 * dt;
    if (this.st === 'ko') { this.vx = damp(this.vx, 0, this.ground ? 6 : .8, dt); W.move(this, dt); if (this.t > 1.3) { this.dead = true; g.fx.sparks(this.x, this.y - 20, 14, [.5, 1, .5], 260); } return; }
    if (this.st === 'hurt') { this.vx = damp(this.vx, 0, 5, dt); W.move(this, dt); if (this.t > .35 && this.ground) { this.set('walk'); this.cd = .5; } return; }
    if (this.st === 'walk') {
      const see = this.sees(620, 130) && W.ray(this.x, this.y - 60, p.x, p.y - 60); if (see) { this.face = sign(dx); this.vx = approach(this.vx, d < 230 ? -this.face * 130 : d > 420 ? this.face * 110 : 0, 900 * dt); if (this.cd <= 0) { this.set('aim'); this.vx = 0; this.mark(); } }
      else { this.vx = this.face * 58; if (Math.abs(this.x - this.hx) > 170) this.face = sign(this.hx - this.x); } const f = sign(this.vx); if (this.ground && this.vx && (W.floorAt(this.x + f * 30, this.y - 6, 40) === null || this.wall === f)) { if (!see) { this.face = -f; this.x -= f * 3; } this.vx = 0; }
    } else if (this.st === 'aim') { this.vx = 0; if (this.t > .5) { this.set('shoot'); this.shot(); } }
    else if (this.st === 'shoot') { this.vx = damp(this.vx, 0, 8, dt); if (this.t > .45) { this.set('walk'); this.cd = rnd(1.3, 2.4); } }
    W.move(this, dt); this.touch(); this.stepA = (this.stepA || 0) + Math.abs(this.vx) * dt / 40;
  }
  shot() { const g = this.g; g.shots.push({ kind: 'ray', x: this.x + this.face * 56, y: this.y - 62, vx: this.face * 430, vy: 0, r: 13, d: 1, t: 0, life: 2.2 }); this.vx = -this.face * 110; g.audio.sfx('ufo_tiro', { vol: .6, pan: g.pan(this.x) }); g.fx.sparks(this.x + this.face * 56, this.y - 62, 7, [.6, 1, .5], 220); }
  draw(G, a) { const x = lerp(this.px, this.x, a), y = lerp(this.py, this.y, a), s = this.sc, t = this.t, o = { flip: this.face < 0, sx: s * this.sq, sy: s * (2 - this.sq), rim: .8 }; if (this.fl > 0) { o.add = [.5, .5, .5]; o.e = .7; } let f = 'et_idle'; if (this.st === 'ko') { f = this.ground ? 'et_ko' : 'et_hurt'; o.a = t > .9 && (t * 20 | 0) % 2 ? .25 : 1; } else if (this.st === 'hurt') f = 'et_hurt'; else if (this.st === 'aim') { f = 'et_shoot'; o.skew = -.05; o.add = [0, .25 * Math.abs(Math.sin(t * 20)), 0]; } else if (this.st === 'shoot') f = 'et_shoot'; else if (Math.abs(this.vx) > 20) f = ['et_w0', 'et_w1'][(this.stepA | 0) % 2]; else o.breath = Math.sin(t * 4) * 2; G.sp(f, x, y, o); }
}

// ------------------------------------------------------------------ chefe
export class BossET extends Foe {
  constructor(g, x, y, arena) { super(g, x, y, { hp: 36, sc: 1.32, h: 160, hw: 34, dmg: 1, heavy: true, boss: true, arena }); this.set('wait'); this.name = 'ET LADRÃO'; this.q = []; this.ph2 = false; }
  onHit(h) { if (this.st === 'wait' || this.st === 'intro') return false; if (this.st === 'roar') { this.g.fx.anim(['ic_tink'], this.x, this.y - 100, { l: .2, s: .8 }); this.g.audio.sfx('texto_bipe', { rate: 1.8 }); return true; } const ok = super.onHit({ ...h, kx: h.kx * .22, ky: 0 }); this.g.ui.boss(this); if (this.hp > 0 && !this.ph2 && this.hp <= this.max * .5) { this.ph2 = true; this.set('roar'); this.g.drop(this.x, this.y - 120, 'choco'); this.vx = 0; this.g.shake(14, .6); this.g.audio.sfx('glitch'); } return ok; }
  kill(h) { this.set('ko'); this.vx = sign(h.kx) * 260; this.vy = -640; this.ground = false; this.hp = 0; this.g.bossDown(this); }
  next() { const g = this.g; if (!this.q.length) { this.q = this.ph2 ? ['shoot3', 'jump', 'beam', 'dash', 'jump', 'shoot3', 'bombs'] : ['shoot', 'jump', 'dash', 'shoot', 'bombs']; if (Math.random() < .5) this.q.reverse(); } this.set(this.q.shift()); this.n = 0; this.face = sign(g.player.x - this.x); }
  update(dt) {
    const g = this.g, p = g.player, W = g.world, A = this.arena; this.px = this.x; this.py = this.y; this.t += dt; this.spring(dt); const dx = p.x - this.x, sp = this.ph2 ? 1.3 : 1, t = this.t * sp; this.vy += 2300 * dt;
    if (this.st === 'wait') { this.vx = 0; } else if (this.st === 'ko') { this.vx = damp(this.vx, 0, this.ground ? 4 : .4, dt); }
    else if (this.st === 'roar') { this.vx = 0; if (this.t > 1.1) this.set('rest'); if (Math.random() < dt * 20) g.fx.sparks(this.x + rnd(-40, 40), this.y - rnd(40, 160), 3, [1, .4, .3], 300); }
    else if (this.st === 'rest') { this.face = sign(dx); this.vx = approach(this.vx, Math.abs(dx) > 260 ? this.face * 120 : 0, 900 * dt); if (this.t > (this.ph2 ? .42 : .75)) this.next(); }
    else if (this.st === 'shoot' || this.st === 'shoot3') { this.vx = damp(this.vx, 0, 9, dt); const N = this.st === 'shoot3' ? 3 : 2; if (t > .5 + this.n * .42 && this.n < N) { const lo = this.n % 2 === 0; g.shots.push({ kind: 'ray', x: this.x + this.face * 104, y: this.y - (lo ? 48 : 112), vx: this.face * 560 * (this.ph2 ? 1.12 : 1), vy: 0, r: 18, d: 1, t: 0, life: 2.4, big: 1 }); this.n++; this.vx = -this.face * 160; g.audio.sfx('ufo_tiro'); g.shake(3, .1); g.fx.sparks(this.x + this.face * 100, this.y - 100, 10, [.6, 1, .5], 300); } if (t > .8 + N * .42) this.set('rest'); }
    else if (this.st === 'jump') { if (t < .42) { this.vx = 0; } else if (!this.n) { this.n = 1; this.vy = -1130; this.ground = false; this.vx = clamp(dx * 1.05, -560, 560); g.audio.sfx('pulo', { rate: .6 }); g.fx.dust(this.x, this.y, 10); } else if (this.vy > 0) this.vy += 1900 * dt; if (this.n === 1 && this.ground) { this.n = 2; this.vx = 0; this.sq = 1.4; this.lt = this.t; g.shake(15, .35); g.audio.sfx('explosao', { vol: .7 }); g.input.rumble(.7, .4, 180); g.fx.dust(this.x - 30, this.y, 12, -1); g.fx.dust(this.x + 30, this.y, 12, 1); for (const s of [-1, 1]) g.shots.push({ kind: 'wave', x: this.x + s * 60, y: this.y, vx: s * 430, vy: 0, r: 26, d: 1, t: 0, life: 1.3, face: s }); } if (this.n === 2 && this.t - this.lt > .45) this.set('rest'); }
    else if (this.st === 'dash') { if (t < .55) { this.vx = damp(this.vx, -this.face * 60, 8, dt); } else if (t < 1.25) { this.vx = this.face * 760; if ((this.gh = (this.gh || 0) - dt) <= 0) { this.gh = .04; g.fx.ghost('et_punch', this.x, this.y, { flip: this.face < 0, sx: this.sc, sy: this.sc }, [.6, 1, .4]); } if (this.wall) { this.set('stun'); this.vx = -this.face * 240; this.vy = -380; this.ground = false; g.shake(16, .3); g.audio.sfx('acerta_inimigo', { rate: .6 }); g.fx.debris(this.x + this.face * 40, this.y - 80, 12); } } else this.set('rest'); }
    else if (this.st === 'stun') { this.vx = damp(this.vx, 0, 3, dt); if (this.t > 1.3) this.set('rest'); }
    else if (this.st === 'bombs') { this.vx = damp(this.vx, 0, 9, dt); if (t > .5 + this.n * .2 && this.n < (this.ph2 ? 7 : 5)) { const k = this.n++, w = A.x1 - A.x0; g.shots.push({ kind: 'bomb', x: clamp(k % 2 ? p.x + rnd(-60, 60) : A.x0 + 60 + rnd(w - 120), A.x0 + 40, A.x1 - 40), y: A.top, vx: 0, vy: 160, r: 18, d: 1, t: 0, life: 5, mark: 1 }); } if (t > 2.4) this.set('rest'); }
    else if (this.st === 'beam') { this.vx = damp(this.vx, 0, 9, dt); if (!this.n && this.t > .4) { this.n = 1; const s = p.x > (A.x0 + A.x1) / 2 ? 1 : -1; g.shots.push({ kind: 'beam', x: s > 0 ? A.x0 - 30 : A.x1 + 30, y: 0, vx: s * 330, vy: 0, r: 52, d: 1, t: 0, life: (A.x1 - A.x0 + 60) / 330, y0: A.top - 160 }); g.audio.sfx('holograma', { rate: .7 }); } if (this.t > 2.2) this.set('rest'); }
    W.move(this, dt); this.x = clamp(this.x, A.x0 + 40, A.x1 - 40); if (!['ko', 'wait', 'stun', 'rest', 'roar'].includes(this.st)) this.touch(); this.stepA = (this.stepA || 0) + Math.abs(this.vx) * dt / 60;
  }
  light(L) { if (this.st === 'roar' || this.ph2) L.push({ x: this.x, y: this.y - 80, r: 260, c: [1, .35, .3], i: .5 }); }
  draw(G, a) {
    let x = lerp(this.px, this.x, a), y = lerp(this.py, this.y, a); const s = this.sc, t = this.t, o = { flip: this.face < 0, sx: s * this.sq, sy: s * (2 - this.sq), rim: 1 }; if (this.ph2 && this.st !== 'ko') o.c = [1, .84, .8]; if (this.fl > 0) { o.add = [.45, .45, .45]; o.e = .7; } let f = 'et_idle';
    switch (this.st) { case 'ko': f = this.ground ? 'et_ko' : 'et_hurt'; if (!this.ground) o.rot = -this.face * t * 2; break; case 'roar': f = 'et_jump'; x += Math.sin(t * 90) * 4; o.add = [.5 * Math.abs(Math.sin(t * 24)), 0, 0]; break; case 'shoot': case 'shoot3': f = 'et_shoot'; if (t < .4) { o.add = [0, .3 * Math.abs(Math.sin(t * 22)), 0]; o.skew = -.05; } break;
      case 'jump': f = this.n === 1 ? 'et_jump' : 'et_crouch'; if (!this.n) { o.sy *= .9; x += Math.sin(t * 80) * 2; } break; case 'dash': if (t < .5) { f = 'et_crouch'; o.skew = -.15; o.add = [.35 * Math.abs(Math.sin(t * 24)), 0, 0]; x += Math.sin(t * 80) * 2; } else { f = 'et_punch'; o.skew = .12; } break; case 'stun': f = this.t < .3 ? 'et_hurt' : 'et_crouch'; if (this.t > .3) G.sp('it_twinkle', x + Math.cos(t * 7) * 40, y - 190 + Math.sin(t * 7) * 8, { sx: .8, sy: .8, e: 1 }); break; case 'bombs': case 'beam': f = 'et_jump'; y -= Math.abs(Math.sin(t * 6)) * 10; break; case 'taunt': f = 'et_grab'; break; default: if (Math.abs(this.vx) > 25) f = ['et_w0', 'et_w1'][(this.stepA | 0) % 2]; else o.breath = Math.sin(t * 3.6) * 3; }
    G.sp(f, x, y, o);
  }
}
