import { clamp, lerp, approach, damp, rnd, sign } from './util.js';
import { overlap, body } from './world.js';

const RUN = 345, GUP = 2050, GDN = 2900, JV = 905, VMAX = 1050;
// golpes: [quadros], início e fim do acerto, duração, dano, caixa (dx, dy, w, h), empurrão, avanço, som
const ATK = {
  j1: { f: ['jab'], a: .05, b: .13, t: .24, d: 1, bx: [8, -86, 104, 44], kx: 150, ky: -60, lg: 210, s: 'soco', fx: [66, -66, .5] },
  j2: { f: ['med'], a: .05, b: .14, t: .27, d: 1, bx: [8, -88, 112, 50], kx: 190, ky: -90, lg: 230, s: 'soco', rate: 1.12, fx: [74, -68, .55] },
  j3: { f: ['kick0', 'kick1'], a: .1, b: .2, t: .36, d: 2, bx: [4, -92, 122, 56], kx: 430, ky: -260, lg: 280, s: 'soco_medio', fx: [80, -64, .7], big: 1 },
  up: { f: ['kneel', 'dance2'], a: .07, b: .2, t: .38, d: 2, bx: [-14, -200, 84, 160], kx: 60, ky: -720, lg: 40, s: 'soco_medio', rate: 1.2, fx: [26, -138, .8, -1.4], big: 1 },
  low: { f: ['sweep0', 'sweep1'], a: .07, b: .2, t: .34, d: 1, bx: [-10, -44, 120, 46], kx: 190, ky: -330, lg: 330, s: 'rasteira', fx: [64, -22, .55] },
  air: { f: ['airk'], a: .04, b: .24, t: .32, d: 1, bx: [-6, -88, 112, 74], kx: 260, ky: -190, lg: 0, s: 'soco', rate: .92, fx: [62, -52, .65] },
};
export class Player {
  constructor(g, x, y) {
    Object.assign(this, { g, x, y, vx: 0, vy: 0, hw: 21, h: 108, face: 1, ground: false, hp: 10, max: 10, st: 'idle', t: 0, coy: 0, jb: 0, air: 0, dj: 0, inv: 0, sqx: 1, sqy: 1, svx: 0, svy: 0, lean: 0, bend: 0, bv: 0, ph: 0, blink: 0, ch: 0, atk: null, cmb: 0, ct: 0, dcd: 0, ad: 1, idle: 0, ghost: 0, px: x, py: y, wl: 0, drop: 0, lock: 0, ctl: true, anim: null, hits: new Set(), step: 0, safe: { x, y } });
  }
  has(a) { return this.g.save.ab[a]; }
  squash(x, y) { this.sqx = x; this.sqy = y; }
  box() { return body(this); }
  update(dt) {
    const g = this.g, I = g.input, W = g.world; this.px = this.x; this.py = this.y; this.t += dt; this.inv -= dt; this.dcd -= dt; this.ct -= dt; this.ghost -= dt; this.lock -= dt; if (this.drop > 0 && (this.drop -= dt) <= 0) this.drop = 0;
    if (this.st === 'dead') { this.vy = Math.min(this.vy + GDN * dt, VMAX); this.vx = damp(this.vx, 0, 3, dt); W.move(this, dt); this.anims(dt); return; }
    const ctl = this.ctl && !g.scene; let ax = ctl ? I.ax : 0; const hit = a => ctl && I.hit(a), dn = a => ctl && I.down(a);
    const was = this.ground;
    if (this.st === 'hurt') { this.vy += GUP * dt; this.vx = damp(this.vx, 0, 2.2, dt); W.move(this, dt); if (this.t > .3 && (this.ground || this.t > .55)) this.set('idle'); this.anims(dt); return; }
    // dash
    if (this.st === 'dash') {
      this.vx = this.face * 900; this.vy = 0; if (this.ghost <= 0) { this.ghost = .028; this.trail(); } W.move(this, dt);
      if (this.wall && this.wq?.crack) g.breakWall(this.wq, this.face);
      if (this.jb > 0 || hit('jump')) { if (this.ground || this.coy > 0) { this.jump(1); this.vx = this.face * 560; this.lock = .12; } }
      if (this.t > .17 || this.wall) { this.vx = this.face * (this.ground ? RUN : RUN * 1.05); this.set(this.ground ? 'run' : 'fall'); }
      this.anims(dt); return;
    }
    if (hit('dash') && this.has('dash') && this.dcd <= 0 && (this.ground || this.ad > 0) && this.st !== 'pound') {
      if (ax) this.face = ax; if (this.wl) this.face = -this.wl; if (!this.ground) this.ad--; this.set('dash'); this.atk = null; this.ch = 0; this.dcd = .42; this.inv = Math.max(this.inv, .2); this.squash(1.3, .74); g.audio.sfx('dash', { vol: .8 }); g.fx.dust(this.x - this.face * 14, this.y, this.ground ? 7 : 0, -this.face); g.fx.shock(this.x, this.y - 55, 70, [.4, .75, 1], .2); this.trail(); return;
    }
    // pisão
    if (this.st === 'pound') {
      if (this.t < .16) { this.vx *= .8; this.vy = -60; } else { this.vy = 1500; this.vx = 0; if (this.ghost <= 0) { this.ghost = .03; this.trail(); } }
      W.move(this, dt);
      if (this.ground) { if (this.on?.crackTop) g.breakWall(this.on, 0); g.shake(11, .25); g.fx.shock(this.x, this.y - 6, 210); g.fx.dust(this.x - 20, this.y, 8, -1); g.fx.dust(this.x + 20, this.y, 8, 1); g.audio.sfx('explosao', { vol: .45, rate: 1.5 }); g.hitArea({ x: this.x - 135, y: this.y - 70, w: 270, h: 76 }, { d: 2, kx: 300, ky: -430, from: this, big: 1 }); this.squash(1.5, .6); this.set('land2'); g.input.rumble(.8, .4, 160); }
      this.anims(dt); return;
    }
    // golpes
    const A = this.atk;
    if (A) {
      this.at += dt; if (this.ground) this.vx = damp(this.vx, 0, 9, dt); else { this.vx = approach(this.vx, ax * RUN * .8, 1300 * dt); this.vy += (this.vy < 0 ? GUP : GDN * .62) * dt; }
      if (!this.sw && this.at >= A.a) { this.sw = 1; g.audio.sfx(A.s, { rate: A.rate, vol: .7 }); this.vx += this.face * A.lg * (this.ground ? 1 : 0); const f = A.fx; g.fx.anim(['fx_slash'], this.x + f[0] * this.face, this.y + f[1], { l: .13, s: f[2] * .9, sx: A.big ? 1.1 : .75, sy: A.big ? .9 : .6, flip: this.face < 0, rot: (f[3] || 0) * this.face, e: 1, a: .85, blend: true }); this.squash(1.12, .92); if (A.big) g.shake(2, .08); }
      if (this.at >= A.a && this.at <= A.b) { const b = A.bx; g.hitArea({ x: this.face > 0 ? this.x + b[0] : this.x - b[0] - b[2], y: this.y + b[1], w: b[2], h: b[3] }, { d: A.d, kx: A.kx * this.face, ky: A.ky, from: this, set: this.hits, big: A.big, atk: A }); }
      if (hit('attack')) this.ab = .22; else if (this.ab > 0) this.ab -= dt;
      const late = this.at > A.b + .02; W.move(this, dt); this.footing(was, dt);
      if (late && (this.jb = hit('jump') ? .12 : this.jb - dt) > 0 && this.ground) { this.atk = null; this.jump(); }
      else if (late && this.ab > 0 && this.ground && A !== ATK.up) this.next(ax);
      else if (this.at >= A.t || (A === ATK.air && this.ground)) { this.atk = null; this.ct = .28; this.set(this.ground ? 'idle' : 'fall'); }
      this.anims(dt); return;
    }
    // carregar o soco (segurando)
    if (dn('attack') && !this.wl && this.has('charge')) { if (this.ch > 0 || this.held > .16) { const o = this.ch; this.ch += dt; if (o < .5 && this.ch >= .5) this.chFx(1); if (o < 1.15 && this.ch >= 1.15) this.chFx(2); } this.held = (this.held || 0) + dt; }
    else { if (this.ch >= .5) { this.blast(this.ch >= 1.15 ? 2 : 1); this.ch = 0; this.held = 0; this.anims(dt); return; } this.ch = 0; this.held = 0; }
    if (hit('attack')) { this.held = 0; if (!this.ground && dn('down') && this.has('pound')) { this.set('pound'); this.wl = 0; g.audio.sfx('pulo', { rate: .7 }); this.anims(dt); return; } if (this.wl) { this.face = -this.wl; } this.next(ax); this.anims(dt); return; }
    // andar
    const sp = this.ch > .1 ? RUN * .62 : RUN; const pushing = this.lock > 0;
    if (!pushing) { const acc = this.ground ? (ax && sign(ax) !== sign(this.vx) && Math.abs(this.vx) > 60 ? 4200 : 2700) : 2100; if (ax) this.vx = approach(this.vx, ax * sp, (Math.abs(this.vx) > sp && sign(this.vx) === ax ? 700 : acc) * dt); else this.vx = approach(this.vx, 0, (this.ground ? 3300 : 1100) * dt); }
    if (ax && !pushing) { if (this.ground && this.face !== ax && Math.abs(this.vx) > 180) { g.fx.dust(this.x, this.y, 4, this.face); this.squash(.86, 1.08); } this.face = ax; }
    // pulo
    this.jb = hit('jump') ? .13 : this.jb - dt; this.coy = this.ground ? .1 : this.coy - dt;
    if (this.jb > 0) {
      if (dn('down') && this.ground && this.on?.one) { this.drop = .22; this.y += 3; this.ground = false; this.jb = 0; this.coy = 0; }
      else if (this.coy > 0) this.jump();
      else if (this.wl) { const w = this.wl; this.vx = -w * 430; this.vy = -JV * .95; this.face = -w; this.lock = .16; this.wl = 0; this.jb = 0; this.dj = 0; this.ad = 1; this.squash(.78, 1.2); g.audio.sfx('pulo', { rate: 1.1 }); g.fx.dust(this.x + w * 20, this.y - 40, 6, -w); this.set('jump'); }
      else if (this.has('djump') && !this.dj) { this.dj = 1; this.vy = -JV * .92; this.jb = 0; this.set('spin'); g.audio.sfx('pulo', { rate: 1.28 }); g.fx.shock(this.x, this.y, 80, [.5, .85, 1], .25); g.fx.sparks(this.x, this.y, 8, [.5, .9, 1], 240); this.squash(.8, 1.2); }
    }
    if (ctl && I.up('jump') && this.vy < -260 && this.st !== 'hurt') this.vy *= .48;
    // parede
    const wl = this.has('wall') && !this.ground && this.vy > -80 && this.wall && ax === this.wall && !this.wq?.one && this.wq?.h > 90 ? this.wall : 0;
    if (wl && !this.wl) { this.vy = Math.min(this.vy, 60); this.dj = 0; this.ad = 1; } this.wl = wl;
    this.vy += (this.vy < 0 ? GUP : GDN) * (Math.abs(this.vy) < 90 && dn('jump') ? .55 : 1) * dt; this.vy = Math.min(this.vy, wl ? 165 : VMAX);
    if (wl && Math.random() < dt * 24) g.fx.dust(this.x + wl * 20, this.y - 20, 1, -wl);
    W.move(this, dt);
    this.footing(was, dt);
    if (this.ground) this.set(Math.abs(this.vx) > 40 ? 'run' : this.st === 'land' && this.t < .1 || this.st === 'land2' && this.t < .22 ? this.st : this.st === 'dance' ? 'dance' : 'idle'); else if (wl) { this.set('wall'); this.face = -wl; } else if (this.st !== 'spin' || this.vy > 200) this.set(this.vy < 0 ? (this.st === 'leap' ? 'leap' : 'jump') : 'fall');
    if (this.ground && hit('dance') && this.st === 'idle') { this.set('dance'); g.audio.sfx('menu_ok', { vol: .4 }); }
    if (this.st === 'idle') this.idle += dt; else this.idle = 0;
    this.anims(dt);
  }
  footing(was, dt) {
    if (this.ground) {
      this.dj = 0; this.ad = 1; if (!this.on.one && !this.on.move && !this.on.haz && this.x - this.on.x > 50 && this.on.x + this.on.w - this.x > 50) this.safe = { x: this.x, y: this.y };
      if (!was) { const v = this.lv || 0; if (v > 260) { const k = clamp(v / 1050, .3, 1); this.squash(1 + .34 * k, 1 - .3 * k); this.g.fx.dust(this.x, this.y, 3 + 6 * k | 0, 0); this.g.audio.sfx('aterrissa', { vol: .3 + .4 * k }); if (v > 900) this.g.shake(4, .12); this.set('land'); } if (this.on.bounce) { this.vy = -1180; this.ground = false; this.squash(.7, 1.35); this.g.audio.sfx('pulo', { rate: .85 }); this.set('spin'); this.on.bt = 1; } }
    }
  }
  jump(long) { this.vy = -JV * (long ? .9 : 1); this.ground = false; this.coy = 0; this.jb = 0; this.on = null; this.set(Math.abs(this.vx) > 200 ? 'leap' : 'jump'); this.squash(.78, 1.24); this.g.audio.sfx('pulo', { vol: .7 }); this.g.fx.dust(this.x, this.y, 5, -this.face * (Math.abs(this.vx) > 100 ? 1 : 0)); }
  next(ax) {
    const I = this.g.input; if (ax) this.face = ax; let k;
    if (!this.ground) k = 'air'; else if (I.down('up')) k = 'up'; else if (I.down('down')) k = 'low'; else { this.cmb = this.ct > 0 || this.atk ? (this.cmb + 1) % 3 : 0; k = ['j1', 'j2', 'j3'][this.cmb]; }
    if (k !== 'j1' && k !== 'j2' && k !== 'j3') this.cmb = -1; this.atk = ATK[k]; this.at = 0; this.sw = 0; this.ab = 0; this.hits = new Set(); this.st = 'atk'; this.t = 0; this.wl = 0; if (k === 'up') this.vy = 0;
  }
  chFx(l) { const g = this.g; g.audio.sfx(l === 2 ? 'checkpoint' : 'texto_bipe', { vol: .5, rate: l === 2 ? 1.3 : 1 }); g.fx.shock(this.x, this.y - 60, l === 2 ? 130 : 80, [.4, .85, 1], .25); g.input.rumble(.2, .3, 80); }
  blast(l) {
    const g = this.g; this.atk = { f: [l === 2 ? 'big' : 'med'], a: 0, b: 0, t: l === 2 ? .42 : .3, d: 0, bx: [0, 0, 0, 0], kx: 0, ky: 0, lg: 0, s: '', fx: [0, 0, 0] }; this.at = 0; this.sw = 1; this.hits = new Set(); this.st = 'atk'; this.t = 0; this.cmb = -1;
    g.shots.push({ kind: 'fist', x: this.x + this.face * 60, y: this.y - 62, vx: this.face * (l === 2 ? 860 : 760), vy: 0, r: l === 2 ? 46 : 26, d: l === 2 ? 5 : 2, l, t: 0, life: l === 2 ? .95 : .6, mine: true, set: new Set(), face: this.face });
    this.vx = -this.face * (l === 2 ? 300 : 120); this.squash(.8, 1.12); g.shake(l === 2 ? 9 : 3, .16); g.audio.sfx(l === 2 ? 'soco_carregado' : 'soco_medio'); g.fx.sparks(this.x + this.face * 60, this.y - 62, l === 2 ? 26 : 10); g.fx.shock(this.x + this.face * 60, this.y - 62, l === 2 ? 170 : 90); g.input.rumble(.6, .6, 150); if (l === 2) g.flash(.16, [.5, .85, 1]);
  }
  trail() { const f = this.frame(); this.g.fx.ghost(f, this.x, this.y, this.drawOpt()); }
  hurt(d, dir, o = {}) {
    if (this.inv > 0 || this.st === 'dead' || this.g.scene) return false; const g = this.g; this.hp -= d; this.inv = 1.25; this.atk = null; this.ch = 0; this.wl = 0; this.face = -dir || this.face; this.vx = dir * 300; this.vy = -430; this.ground = false; this.set('hurt'); g.audio.sfx('dante_dano'); g.stop(.09); g.shake(12, .28); g.hurtFx = 1; g.fx.hit(this.x, this.y - 60, .9, [1, .5, .3]); g.input.rumble(1, .6, 220); g.ui.hud();
    if (this.hp <= 0) { this.hp = 0; g.ui.hud(); this.set('dead'); this.vy = -520; g.die(); } return true;
  }
  set(s) { if (this.st !== s) { this.st = s; this.t = 0; } }
  // molas: esticar/amassar, inclinação e cabelo que chega atrasado
  anims(dt) {
    this.svx += ((1 - this.sqx) * 520 - this.svx * 24) * dt; this.sqx += this.svx * dt; this.svy += ((1 - this.sqy) * 520 - this.svy * 24) * dt; this.sqy += this.svy * dt; if (Math.abs(this.sqx - 1) > .5) this.svx *= .8;
    const acc = (this.vx - (this.ovx || 0)) / Math.max(dt, .001); this.ovx = this.vx; const dv = (this.vy - (this.ovy || 0)); this.ovy = this.vy;
    const tl = this.st === 'run' ? clamp(this.vx * this.face / RUN, -1, 1.3) * .1 + clamp(acc * this.face / 9000, -.12, .12) : this.st === 'dash' ? .2 : 0; this.lean = damp(this.lean, tl, 14, dt);
    const tb = -clamp(this.vx * this.face / 900, -.35, .5) * .22 - (this.ground ? 0 : 0); this.bv += ((tb - this.bend) * 260 - this.bv * 13) * dt; this.bend += this.bv * dt; if (Math.abs(dv) > 300) this.bv += (Math.random() - .5) * 1.2;
    if (this.st === 'run') { const o = this.ph; this.ph += Math.abs(this.vx) * dt / 62; if ((o | 0) !== (this.ph | 0) && (this.ph | 0) % 2 === 0) { this.g.fx.dust(this.x - this.face * 8, this.y, 1, -this.face); this.g.audio.sfx('aterrissa', { vol: .1, rate: 1.5 }); if (this.g.wetAt(this.x, this.y)) this.g.splash(this.x, this.y); } } else this.ph = 0;
  }
  frame() {
    if (this.anim) return this.anim; const t = this.t;
    switch (this.st) {
      case 'run': return 'run' + ((this.ph | 0) % 4); case 'jump': return this.t < .06 ? 'kneel' : 'jump'; case 'leap': return 'leap'; case 'spin': return 'tuck'; case 'fall': return this.vy > 700 ? 'knock' : 'jump'; case 'land': return 'kneel'; case 'land2': return 'sweep0'; case 'wall': return 'leap'; case 'dash': return 'dash'; case 'pound': return this.t < .16 ? 'tuck' : 'sweep0'; case 'hurt': return t < .12 ? 'hurt' : 'knock';
      case 'dead': return this.ground ? 'ko' : 'knock'; case 'dance': { const s = [0, 1, 2, 1][(t * 3.3 | 0) % 4]; return 'dance' + s; } case 'atk': { const A = this.atk; if (!A) return 'idle'; return A.f.length > 1 && this.at < A.a ? A.f[0] : A.f[A.f.length - 1]; }
    }
    if (this.ch > .12) return 'aura' + Math.min(5, this.ch * 7 | 0); if (this.has('charge') && this.idle > 9 && this.idle % 9 < 2.2) return 'aura' + [2, 3, 4, 5, 5, 4, 3, 2][this.idle % 9 / 2.2 * 8 | 0]; return 'idle';
  }
  drawOpt() {
    const o = { flip: this.face < 0, sx: this.sqx, sy: this.sqy, skew: this.lean, bend: this.bend, rim: .9 }; const t = this.g.time;
    if (this.st === 'idle' || this.st === 'dance') o.breath = Math.sin(t * 3) * 2.4 + (this.st === 'dance' ? Math.abs(Math.sin(t * 10.4)) * 7 : 0);
    if (this.st === 'run') { const b = Math.sin(this.ph * Math.PI); o.sy *= 1 + b * .025; }
    if (this.st === 'spin') { o.rot = this.face * this.t * 17; o.skew = o.bend = 0; } if (this.st === 'pound' && this.t < .16) { o.rot = this.face * this.t * 39; } if (this.st === 'wall') { o.rot = this.face * -.12; }
    if (this.st === 'fall' && this.vy <= 700) o.breath = -3 + Math.sin(t * 26) * 2; if (this.st === 'dead' && !this.ground) o.rot = -this.face * Math.min(1.3, this.t * 3); return o;
  }
  draw(G, a) {
    const x = lerp(this.px, this.x, a); let y = lerp(this.py, this.y, a); const f = this.frame(), o = this.drawOpt(); const tk = f === 'tuck'; if (this.st === 'run') y -= Math.abs(Math.sin(this.ph * Math.PI)) * 5;
    if (this.ch > .12) { const k = clamp(this.ch / 1.15, 0, 1), p = .5 + .5 * Math.sin(this.g.time * (k >= 1 ? 26 : 12)); for (const s of [-1, 1]) G.sp(f, x + s * (3 + 3 * p) * k, y + 1, { ...o, rim: 0, sx: o.sx * (1.05 + .04 * p), sy: o.sy * (1.04 + .03 * p), c: [0, 0, 0], add: k >= 1 ? [.55, .95, 1] : [.1, .5, 1], a: .55 * k, e: 1, blend: true }); }
    if (this.inv > 0 && this.st !== 'dash' && this.st !== 'dead' && (this.inv * 16 | 0) % 2) o.a = .45; if (this.st === 'hurt' && this.t < .08) { o.add = [.55, .3, .3]; o.e = .8; }
    if (tk) y -= 58; G.sp(f, x, y, o);
  }
}
