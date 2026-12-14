"""Demo da musica da fase 1 (Cidade) v2: synthwave escuro + koto/flauta + bateria de trap.
7 canais, ondas simples e eco do SNES, 32 kHz."""
import numpy as np, subprocess, os
from scipy.signal import butter, lfilter

SR = 32000
BPM = 112
STEP = 60.0 / BPM / 4
BAR = STEP * 16
rng = np.random.RandomState(3)

def midi(n): return 440.0 * 2 ** ((n - 69) / 12.0)
def lp(x, fc, order=2):
    b, a = butter(order, min(fc, SR / 2 - 100) / (SR / 2)); return lfilter(b, a, x)
def hp(x, fc):
    b, a = butter(2, fc / (SR / 2), 'high'); return lfilter(b, a, x)
def saw(f, t, det=0.0): return 2 * ((t * f * (1 + det)) % 1) - 1
def sq(f, t, duty=0.5): return np.where((t * f) % 1 < duty, 1.0, -1.0)

# ------------------------------------------------------------ instrumentos
def kick():
    n = int(SR * 0.35); t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t / 0.03)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.18)
    return np.tanh(s * 1.6) * 0.9

def snare_gated():
    """Caixa com reverb cortado de repente (gated reverb dos anos 80)."""
    n = int(SR * 0.32); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.04)
    nz = hp(rng.randn(n), 900) * (0.55 + 0.45 * np.exp(-t / 0.05))
    s = body * 0.6 + nz * 0.5
    s[int(0.24 * SR):] *= np.linspace(1, 0, n - int(0.24 * SR)) ** 4   # corte do gate
    return s * 0.6

def hat():
    n = int(SR * 0.04); t = np.arange(n) / SR
    return hp(rng.randn(n), 7000) * np.exp(-t / 0.01) * 0.12

def bass_note(m, du, cutoff):
    n = int(SR * du); t = np.arange(n) / SR
    s = saw(midi(m), t) + 0.5 * saw(midi(m), t, 0.006)
    e = np.minimum(1, t / 0.003) * np.exp(-t / 0.25)
    return lp(s * e, cutoff) * 0.5

def pad(chord, du):
    n = int(SR * du); t = np.arange(n) / SR
    s = np.zeros(n)
    for m in chord:
        for det in (-0.005, 0, 0.005): s += saw(midi(m), t, det)
    s = lp(s / (3 * len(chord)), 1400)
    e = np.minimum(1, t / 0.6) * np.minimum(1, (du - t) / 0.5).clip(0, 1)
    return s * e * 0.55

def arp_note(m, du):
    n = int(SR * du); t = np.arange(n) / SR
    return lp(sq(midi(m), t, 0.25), 1700) * np.exp(-t / 0.08) * 0.16

def lead(notes, total):
    """Lead com portamento (desliza de uma nota para outra) e vibrato."""
    out = np.zeros(total); prev = None
    for st, m, du in notes:
        n = int(SR * du); t = np.arange(n) / SR
        f1 = midi(m); f0 = midi(prev) if prev else f1
        f = (f1 + (f0 - f1) * np.exp(-t / 0.04)) * (1 + 0.007 * np.sin(2 * np.pi * 5 * t) * np.minimum(1, t / 0.3))
        ph = np.cumsum(f) / SR
        s = (2 * (ph % 1) - 1) * 0.6 + np.where(ph % 1 < 0.5, 1, -1) * 0.4
        e = np.minimum(1, t / 0.02) * np.minimum(1, (du - t) / 0.05).clip(0, 1)
        s = lp(s * e, 2600) * 0.32
        i = int(st * SR); out[i:i + n] += s[:max(0, total - i)]
        prev = m
    return out

def kick808(dur=0.6):
    n = int(SR * dur); t = np.arange(n) / SR
    f = 45 + 120 * np.exp(-t / 0.045)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t / 0.35)
    s += 0.6 * np.sin(ph) * np.exp(-t / 0.02)          # clique
    return np.tanh(s * 2.2) * 0.9

