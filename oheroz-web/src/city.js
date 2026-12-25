import { World } from './world.js';
import { Minion, Drone, Alien, BossET } from './foes.js';
import { Item, Chest, Totem, Cat, Sign, Npc, Actor } from './things.js';
import { clamp, lerp, ease, rnd, sign } from './util.js';
import { LABEL } from './input.js';
// Fase 1: Cidade. Rua em y = 0; telhados para cima; galeria embaixo.
export const START = { x: 372, y: 0 };
export const CPS = { casa: { x: 780, y: 0, n: 'Casa do Dante' }, praca: { x: 2905, y: 0, n: 'Pracinha' }, galeria: { x: 3330, y: 640, n: 'Galeria' }, obra: { x: 5205, y: 0, n: 'Depois da obra' }, viaduto: { x: 7060, y: 0, n: 'Viaduto' }, praca_et: { x: 8560, y: 0, n: 'Praça do Disco' } };
export const ZONES = [[0, 860, 'Rua do Dante'], [860, 2700, 'Rua do Comércio'], [2700, 4640, 'Pracinha'], [4640, 7000, 'A Obra'], [7000, 8500, 'Embaixo do Viaduto'], [8500, 1e5, 'Praça do Disco']];
const WARM = [1, .66, .32], COOL = [.45, .65, 1], GREEN = [.4, 1, .55];

