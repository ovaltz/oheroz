"""Efeitos sonoros do oHeroz, sintetizados no estilo SNES (amostras curtas, 16 kHz).
Gera cada efeito em .wav e um MP3 de demonstracao com todos em sequencia."""
import numpy as np, subprocess, os
from scipy.signal import butter, lfilter
SR = 32000
rng = np.random.RandomState(1)
OUT = os.path.dirname(os.path.abspath(__file__))

def T(d): return np.arange(int(SR * d)) / SR
def lp(x, f): b, a = butter(2, min(f, SR/2-100)/(SR/2)); return lfilter(b, a, x)
def hp(x, f): b, a = butter(2, f/(SR/2), 'high'); return lfilter(b, a, x)
def sweep(f0, f1, d, wave='sq', curve=1.0):
    t = T(d); k = (t / d) ** curve
    f = f0 + (f1 - f0) * k
    ph = np.cumsum(f) / SR
    if wave == 'sq': return np.where(ph % 1 < 0.5, 1.0, -1.0)
    if wave == 'saw': return 2 * (ph % 1) - 1
    if wave == 'tri': return 2 * np.abs(2 * (ph % 1) - 1) - 1
    return np.sin(2 * np.pi * ph)
def env(d, a=0.003, r=None):
    t = T(d); r = r or d / 3
    return np.minimum(1, t / a) * np.exp(-t / r)
def noise(d): return rng.randn(int(SR * d))
def notes(seq, wave='sq', dur=0.07, rel=0.06):
    out = []
    for m in seq:
        f = 440 * 2 ** ((m - 69) / 12)
        out.append(sweep(f, f, dur, wave) * env(dur, r=rel))
    return np.concatenate(out)
def cat(*xs): return np.concatenate(xs)
def silence(d): return np.zeros(int(SR * d))