def clap():
    n = int(SR * 0.25); t = np.arange(n) / SR
    nz = rng.randn(n)
    e = np.exp(-t / 0.06) * (1 + 0.6 * (np.sin(2 * np.pi * 90 * t) > 0.7))
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.03)
    s = nz * e + tone
    s = np.diff(np.concatenate([[0], s]))               # mais agudo
    return s / np.abs(s).max() * 0.55

def hat(open_=False):
    n = int(SR * (0.18 if open_ else 0.05)); t = np.arange(n) / SR
    s = rng.randn(n)
    s = np.diff(np.concatenate([[0], np.diff(np.concatenate([[0], s]))]))
    s *= np.exp(-t / (0.06 if open_ else 0.012))
    return s / np.abs(s).max() * 0.22

def koto(m, du):
    """Corda dedilhada (Karplus-Strong) com um pequeno puxao de nota no ataque, estilo koto."""
    f = midi(m); n = int(SR * max(du, 0.35))
    per = SR / f
    L = int(per); buf = rng.uniform(-1, 1, L) * 0.9
    out = np.zeros(n); idx = 0
    for i in range(n):
        out[i] = buf[idx]
        nxt = (idx + 1) % L
        buf[idx] = 0.996 * 0.5 * (buf[idx] + buf[nxt])
        idx = nxt
    t = np.arange(n) / SR
    out *= np.exp(-t / 0.9)
    # brilho de corda puxada: um pouco de onda quadrada no ataque
    out += 0.15 * np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t / 0.05)
    return out * 0.5

def flute(m, du):
    """Flauta tipo shakuhachi: seno com sopro e vibrato que entra devagar."""
    n = int(SR * du); t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.4)
    ph = 2 * np.pi * np.cumsum(midi(m) * vib) / SR
    s = np.sin(ph) + 0.15 * np.sin(2 * ph) + 0.08 * rng.randn(n) * np.exp(-t / 0.15)
    e = np.minimum(1, t / 0.08) * np.minimum(1, (du - t) / 0.08).clip(0, 1)
    return s * e * 0.28


# ------------------------------------------------------------- composicao
# do menor: Cm  Ab  Eb  Bb
ROOT = [36, 32, 39, 34]                                   # baixo
CHORD = [[60, 63, 67], [56, 60, 63], [55, 58, 63], [58, 62, 65]]
ARP = [[60, 63, 67, 72], [60, 63, 68, 72], [58, 63, 67, 70], [58, 62, 65, 70]]
MEL = [  # (passo, nota, passos)
    [(0, 67, 8), (8, 75, 4), (12, 74, 4)],
    [(0, 72, 12), (12, 75, 4)],
    [(0, 70, 8), (8, 67, 4), (12, 70, 4)],
    [(0, 74, 8), (8, 72, 4), (12, 70, 4)],
    [(0, 79, 8), (8, 75, 4), (12, 74, 4)],
    [(0, 72, 6), (6, 75, 2), (8, 77, 8)],
    [(0, 75, 8), (8, 74, 4), (12, 70, 4)],
    [(0, 74, 12), (12, 72, 4)],
]
SECTIONS = [('intro', 4), ('groove', 8), ('tema', 8)]
nbars = sum(n for _, n in SECTIONS)
total = int(SR * BAR * nbars) + SR * 3
ch = {k: np.zeros(total) for k in ('kick', 'snare', 'hat', 'bass', 'pad', 'arp', 'lead', 'koto', 'flute')}

def put(name, s, t):
    i = int(t * SR); j = min(total, i + len(s)); ch[name][i:j] += s[:j - i]

