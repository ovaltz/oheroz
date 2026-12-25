import { GL, ZERO } from './gl.js';
import { Input, LABEL } from './input.js';
import { Audio2 } from './audio.js';
import { FX } from './fx.js';
import { Player } from './player.js';
import { overlap, body } from './world.js';
import { buildCity, spawnFoes, intro, bossEnd, CPS, ZONES, START } from './city.js';
import { Item, Actor } from './things.js';
import { UI } from './ui.js';
import { clamp, lerp, damp, rnd, sign } from './util.js';

const SAVE = 'oheroz-web-1', VH = 720, DT = 1 / 120;
const fresh = () => ({ got: {}, v: 2, ab: { charge: 0, dash: 0, djump: 0, wall: 0, pound: 0 }, cp: null, seen: {}, max: 10, cups: 0, cats: 0, time: 0, deaths: 0, map: {}, opt: { mus: .7, sfx: .85, shake: 1, q: 'auto' } });

class Game {
  constructor(cv) {
    this.G = new GL(cv); this.input = new Input(); this.audio = new Audio2(); this.fx = new FX(); this.save = this.load(); this.ui = new UI(this); this.time = 0; this.acc = 0; this.shots = []; this.foes = []; this.ents = []; this.actors = []; this.scene = null; this.state = 'title'; this.stopT = 0; this.slow = 1; this.sh = 0; this.fade = 1; this.fl = 0; this.hurtFx = 0; this.kills = 0; this.amb = [1, .9, 1.05]; this.cam = new Cam(this); this.rain = []; this.q = 1; this.fps = 60;
    this.audio.volumes(this.save.opt.mus, this.save.opt.sfx);
  }
  load() { try { const s = JSON.parse(localStorage.getItem(SAVE)); if (s) { if (s.v !== 2) { s.v = 2; s.ab = {}; if (s.got) delete s.got.bau_dash; } return { ...fresh(), ...s, ab: { ...fresh().ab, ...s.ab }, opt: { ...fresh().opt, ...s.opt } }; } } catch {} return fresh(); }
  store() { try { localStorage.setItem(SAVE, JSON.stringify(this.save)); } catch {} }
  get hasSave() { return !!this.save.got.intro; }
  // ---------------------------------------------------------------- começo
  start(novo) {
    if (novo) { const o = this.save.opt; this.save = fresh(); this.save.opt = o; this.store(); }
    this.audio.init(); const c = CPS[this.save.cp] || START; const { W, ents } = buildCity(this); this.world = W; this.ents = ents; this.foes = spawnFoes(this, W); this.shots = []; this.actors = []; this.boss = null; this.walls = null; this.scene = null; this.ui.boss(null);
    const p = this.player = new Player(this, c.x + (this.save.cp ? -40 : 0), c.y); p.max = p.hp = this.save.max; p.vis = true; this.cam.lock = null; this.cam.arena = null; this.cam.snap(); this.state = 'play'; this.fade = 0; this.fadeT = 1; this.audio.muffle(false); this.audio.music('cidade'); this.ui.show(null); this.ui.hud(); this.ui.bars(false); this.zone = null;
    if (!this.save.got.intro) this.play(intro);
  }
  respawn() { this.start(false); }
  play(fn) { this.ui.tip(null); this.scene = fn(this); this.player.vx = 0; this.player.atk = null; this.player.ch = 0; if (this.player.st !== 'dead') this.player.set('idle'); this.scene.next(); }
  *say(L) { for (const l of L) { this.ui.dialog(l); while (!this.ui.done) yield; } this.ui.dialog(null); let t = .08; while (t > 0) t -= yield; }
  talk(L) { const g = this; this.play(function* () { yield* g.say(L); }); }
  *fadeTo(v) { this.fadeT = v; while (Math.abs(this.fade - v) > .02) yield; }
  // -------------------------------------------------------------- utilidades
  shake(v, t = .2) { v *= this.save.opt.shake; if (v >= this.sh) { this.sh = v; this.shT = this.shL = t; } }
  stop(t) { this.stopT = Math.max(this.stopT, t); }
  flash(v, c = [1, 1, 1]) { this.fl = v; this.flc = c; }
  pan(x) { return clamp((x - this.cam.x) / 700, -.8, .8); }
  wetAt(x, y) { return y > -6 && y < 6; }
  splash(x, y) { for (let i = 0; i < 3; i++) this.fx.add({ x: x + rnd(-8, 8), y: y + 1, vx: rnd(-70, 70), vy: rnd(-150, -50), g: 900, l: rnd(.18, .32), s: 3, s1: 1, c: [.65, .6, .95], a: .7, e: 1 }); }
  alert(f) { for (const o of this.foes) if (o !== f && o.st === 'walk' && Math.abs(o.x - f.x) < 320 && Math.abs(o.y - f.y) < 80) { o.face = sign(this.player.x - o.x); } }
  drop(x, y, k) { const hp = this.player.hp / this.player.max; if (!k) { const r = Math.random(); k = r < (hp < .5 ? .5 : .2) ? 'choco' : null; if (r > .97) k = 'shake'; } if (k) this.ents.push(new Item(this, x, y, k, { fall: true, vx: rnd(-80, 80), vy: -420, life: 9, t: 0 })); }
  hitArea(b, h) {
    const set = h.set || new Set(); let any = false;
    for (const f of this.foes) { if (f.dead || set.has(f) || f.st === 'ko') continue; const fb = { x: f.x - f.hw - 6, y: (f instanceof Object && f.ph !== undefined && f.sc === .5 ? f.y - 60 : f.y - f.h), w: f.hw * 2 + 12, h: f.h }; if (!overlap(b, fb)) continue; set.add(f); const kx = h.kx || (h.from ? sign(f.x - h.from.x) * 260 : rnd(-1, 1) * 200); const hh = { ...h, kx: h.from && h.kx > 0 && !h.atk ? Math.abs(h.kx) * sign(f.x - h.from.x) : kx }; if (f.onHit(hh)) { any = true; const hx = clamp((b.x + b.w / 2 + f.x) / 2, fb.x, fb.x + fb.w), hy = clamp(b.y + b.h / 2, fb.y + 10, fb.y + fb.h - 6); this.fx.hit(hx, hy, h.big ? 1.25 : .85); this.input.rumble(h.big ? .5 : .25, .3, 90); if (h.from && !h.from.ground && h.atk) { h.from.vy = Math.min(h.from.vy, -240); h.from.ad = 1; } } }
    for (const s of this.shots) if (!s.mine && (s.kind === 'ray' || s.kind === 'bomb') && !s.dead && h.atk && overlap(b, { x: s.x - s.r, y: s.y - s.r, w: s.r * 2, h: s.r * 2 })) { s.mine = true; s.set = new Set(); s.vx = h.from.face * (s.kind === 'ray' ? 760 : 620); s.vy = s.kind === 'bomb' ? -260 : 0; s.t = 0; s.d = 3; s.life = 2; any = true; this.stop(.07); this.shake(6, .15); this.fx.shock(s.x, s.y, 90); this.audio.sfx('checkpoint', { rate: 1.6, vol: .6 }); }   // rebater
    if (h.from && h.atk) for (const q of this.world.near(b.x, b.x + b.w)) if (q.punch && !q.gone && !set.has(q) && overlap(b, q)) { set.add(q); any = true; const hx = this.player.face > 0 ? q.x : q.x + q.w, hy = this.player.y - 62; if (--q.punch <= 0) { this.breakWall(q, this.player.face); continue; } this.fx.hit(hx, hy, .9); this.fx.debris(hx, hy, 9, [.36, .32, .34], 380); this.fx.smoke(hx, hy, 2, [.35, .3, .4], 22); this.stop(.05); this.shake(6, .16); this.audio.sfx('acerta_inimigo', { rate: .7 }); this.input.rumble(.4, .3, 90); }   // parede fraca: quebra na pancada
    if (h.from && set.size === 0 && h.atk) for (const q of this.world.near(b.x, b.x + b.w)) if (q.crack && overlap(b, q) && !q.tk) { q.tk = .4; this.fx.anim(['ic_tink'], clamp(this.player.x + this.player.face * 40, q.x, q.x + q.w), this.player.y - 60, { l: .18, s: .7 }); this.audio.sfx('texto_bipe', { rate: 1.7 }); setTimeout(() => q.tk = 0, 400); }
    return any;
  }
  breakWall(q, dir) { if (q.gone) return; q.gone = true; this.world.remove(q); if (q.id) this.save.got[q.id] = 1; this.store(); this.stop(.1); this.shake(16, .4); this.audio.sfx('explosao'); this.audio.sfx('acerta_inimigo', { rate: .6 }); for (let i = 0; i < 5; i++) { this.fx.debris(q.x + q.w / 2, q.y + q.h * (i + .5) / 5, 9, [.36, .32, .34], 520); this.fx.smoke(q.x + q.w / 2, q.y + q.h * (i + .5) / 5, 3, [.35, .3, .4], 30); } this.input.rumble(1, .6, 260); }
  collect(e) {
    const p = this.player, S = this.save; if (e.id) S.got[e.id] = 1; const c = { cup: [1, .85, .45], heart: [1, .4, .45], letter: [1, .85, .3], choco: [1, .7, .5], shake: [.8, .9, 1], cat: [1, .8, .5] }[e.k]; this.fx.sparks(e.x, e.y - 14, e.k === 'cup' ? 9 : 24, c, e.k === 'cup' ? 220 : 380);
    if (e.k === 'cup') { S.cups++; this.audio.sfx('item_vida', { vol: .55, rate: 1 + (S.cups % 8) * .05 }); if (S.cups % 10 === 0) { p.hp = Math.min(p.max, p.hp + 4); this.ui.toast('10 copos: vida recuperada!'); } } else if (e.k === 'choco') { p.hp = Math.min(p.max, p.hp + 2); this.audio.sfx('item_vida'); } else if (e.k === 'shake') { p.hp = p.max; this.audio.sfx('vida_extra'); }
    else if (e.k === 'heart') { S.max += 2; p.max = p.hp = S.max; this.audio.sfx('vida_extra'); this.ui.toast('Coração! Sua vida máxima aumentou'); this.fx.shock(e.x, e.y, 200, c); } else if (e.k === 'letter') { this.audio.sfx('fase_completa'); this.ui.toast('Você achou a letra <b>O</b> de ODANTZ!'); this.fx.shock(e.x, e.y, 240, c); this.flash(.25, [1, .9, .5]); } else if (e.k === 'cat') { S.cats++; this.ui.toast(`Gato encontrado! ${S.cats} de 4`); if (S.cats === 4) { S.max += 2; p.max = p.hp = S.max; setTimeout(() => this.ui.toast('Todos os gatos! Vida máxima aumentou'), 2300); } }
    this.ui.hud(); this.store();
  }
  openChest(c) {
    const g = this; this.save.got[c.id] = 1; this.save.ab[c.give] = 1; this.store();
    this.play(function* () {
      const w = function* (t) { while (t > 0) t -= yield; }; g.player.walkTo = c.x - 74; yield* w(.45); g.player.walkTo = null; c.open = true; c.t = 0; g.audio.sfx('bau_abre'); g.shake(6, .3); g.fx.shock(c.x, c.y - 50, 260); g.fx.sparks(c.x, c.y - 60, 40, [.4, .9, 1], 520); g.player.face = sign(c.x - g.player.x); yield* w(.7); const h = new Actor('holo0', c.x + 95, c.y, { o: { e: 1, a: .8 } }); g.actors.push(h); g.audio.sfx('holograma'); h.f = 'holo1'; yield* w(.35);
      yield* g.say([['valtz', 'Filho, se você achou esse baú é porque já está ficando forte.', 'oValtz (holograma)'], ['valtz', `Esse é o DASH. Aperte <b>${LABEL[g.input.mode].dash}</b> para disparar, no chão ou no ar. Ele passa por tiros e quebra paredes rachadas!`, 'oValtz (holograma)']]);
      g.audio.sfx('guarana_poder'); g.player.anim = 'aura5'; g.fx.shock(g.player.x, g.player.y - 60, 180); g.fx.sparks(g.player.x, g.player.y - 60, 30); h.vis = false; yield* w(.7); g.player.anim = null; g.ui.zone('Novo poder', 'DASH'); });
  }
  tease(x) { const g = this; const a = new Actor('et_run0', this.player.x + 420, 0, { seq: ['et_run0', 'et_run1'], fps: 9, o: { rim: 1 } }); a.upd = dt => { a.x += 470 * dt; if (Math.random() < dt * 12) g.fx.dust(a.x - 20, 0, 1, -1); if (a.x > g.player.x + 1100 || a.x > x) a.vis = false; }; this.actors.push(a); this.audio.sfx('gato_miau', { rate: 1.7, vol: .5, pan: .5 }); this.ui.toast('O ET! Corre atrás dele!'); }
  die() { this.save.deaths++; this.store(); this.slow = .35; this.audio.music(null); this.audio.sfx('game_over'); setTimeout(() => { this.slow = 1; }, 700); setTimeout(() => { this.fadeT = 0; }, 1300); setTimeout(() => { if (this.state === 'play') this.respawn(); }, 2000); }
  fall() { const p = this.player; if (p.hp <= 0) return; p.hp -= 1; this.ui.hud(); this.hurtFx = 1; this.audio.sfx('dante_dano'); this.shake(10, .25); this.fx.hit(p.x, p.y - 40, 1, [1, .4, .3]); if (p.hp <= 0) { p.set('dead'); p.vy = -500; this.die(); return; } p.x = p.px = p.safe.x; p.y = p.py = p.safe.y; p.vx = p.vy = 0; p.inv = 1.6; p.set('idle'); this.fade = 0; this.fadeT = 1; this.cam.snap(); }
  bossDown(b) { this.play(bossEnd); }
  // ------------------------------------------------------------------- passo
  step(dt) {
    const I = this.input; I.step();
    if (this.state === 'title') { this.time += dt; this.fade = Math.min(1, this.fade + dt * 1.6); return; }
    if (this.state === 'pause') { if ((I.hit('pause') || I.hit('map') || I.hit('dash')) && this.ui.menu === 'pause') this.pause(false); else if (I.hit('pause') && this.ui.back) this.ui.back(); return; }
    if (this.ui.done === false && (I.hit('jump') || I.hit('attack') || I.hit('ok') || I.hit('up'))) this.ui.advance();
    if (this.state === 'end') return; if ((I.hit('pause') || I.hit('map')) && this.player.st !== 'dead') { this.pause(true); return; }
    this.fade = this.fade < this.fadeT ? Math.min(this.fadeT, this.fade + dt * 2.6) : Math.max(this.fadeT, this.fade - dt * 2.2); this.fl = Math.max(0, this.fl - dt * 2.2); this.hurtFx = Math.max(0, this.hurtFx - dt * 2.4); if (this.shT > 0) this.shT -= dt; else this.sh = 0;
    if (this.stopT > 0) { this.stopT -= dt; return; } dt *= this.slow; this.time += dt; this.save.time += dt; const p = this.player, W = this.world;
    W.step(dt, this.time); this.near = null;
    if (this.scene) { if (p.walkTo != null) { const d = p.walkTo - p.x; if (Math.abs(d) > 8) { p.face = sign(d); p.vx = sign(d) * 260; p.set('run'); } else { p.vx = 0; p.set('idle'); } } else { p.vx = damp(p.vx, 0, 10, dt); if (p.st === 'run' && p.ground) p.set('idle'); } p.px = p.x; p.py = p.y; p.t += dt; if (!p.anim || p.walkTo != null) { p.vy += 2900 * dt; W.move(p, dt); } p.anims(dt); const r = this.scene.next(dt); if (r.done) { this.scene = null; } }
    else { p.update(dt); if (p.on?.haz || W.near(p.x, p.x).some(q => q.haz && overlap(p.box(), q)) || p.y > 1200) { if (p.st !== 'dead') this.fall(); } }
    for (const f of this.foes) if (Math.abs(f.x - this.cam.x) < 1500 || f.boss) { if (this.scene && !f.boss) { f.px = f.x; f.py = f.y; } else f.update(dt); if (f.gone) f.dead = true; } this.foes = this.foes.filter(f => !f.dead);
    for (const e of this.ents) if (Math.abs(e.x - this.cam.x) < 1700 && !(this.scene && e.fn)) e.update(dt); this.ents = this.ents.filter(e => !e.dead); for (const a of this.actors) { a.update(dt); a.upd?.(dt); } this.actors = this.actors.filter(a => a.vis || this.scene);
    if (this.near && !this.scene && !p.atk) { this.ui.prompt(this.near); if (I.hit('up')) { p.vx = 0; this.near.act(); } } else this.ui.prompt(null);
    this.stepShots(dt); this.fx.step(dt, W); this.cam.step(dt); this.mapStep(); const z = ZONES.find(z => p.x >= z[0] && p.x < z[1]); const nz = p.y > 330 ? 'Galeria' : z?.[2]; if (nz && nz !== this.zone && !this.scene) { if (this.zone !== null) this.ui.zone('', nz); this.zone = nz; }
    const ug = clamp((p.y - 60) / 260, 0, 1), vd = p.x > 7200 && p.x < 8350 && p.y > -330 ? 1 : 0; const T = [lerp(lerp(1.16, .84, vd), .66, ug), lerp(lerp(1.04, .76, vd), .66, ug), lerp(lerp(1.2, 1.02, vd), .92, ug)]; for (let i = 0; i < 3; i++) this.amb[i] = damp(this.amb[i], T[i], 3, dt); this.audio.echo(ug * .5); this.ug = ug;
  }
  pause(on) { if (on) this.ui.tip(null); this.state = on ? 'pause' : 'play'; this.ui.show(on ? 'pause' : null); this.audio.muffle(on); this.audio.sfx('pausa', { vol: .5 }); }
  mapStep() { const p = this.player, k = (p.x / 320 | 0) + ',' + Math.floor(p.y / 200); if (k !== this.mk) { this.mk = k; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) this.save.map[((p.x / 320 | 0) + a) + ',' + (Math.floor(p.y / 200) + b)] = 1; } }
  stepShots(dt) {
    const p = this.player, W = this.world;
    for (const s of this.shots) {
      s.t += dt; s.px = s.x; s.py = s.y; s.x += s.vx * dt; s.y += s.vy * dt; const b = { x: s.x - s.r, y: s.y - s.r, w: s.r * 2, h: s.r * 2 }; if (s.t > s.life) s.dead = true;
      if (s.kind === 'fist') { if (Math.random() < dt * 90) this.fx.add({ x: s.x - s.face * s.r, y: s.y + rnd(-s.r, s.r) * .7, vx: -s.vx * .1, l: .3, s: rnd(10, 26), s1: 2, c: [.2, .6, 1], a: .8, sp: 'glow', e: 1, add: true }); this.hitArea(b, { d: s.d, kx: s.face * (s.l === 2 ? 620 : 320), ky: s.l === 2 ? -380 : -200, set: s.set, big: s.l === 2, from: null }); if (s.l === 1 && s.set.size) s.dead = true; const q = W.at(s.x, s.y); if (q) { s.dead = true; if (q.crack && s.l === 2) this.breakWall(q, s.face); } if (s.dead) { this.fx.anim(['fx_burst'], s.x, s.y, { l: .22, s: s.l === 2 ? 1.1 : .6 }); this.fx.sparks(s.x, s.y, 14); } }
      else if (s.kind === 'ray') { if (s.mine) { if (this.hitArea(b, { d: s.d, kx: sign(s.vx) * 380, ky: -260, set: s.set, big: 1 })) s.dead = true; } else if (overlap(b, p.box())) { if (p.st === 'dash') {} else if (p.hurt(s.d, sign(s.vx))) s.dead = true; } if (W.at(s.x, s.y)) s.dead = true; if (s.dead) this.fx.sparks(s.x, s.y, 12, [.6, 1, .5], 300); }
      else if (s.kind === 'wave') { s.y = 0 + s.y; if (Math.random() < dt * 60) this.fx.dust(s.x, s.y, 1, -s.face); if (overlap({ x: s.x - 20, y: s.y - 46, w: 40, h: 46 }, p.box())) p.hurt(s.d, s.face); if (W.floorAt(s.x, s.y - 4, 20) === null || W.at(s.x + s.face * 14, s.y - 20)) s.dead = true; }
      else if (s.kind === 'bomb') { s.vy += 900 * dt; const f = W.floorAt(s.x, s.y - 20, 30); let boom = s.vy > 0 && f !== null && s.y > f - 14 || !s.mine && overlap(b, p.box()) || W.at(s.x, s.y); if (s.mine && this.foes.some(o => o.st !== 'ko' && overlap(b, body(o)))) boom = true; if (boom) { s.dead = true; this.fx.explode(s.x, s.y - 14, .85); this.shake(8, .22); this.audio.sfx('explosao', { vol: .7, pan: this.pan(s.x) }); const a = { x: s.x - 80, y: s.y - 90, w: 160, h: 110 }; if (!s.mine && overlap(a, p.box())) p.hurt(1, sign(p.x - s.x)); this.hitArea(a, { d: 3, kx: 0, ky: -380, big: 1 }); } }
      else if (s.kind === 'beam') { if (overlap({ x: s.x - 40, y: -1000, w: 80, h: 1000 }, p.box())) p.hurt(1, sign(s.vx)); if (Math.random() < dt * 50) this.fx.sparks(s.x + rnd(-40, 40), -4, 2, [.6, 1, .6], 260); }
    }
    this.shots = this.shots.filter(s => !s.dead);
  }
  // ------------------------------------------------------------------ desenho
  view() { const c = this.cam, a = this.cv_aspect, h = VH / c.zoom, w = h * a; const s = this.shT > 0 ? this.sh * (this.shT / this.shL) : 0; return { x: c.x - w / 2 + rnd(-s, s), y: c.y - h / 2 + rnd(-s, s) * .8, w, h }; }
  letter(G, x, y, k, t) { const s = 1 + Math.sin(t * 3) * .05; G.sp('glow', x, y - 18, { sx: 1.5, sy: 1.5, c: [1, .7, .2], a: .5, e: 1, blend: true }); G.sp('gO', x, y, { sx: s * Math.cos(Math.sin(t * 1.7) * .8), sy: s, e: .8 }); }
  draw(al) {
    const G = this.G; if (this.state === 'title') { this.drawTitle(); return; } const W = this.world, v = this.view(), p = this.player, t = this.time; const C = this.cam; G.begin(v); const cy = v.y + v.h / 2, cx = v.x;
    const far = cy + 236 + (-230 - cy) * .10; if (v.y < 330) G.sky(v.x * .05, far - 40 - v.y - v.h, v.w, v.h, t, .88);
    G.scene(v); const in_ = (x, w) => x < v.x + v.w && x + w > v.x;
    if (v.y < 330) {
      this.layer(G, v, 'bg_far', .07, far, 1.12, { e: 1, c: [1, 1, 1] }); G.rect(v.x, far - 2, v.w, v.y + v.h - far + 4, [.17, .07, .22], 1, 1);
      this.heli(G, v, t, far); const mid = cy + 330 + (-230 - cy) * .26; this.layer(G, v, 'bg_mid', .2, mid, 1, { e: 1, c: [.92, .9, 1] }); for (let i = 0; i < 6; i++) G.rect(v.x, mid - 330 + i * 60, v.w, 460 - i * 40, [.42, .14, .34], .035, 1);
    }
    for (const f of W.fill) if (in_(f[0], f[2])) G.tile('t_pedra', f[0], f[1], f[2], f[3], { ox: 0, oy: 0, c: [.16, .17, .25] });
    for (const f of W.back) if (in_(f[0], f[2])) { G.tile(f[4], f[0], f[1], f[2], f[3], { ox: 0, oy: 0, c: f[5] }); }
    if (W.pillars) for (const x of W.pillars) if (in_(x - 40, 80)) { G.tile('t_laje', x - 34, -322, 68, 330, { ox: x, oy: 0, c: [.5, .46, .62] }); G.rect(x - 34, -322, 5, 330, [.9, .5, .4], .25); G.rect(x - 60, -330, 120, 22, [.24, .2, .32], 1); }
    this.wires(G, W, v); for (const z of [-1, 0]) for (const d of W.decor) if ((d.z ?? 0) === z && (z || !d.top)) this.decor(G, d, v, t);
    for (const g of W.ground) { const a = Math.max(g[0], v.x), b = Math.min(g[1], v.x + v.w); if (b > a) { G.tile('t_rua', a, -30, b - a, 232, { ox: 0, oy: -30, c: [.86, .84, 1] }); G.rect(a, -31, b - a, 3, [.05, .03, .08], .6); if (g[0] > -200 && g[0] > v.x - 20) G.rect(g[0], -30, 7, 232, [.1, .07, .13], 1); if (g[1] < v.x + v.w) G.rect(g[1] - 7, -30, 7, 232, [.1, .07, .13], 1); } }
    for (const q of W.near(v.x, v.x + v.w)) this.solid(G, q, t); if (W.ropes) for (const r of W.ropes) this.rope(G, r, t, v);
    this.fx.drawBack(G); for (const e of this.ents) if (Math.abs(e.x - C.x) < v.w) e.draw(G, al); for (const a of this.actors) { if (a.beam && a.vis) this.beam(G, a.x, a.y + 20, 0, 90, t); a.draw(G); } for (const f of this.foes) if (Math.abs(f.x - C.x) < v.w) { this.shadow(G, f.x, f.y, f.hw * 2.1); f.draw(G, al); }
    if (p.vis) { this.shadow(G, lerp(p.px, p.x, al), p.y, 52); p.draw(G, al); } this.drawShots(G, t, al); this.fx.draw(G);
    // luzes
    const L = []; for (const l of W.lights) if (l.x + l.r > v.x && l.x - l.r < v.x + v.w) L.push(l.fl ? { ...l, i: l.i * (.8 + .25 * Math.sin(t * 13) * Math.sin(t * 7.3)) } : l); for (const e of this.ents) if (Math.abs(e.x - C.x) < v.w) e.light?.(L); for (const f of this.foes) f.light?.(L); this.fx.lights(L);
    for (const s of this.shots) L.push({ x: s.x, y: s.y - (s.kind === 'wave' ? 20 : 0), r: s.kind === 'fist' ? s.r * 7 : s.kind === 'beam' ? 420 : 170, c: s.kind === 'fist' ? [.3, .7, 1] : s.kind === 'bomb' ? [1, .5, .3] : s.kind === 'wave' ? [1, .7, .4] : [.5, 1, .5], i: .9 });
    if (p.vis) { L.push({ x: p.x, y: p.y - 60, r: 300, c: [.75, .78, 1], i: .16 + .5 * (this.ug || 0) }); if (p.ch > .12) L.push({ x: p.x, y: p.y - 60, r: 320, c: [.3, .7, 1], i: Math.min(1, p.ch) }); if (p.st === 'dash') L.push({ x: p.x, y: p.y - 60, r: 260, c: [.3, .7, 1], i: .8 }); } for (const a of this.actors) if (a.vis && a.f.startsWith('ufo')) { L.push({ x: a.x, y: a.y, r: 420, c: [.6, .7, 1], i: .9 }); if (a.beam) L.push({ x: a.x, y: a.y, r: 620, cone: 150, c: [.6, .8, 1], i: 1 }); }
    G.lights(v, this.amb, L);
    G.compose({ t: this.time, dry: W.dry, line: 3, wet: v.y < 100 ? clamp(1 - (this.ug || 0) * 2, 0, 1) * .95 : 0, flash: this.fl, flashC: this.flc, ca: this.sh > 7 ? this.sh * .00022 : 0, fade: this.fade, hurt: this.hurtFx * .5 + (p.hp <= 2 && p.st !== 'dead' ? .13 + .07 * Math.sin(t * 5) : 0) });
    G.over(v); this.front(G, v, t); G.flush();
  }
  layer(G, v, n, k, yb, s, o) { const m = G.meta[n], w = m[0] * s, h = m[1] * s, T = G.tex[n]; const off = ((v.x * k) % w + w) % w; G.blend(false); G.bind(T); for (let x = v.x - off; x < v.x + v.w; x += w) G.quad(x, yb - h, x, yb, x + w, yb - h, x + w, yb, 0, 0, 1, 1, o.c, 1, ZERO, o.e, 0); }
  shadow(G, x, y, w) { const f = this.world.floorAt(x, y - 4, 260); if (f === null) return; const k = 1 - (f - y) / 260; G.sp('glow', x, f + 1, { sx: w / 40 * (.6 + .4 * k), sy: .16, c: [0, 0, 0], a: .55 * k }); }
  decor(G, d, v, t) { const m = G.meta[d.n]; if (!m) return; const s = d.sc || 1, w = m[3] * m[7] * s * (d.sx || 1); if (d.lamp) { G.rect(d.x - 16, d.y, 32, 6, [1, .9, .7], 1, 1); G.rect(d.x - 1, 334, 2, d.y - 334, [.1, .1, .15], 1); return; } if (d.x - w > v.x + v.w || d.x + w < v.x) return; const n = d.anim ? d.anim[(t * 9 | 0) % d.anim.length] : d.n; const o = { flip: d.flip, sx: s * (d.sx || 1), sy: s, c: d.c, e: d.e || 0 }; if (d.n === 'arvore') o.bend = Math.sin(t * .9 + d.x) * .012; G.sp(n, d.x, d.y, o); }
  solid(G, q, t) {
    if (q.tex) { G.tile(q.tex, q.x, q.y, q.w, q.h, { ox: 0, oy: 0, c: q.c }); if (q.shaft) return; if (q.legs) for (const x of [q.x + 8, q.x + q.w - 14]) { G.rect(x, q.y + q.h, 6, q.legs, [.16, .13, .2]); G.rect(x + 1, q.y + q.h, 1.5, q.legs, [.7, .55, .6], .5); } G.rect(q.x, q.y, q.w, 3, [.95, .85, 1], .22); G.rect(q.x, q.y + 3, q.w, 5, [0, 0, 0], .25); G.rect(q.x, q.y, 3, q.h, [.7, .7, 1], .1); G.rect(q.x + q.w - 5, q.y, 5, q.h, [0, 0, 0], .3); if (q.cap) G.sp('cornija', q.x + q.w / 2, q.y + 14, { sx: (q.w + 14) / 261 }); if (q.crack) { const mx = q.x + q.w / 2; let x = mx, y = q.y; const R = [8, -14, 18, -20, 12, -8, 16, -18, 9, -12]; for (let i = 0; i < 10; i++) { const nx = mx + R[i], ny = y + q.h / 10; G.line(x, y, nx, ny, 5, [.04, .03, .07], 1); G.line(x + 2, y, nx + 2, ny, 1.5, [.5, .8, 1], .35 + .3 * Math.sin(t * 3), 1); if (i % 2) G.line(nx, ny, nx + R[(i + 3) % 10] * 1.6, ny + 16, 3, [.04, .03, .07], 1); x = nx; y = ny; } } }
    else if (q.bus) G.sp('onibus', q.x + q.w / 2, -368, { flip: Math.sin(t * .5) > 0 ? false : true, e: 1.7, c: [1.35, 1.3, 1.35] }); else if (q.plank) { G.sp('cornija', q.x + q.w / 2, q.y + 17, { sx: q.w / 261 }); if (q.lift) { G.line(q.x + 8, q.y, q.x + 8, -1100, 2, [.1, .08, .14], 1); G.line(q.x + q.w - 8, q.y, q.x + q.w - 8, -1100, 2, [.1, .08, .14], 1); G.rect(q.x, q.y - 34, 3, 34, [.75, .55, .2]); G.rect(q.x + q.w - 3, q.y - 34, 3, 34, [.75, .55, .2]); G.rect(q.x, q.y - 34, q.w, 3, [.75, .55, .2]); } }
    else if (q.deck) { G.tile('t_laje', q.x, q.y, q.w, q.h, { ox: 0, oy: q.y, c: [.62, .56, .74] }); G.rect(q.x, q.y + q.h - 10, q.w, 10, [.08, .05, .12], .7); for (let x = q.x; x < q.x + q.w; x += 230) G.sp('cornija', x + 115, q.y + 12, { sx: .9 }); }
    else if (q.gate) { const m = q.x + (q.x < this.world.arena.x0 ? q.w - 8 : 8), a = .7 + .3 * Math.sin(t * 17); G.rect(m - 26, -1400, 52, 1400, [.35, 1, .5], .05 * a, 1, true); G.rect(m - 9, -1400, 18, 1400, [.35, 1, .5], .12, 1, true); G.rect(m - 2, -1400, 4, 1400, [.75, 1, .8], .7 * a, 1, true); for (let i = 0; i < 12; i++) { const y = -((t * 90 + i * 60) % 720); G.rect(m - 14, y, 28, 3, [.6, 1, .7], .4, 1, true); } G.rect(m - 18, -8, 36, 10, [.12, .13, .2]); G.rect(m - 14, -10, 28, 4, [.5, 1, .6], 1, 1);  }
  }
  rope(G, r, t, v) { if (r.x > v.x + v.w || r.x + r.w < v.x) return; r.bt = Math.max(0, (r.bt || 0) - .02); const n = 14, sag = 16 + r.bt * 26 * Math.sin(t * 30); let px, py; const C = [[.85, .3, .3], [.9, .85, .75], [.3, .5, .85], [.95, .75, .3], [.4, .7, .5]]; for (let i = 0; i <= n; i++) { const k = i / n, x = r.x + k * r.w, y = r.y + 4 * sag * k * (1 - k); if (i) G.line(px, py, x, y, 3, [.75, .68, .7], 1); if (i % 2 && i < n) { const w = 24, h = 34 + (i * 7) % 14, sw = Math.sin(t * 2 + i) * 4; const c = C[(i + (r.x | 0)) % 5]; const m = G.meta.px, T = G.tex[m[0]]; G.blend(false); G.bind(T); const a = (m[1] + 4) / T.w, b = (m[2] + 4) / T.h; G.quad(x - w / 2, y, x - w / 2 + sw, y + h, x + w / 2, y, x + w / 2 + sw, y + h, a, b, a, b, c, 1, ZERO, 0, 0); G.rect(x - w / 2, y, w, 4, [1, 1, 1], .18); } px = x; py = y; } }
  wires(G, W, v) { const P = [...W.posts].sort((a, b) => a - b); for (let i = 0; i < P.length - 1; i++) { const a = P[i], b = P[i + 1]; if (b < v.x || a > v.x + v.w || b - a > 1300) continue; for (let j = 0; j < 3; j++) { const y0 = -398 + j * 15; let px = a - 20, py = y0; for (let k = 1; k <= 14; k++) { const q = k / 14, x = a - 20 + (b - a) * q, y = y0 + (60 + j * 9) * 4 * q * (1 - q) * Math.min(1, (b - a) / 900); G.line(px, py, x, y, 2, [.05, .03, .09], 1); px = x; py = y; } } } }
  heli(G, v, t, far) { const x = v.x + ((t * 46 + 300) % (v.w + 500)) - 250, y = far - 470 + Math.sin(t * .8) * 14; G.rect(x - 16, y - 5, 30, 10, [.09, .05, .16], 1, 1); G.rect(x + 12, y - 2, 26, 3, [.09, .05, .16], 1, 1); const r = Math.abs(Math.sin(t * 40)) * 30; G.rect(x - r, y - 10, r * 2, 2, [.09, .05, .16], .8, 1); if ((t * 1.6 | 0) % 2) G.sp('glow', x - 14, y + 5, { sx: .3, sy: .3, c: [1, .2, .2], e: 1, blend: true }); const a = Math.sin(t * .6) * 60; G.line(x - 8, y + 6, x - 60 + a, y + 190, 26, [1, .95, .75], .05, 1, true); G.line(x - 8, y + 6, x - 60 + a, y + 190, 12, [1, .95, .75], .07, 1, true); }
  beam(G, x, y0, y1, w, t) { for (let i = 0; i < 4; i++) { const k = w * (1 - i * .2) * (.94 + .06 * Math.sin(t * 20 + i)); const m = G.meta.px, T = G.tex[m[0]]; G.blend(true); G.bind(T); const a = (m[1] + 4) / T.w, b = (m[2] + 4) / T.h; G.quad(x - k * .28, y0, x - k, y1, x + k * .28, y0, x + k, y1, a, b, a, b, [.35, .65, 1], .085, ZERO, 1, 0); } for (let i = 0; i < 9; i++) { const q = ((t * .8 + i / 9) % 1); G.rect(x - w * lerp(.28, 1, q), lerp(y0, y1, q), w * 2 * lerp(.28, 1, q), 2, [.7, .9, 1], .16, 1, true); } }
  drawShots(G, t, al) {
    for (const s of this.shots) { const x = s.x, y = s.y; if (s.kind === 'fist') { const k = s.l === 2 ? .95 : .5; G.sp('glow', x, y, { sx: k * 4, sy: k * 3.4, c: [.2, .55, 1], a: .7, e: 1, blend: true }); G.sp('fx_fist1', x - s.face * 10, y, { flip: s.face < 0, sx: k * (1 + .06 * Math.sin(t * 60)), sy: k, e: 1 }); } else if (s.kind === 'ray') { const c = s.mine ? [.4, .8, 1] : [.5, 1, .4]; G.sp('glow', x, y, { sx: s.r / 9, sy: s.r / 9, c, a: .5, e: 1, blend: true }); G.sp('glow', x - sign(s.vx) * s.r * 1.5, y, { sx: s.r / 5, sy: s.r / 18, c, a: .55, e: 1, blend: true }); G.sp('dot', x, y, { sx: s.r / 9 * (1 + .15 * Math.sin(t * 50)), sy: s.r / 9, c: [.95, 1, .9], e: 1 }); }
      else if (s.kind === 'bomb') { if (s.mark && s.t < 3) { const f = 0; G.sp('glow', x, f, { sx: 1.5, sy: .3, c: [1, .25, .2], a: .5 + .3 * Math.sin(t * 24), e: 1, blend: true }); } G.sp('bomb', x, y, { sx: .8, sy: .8, rot: s.t * 5, rim: .6 }); G.sp('glow', x + 8, y - 18, { sx: .4, sy: .4, c: [1, .7, .3], e: 1, blend: true, a: .6 + .4 * Math.sin(t * 50) }); } else if (s.kind === 'wave') { const k = 1 - s.t / s.life; G.sp('fx_slash', x, y - 26, { flip: s.face < 0, sx: .36, sy: .5 * (.6 + .4 * k), c: [1.6, .7, .3], e: 1, a: .5 + .5 * k }); } else if (s.kind === 'beam') { G.sp('ufo0', x, s.y0, { e: 1.5, rim: .5 }); this.beam(G, x, s.y0 + 20, 0, 52, t); } }
  }
  front(G, v, t) {
    if (!this.rain.length) for (let i = 0; i < 90; i++) this.rain.push([rnd(), rnd(), rnd(.7, 1.3)]); const dt = Math.min(.05, t - (this.rt || t)); this.rt = t; const open = clamp(1 - (this.ug || 0) * 3, 0, 1) * this.fade;
    if (open > 0) for (const r of this.rain) { r[1] += dt * 1.5 * r[2]; r[0] -= dt * .16; if (r[1] > 1.1) { r[1] = -.1; r[0] = rnd(1.2); if (Math.random() < .5) { const x = v.x + rnd(v.w), f = this.world.floorAt(x, v.y, v.h); if (f !== null) this.fx.add({ x, y: f - 1, vy: -60, g: 500, l: .16, s: 4, s1: 1, c: [.7, .7, 1], a: .5, e: 1 }); } } const x = v.x + r[0] * v.w, y = v.y + r[1] * v.h; G.line(x, y, x - 5 * r[2], y + 34 * r[2], 1.3, [.72, .74, 1], .2 * open * r[2]); }
    // silhuetas bem na frente (fora de foco), dão profundidade
    if (open > .2) for (let i = -1; i < 12; i++) { const X = i * 1450 + 620, x = X - (v.x + v.w / 2 - X) * .32; if (x > v.x - 500 && x < v.x + v.w + 500 && v.y + v.h > 60) G.sp(i % 2 ? 'mureta' : 'cacamba', x, v.y + v.h + 205 + (v.y + v.h - 150) * -.3, { sx: 1.35, sy: 1.35, c: [.05, .03, .09], a: .95 * open }); }
  }
  drawTitle() { const G = this.G, t = this.time, a = this.cv_aspect, v = { x: t * 26, y: -640, w: 720 * a, h: 720 }; G.begin(v); G.sky(v.x * .05, -120, v.w, v.h, t, .9); G.scene(v); const far = 0; this.layer(G, v, 'bg_far', .5, far, 1.35, { e: 1, c: [1, 1, 1] }); G.rect(v.x, far - 2, v.w, 90, [.17, .07, .22], 1, 1); this.heli(G, v, t, far - 60); this.layer(G, v, 'bg_mid', 0, 180, .9, { e: 1, c: [.8, .75, .9] }); G.lights(v, [1, 1, 1], []); G.compose({ t, line: 1e6, wet: 0, fade: this.fade }); G.over(v); this.world = this.world || { floorAt: () => null }; this.front(G, { ...v, y: -9000 }, t); G.flush(); }
  // -------------------------------------------------------------------- laço
  resize() { const w = innerWidth, h = innerHeight, d = Math.min(devicePixelRatio || 1, 2); let k = d; const maxH = this.save.opt.q === 'baixa' ? 540 : this.save.opt.q === 'alta' ? 1440 : 1080; k = Math.min(k, maxH / h) * this.q; this.cv_aspect = clamp(w / h, .8, 2.4); this.G.resize(Math.max(320, w * k | 0) & ~3, Math.max(240, h * k | 0) & ~3); }
  loop(ts) {
    requestAnimationFrame(t => this.loop(t)); const d = Math.min(.1, (ts - (this.last || ts)) / 1000); this.last = ts; if (window.T?.hold) { this.draw(1); return; } this.input.poll(); this.acc += d; let n = 0;
    while (this.acc >= DT && n < 12) { this.acc -= DT; n++; this.step(DT); if (this.stopT > 0 && this.acc > DT * 4) this.acc = DT * 4; } if (n >= 12) this.acc = 0; this.draw(clamp(this.acc / DT, 0, 1)); this.ui.frame(d);
    this.fps = lerp(this.fps, 1 / Math.max(d, .001), .03); if (this.save.opt.q === 'auto' && this.time > 3 && this.fps < 48 && this.q > .55 && ts - (this.qt || 0) > 2500) { this.q -= .15; this.qt = ts; this.resize(); }
  }
}
class Cam {
  constructor(g) { this.g = g; this.x = 0; this.y = 0; this.lx = 0; this.zoom = 1; this.lock = null; this.arena = null; }
  target() {
    const g = this.g, p = g.player, W = g.world, h = VH / this.zoom, w = h * (g.cv_aspect || 1.78); if (this.lock) return [this.lock.x, this.lock.y]; let x = p.x + this.lx, y = p.y - 148; if (p.y > 40) y = p.y - 110;
    if (this.arena) { const m = (this.arena.x0 + this.arena.x1) / 2, s = Math.max(0, (this.arena.x1 - this.arena.x0 + 160 - w) / 2); x = clamp(p.x, m - s, m + s); }
    const fl = p.y <= 60 ? 198 : 900; if (y + h / 2 > fl) y = fl - h / 2; x = clamp(x, W.bounds.x0 + w / 2, W.bounds.x1 - w / 2); y = Math.max(y, W.bounds.y0 + h / 2); return [x, y];
  }
  snap() { const [x, y] = this.target(); this.x = x; this.y = y; }
  step(dt) { const p = this.g.player; this.lx = damp(this.lx, p.face * 90 + clamp(p.vx * .28, -120, 120), 2.2, dt); const [x, y] = this.target(); this.x = damp(this.x, x, 6.5, dt); const fast = p.vy > 700 || Math.abs(y - this.y) > 260; if (p.ground || p.wl || Math.abs(y - this.y) > 90 || this.lock) this.y = damp(this.y, y, fast ? 8 : 4, dt); }
}

