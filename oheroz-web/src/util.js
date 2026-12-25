export const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export const lerp = (a, b, t) => a + (b - a) * t;
export const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
export const pick = a => a[Math.random() * a.length | 0];
export const sign = v => v < 0 ? -1 : 1;
export const approach = (v, t, d) => v < t ? Math.min(v + d, t) : Math.max(v - d, t);
export const damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));
export const ease = { out: t => 1 - (1 - t) ** 3, in: t => t * t * t, io: t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2, back: t => 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2 };

// arquivo do jogo: na versao de um arquivo so, vem embutido em ASSETS
export const url = p => (globalThis.ASSETS && ASSETS[p]) || p;