K, SN, H = kick808(), clap(), hat()
K2 = kick()
lead_notes = []
bar = 0
for sec, nb in SECTIONS:
    for b in range(nb):
        t0 = bar * BAR; ci = bar % 4
        put('pad', pad(CHORD[ci], BAR + 0.15), t0)
        # baixo pulsante em colcheias; na intro o filtro vai abrindo
        cut = 350 + (b / 4.0) * 900 if sec == 'intro' else 1300
        for s in range(0, 16, 2):
            m = ROOT[ci] + (12 if s in (6, 14) else 0)
            put('bass', bass_note(m, STEP * 2, cut), t0 + s * STEP)
        # koto: frase oriental em semicolcheias (escala menor sem o 2o e o 6o graus: cara japonesa)
        KOTO = [[72, 75, 79, 75, 77, 75, 72, 70], [72, 75, 80, 79, 75, 72, 70, 67],
                [70, 75, 79, 82, 79, 75, 70, 67], [70, 74, 77, 82, 77, 74, 72, 70]]
        if sec != 'intro' or b >= 2:
            for k, m in enumerate(KOTO[ci]):
                put('koto', koto(m, STEP * 2 + 0.25) * (0.6 if sec == 'intro' else 1), t0 + k * 2 * STEP)
        if sec == 'intro':
            put('flute', flute(CHORD[ci][2] + 12, BAR * 0.9), t0)
        if sec != 'intro':
            # trap em meio-tempo: 808 em 1, "e do 2" e 3e; palma no 3; chimbal em semicolcheias com rolagens
            for s_ in (0, 7, 10): put('kick', K, t0 + s_ * STEP)
            if b % 2 == 1: put('kick', K * 0.8, t0 + 14 * STEP)
            put('snare', SN, t0 + 8 * STEP)
            for s_ in range(16):
                if b % 4 == 3 and s_ >= 12:
                    continue
                put('hat', H * (1.0 if s_ % 2 == 0 else 0.55), t0 + s_ * STEP)
            if b % 4 == 3:
                for k in range(6): put('hat', H * 0.8, t0 + (12 + k * 4 / 6.0) * STEP)
            if b % 8 == 7:
                for k in range(8): put('hat', H * 0.7, t0 + (8 + k * 0.5) * STEP)
            put('kick', K2 * 0.35, t0)                       # bumbo seco para dar ataque ao 808
        else:
            if b == 3:
                for s_ in (12, 13, 14, 15): put('snare', SN * (0.3 + 0.15 * (s_ - 12)), t0 + s_ * STEP)
        if sec == 'tema':
            for st, m, du in MEL[b]:
                lead_notes.append((t0 + st * STEP, m, du * STEP))
        bar += 1
ch['lead'] = lead(lead_notes, total)

# --------------------------------------------------------------- mixagem
vol = dict(kick=1.0, snare=0.7, hat=0.5, bass=0.7, pad=0.5, arp=0.0, lead=0.8, koto=0.85, flute=0.9)
pan = dict(kick=0, snare=0, hat=0.25, bass=0, pad=0, arp=-0.35, lead=0.1, koto=-0.3, flute=-0.1)
L = np.zeros(total); R = np.zeros(total)
for k, s in ch.items():
    s = s * vol[k]; L += s * (1 - max(0, pan[k])); R += s * (1 + min(0, pan[k]))
# eco do SNES: atraso longo no tempo da musica (colcheia pontuada)
d = int(STEP * 3 * SR)
wet = ch['koto'] * 0.8 + ch['lead'] * 0.8 + ch['flute'] * 0.7 + ch['snare'] * 0.2
echo = np.zeros(total)
for i in range(d, total):
    echo[i] = 0.4 * wet[i - d] + 0.5 * echo[i - d]
echo = lp(echo, 3000)
L += echo * 0.55; R += np.roll(echo, 200) * 0.55
mix = np.stack([L, R], 1)
mix /= np.abs(mix).max() * 1.05
mix = np.tanh(mix * 1.3) / np.tanh(1.3)
mix = np.round(mix * 2048) / 2048                          # resolucao reduzida
mix = np.stack([lp(mix[:, c], 6500) for c in range(2)], 1)   # filtro do console
fade = int(2.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
out = os.path.dirname(os.path.abspath(__file__))
raw = os.path.join(out, 'demo_cidade2.raw'); open(raw, 'wb').write((mix * 32000).astype('<i2').tobytes())
mp3 = os.path.join(out, 'oheroz-demo-musica-cidade-v2.mp3')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', raw, '-b:a', '192k', mp3], check=True)
os.remove(raw)
print(mp3, round(total / SR, 1), 's')
