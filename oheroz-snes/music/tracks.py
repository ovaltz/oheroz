"""Trilhas das fases (SNESMOD): base synthwave sombria do Katana Zero misturada com o clima de cada fase.
Gera res/<nome>.it e uma previa em music/previa/<nome>.mp3 (mixagem simples em Python, so para ouvir).

Canais: 0 bumbo, 1 caixa/palma, 2 chimbal/percussao, 3 baixo, 4 acorde (pad), 5 arpejo, 6 melodia. O canal 8 fica para os efeitos.
Nota do tracker = nota MIDI (60 = C4)."""
import os
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import itwriter as IT  # noqa: E402
import build_audio as BA  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, '..', 'res')
PREV = os.path.join(HERE, 'previa')
rng = np.random.RandomState(11)
midi, lp, hp, norm, pad16 = BA.midi, BA.lp, BA.hp, BA.norm, BA.pad16
C4 = midi(60)


# =============================================================== instrumentos
def _fade_end(s, sr, ms=12):
    n = int(sr * ms / 1000)
    s[-n:] *= np.linspace(1, 0, n)
    return s


def oneshot(fn, f, sr, dur, tau, att=0.002):
    t = np.arange(int(sr * dur)) / sr
    s = fn(f, t) * np.minimum(1, t / att) * np.exp(-t / tau)
    return norm(_fade_end(s, sr))


def saw_w(f, t, kmax=16, roll=0.18):
    return sum(np.sin(2 * np.pi * k * f * t) / k * np.exp(-roll * k) for k in range(1, kmax + 1) if k * f < 3800)


def pulse_w(f, t):
    return sum(np.sin(np.pi * k * 0.25) / k * np.exp(-0.35 * k) * np.sin(2 * np.pi * k * f * t) for k in range(1, 5))


def pluck_w(f, t):      # marimba / steel drum: fundamental + 4a harmonica que some rapido
    return np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / 0.03) + 0.25 * np.sin(2 * np.pi * 2.01 * f * t)


def piano_w(f, t):
    return sum(np.sin(2 * np.pi * k * f * t) * (0.7 ** k) * np.exp(-t * k * 1.5) for k in range(1, 7) if k * f < 4000)


def bell_w(f, t):       # sino FM
    return np.sin(2 * np.pi * f * t + 2.2 * np.exp(-t / 0.25) * np.sin(2 * np.pi * 3.5 * f * t))


def noise_hit(sr, dur, tau, lo=4000, hi=7000, peak=0.5):
    t = np.arange(int(sr * dur)) / sr
    n = rng.randn(len(t))
    n = np.diff(np.concatenate([[0], np.diff(np.concatenate([[0], n]))]))
    n = lp(hp(n, lo, sr), hi, sr) * np.exp(-t / tau)
    n[-40:] *= np.linspace(1, 0, 40)
    return norm(n, peak)


def kick_short():
    k = BA.kick808()
    n = int(12000 * 0.17)
    k = k[:n].copy()
    k[int(12000 * 0.13):] *= np.linspace(1, 0, n - int(12000 * 0.13))
    k[:24] *= np.linspace(0, 1, 24)
    return k


def sub808(sr=8000, dur=0.55):
    """808 longo e grave (chefe): gravado em C2, cai de tom no ataque."""
    t = np.arange(int(sr * dur)) / sr
    f = midi(36) * (1 + 1.5 * np.exp(-t / 0.02))
    s = np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / sr)) * np.exp(-t / 0.35)
    s[:16] *= np.linspace(0, 1, 16)
    return norm(_fade_end(s, sr, 30))


def loop_wave(cycle, n_rep=1):
    return np.tile(cycle, n_rep)


def chord_pad(ratios, root_div, kmax=5):
    loop = BA.chord_loop(ratios, kmax=kmax)
    att = np.tile(loop, 10) * np.linspace(0, 1, 2560)
    return np.concatenate([att, loop]), 256 * C4 / root_div, (2560, 2816)