S = {}
S['pulo'] = sweep(260, 720, 0.16, 'sq', 0.6) * env(0.16, r=0.08) * 0.5
S['aterrissa'] = lp(noise(0.08), 900) * env(0.08, r=0.02) * 0.8
S['soco'] = (hp(noise(0.09), 1200) * env(0.09, r=0.025) + sweep(300, 90, 0.09, 'sin') * env(0.09, r=0.03)) * 0.6
S['soco_medio'] = (lp(noise(0.18), 3000) * env(0.18, r=0.05) + sweep(500, 120, 0.18, 'saw') * env(0.18, r=0.06)) * 0.5
S['carregando'] = sweep(180, 620, 1.2, 'saw', 0.7) * (0.35 + 0.15 * np.sin(2 * np.pi * 18 * T(1.2))) * np.minimum(1, T(1.2) / 0.1) * 0.3
S['soco_carregado'] = (lp(noise(0.5), 2500) * env(0.5, r=0.15) + sweep(900, 60, 0.5, 'saw', 0.5) * env(0.5, r=0.18) + sweep(120, 40, 0.5, 'sin') * env(0.5, r=0.2)) * 0.5
S['dash'] = hp(noise(0.2), 2000) * np.sin(np.pi * T(0.2) / 0.2) * 0.5 + sweep(900, 300, 0.2, 'tri') * env(0.2, r=0.08) * 0.2
S['rasteira'] = lp(noise(0.3), 1200) * np.sin(np.pi * T(0.3) / 0.3) * 0.6
S['acerta_inimigo'] = (sweep(800, 200, 0.07, 'sq') * env(0.07, r=0.03) + hp(noise(0.07), 3000) * env(0.07, r=0.015)) * 0.5
S['inimigo_derrotado'] = cat(lp(noise(0.25), 2200) * env(0.25, r=0.08), silence(0.01)) * 0.7 + 0
S['dante_dano'] = cat(sweep(600, 200, 0.12, 'sq') * env(0.12, r=0.06), sweep(500, 150, 0.12, 'sq') * env(0.12, r=0.06)) * 0.45
S['item_vida'] = notes([76, 79, 84, 88], 'tri', 0.06, 0.05) * 0.6
S['vida_extra'] = notes([72, 76, 79, 84, 79, 84, 88, 91], 'sq', 0.07, 0.07) * 0.35
S['guarana_poder'] = cat(*[sweep(300 + k * 120, 600 + k * 120, 0.05, 'tri') * env(0.05, r=0.04) for k in range(6)]) * 0.5
S['bau_abre'] = cat(lp(noise(0.12), 600) * env(0.12, r=0.05) * 0.6, notes([67, 71, 74, 79, 83], 'tri', 0.08, 0.1) * 0.6)
S['holograma'] = sweep(1200, 2400, 0.6, 'sin') * (0.5 + 0.5 * np.sin(2 * np.pi * 30 * T(0.6))) * env(0.6, a=0.1, r=0.4) * 0.3
S['ufo_tiro'] = sweep(1600, 400, 0.18, 'sq', 0.5) * env(0.18, r=0.08) * 0.35
S['explosao'] = lp(noise(0.8), 900) * env(0.8, r=0.25) * 0.9 + sweep(90, 30, 0.8, 'sin') * env(0.8, r=0.3) * 0.6
S['chefe_derrotado'] = cat(*[lp(noise(0.18), 1500 - k * 150) * env(0.18, r=0.07) for k in range(6)], lp(noise(1.0), 700) * env(1.0, r=0.35)) * 0.8
S['porta_chefe'] = cat(*[(lp(noise(0.09), 400) * env(0.09, r=0.04) + sweep(70, 70, 0.09, 'sq') * env(0.09, r=0.04) * 0.3) for _ in range(5)]) * 0.8
S['menu_move'] = notes([84], 'sq', 0.04, 0.03) * 0.3
S['menu_ok'] = notes([79, 91], 'sq', 0.06, 0.05) * 0.35
S['pausa'] = notes([72, 67, 72, 79], 'tri', 0.05, 0.05) * 0.5
S['texto_bipe'] = cat(*[cat(notes([60 + (k * 5) % 7], 'sq', 0.03, 0.02) * 0.25, silence(0.035)) for k in range(8)])
S['texto_bipe_glitch'] = cat(*[cat(lp(notes([43 + (k * 3) % 5], 'saw', 0.04, 0.03), 900) * 0.5, hp(noise(0.02), 3000) * 0.1, silence(0.03)) for k in range(8)])
S['glitch'] = cat(*[(hp(noise(0.03), 2000 + 2000 * (k % 3)) * 0.4 if k % 2 else sweep(200 * (k % 5 + 1), 50, 0.03, 'sq') * 0.3) for k in range(14)])
S['radio_chiado'] = lp(hp(noise(1.2), 1500), 5000) * (0.25 + 0.1 * np.sin(2 * np.pi * 3 * T(1.2))) * 0.6
S['transformacao'] = cat(sweep(200, 1600, 1.0, 'saw', 0.5) * np.minimum(1, T(1.0) / 0.2) * 0.25 + hp(noise(1.0), 4000) * 0.05 * T(1.0), notes([84, 88, 91, 96], 'tri', 0.07, 0.15) * 0.6)
S['bola_joga'] = hp(noise(0.15), 2500) * np.sin(np.pi * T(0.15) / 0.15) * 0.4
S['bola_abre'] = cat(notes([88], 'sq', 0.03, 0.02) * 0.4, lp(noise(0.15), 4000) * env(0.15, r=0.05) * 0.5)
S['gato_miau'] = lp(cat(sweep(650, 1050, 0.1, 'saw'), sweep(1050, 600, 0.18, 'saw')) * cat(np.minimum(1, T(0.1) / 0.03), np.exp(-T(0.18) / 0.08)), 2500) * 0.4
S['gato_arranhao'] = cat(*[hp(noise(0.05), 3500) * env(0.05, r=0.015) for _ in range(3)]) * 0.5
S['checkpoint'] = notes([72, 79, 84], 'tri', 0.07, 0.08) * 0.6
S['game_over'] = notes([67, 63, 60, 55], 'tri', 0.25, 0.3) * 0.6
S['fase_completa'] = notes([60, 64, 67, 72, 67, 72, 76, 79], 'sq', 0.11, 0.12) * 0.35

order = list(S.keys())
demo = []; marks = []; tpos = 0.0
for k in order:
    x = S[k]; x = x / max(1e-6, np.abs(x).max()) * 0.8
    x = np.round(x * 2048) / 2048
    import wave
    with wave.open(os.path.join(OUT, k + '.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32000).astype('<i2').tobytes())
    marks.append((tpos, k)); demo += [x, silence(0.55)]; tpos += len(x) / SR + 0.55
d = np.concatenate(demo)
raw = os.path.join(OUT, 'demo.raw'); open(raw, 'wb').write((d * 32000).astype('<i2').tobytes())
mp3 = os.path.join(OUT, 'oheroz-efeitos-sonoros.mp3')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', raw, '-b:a', '160k', mp3], check=True)
os.remove(raw)
for t, k in marks: print('%5.1f %s %.2fs' % (t, k, len(S[k]) / SR))
print('total %.1f s' % tpos)
