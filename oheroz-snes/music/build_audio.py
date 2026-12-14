"""Gera os modulos do SNESMOD a partir das demos aprovadas:
 res/sfx.it     efeitos sonoros (tem que ser o primeiro modulo do soundbank, ate 16 efeitos)
 res/cidade.it  musica da fase 1 (demo v3: synthwave + trap + tamborzao), 7 canais
O canal 8 fica livre para os efeitos."""
import os
import sys
import wave

import numpy as np
from scipy.signal import butter, lfilter, resample_poly

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import itwriter as IT  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, '..', 'res')
rng = np.random.RandomState(7)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12.0)


def lp(x, fc, sr):
    b, a = butter(2, min(fc, sr / 2 - 50) / (sr / 2))
    return lfilter(b, a, x)


def hp(x, fc, sr):
    b, a = butter(2, fc / (sr / 2), 'high')
    return lfilter(b, a, x)


def norm(x, peak=0.6):
    return x / max(1e-9, np.abs(x).max()) * peak


def pad16(x):
    """Comprimento multiplo de 16 (bloco BRR)."""
    n = (-len(x)) % 16
    return np.concatenate([x, np.zeros(n)])


# ================================================================= efeitos
SFX = [  # (nome no jogo, arquivo, taxa em kHz: 4/8/12/16, corte em segundos)
    ('PULO', 'pulo', 12, 0.16),
    ('SOCO', 'soco', 12, 0.09),
    ('SOCO_MED', 'soco_medio', 12, 0.18),
    ('SOCO_BIG', 'soco_carregado', 8, 0.45),
    ('ACERTA', 'acerta_inimigo', 12, 0.07),
    ('DERROTA', 'inimigo_derrotado', 8, 0.26),
    ('DANO', 'dante_dano', 8, 0.24),
    ('ITEM', 'item_vida', 8, 0.24),
    ('VIDA', 'vida_extra', 8, 0.56),
    ('PODER', 'guarana_poder', 8, 0.3),
    ('RAIO', 'ufo_tiro', 8, 0.18),
    ('EXPLODE', 'explosao', 8, 0.7),
    ('BIPE', 'texto_bipe', 12, 0.07),
    ('CHECK', 'checkpoint', 12, 0.21),
    ('OK', 'menu_ok', 12, 0.12),
    ('TELEFONE', None, 8, 0.5),
]


def read_wav(name):
    w = wave.open(os.path.join(HERE, 'sfx', name + '.wav'))
    d = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float64) / 32768
    return d, w.getframerate()


def phone_ring(sr):
    """Toque de celular: dois bipes alternando 1300/1600 Hz."""
    t = np.arange(int(sr * 0.5)) / sr
    f = np.where((t * 25).astype(int) % 2 == 0, 1320, 1640)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / sr)) * 0.5
    env = ((t % 0.25) < 0.2).astype(float)
    return lp(s * env, 3500, sr)


def build_sfx():
    samples, insts = [], []
    for i, (nm, f, khz, cut) in enumerate(SFX):
        sr = khz * 1000
        if f is None:
            d = phone_ring(sr)
        else:
            d, r0 = read_wav(f)
            d = d[:int(r0 * cut)]
            d = resample_poly(d, sr, r0)
        fade = min(len(d), int(sr * 0.01))
        d[-fade:] *= np.linspace(1, 0, fade)
        d[:8] *= np.linspace(0, 1, 8)
        d = pad16(norm(d, 0.7))
        samples.append(IT.Sample(nm.lower(), d, sr))
        insts.append(IT.Instrument(nm.lower(), i))
    pat = [[{0: (60, 0, 64)}]] + [{}] * 31
    pat = [[{0: (60, 0, 64, None, None)}] + [{} for _ in range(31)]]
    size = IT.write_it(os.path.join(RES, 'sfx.it'), 'oheroz sfx', samples, insts, pat, [0])
    bytes_brr = sum(len(s.data) for s in samples) * 9 // 16
    print('sfx.it', size, 'bytes; BRR ~%d bytes' % bytes_brr)
    return [n for n, _, _, _ in SFX]


# ================================================================== musica
def cycle(harm, n=64):
    """Uma volta de onda com os harmonicos dados {k: amp}."""
    t = np.arange(n) / n
    s = np.zeros(n)
    for k, a in harm.items():
        s += a * np.sin(2 * np.pi * k * t)
    return norm(s, 0.9)


def saw_cycle(n=64, kmax=20, roll=0.0):
    return cycle({k: (1.0 / k) * np.exp(-roll * k) for k in range(1, kmax + 1)}, n)


def chord_loop(ratios, n=256, kmax=5):
    """Acorde em loop: soma de serras (harmonicos ate kmax) nas razoes dadas do fundamental."""
    h = {}
    for r in ratios:
        for k in range(1, kmax + 1):
            if r * k < n // 2 - 4:
                h[r * k] = h.get(r * k, 0) + (1.0 / k) * np.exp(-0.25 * k)
    return cycle(h, n)