# cada instrumento: nome -> (dados, taxa, loop)
def inst_lib():
    L = {}
    L['kick'] = (kick_short(), 12000, None)
    L['clap'] = (BA.clap(), 12000, None)
    L['hat'] = (noise_hit(16000, 0.045, 0.012), 16000, None)
    L['hato'] = (noise_hit(16000, 0.1, 0.03), 16000, None)
    L['shaker'] = (noise_hit(16000, 0.06, 0.02, 5000, 7800, 0.35), 16000, None)
    L['gate'] = (noise_hit(16000, 0.09, 0.06), 16000, None)
    L['rise'] = (noise_hit(8000, 0.6, 0.35, 1200, 3600, 0.5)[::-1].copy(), 8000, None)    # ruido que cresce (virada)
    L['bass'] = (oneshot(saw_w, midi(36), 8000, 0.21, 0.09), 8000 * 4, None)
    L['bassl'] = (oneshot(saw_w, midi(36), 8000, 0.42, 0.22), 8000 * 4, None)
    L['sub'] = (sub808(), 8000 * 4, None)
    L['arp'] = (oneshot(pulse_w, midi(84), 16000, 0.1, 0.03), 16000 / 4.0, None)
    L['pluck'] = (oneshot(pluck_w, midi(72), 12000, 0.24, 0.09), 12000 / 2.0, None)
    L['piano'] = (oneshot(piano_w, midi(72), 12000, 0.42, 0.2), 12000 / 2.0, None)
    L['bell'] = (oneshot(bell_w, midi(84), 12000, 0.4, 0.16), 12000 / 4.0, None)
    lead = 0.6 * BA.saw_cycle(32, 6, 0.25) + 0.4 * BA.cycle({k: 1.0 / k for k in range(1, 7, 2)}, 32)
    L['lead'] = (norm(lead), 32 * C4, (0, 32))
    dark = BA.cycle({1: 1.0, 2: 0.55, 3: 0.45, 4: 0.3, 5: 0.28, 6: 0.18, 7: 0.15, 9: 0.08}, 64)   # serra mais "suja" (chefe)
    L['dark'] = (norm(dark), 64 * C4, (0, 64))
    brass = BA.cycle({k: np.exp(-0.28 * k) for k in range(1, 10)}, 64)
    L['brass'] = (norm(brass), 64 * C4, (0, 64))
    sq = BA.cycle({k: 1.0 / k for k in range(1, 12, 2)}, 32)
    L['square'] = (norm(sq), 32 * C4, (0, 32))
    for nm, ratios, div in [('padm', [10, 12, 15], 10), ('padM', [4, 5, 6], 4), ('pad7', [8, 10, 12, 15], 8),
                            ('padm7', [10, 12, 15, 18], 10), ('padd', [10, 12, 14.142], 10)]:
        d, r, lpn = chord_pad([int(x) if float(x).is_integer() else x for x in ratios], div)
        L[nm] = (d, r, lpn)
    return L


# ================================================================ composicao
KICK, SNR, HAT, BASS, PADC, ARPC, LEAD = range(7)