export function buildCity(g) {
  const W = new World(), D = (n, x, y, o = {}) => W.decor.push({ n, x, y, ...o }), L = (x, y, r, c, i = .8, o = {}) => W.lights.push({ x, y, r, c, i, ...o });
  const ents = [], S = g.save; const add = e => (ents.push(e), e);
  W.bounds = { x0: 0, x1: 9960, y0: -2050, y1: 860 }; W.end = 9960; W.ground = []; W.fill = []; W.back = [];
  const B = -24;                                        // pé das fachadas
  // ------------------------------------------------------------ chão da rua
  const street = (x0, x1) => { W.solid(x0, 0, x1 - x0, 300, { street: 1 }); W.ground.push([x0, x1]); };
  street(-200, 3470); street(3610, 4632); street(5090, 10200);
  W.solid(-60, -2600, 60, 3600); W.solid(9960, -2600, 60, 3600);
  // ------------------------------------------------------------ construtores
  const predio = (x, cols, fl, o = {}) => {
    const c = o.c || [1, 1, 1];
    for (let k = 0; k < cols; k++) {
      const cx = x + 124 + k * 248, f = (k + (o.f || 0)) % 2 === 1; const off = (o.off || '').includes(k + 'g'); D(off ? 'terreo_off' : 'terreo', cx, B, { flip: f, c, e: off ? 0 : 1.9 }); if (!off) L(cx + (f ? -50 : 50), B - 100, 210, WARM, .5);
      for (let i = 0; i < fl; i++) {
        const y = B - 192 - i * 164, d = (o.off || '').includes(k + '' + i + ','); D(d ? 'andar_off' : 'andar', cx, y, { flip: f, c, e: d ? 0 : 1.9 }); if (!d) L(cx + (f ? 72 : -72), y - 100, 190, WARM, .55);
        const px = x + k * 248 + (f ? 4 : 120); W.plat(px, y - 15, 124); }
      D('cornija', cx, B - 192 - fl * 164 + 2, { flip: f, c });
    }
    const top = B - 192 - fl * 164 - 14; W.plat(x - 6, top, cols * 248 + 12, { roof: 1 }); return { x, w: cols * 248, top };
  };
  const prop = (n, x, o = {}) => D(n, x, o.y ?? -6, o); const box = (n, x, y, w, h, o = {}) => { D(n, x, y + (o.dy || 4), o); return W.solid(x - w / 2, y - h, w, h, { prop: 1 }); };
  const top = (x0, x1, y) => W.plat(x0, y, x1 - x0); const poste = x => { D('poste', x, -10, { z: 0 }); W.posts = W.posts || []; W.posts.push(x); L(x + 128, -428, 330, [1, .8, .5], .55); L(x + 128, -430, 440, [1, .78, .5], .5, { cone: 150 }); L(x + 128, -432, 40, [1, .9, .7], 1.4); };
  const cups = (...a) => { for (let i = 0; i < a.length; i += 2) { const id = 'cup' + (W.nc = (W.nc || 0) + 1); if (!S.got[id]) add(new Item(g, a[i], a[i + 1], 'cup', { id })); } };
  const brick = (x, y, w, h, o = {}) => W.solid(x, y, w, h, { tex: 't_tijolo', c: [.8, .72, .78], ...o });
  const stone = (x, y, w, h, o = {}) => W.solid(x, y, w, h, { tex: 't_pedra', c: [.62, .64, .8], ...o });
  const rope = (x0, x1, y) => { const q = W.plat(x0, y, x1 - x0, { bounce: 1, rope: 1 }); (W.ropes = W.ropes || []).push(q); };

  // ================================================= A. Rua do Dante
  D('casa', 377, B + 6, { e: 1.7 }); L(150, -200, 250, [1, .6, .25], 1.1); L(420, -170, 200, WARM, .6); top(118, 640, -338);
  prop('caixotes', 722); W.solid(662, -150, 118, 150, { prop: 1 });
  add(new Cat(g, 250, -338, 'laranja', 'cat1')); cups(560, -360, 722, -190);
  poste(860); add(new Totem(g, CPS.casa.x + 40, 0, 'casa', CPS.casa.n));
  // ================================================= B. Rua do Comércio
  D('lanches', 1090, B, { e: 1.8 }); L(1010, -120, 230, WARM, .8); L(1090, -330, 230, [1, .85, .6], .7); top(960, 1230, -270); top(1010, 1185, -368);
  box('cacamba', 1335, 0, 172, 122); D('farmacia', 1560, B, { e: 1.7 }); L(1500, -110, 220, [1, .9, .4], .8); L(1560, -260, 240, GREEN, .5); top(1428, 1692, -334);
  cups(1090, -400, 1335, -160, 1560, -366);
  const p1 = predio(1760, 1, 4, { off: '02,', c: [.95, 1, 1.04] }); poste(1725);
  D('banca', 2170, B, { e: 1.8 }); L(2150, -110, 240, WARM, .9); top(2042, 2300, -280);
  prop('ponto', 2480, { y: -4 }); top(2345, 2622, -192); L(2480, -120, 200, COOL, .35);
  const p2 = predio(2640, 1, 2, { f: 1, c: [1, .92, .86] });
  rope(2016, 2330, p1.top + 250); rope(2350, 2630, p2.top + 30); cups(2110, p1.top + 200, 2230, p1.top + 200, 2490, p2.top - 20);
  brick(1772, p1.top - 210, 74, 210, { cap: 1 }); brick(1940, p1.top - 330, 60, 250, { cap: 1, legs: 80 }); cups(1806, p1.top - 246, 1970, p1.top - 366); D('varal', 1890, p1.top - 2, { sc: .62 });
  // ================================================= C. Pracinha e bueiro
  add(new Totem(g, CPS.praca.x + 60, 0, 'praca', CPS.praca.n)); prop('carrinho', 3130); L(3130, -150, 180, WARM, .5);
  D('mural', 3330, B, {}); poste(3010); D('arvore', 3800, -14, { z: 0 }); D('arvore', 2790 + 280, -20, { z: -1, sc: .8, c: [.8, .8, 1] });
  add(new Npc(g, 3240, 0, 'kid0', [[['menino', 'Dante! Um ET passou correndo com um pote de macarrão na cabeça!'], ['dante_bravo', 'Esse macarrão é MEU!'], ['menino', 'Ele foi pra lá do buraco da obra. Mas pular aquilo... só se você fosse muito rápido.'], ['menino', 'Dizem que tem um baú brilhando lá embaixo, no bueiro.']], [['menino', 'O bueiro é logo ali. Eu que não desço!']]], { flip: false }));
  D('muro_tijolo', 3950, B, {}); const p3 = predio(4090, 1, 3, { off: '01,0g', c: [.9, .95, 1.1] }); poste(4040); D('sobrado', 4478, B, { e: 1.9 }); L(4400, -330, 200, WARM, .6); L(4540, -120, 200, WARM, .5); top(4418, 4600, -190 - 24 - 17);
  prop('caixotes', 4010); W.solid(3952, -150, 116, 150, { prop: 1 }); cups(3800, -330, 4210, -260, 4210, p3.top - 40, 4500, -270);
  // galeria: x 2560..4930, teto 330, piso 640
  W.back.push([2500, 300, 2520, 372, 't_tijolo', [.30, .34, .5]]); W.fill.push([-200, 202, 2560, 800], [2300, 202, 2900, 700], [5090, 202, 5100, 800]);
  stone(2300, 300, 1170, 34); stone(3610, 300, 1090, 34); stone(2300, 334, 240, 520); stone(3440, 0, 30, 334, { shaft: 1 }); stone(3610, 0, 30, 334, { shaft: 1 });
  W.back.push([3470, 0, 140, 334, 't_tijolo', [.34, .38, .55]]);
  stone(2540, 560, 330, 300); stone(2870, 600, 130, 260); stone(3000, 640, 700, 220); stone(3700, 760, 220, 100); stone(3920, 640, 380, 220); stone(4300, 640, 720, 220); stone(5020, 0, 72, 860); stone(4632, 170, 258, 164);
  W.plat(3480, 470, 70, { plank: 1 }); W.plat(3545, 330, 56, { plank: 1 }); W.plat(3478, 180, 60, { plank: 1 });
  D('espinho', 3765, 764, { sx: .62 }); D('espinho', 3860, 764, { sx: .62 }); W.solid(3706, 742, 208, 20, { haz: 1, hid: 1 }); W.plat(3780, 580, 66, { plank: 1, move: (q, t) => { q.y = 590 + Math.sin(t * 1.3) * 34; } });
  add(new Chest(g, 2640, 560, 'bau_dash', 'dash')); L(2640, 480, 260, [.3, .85, 1], .5); add(new Cat(g, 2900, 600, 'preto', 'cat2'));
  for (const x of [2760, 3080, 3380, 3700, 4080, 4560, 4840]) { L(x, 430, 380, [1, .74, .42], .95); L(x, 352, 420, [1, .8, .5], .7, { cone: 170 }); L(x, 360, 34, [1, .9, .7], 1.5); D('px', x, 352, { lamp: 1 }); }
  add(new Totem(g, 3330, 640, 'galeria', CPS.galeria.n));
  if (!S.got.wall1) stone(4300, 334, 62, 306, { crack: 1, id: 'wall1', c: [.85, .8, .86] });
  if (!S.got.heart1) add(new Item(g, 4480, 600, 'heart', { id: 'heart1' })); cups(4400, 600, 4560, 600, 2960, 570, 3100, 600);
  W.solid(4700, 640, 320, 10); W.plat(4900, 520, 110, { plank: 1 }); W.plat(4892, 390, 60, { plank: 1 }); W.plat(4960, 270, 60, { plank: 1 }); W.plat(4892, 150, 60, { plank: 1 });
  W.back.push([4890, 170, 130, 170, 't_tijolo', [.34, .38, .55]]);
  // ================================================= D. A obra
  W.fill.push([4632, 170, 460, 200]); D('espinho', 4692, 174, { sx: .62 }); D('espinho', 4792, 174, { sx: .62 }); D('espinho', 4852, 174, { sx: .4 }); W.solid(4636, 150, 252, 22, { haz: 1, hid: 1 });
  W.back.push([4632, 0, 460, 172, 't_pedra', [.34, .3, .42]]); D('mureta', 4560, -14, { sc: .5, z: 0 }); L(4895, 40, 300, [1, .4, .25], .35);
  add(new Totem(g, CPS.obra.x, 0, 'obra', CPS.obra.n)); poste(5130);
  const p4 = predio(5300, 2, 5, { off: '01,13,04,', c: [1.02, .95, .9] });
  W.plat(5240, -60, 92, { plank: 1, lift: 1, move: (q, t) => { q.y = lerp(-20, p4.top, .5 - .5 * Math.cos(t * .42)); } });
  add(new Cat(g, 5420, p4.top, 'cinza', 'cat3')); cups(5480, -520, 5700, -360, 5560, p4.top - 30, 5640, p4.top - 30);
  const p5 = predio(5900, 1, 6, { f: 1, off: '00,03,', c: [.92, .98, 1.08] });
  brick(5906, p5.top - 430, 66, 330, { cap: 1, legs: 100 }); brick(6084, p5.top - 400, 66, 400, { cap: 1 });
  if (!S.got.letterO) add(new Item(g, 6117, p5.top - 440, 'letter', { id: 'letterO' })); cups(6028, p5.top - 200, 6028, p5.top - 320);
  const p6 = predio(6340, 2, 3, { off: '10,', c: [1, .97, .9] }); rope(6160, 6330, p6.top - 120); prop('banca', 6240, { e: 1.8 }); top(6112, 6372, -258); L(6230, -110, 230, WARM, .8);
  box('cacamba', 6910, 0, 172, 122); poste(6880); cups(6500, p6.top - 30, 6620, p6.top - 30, 6910, -160);
  // ================================================= E. Viaduto
  add(new Totem(g, CPS.viaduto.x + 20, 0, 'viaduto', CPS.viaduto.n)); W.solid(7200, -372, 1150, 52, { deck: 1 }); W.pillars = [7290, 7640, 7990, 8290];
  W.plat(7120, -150, 76, { plank: 1 }); W.plat(7150, -268, 60, { plank: 1 }); W.plat(8352, -270, 70, { plank: 1 }); W.plat(8396, -140, 70, { plank: 1 });
  W.bus = W.plat(7300, -372 - 176, 520, { move: (q, t) => { q.x = lerp(7230, 7800, .5 - .5 * Math.cos(t * .5)); }, bus: 1 });
  for (const x of [7460, 7820, 8160]) { L(x, -305, 330, [.7, .5, 1], .75, { cone: 120 }); L(x, -312, 34, [.85, .7, 1], 1.5); }
  D('fogo0', 7560, -4, { anim: ['fogo0', 'fogo1', 'fogo2'], e: 1.6 }); L(7560, -50, 260, [1, .55, .2], 1, { fl: 1 }); D('mureta', 7900, -8, { z: 0 }); D('caixote', 8080, 2); W.solid(8022, -78, 116, 78, { prop: 1 });
  add(new Cat(g, 8290, -372, 'pb', 'cat4')); cups(7560, -600, 7760, -600, 7400, -420, 8080, -120);
  // ================================================= F. Praça do Disco
  add(new Totem(g, CPS.praca_et.x, 0, 'praca_et', CPS.praca_et.n)); poste(8480); W.dry = [3470, 3610, 4632, 5090]; W.arena = { x0: 8840, x1: 9880, top: -560 };
  D('arvore', 8760, -14, {}); D('mural', 9200, B); D('ponto', 9560, B + 8); D('mureta', 9000, B + 4); D('sobrado', 9860, B, { e: 1.9 }); L(9780, -330, 200, WARM, .6);
  L(9360, -600, 700, [.5, .4, 1], .3);
  // ------------------------------------------------------------ inimigos
  W.spawns = [
    [Minion, 1230, 0], [Minion, 1880, 0], [Minion, 2060, 0, { cd: 1 }], [Drone, 2380, -420], [Minion, 2560, 0], [Minion, 1500, -334, { rng: 80 }], [Minion, 2760, p2.top, { rng: 90 }],
    [Minion, 3720, 0], [Drone, 3900, -380], [Minion, 4330, 0], [Minion, 4520, 0], [Minion, 4190, p3.top, { rng: 80 }],
    [Alien, 3200, 640], [Alien, 4060, 640], [Minion, 2980, 600, { rng: 60 }], [Alien, 4600, 640],
    [Minion, 5480, 0, { big: 1 }], [Minion, 5760, 0], [Drone, 5700, -640], [Drone, 6060, -820], [Alien, 5540, p4.top], [Alien, 6700, p6.top], [Minion, 6420, 0], [Minion, 6620, 0], [Minion, 6300, 0], [Drone, 6560, -330],
    [Minion, 7440, 0], [Alien, 7740, 0], [Minion, 7940, 0, { big: 1 }], [Alien, 8180, 0], [Drone, 7600, -640], [Alien, 8240, -372], [Minion, 8420, 0]];
  // ------------------------------------------------------------ dicas
  const tip = (x, y, w, h, f) => add(new Sign(g, x, y, w, h, (G, on) => G.ui.tip(on ? f(LABEL[G.input.mode]) : null)));
  tip(420, -160, 200, 160, l => `<b>${l.move}</b> anda   <b>${l.jump}</b> pula (segure para pular mais alto)`); tip(1000, -160, 260, 160, l => `<b>${l.attack}</b> bate. Aperte 3 vezes para o combo. Segure para carregar o soco`);
  tip(1290, -260, 110, 260, l => `Suba pelos toldos, sacadas e telhados: tem coisa escondida lá em cima`); tip(3400, -200, 90, 200, l => `Dá para descer pelo bueiro`); tip(3440, 340, 200, 300, l => `Encoste na parede e aperte <b>${l.jump}</b> para saltar de parede em parede`);
  tip(4500, -200, 130, 200, l => S.ab.dash ? `<b>${l.dash}</b> no ar atravessa o buraco` : `Longe demais para um pulo comum. Deve ter algum jeito...`); tip(4180, 440, 120, 200, l => S.ab.dash ? (S.got.wall1 ? null : `Parede rachada: use o dash (<b>${l.dash}</b>)`) : `Essa parede está rachada...`);
  add(new Sign(g, 1700, -900, 60, 900, G => G.tease(2450), true)); add(new Sign(g, 6950, -400, 60, 400, G => G.tease(7700), true)); add(new Sign(g, W.arena.x0 + 60, -500, 60, 500, G => { if (!S.got.boss) G.play(bossIntro); }, true));
  W.index(); return { W, ents };
}