def kick808(sr=12000):
    t = np.arange(int(sr * 0.36)) / sr
    f = 45 + 120 * np.exp(-t / 0.045)
    ph = 2 * np.pi * np.cumsum(f) / sr
    s = np.sin(ph) * np.exp(-t / 0.3) + 0.6 * np.sin(ph) * np.exp(-t / 0.02)
    s = np.tanh(s * 2.2)
    s[-200:] *= np.linspace(1, 0, 200)
    return norm(s)


def clap(sr=12000):
    t = np.arange(int(sr * 0.2)) / sr
    nz = rng.randn(len(t))
    e = np.exp(-t / 0.05) * (1 + 0.6 * (np.sin(2 * np.pi * 90 * t) > 0.7))
    s = nz * e + np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.03)
    s = np.diff(np.concatenate([[0], s]))
    s[-100:] *= np.linspace(1, 0, 100)
    s[:12] *= np.linspace(0, 1, 12)
    return norm(s)


def noise_loop(sr=16000, n=1024):
    s = rng.randn(n)
    s = np.diff(np.concatenate([[0], np.diff(np.concatenate([[0], s]))]))
    return norm(lp(hp(s, 4000, sr), 7000, sr))


C4 = midi(60)
INSTR = {}      # nome -> indice do instrumento