def drums(style, rows, put, sec, b):
    full = sec != 'intro'
    if style == 'synth':                       # synthwave: bumbo 4 no chao, palma 2 e 4
        if full:
            for s in (0, 4, 8, 12):
                put(s, KICK, 60, 'kick', 62)
            for s in (4, 12):
                put(s, SNR, 60, 'clap', 52)
            for s in range(2, 16, 4):
                put(s, HAT, 60, 'hato' if s in (2, 10) else 'hat', 34)
    elif style == 'trap':                      # trap pesado (chefe): bumbo quebrado, palma no 3, chimbal rapido com rolagem
        if full:
            for s in (0, 3, 10):
                put(s, KICK, 60, 'kick', 64)
            put(8, SNR, 60, 'clap', 58)
            for s in range(0, 16, 2):
                put(s, HAT, 60, 'hat', 38)
            if b % 2 == 1:
                for s in (12, 13, 14, 15):
                    put(s, HAT, 60, 'hat', 30 + 2 * (s - 12), 0x11, 0x02)
        elif b % 2 == 1:
            for s in (12, 13, 14, 15):
                put(s, SNR, 60, 'gate', 18 + 10 * (s - 12))
    elif style == 'praia':                     # bossa/funk: bumbo do tamborzao, aro, chocalho
        if full:
            for s in (0, 6, 8, 14):
                put(s, KICK, 60, 'kick', 56)
            for s in (4, 12):
                put(s, SNR, 60, 'clap', 46)
            for s in range(16):
                put(s, HAT, 60, 'shaker', 30 if s % 2 else 40)
        else:
            for s in range(0, 16, 2):
                put(s, HAT, 60, 'shaker', 26)
    elif style == 'tribal':                    # tambores de aventura (Parque dos Dinossauros)
        if full:
            put(0, KICK, 60, 'kick', 62)
            put(8, KICK, 60, 'kick', 58)
            for s, n in ((3, 67), (6, 64), (10, 69), (13, 64), (14, 62)):
                put(s, HAT, n, 'kick', 50)
            for s in (4, 12):
                put(s, SNR, 60, 'clap', 50)
        else:
            for s, n in ((0, 64), (6, 64), (10, 67)):
                put(s, HAT, n, 'kick', 40)
    elif style == 'calm':                      # Minecraft: batida macia
        if full:
            put(0, KICK, 60, 'kick', 48)
            put(10, KICK, 60, 'kick', 40)
            put(8, SNR, 60, 'clap', 34)
            for s in range(0, 16, 4):
                put(s + 2, HAT, 60, 'hat', 24)
    elif style == 'space':                     # Espaco: bumbo largo, chimbal em 16 baixinho
        if full:
            put(0, KICK, 60, 'kick', 60)
            put(11, KICK, 60, 'kick', 50)
            put(8, SNR, 60, 'clap', 50)
            for s in range(16):
                put(s, HAT, 60, 'hat', 30 if s % 4 == 2 else 18)
    elif style == 'orch':                      # orquestra (Parque): tímpanos, sem bateria
        if full:
            put(0, KICK, 48, 'kick', 60)
            put(8, KICK, 43, 'kick', 46)
            if b % 4 == 3:
                for s in range(8, 16):
                    put(s, HAT, 48, 'kick', 22 + 4 * (s - 8))      # rufar
        elif b == 0:
            put(0, KICK, 43, 'kick', 50)
    elif style == 'none':
        pass
    elif style == 'mall':                      # Shopping: groove vaporwave
        if full:
            for s in (0, 7, 8):
                put(s, KICK, 60, 'kick', 56)
            for s in (4, 12):
                put(s, SNR, 60, 'clap', 48)
            for s in range(0, 16, 2):
                put(s, HAT, 60, 'hato' if s % 4 == 2 else 'hat', 30)


