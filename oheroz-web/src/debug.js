// Ferramentas de teste (só quando a página abre com ?debug): avança o jogo em ritmo fixo e tira medidas.
export function debug(g) {
  const T = window.T = {
    at(x, y) { const p = g.player; p.x = p.px = x; p.y = p.py = y; p.vx = p.vy = 0; p.safe = { x, y }; g.cam.arena = null; g.cam.snap(); g.zone = null; },
    go(n = false) { g.save.got.intro = 1; g.ui.go(n); g.fade = 1; g.save.got.intro = 1; g.scene = null; g.cam.lock = null; g.ui.bars(false); g.player.vis = true; g.actors.length = 0; g.audio.volumes(0, 0); T.hold = true; },
    // segura teclas por t segundos, simulando no passo fixo
    run(t, keys = [], cb) { const I = g.input; I.k = {}; for (const k of keys) I.k[k] = 1; const n = t * 120 | 0; for (let i = 0; i < n; i++) { I.poll(); g.step(1 / 120); if (i % 8 === 0) g.ui.frame(1 / 15); if (cb && cb(i / 120)) break; } I.k = {}; I.poll(); return T.st(); },
    tap(k, t = .05) { return T.run(t, [k]); },
    st() { const p = g.player; return [p.x | 0, p.y | 0, p.st, p.hp, g.foes.length, g.zone]; },
    draw() { g.draw(1); },
    // roda um roteiro curto de teclas: [[segundos, teclas...], ...] e devolve o trajeto
    seq(x, y, L) { T.at(x, y); T.run(.05); const r = []; let top = 1e9; for (const [t, ...k] of L) { T.run(t, k, () => { top = Math.min(top, g.player.y); }); r.push(T.st().slice(0, 3).join(' ')); } return { r, top: top | 0 }; },
    // passa as falas até a cena acabar (ou até o limite)
    talk(max = 60, stop) { let n = 0; while (g.scene && g.state === 'play' && n++ < max && !(stop && stop())) { T.run(.4); T.run(.03, ['attack']); } return n; },
    boss() { g.save.cp = 'praca_et'; g.save.ab.dash = 1; T.go(false); T.at(8700, 0); g.foes.length = 0; T.run(1.6, ['right']); T.talk(); },
    // aperta botoes ao acaso por s segundos (sempre com pressa de ir para a direita) e procura erros
    fuzz(s, seed = 1) { let r = seed; const R = () => (r = (r * 16807) % 2147483647) / 2147483647; const p0 = g.player; const Z = {}; let deaths = 0, bad = null, far = 0; for (let t = 0; t < s && !bad; t += .22) { const k = []; const q = R(); k.push(q < .72 ? 'right' : q < .84 ? 'left' : 'down'); if (R() < .42) k.push('jump'); if (R() < .4) k.push('attack'); if (R() < .16) k.push('dash'); if (R() < .1) k.push('up'); try { T.run(.22, k); } catch (e) { bad = e.stack; } const p = g.player; if (p.hp <= 0) { deaths++; g.respawn(); g.scene = null; g.cam.lock = null; } if (!isFinite(p.x + p.y + p.vx + p.vy)) bad = 'NaN ' + T.st(); if (p.y > 1000 || p.x < -10 || p.x > 9980) bad = 'fora ' + T.st(); far = Math.max(far, p.x); Z[g.zone] = (Z[g.zone] || 0) + 1; if (g.state !== 'play') { g.state = 'play'; g.ui.show(null); } } return { bad, deaths, far: far | 0, Z, fx: g.fx.p.length, shots: g.shots.length }; },
    hold: false,
  };
}