def build_music():
    samples, insts = [], []

    def add(name, data, rate, loop=False, env=None, fade=0, vol=64):
        data = pad16(np.asarray(data, np.float64))
        samples.append(IT.Sample(name, data, rate, (0, len(data)) if loop else None, vol))
        insts.append(IT.Instrument(name, len(samples) - 1, env, fade))
        INSTR[name] = len(insts) - 1

    # tudo com o decaimento ja gravado na amostra (o SNES estala quando uma nota ainda alta e
    # cortada por outra no mesmo canal). C-5 do tracker (60) sai em C4.
    def oneshot(wave_fn, f, sr, dur, tau, att=0.002):
        t = np.arange(int(sr * dur)) / sr
        s = wave_fn(f, t) * np.minimum(1, t / att) * np.exp(-t / tau)
        fade = int(sr * 0.012)
        s[-fade:] *= np.linspace(1, 0, fade)
        return norm(s)

    def saw_w(f, t, kmax=16, roll=0.18):
        return sum(np.sin(2 * np.pi * k * f * t) / k * np.exp(-roll * k) for k in range(1, kmax + 1) if k * f < 3800)

    def pulse_w(f, t):
        return sum(np.sin(np.pi * k * 0.25) / k * np.exp(-0.35 * k) * np.sin(2 * np.pi * k * f * t) for k in range(1, 5))

    def noise_hit(sr, dur, tau):
        t = np.arange(int(sr * dur)) / sr
        n = rng.randn(len(t))
        n = np.diff(np.concatenate([[0], np.diff(np.concatenate([[0], n]))]))
        n = lp(hp(n, 4000, sr), 7000, sr) * np.exp(-t / tau)
        n[-40:] *= np.linspace(1, 0, 40)
        return norm(n, 0.5)

    k = kick808()
    k[int(12000 * 0.17):] *= 0
    k[int(12000 * 0.13):int(12000 * 0.17)] *= np.linspace(1, 0, int(12000 * 0.17) - int(12000 * 0.13))
    k = k[:int(12000 * 0.17)]
    k[:24] *= np.linspace(0, 1, 24)                  # 2 ms de entrada: sem degrau no ataque
    add('kick', k, 12000)
    add('clap', clap(), 12000)
    add('hat', noise_hit(16000, 0.045, 0.012), 16000)
    add('hato', noise_hit(16000, 0.16, 0.04), 16000)
    add('gate', noise_hit(16000, 0.09, 0.06), 16000)
    add('bass', oneshot(saw_w, midi(36), 8000, 0.21, 0.09), 8000 * 4)            # gravado em C2
    add('arp', oneshot(pulse_w, midi(84), 16000, 0.1, 0.03), 16000 / 4.0)        # gravado em C6
    lead = 0.6 * saw_cycle(32, 6, 0.25) + 0.4 * cycle({k: 1.0 / k for k in range(1, 7, 2)}, 32)
    add('lead', norm(lead), 32 * C4, True)

    def pad_sample(ratios, root_div):
        loop = chord_loop(ratios)
        att = np.tile(loop, 10) * np.linspace(0, 1, 2560)
        data = np.concatenate([att, loop])
        rate = 256 * C4 / root_div
        samples.append(IT.Sample('pad', pad16(data), rate, (2560, 2816), 64))
        insts.append(IT.Instrument('pad', len(samples) - 1))
        return len(insts) - 1
    INSTR['padm'] = pad_sample([10, 12, 15], 10)
    INSTR['padM'] = pad_sample([4, 5, 6], 4)
    add('tom', k, 12000)          # o 808 mais agudo vira tom

    # ---- composicao (igual a demo v3): do menor Cm Ab Eb Bb
    ROOT = [36, 32, 39, 34]
    PAD = [('padm', 60), ('padM', 56), ('padM', 51), ('padM', 58)]
    ARP = [[60, 63, 67, 72], [60, 63, 68, 72], [58, 63, 67, 70], [58, 62, 65, 70]]
    MEL = [
        [(0, 67, 8), (8, 75, 4), (12, 74, 4)],
        [(0, 72, 12), (12, 75, 4)],
        [(0, 70, 8), (8, 67, 4), (12, 70, 4)],
        [(0, 74, 8), (8, 72, 4), (12, 70, 4)],
        [(0, 79, 8), (8, 75, 4), (12, 74, 4)],
        [(0, 72, 6), (6, 75, 2), (8, 77, 8)],
        [(0, 75, 8), (8, 74, 4), (12, 70, 4)],
        [(0, 74, 12), (12, 72, 4)],
    ]
    KICK, SNR, HAT, BASS, PADC, ARPC, LEAD = range(7)

    def bar_rows(sec, b, gbar):
        rows = [dict() for _ in range(16)]
        ci = gbar % 4

        def put(r, c, note, ins, vol=None, cmd=None, val=None):
            rows[r][c] = (note, INSTR[ins] if ins else None, vol, cmd, val)
        nm, root = PAD[ci]
        put(0, PADC, root, nm, 52)
        for r in (12, 13, 14, 15):
            put(r, PADC, None, None, None, 0x04, 0x03)            # D03: o pad some antes do proximo acorde
        for s in range(0, 16, 2):
            m = ROOT[ci] + (12 if s in (6, 14) else 0)
            v = (24 + b * 10) if sec == 'intro' else 56
            put(s, BASS, m, 'bass', v)
        if sec != 'intro' or b >= 2:
            for s in range(16):
                put(s, ARPC, ARP[ci][s % 4] + 12, 'arp', 26 if sec == 'intro' else 44)
        if sec in ('groove', 'final'):
            for s in (0, 7, 10):
                put(s, KICK, 60, 'kick', 64)
            put(8, SNR, 60, 'clap', 56)
            for s in range(0, 16, 2):
                put(s, HAT, 60, 'hat', 40)
            if b % 4 == 3:
                for s in (12, 13, 14, 15):
                    put(s, HAT, 60, 'hat', 34, 0x11, 0x03)       # Q03: rolagem do chimbal
        elif sec == 'tema':
            for s in (0, 6, 8, 14):
                put(s, KICK, 60, 'kick', 60)
            for s in (3, 11):
                put(s, SNR, 60, 'clap', 50)
            put(7, HAT, 67, 'tom', 46)                      # no canal do chimbal: o bumbo do 6 ainda soa
            for s in (10, 13):
                put(s, KICK, 67 if s != 10 else 64, 'tom', 46)
            for s in range(2, 16, 4):
                put(s, HAT, 60, 'hato', 36)
        else:
            if b == 3:
                for s in (12, 13, 14, 15):
                    put(s, SNR, 60, 'gate', 20 + 8 * (s - 12))
        if sec in ('tema', 'final'):
            first = True
            for st, m, du in MEL[b % 8]:
                if first and b == 0 and sec == 'tema':
                    put(st, LEAD, m, 'lead', 50)                  # so a primeira nota do tema ataca
                else:
                    put(st, LEAD, m, None, None, 0x07, 0x30)      # G30: desliza para a nota (sem estalo)
                if du >= 8:
                    rows[min(15, st + 4)].setdefault(LEAD, (None, None, None, 0x08, 0x43))   # H43: vibrato
                first = False
            if sec == 'final' and b == 3:
                for r in (12, 13, 14, 15):
                    rows[r][LEAD] = (None, None, None, 0x04, 0x04)     # some antes de voltar ao groove
        return rows

    SECTIONS = [('intro', 4), ('groove', 8), ('tema', 8), ('final', 4)]
    bars = []
    g = 0
    for sec, nb in SECTIONS:
        for b in range(nb):
            bars.append(bar_rows(sec, b, g))
            g += 1
    # padroes de 4 compassos (64 linhas): intro, groove, groove, tema A, tema B, final
    pats = [sum(bars[i:i + 4], []) for i in range(0, len(bars), 4)]
    pats[-1][-1][7] = (None, None, None, 0x02, 1)                 # B01: volta para o groove
    orders = list(range(len(pats)))
    msg = '[[SNESMOD]]\nedl 3\nefb 28\nevol 30 30\nefir 127 0 0 0 0 0 0 0\neon 6 7\n'
    size = IT.write_it(os.path.join(RES, 'cidade.it'), 'oheroz cidade', samples, insts, pats, orders,
                       speed=6, tempo=130, chvol=[64, 56, 44, 56, 40, 40, 52, 64],
                       chpan=[32, 32, 44, 32, 32, 20, 38, 32], message=msg)
    print('cidade.it', size, 'bytes')


if __name__ == '__main__':
    os.makedirs(RES, exist_ok=True)
    names = build_sfx()
    build_music()
    with open(os.path.join(RES, 'sfx_ids.h'), 'w') as f:
        f.write('/* GERADO por music/build_audio.py */\n')
        for i, n in enumerate(names):
            f.write('#define SFX_%s %d\n' % (n, i))
        f.write('static const unsigned char sfx_rate[] = {%s};\n' % ', '.join(str(k // 4) for _, _, k, _ in SFX))