def build_track(T):
    """T: dict com bpm, chords [(baixo, pad, raiz do pad, arpejo[4])], drum, bass ('8ths'|'off'|'sub'|'walk'),
    arp ins, lead ins, mel (8 compassos de (passo, nota, duracao)), sections."""
    L = inst_lib()
    dk = {'synth': ['hat', 'hato'], 'trap': ['hat', 'gate'], 'praia': ['shaker'], 'tribal': [], 'calm': ['hat'],
          'space': ['hat'], 'mall': ['hat', 'hato'], 'orch': [], 'none': []}[T['drum']]
    used = ['kick', 'clap', 'gate'] + dk + [T['bass_ins'], T['arp_ins'], T['lead_ins']] + \
        sorted(set(c[1] for c in T['chords'])) + T.get('extra', [])
    used = list(dict.fromkeys(used))
    samples, insts, idx = [], [], {}
    for nm in used:
        d, r, lpn = L[nm]
        samples.append(IT.Sample(nm, pad16(np.asarray(d, np.float64)), r, lpn, 64))
        insts.append(IT.Instrument(nm, len(samples) - 1))
        idx[nm] = len(insts) - 1
    ch = T['chords']
    mel = T['mel']

    def bar_rows(sec, b, g):
        rows = [dict() for _ in range(16)]
        ci = g % len(ch)
        bass_n, pad_nm, pad_root, arp = ch[ci]

        def put(r, c, note, ins, vol=None, cmd=None, val=None):
            rows[r][c] = (note, idx[ins] if ins else None, vol, cmd, val)
        put(0, PADC, pad_root, pad_nm, T.get('pad_vol', 48))
        for r in (12, 13, 14, 15):
            put(r, PADC, None, None, None, 0x04, 0x03)
        bv = T.get('bass_vol', 56) if sec != 'intro' else 30 + 6 * b
        bs = T['bass']
        if bs == '8ths':
            for s in range(0, 16, 2):
                put(s, BASS, bass_n + (12 if s in (6, 14) else 0), T['bass_ins'], bv)
        elif bs == 'off':                     # baixo no contratempo (praia)
            for s in (0, 3, 6, 8, 11, 14):
                put(s, BASS, bass_n + (12 if s in (11,) else 0), T['bass_ins'], bv)
        elif bs == 'sub':                     # 808 longo junto com o bumbo (chefe)
            for s in (0, 3, 10):
                put(s, BASS, bass_n, T['bass_ins'], bv)
            put(14, BASS, bass_n + 1 if T.get('phryg') else bass_n + 12, T['bass_ins'], bv - 8)
        elif bs == 'half':                    # baixo calmo: tonica e quinta
            put(0, BASS, bass_n, T['bass_ins'], bv)
            put(8, BASS, bass_n + 7, T['bass_ins'], bv - 8)
        elif bs == 'walk':
            for s, d in ((0, 0), (4, 7), (8, 12), (12, 7)):
                put(s, BASS, bass_n + d, T['bass_ins'], bv)
        elif bs == 'pulse':                   # semicolcheias (espaco)
            for s in range(0, 16, 1 if sec != 'intro' else 4):
                put(s, BASS, bass_n + (12 if s % 8 == 6 else 0), T['bass_ins'], bv - (8 if s % 2 else 0))
        if sec != 'intro' or b >= T.get('arp_from', 2):
            step = T.get('arp_step', 1)
            for s in range(0, 16, step):
                put(s, ARPC, arp[(s // step) % 4] + T.get('arp_oct', 12), T['arp_ins'], T.get('arp_vol', 40) if sec != 'intro' else 26)
        drums(T['drum'], rows, put, sec, b)
        if sec == 'intro' and b == T['intro'] - 1:
            put(0, SNR, 60, 'gate', 24)
        if sec in ('tema', 'final'):
            first = True
            for st, m, du in mel[b % len(mel)]:
                if first or T.get('retrig'):
                    put(st, LEAD, m, T['lead_ins'], T.get('lead_vol', 48))
                else:
                    put(st, LEAD, m, None, None, 0x07, T.get('glide', 0x30))
                if du >= 8 and T.get('vib', True):
                    rows[min(15, st + 4)].setdefault(LEAD, (None, None, None, 0x08, 0x43))
                if T.get('retrig') and du <= 16 and st + du < 16:
                    rows[st + du].setdefault(LEAD, (None, None, None, 0x04, 0x08))   # notas soltas (pluck/piano tocam e acabam)
                first = False
            if b == len(mel) - 1 or sec == 'final':
                for r in (12, 13, 14, 15):
                    rows[r].setdefault(LEAD, (None, None, None, 0x04, 0x04))
        if sec == 'groove' and b == 3 and 'rise' in idx:
            put(0, LEAD, 60, 'rise', 40)
        return rows

    secs = [('intro', T['intro']), ('groove', 4), ('tema', 8), ('groove', 4), ('final', 4)]
    bars, g = [], 0
    for sec, nb in secs:
        for b in range(nb):
            bars.append(bar_rows(sec, b, g))
            g += 1
    pats = [sum(bars[i:i + 4], []) for i in range(0, len(bars), 4)]
    while len(pats[-1]) < 64:
        pats[-1].append({})
    loop_to = (T['intro'] + 3) // 4
    pats[-1][-1][7] = (None, None, None, 0x02, loop_to)          # B: volta para o groove
    orders = list(range(len(pats)))
    e = T.get('echo', (3, 28, 30))
    msg = '[[SNESMOD]]\nedl %d\nefb %d\nevol %d %d\nefir 127 0 0 0 0 0 0 0\neon 5 6\n' % (e[0], e[1], e[2], e[2])
    path = os.path.join(RES, T['name'] + '.it')
    size = IT.write_it(path, 'oheroz ' + T['name'], samples, insts, pats, orders, speed=6, tempo=T['bpm'],
                       chvol=T.get('chvol', [64, 56, 44, 56, 40, 40, 52, 64]),
                       chpan=[32, 32, 44, 32, 30, 22, 40, 32], message=msg)
    brr = sum(len(s.data) for s in samples) * 9 // 16
    print('%-10s %6d bytes .it  BRR ~%5d bytes  %d compassos' % (T['name'], size, brr, len(bars)))
    return samples, insts, pats, orders, T


# ================================================================== previa
def render(samples, insts, pats, orders, T, secs=75, sr=32000):
    """Mixagem simples (sem o chip do SNES): toca as amostras com troca de tom linear, eco curto."""
    row_s = 15.0 / T['bpm']
    chvol = T.get('chvol', [64, 56, 44, 56, 40, 40, 52, 64])
    pan = [32, 32, 44, 32, 30, 22, 40, 32]
    out = np.zeros((int(sr * (secs + 2)), 2))
    state = [None] * 8                     # (amostra, nota, vol, t0)
    t = 0.0
    seq = []
    o = 0
    while t < secs:
        p = pats[orders[o]]
        jump = None
        for row in p:
            seq.append((t, row))
            for c, v in row.items():
                if v[3] == 0x02:
                    jump = v[4]
            t += row_s
            if t >= secs:
                break
        o = jump if jump is not None else (o + 1) % len(orders)

    def play(c, ins, note, vol, t0, t1, fade):
        s = samples[insts[ins].sample]
        f = s.rate * 2 ** ((note - 60) / 12.0) / sr
        n = int((t1 - t0) * sr)
        if n <= 0:
            return
        pos = np.arange(n) * f
        d = s.data
        if s.loop:
            a, b = s.loop
            over = pos >= b
            pos[over] = a + (pos[over] - a) % (b - a)
        else:
            n = min(n, int((len(d) - 1) / f))
            pos = pos[:n]
        if n <= 0:
            return
        x = np.interp(pos, np.arange(len(d)), d) * vol / 64.0 * chvol[c] / 64.0
        if fade:
            x *= np.linspace(1, 0, len(x)) ** 0.5
        i0 = int(t0 * sr)
        x = x[:max(0, len(out) - i0)]
        g = pan[c] / 64.0
        out[i0:i0 + len(x), 0] += x * (1 - g) * 1.2
        out[i0:i0 + len(x), 1] += x * g * 1.2

    cur = [None] * 8                          # (ins, note, vol, t0, fade)
    for t0, row in seq:
        for c in range(8):
            if c not in row:
                continue
            note, ins, vol, cmd, val = (list(row[c]) + [None] * 5)[:5]
            if cmd == 0x04 and cur[c] and note is None:
                cur[c] = cur[c][:4] + (True,)
                continue
            if note is None:
                continue
            if cur[c]:
                i, nn, vv, ts, fd = cur[c]
                play(c, i, nn, vv, ts, t0, fd)
            if ins is None and cur[c]:
                ins = cur[c][0]
            if vol is None:
                vol = cur[c][2] if cur[c] else 48
            if ins is None:
                continue
            cur[c] = (ins, note, vol, t0, False)
    for c in range(8):
        if cur[c]:
            i, nn, vv, ts, fd = cur[c]
            play(c, i, nn, vv, ts, ts + 1.5, True)
    d = int(sr * 0.18)                        # eco
    wet = np.zeros_like(out)
    wet[d:] = out[:-d] * 0.32
    wet[2 * d:] += out[:-2 * d] * 0.14
    mix = out + wet
    mix = np.tanh(mix / max(1e-9, np.abs(mix).max()) * 1.3) * 0.85
    os.makedirs(PREV, exist_ok=True)
    wav = os.path.join(PREV, T['name'] + '.wav')
    w = wave.open(wav, 'wb')
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((mix[:int(sr * secs)] * 32767).astype('<i2').tobytes())
    w.close()
    mp3 = os.path.join(PREV, 'oheroz-trilha-' + T['name'] + '.mp3')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-b:a', '160k', mp3])
    os.remove(wav)
    return mp3


# =================================================================== trilhas
def M(*notes):
    """atalho: M((passo, nota, duracao), ...)"""
    return list(notes)


TRACKS = [
    # Escola: synthwave animado, la menor (Am F C G), arpejo de pulso e melodia de onda quadrada
    dict(name='escola', bpm=124, intro=4, drum='synth', bass='8ths', bass_ins='bass', arp_ins='arp', lead_ins='square',
         chords=[(33, 'padm', 57, [57, 60, 64, 69]), (29, 'padM', 53, [57, 60, 65, 69]),
                 (36, 'padM', 60, [55, 60, 64, 67]), (31, 'padM', 55, [55, 59, 62, 67])],
         mel=[M((0, 76, 4), (4, 74, 2), (6, 72, 2), (8, 76, 8)), M((0, 77, 6), (6, 76, 2), (8, 72, 8)),
              M((0, 79, 4), (4, 76, 4), (8, 72, 4), (12, 74, 4)), M((0, 74, 12), (12, 71, 4)),
              M((0, 76, 4), (4, 74, 2), (6, 72, 2), (8, 76, 4), (12, 81, 4)), M((0, 81, 6), (6, 79, 2), (8, 77, 8)),
              M((0, 79, 4), (4, 76, 4), (8, 74, 4), (12, 72, 4)), M((0, 71, 8), (8, 74, 8))],
         lead_vol=44, extra=['rise']),
    # Praia: perto da referencia dele (mi menor, bossa lenta com chocalho em semicolcheias, steel drum)
    dict(name='praia', bpm=86, intro=4, drum='praia', bass='off', bass_ins='bass', arp_ins='pluck', lead_ins='pluck',
         arp_step=2, arp_vol=30, retrig=True,
         chords=[(31, 'padM', 55, [62, 67, 71, 74]), (36, 'padM', 60, [64, 67, 72, 76]),
                 (28, 'padm', 52, [64, 67, 71, 76]), (28, 'padm', 52, [62, 67, 71, 74])],
         mel=[M((0, 74, 3), (3, 71, 3), (6, 74, 2), (8, 79, 4), (12, 78, 4)), M((0, 76, 3), (3, 72, 3), (6, 76, 2), (8, 79, 8)),
              M((0, 78, 2), (2, 79, 2), (4, 78, 2), (6, 76, 2), (8, 71, 8)), M((0, 74, 4), (6, 76, 2), (8, 71, 8)),
              M((0, 74, 3), (3, 79, 3), (6, 83, 2), (8, 81, 4), (12, 79, 4)), M((0, 79, 3), (3, 76, 3), (6, 79, 2), (8, 84, 8)),
              M((0, 83, 2), (2, 81, 2), (4, 79, 2), (6, 78, 2), (8, 76, 8)), M((0, 78, 4), (4, 76, 4), (8, 76, 8))],
         lead_vol=56, pad_vol=40, echo=(3, 40, 34), extra=['rise']),
    # Parque: perto da referencia dele (orquestra epica em si bemol, lenta, metais e timpanos, sem bateria)
    dict(name='parque', bpm=80, intro=2, drum='orch', bass='walk', bass_ins='bassl', arp_ins='arp', lead_ins='brass',
         arp_step=4, arp_vol=26, pad_vol=52,
         chords=[(34, 'padM', 58, [58, 62, 65, 70]), (31, 'padm', 55, [55, 58, 62, 67]),
                 (27, 'padM', 51, [55, 58, 63, 67]), (29, 'padM', 53, [57, 60, 65, 69])],
         mel=[M((0, 70, 6), (6, 72, 2), (8, 74, 8)), M((0, 74, 4), (4, 72, 4), (8, 70, 8)),
              M((0, 67, 6), (6, 70, 2), (8, 75, 8)), M((0, 74, 12), (12, 72, 4)),
              M((0, 77, 6), (6, 75, 2), (8, 74, 8)), M((0, 74, 4), (4, 75, 4), (8, 77, 8)),
              M((0, 79, 6), (6, 77, 2), (8, 75, 4), (12, 74, 4)), M((0, 72, 8), (8, 77, 8))],
         lead_vol=54, glide=0x20, echo=(3, 50, 40)),
    # Shopping: vaporwave noturno, acordes com setima, sino FM
    dict(name='shopping', bpm=108, intro=4, drum='mall', bass='8ths', bass_ins='bass', arp_ins='bell', lead_ins='lead',
         arp_step=4, arp_vol=34,
         chords=[(37, 'pad7', 61, [65, 68, 72, 75]), (36, 'padm7', 60, [63, 67, 70, 74]),
                 (34, 'padm7', 58, [61, 65, 68, 72]), (39, 'pad7', 63, [63, 67, 70, 74])],
         mel=[M((0, 77, 4), (4, 75, 4), (8, 72, 8)), M((0, 74, 6), (6, 75, 2), (8, 79, 8)),
              M((0, 77, 4), (4, 73, 4), (8, 72, 4), (12, 70, 4)), M((0, 75, 16)),
              M((0, 80, 4), (4, 79, 4), (8, 77, 8)), M((0, 75, 6), (6, 77, 2), (8, 79, 8)),
              M((0, 80, 4), (4, 77, 4), (8, 73, 4), (12, 72, 4)), M((0, 70, 8), (8, 75, 8))],
         lead_vol=42, pad_vol=46, echo=(3, 44, 36)),
    # Minecraft: perto da referencia dele (fa maior com o si bemol menor, piano calmo, sem bateria)
    dict(name='minecraft', bpm=86, intro=4, drum='none', bass='half', bass_ins='bassl', arp_ins='piano', lead_ins='piano',
         arp_step=2, arp_vol=30, retrig=True, arp_oct=0,
         chords=[(29, 'padM', 53, [65, 69, 72, 77]), (34, 'padm', 58, [65, 70, 73, 77]),
                 (29, 'padM', 53, [65, 69, 72, 77]), (33, 'padm', 57, [64, 69, 72, 76])],
         mel=[M((0, 77, 6), (8, 76, 4), (12, 72, 4)), M((0, 73, 8), (8, 77, 8)),
              M((0, 81, 6), (8, 79, 4), (12, 77, 4)), M((0, 76, 12)),
              M((0, 72, 4), (4, 77, 4), (8, 81, 8)), M((0, 80, 6), (8, 77, 8)),
              M((0, 79, 4), (4, 77, 4), (8, 76, 4), (12, 72, 4)), M((0, 76, 16))],
         lead_vol=54, pad_vol=34, bass_vol=40, echo=(3, 50, 40)),
    # Espaco: sombrio e espacial, si menor, baixo pulsando em semicolcheias, sino e lead escuro
    dict(name='espaco', bpm=100, intro=4, drum='space', bass='pulse', bass_ins='bass', arp_ins='bell', lead_ins='dark',
         arp_step=2, arp_vol=30,
         chords=[(35, 'padm', 59, [59, 62, 66, 71]), (31, 'padM', 55, [59, 62, 67, 71]),
                 (28, 'padm', 52, [59, 64, 67, 71]), (30, 'padM', 54, [58, 61, 66, 70])],
         mel=[M((0, 71, 8), (8, 74, 4), (12, 73, 4)), M((0, 71, 12), (12, 67, 4)),
              M((0, 76, 8), (8, 74, 4), (12, 71, 4)), M((0, 73, 16)),
              M((0, 78, 8), (8, 76, 4), (12, 74, 4)), M((0, 79, 8), (8, 78, 8)),
              M((0, 76, 4), (4, 74, 4), (8, 71, 8)), M((0, 70, 16))],
         lead_vol=46, echo=(3, 56, 40), extra=['rise']),
    # Chefe: Katana Zero mais sombrio e tenso: do menor frigio (Cm Db Ab G), trap pesado, 808, ostinato de semitom
    dict(name='chefe', bpm=140, intro=2, drum='trap', bass='sub', bass_ins='sub', arp_ins='arp', lead_ins='dark',
         phryg=True, arp_vol=40,
         chords=[(36, 'padm', 60, [60, 61, 67, 61]), (37, 'padM', 61, [61, 65, 68, 65]),
                 (32, 'padM', 56, [60, 63, 68, 63]), (31, 'padd', 55, [55, 59, 62, 61])],
         mel=[M((0, 72, 2), (3, 72, 2), (6, 73, 2), (8, 72, 8)), M((0, 77, 4), (4, 76, 2), (6, 73, 2), (8, 72, 8)),
              M((0, 75, 2), (3, 75, 2), (6, 77, 2), (8, 80, 6), (14, 79, 2)), M((0, 78, 8), (8, 74, 4), (12, 71, 4)),
              M((0, 84, 4), (4, 83, 2), (6, 80, 2), (8, 79, 8)), M((0, 77, 4), (4, 76, 2), (6, 73, 2), (8, 72, 8)),
              M((0, 75, 2), (2, 77, 2), (4, 80, 2), (6, 79, 2), (8, 78, 8)), M((0, 74, 8), (8, 71, 8))],
         lead_vol=50, pad_vol=40, bass_vol=60, echo=(3, 36, 30), extra=['rise'],
         chvol=[64, 58, 46, 60, 36, 40, 52, 64]),
    # Matrix (fase final): a mais sombria. Re menor frigio (Dm Eb Bb C#dim), lenta, baixo pulsando, sino e lead sujo
    dict(name='matrix', bpm=84, intro=4, drum='space', bass='pulse', bass_ins='bass', arp_ins='bell', lead_ins='dark',
         arp_step=2, arp_vol=26, phryg=True,
         chords=[(38, 'padm', 62, [62, 65, 69, 74]), (39, 'padM', 63, [63, 67, 70, 74]),
                 (34, 'padM', 58, [62, 65, 70, 74]), (37, 'padd', 61, [61, 64, 67, 70])],
         mel=[M((0, 74, 8), (8, 75, 4), (12, 74, 4)), M((0, 70, 12), (12, 67, 4)),
              M((0, 69, 6), (6, 70, 2), (8, 74, 8)), M((0, 73, 16)),
              M((0, 77, 8), (8, 75, 4), (12, 74, 4)), M((0, 75, 6), (6, 74, 2), (8, 70, 8)),
              M((0, 69, 4), (4, 70, 4), (8, 65, 8)), M((0, 61, 8), (8, 64, 8))],
         lead_vol=44, pad_vol=44, echo=(3, 56, 44), extra=['rise']),
    # Jantar (final verdadeiro): piano calmo e quentinho, do maior (C Am F G), sem bateria
    dict(name='jantar', bpm=72, intro=2, drum='none', bass='half', bass_ins='bassl', arp_ins='piano', lead_ins='piano',
         arp_step=2, arp_vol=28, retrig=True, arp_oct=0,
         chords=[(36, 'padM', 60, [64, 67, 72, 76]), (33, 'padm', 57, [64, 69, 72, 76]),
                 (29, 'padM', 53, [65, 69, 72, 77]), (31, 'padM', 55, [62, 67, 71, 74])],
         mel=[M((0, 76, 6), (6, 74, 2), (8, 72, 8)), M((0, 72, 4), (4, 76, 4), (8, 81, 8)),
              M((0, 79, 6), (6, 77, 2), (8, 76, 4), (12, 74, 4)), M((0, 74, 12), (12, 71, 4)),
              M((0, 76, 6), (6, 77, 2), (8, 79, 8)), M((0, 81, 4), (4, 79, 4), (8, 76, 8)),
              M((0, 77, 4), (4, 76, 4), (8, 74, 4), (12, 72, 4)), M((0, 72, 16))],
         lead_vol=52, pad_vol=30, bass_vol=36, echo=(3, 60, 44)),
]


if __name__ == '__main__':
    os.makedirs(RES, exist_ok=True)
    only = sys.argv[1:]
    for T in TRACKS:
        if only and T['name'] not in only:
            continue
        out = build_track(T)
        print('   previa:', render(*out))