export function spawnFoes(g, W) { return W.spawns.map(([C, x, y, o]) => new C(g, x, y, { ...(o || {}) })); }

// ===================================================================== cenas (roteiros)
const wait = function* (t) { while (t > 0) t -= yield; };
const tween = function* (t, f) { let k = 0; while (k < t) { k += yield; f(Math.min(1, k / t)); } };
export function* intro(g) {
  const p = g.player, W = g.world; p.x = START.x; p.y = 0; p.vis = false; g.cam.lock = { x: 520, y: -210 }; g.cam.snap(); g.ui.bars(true);
  const d = new Actor('eat0', START.x, 6, { seq: ['eat0', 'eat0', 'eat1', 'eat1', 'eat0', 'eat1'], fps: 2.2 }); g.actors.push(d); yield* wait(2.6);
  const u = new Actor('ufo0', 1500, -760, { seq: ['ufo0', 'ufo2'], fps: 6, o: { sx: 1.1, sy: 1.1, e: 1.5, rim: .6 } }); g.actors.push(u); g.audio.sfx('holograma', { rate: .6 }); u.beam = 0;
  yield* tween(2.2, k => { u.x = lerp(1500, 700, ease.out(k)); u.y = lerp(-760, -470, ease.out(k)) + Math.sin(k * 9) * 8; u.o.rot = (1 - k) * -.25; });
  d.seq = null; d.f = 'eat2'; yield* wait(.7);
  u.beam = 1; const e = new Actor('et_jump', 700, -380, { o: { rim: 1, flip: true } }); g.actors.push(e); yield* tween(.55, k => { e.y = lerp(-380, 0, ease.in(k)); }); e.f = 'et_crouch'; g.shake(8, .25); g.audio.sfx('aterrissa'); g.fx.dust(700, 0, 12); yield* wait(.35); d.f = 'eat3'; yield* wait(.5);
  e.seq = ['et_w0', 'et_w1']; e.fps = 7; yield* tween(.8, k => { e.x = lerp(700, 470, k); }); e.seq = null; e.f = 'et_punch'; yield* wait(.12);
  g.audio.sfx('soco_medio'); g.fx.hit(410, -70, 1.2, [1, .6, .3]); g.shake(14, .3); g.stop(.12); d.f = 'knock'; yield* tween(.5, k => { d.x = lerp(START.x, 200, k); d.y = -Math.sin(k * Math.PI) * 90; }); d.f = 'dizzy'; d.y = 4; g.shake(6, .2); g.fx.dust(200, 0, 8);
  e.f = 'et_grab'; yield* wait(.5); e.o.flip = false; e.seq = ['et_run0', 'et_run1']; e.fps = 9; g.audio.sfx('gato_miau', { rate: 1.6, vol: .5 }); yield* tween(1.5, k => { e.x = lerp(470, 1500, k * k * .6 + k * .4); }); e.vis = false; u.beam = 0;
  yield* tween(.9, k => { u.x = lerp(700, 1900, ease.in(k)); u.y = lerp(-470, -820, ease.in(k)); u.o.rot = k * .3; }); yield* wait(.4); d.f = 'sit'; yield* wait(.8); d.f = 'kneel'; yield* wait(.4); d.f = 'idle'; yield* wait(.25); d.f = 'leap'; g.shake(5, .3); d.y = 0;
  yield* g.say([['dante_bravo', 'MEU MACARRÃÃÃO!!'], ['dante_bravo', 'Volta aqui, ET ladrão!']]); g.actors.length = 0; p.vis = true; p.x = p.px = 200; p.face = 1; g.save.got.intro = 1; g.store(); g.ui.bars(false); g.cam.lock = null; g.ui.zone('Fase 1', 'Cidade');
}
export function* bossIntro(g) {
  const A = g.world.arena, p = g.player; g.ui.bars(true); g.audio.music(null); p.anim = null; g.walls = [g.world.solid(A.x0 - 60, -2000, 60, 2000, { gate: 1 }), g.world.solid(A.x1, -2000, 60, 2000, { gate: 1 })]; g.world.index(); g.fx.debris(A.x0 - 30, -20, 10); g.shake(10, .3); g.audio.sfx('porta_chefe');
  g.cam.arena = A; p.walkTo = A.x0 + 220; yield* wait(.9); p.walkTo = null; const b = new BossET(g, A.x1 - 240, -700, A); b.face = -1; b.st = 'wait'; g.foes.push(b); g.boss = b; g.audio.sfx('pulo', { rate: .6 }); while (!b.ground) yield; g.shake(16, .4); g.audio.sfx('explosao', { vol: .7 }); g.fx.dust(b.x, 0, 20); b.sq = 1.5; yield* wait(.6);
  yield* g.say([['et', 'Zibi zorp! Macarrão da Terra... delicioso!', 'ET'], ['dante_bravo', 'Devolve o meu macarrão!', 'Dante'], ['et', 'Ordens do chefe. Vem pegar!', 'ET']]); g.ui.bars(false); g.audio.music('chefe'); g.ui.boss(b); b.set('rest'); g.ui.zone('Chefe', 'ET Ladrão');
}
export function* bossEnd(g) {
  const A = g.world.arena, p = g.player, b = g.boss; g.ui.boss(null); g.audio.music(null); g.slow = .25; g.flash(.5); yield* wait(.45); g.slow = 1; for (let i = 0; i < 7; i++) { g.fx.explode(b.x + rnd(-60, 60), b.y - rnd(20, 130), .8); g.audio.sfx('explosao', { vol: .5 }); g.shake(9, .2); yield* wait(.2); }
  g.shots.length = 0; p.hp = p.max; g.ui.hud(); g.ui.bars(true); yield* wait(.7); const pot = new Actor('it_bowl', b.x, b.y - 260, { o: { e: .3 } }); g.actors.push(pot); const px = clamp(b.x - 170 * sign(b.x - (A.x0 + A.x1) / 2), A.x0 + 200, A.x1 - 200); yield* tween(.7, k => { pot.x = lerp(b.x, px, k); pot.y = b.y - 260 + 260 * k * k; }); g.audio.sfx('item_vida'); g.fx.sparks(px, -20, 18, [1, .85, .4], 260); p.face = sign(px - p.x); p.walkTo = px - 90 * sign(px - p.x); yield* wait(1.1); p.walkTo = null;
  yield* g.say([['dante_yay', 'Meu macarrão! Finalmente...', 'Dante']]); p.anim = 'dance0'; g.audio.sfx('fase_completa'); for (let i = 0; i < 8; i++) { p.anim = 'dance' + [0, 1, 2, 1][i % 4]; p.squash(1.1, .9); yield* wait(.27); } p.anim = null;
  // Sahur no Bombardiro
  const c = new Actor('croc0', A.x1 + 700, -470, { seq: ['croc0', 'croc1'], fps: 5, o: { flip: true, rim: .8 } }); g.actors.push(c); g.shake(5, 1.4); g.audio.sfx('glitch', { rate: .5 }); yield* tween(1.15, k => { c.x = lerp(A.x1 + 700, p.x + 60, ease.in(k)); c.y = lerp(-470, -150, ease.in(k)); c.o.rot = -.12 * k; }); g.flash(.25); g.shake(20, .4); g.audio.sfx('explosao'); g.fx.explode(p.x, -40, 1); p.anim = 'knock'; const ox = p.x, dx = clamp(p.x - 260, A.x0 + 60, A.x1); pot.vis = false; b.gone = true; yield* tween(.55, k => { p.x = lerp(ox, dx, k); p.y = -Math.sin(k * Math.PI) * 120; c.x -= 9; c.y -= 4; }); p.y = 0; p.anim = 'dizzy';
  yield* tween(.8, k => { c.x -= 7; c.y = lerp(c.y, -420, .04); }); c.o.flip = false; yield* tween(.7, k => { c.x += 5; });
  yield* g.say([['sahur', 'Tung tung tung SAHUR! Esse macarrão agora é meu!', 'Sahur'], ['dante_choro', 'Nãããão! Meu macarrão!', 'Dante']]);
  const v = new Actor('vz_jump', A.x0 - 80, -520, { o: { rim: 1 } }); g.actors.push(v); yield* tween(.6, k => { v.x = lerp(A.x0 - 80, p.x + 130, k); v.y = -520 * (1 - k * k); }); v.f = 'vz_land'; g.shake(12, .3); g.audio.sfx('aterrissa'); g.fx.dust(v.x, 0, 14); yield* wait(.4); v.f = 'vz_charge'; g.audio.sfx('carregando'); yield* wait(.75);
  v.f = 'vz_blast'; g.audio.sfx('soco_carregado'); g.shake(14, .3); g.flash(.2, [.5, .85, 1]); const f = new Actor('fx_fist1', v.x + 120, -90, { o: { e: 1, sx: 1.6, sy: 1.6, rot: -.5 } }); g.actors.push(f); const fx = f.x, fy = f.y; yield* tween(.35, k => { f.x = lerp(fx, c.x, k); f.y = lerp(fy, c.y, k); }); f.vis = false; g.fx.explode(c.x, c.y, 1.4); g.audio.sfx('explosao'); g.shake(16, .4); c.seq = null; c.f = 'croc_hit';
  yield* g.say([['valtz', 'Sai daqui, Sahur!', 'oValtz']]); yield* tween(1.3, k => { c.x += 16 * k + 3; c.y -= 7 * k; c.o.rot = -.2 * k; if (Math.random() < .5) g.fx.smoke(c.x - 120, c.y, 1, [.15, .12, .16], 14); }); c.vis = false; p.anim = 'kneel'; v.f = 'vz_talk'; v.o.flip = true; yield* wait(.4); p.anim = null; p.face = 1;
  yield* g.say([['valtz', 'Você tá bem, filho? Vamos pra casa.', 'oValtz'], ['dante_bravo', 'Não! Primeiro preciso recuperar meu macarrão!', 'Dante'], [null, 'TRIIIM! TRIIIM!'], ['mae_brava', 'Vem pra casa já!', 'Mãe'], ['dante_choro', 'Mas mãeee...', 'Dante'], ['mae_sorri', 'Tá bom, então derrota logo esses Cuecas Duras...', 'Mãe'], ['mae_feliz', '...e chega em casa antes do jantar. Te amo.', 'Mãe'], ['valtz_gota', 'Então vou na frente ver se descubro algo. A gente vai se falando.', 'oValtz']]);
  v.o.flip = false; v.seq = ['vz_run', 'vz_idle']; v.fps = 6; yield* tween(1.2, k => { v.x += 9; }); g.save.got.boss = 1; g.store(); g.ui.bars(false); yield* g.fadeTo(0); g.ui.results();
}