// ================================================================ carregar
const IMGS = ['dante0', 'foes0', 'fx0', 'city0', 'city1', 'bg_far', 'bg_mid', 't_rua', 't_tijolo', 't_pedra', 't_laje'];
const SND = ['acerta_inimigo', 'aterrissa', 'bau_abre', 'bola_joga', 'carregando', 'checkpoint', 'chefe_derrotado', 'dante_dano', 'dash', 'explosao', 'fase_completa', 'game_over', 'gato_miau', 'glitch', 'guarana_poder', 'holograma', 'inimigo_derrotado', 'item_vida', 'menu_move', 'menu_ok', 'pausa', 'porta_chefe', 'pulo', 'rasteira', 'soco', 'soco_carregado', 'soco_medio', 'texto_bipe', 'ufo_tiro', 'vida_extra'];
const MUS = ['cidade', 'chefe'];
async function boot() {
  const bar = document.querySelector('#load i'); let n = 0; const tot = IMGS.length + SND.length + MUS.length + 2; const tick = () => { bar.style.width = ++n / tot * 100 + '%'; };
  const g = window.game = new Game(document.querySelector('#c')); const G = g.G; const get = async (u, t) => {
    const e = globalThis.ASSETS?.[u]; if (e) { const [h, b] = e.split(','), s = atob(b), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return t === 'json' ? JSON.parse(new TextDecoder().decode(a)) : t === 'blob' ? new Blob([a], { type: h.slice(5, -7) }) : a.buffer; }
    const r = await fetch(u); if (!r.ok) throw new Error(u); return r[t]();
  };
  const meta = await get('assets/atlas.json', 'json'); G.meta = meta; g.audio.loops = await get('assets/snd/loops.json', 'json').catch(() => ({})); tick();
  g.audio.raw = {}; await Promise.all([...IMGS.map(async i => { const b = await get('assets/img/' + i + '.webp', 'blob'); const bm = await createImageBitmap(b, { premultiplyAlpha: 'none' }); G.texture(i, bm, i.startsWith('t_') || i.startsWith('bg')); tick(); }), ...[...SND, ...MUS].map(async s => { g.audio.raw[s] = await get('assets/snd/' + s + '.mp3', 'arrayBuffer').catch(() => null); if (!g.audio.raw[s]) delete g.audio.raw[s]; tick(); })]);
  await document.fonts.ready.catch(() => {}); const c = document.createElement('canvas'); c.width = 96; c.height = 96; const x = c.getContext('2d'); x.font = '900 92px "Jersey 20", Impact, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineJoin = 'round'; x.lineWidth = 16; x.strokeStyle = '#2a0f3a'; x.strokeText('O', 48, 52); const gr = x.createLinearGradient(0, 8, 0, 90); gr.addColorStop(0, '#fff3a8'); gr.addColorStop(.5, '#ffc53a'); gr.addColorStop(1, '#f0762a'); x.fillStyle = gr; x.fillText('O', 48, 52); G.texture('gO0', c); G.meta.gO = ['gO0', 0, 0, 96, 96, 48, 80, .56]; tick();
  g.resize(); addEventListener('resize', () => g.resize()); document.addEventListener('visibilitychange', () => { if (document.hidden && g.state === 'play') g.pause(true); }); g.fade = 0; g.fadeT = 1; g.ui.ready(); if (!globalThis.ASSETS && location.search.includes('debug')) (await import('./debug.js')).debug(g); requestAnimationFrame(t => g.loop(t));
}
boot().catch(e => { document.querySelector('#load').innerHTML = '<p>Não deu para abrir o jogo: ' + e.message + '</p>'; console.error(e); });
