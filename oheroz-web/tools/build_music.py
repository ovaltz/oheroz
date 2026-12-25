"""Musicas em alta: usa a mesma composicao das demos do SNES (oheroz-snes/music), agora em 44,1 kHz,
sem o filtro do console, com reverb estereo, compressao ritmada pelo bumbo e emenda perfeita na repeticao.
Uso: python build_music.py cidade|chefe"""
import os, sys, json, subprocess, shutil
import numpy as np
from scipy.signal import fftconvolve, lfilter, butter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', 'oheroz-snes', 'music')
OUT = os.path.join(HERE, '..', 'assets', 'snd')
name = sys.argv[1]
src = open(os.path.join(SRC, {'cidade': 'demo_cidade3.py', 'chefe': 'demo_chefe.py'}[name]), encoding='utf-8').read()
src = src.split('# --------------------------------------------------------------- mixagem')[0].replace('SR = 32000', 'SR = 44100')
second = {'cidade': "('groove', 2)", 'chefe': "('trap', 2)"}[name]
src = src.replace("4)]\nnbars", "4), %s]\nnbars" % second)
assert second in src
G = {}
exec(compile(src, name, 'exec'), G)
SR, BAR, nb, ch = G['SR'], G['BAR'], G['nbars'], G['ch']
total = len(ch['kick'])
VOL = {'cidade': dict(kick=.95, snare=.75, hat=.62, bass=.8, pad=.8, arp=.6, lead=.8, tom=.75), 'chefe': dict(kick=.95, snare=.75, hat=.65, bass=.85, koto=.9, gtr=.62, flute=.9)}[name]
PAN = {'cidade': dict(hat=.25, arp=-.4, lead=.08, tom=.2), 'chefe': dict(hat=.3, koto=-.25, gtr=.3, flute=-.12)}[name]
REV = {'cidade': dict(snare=.22, pad=.35, arp=.4, lead=.45, tom=.2), 'chefe': dict(snare=.18, koto=.45, gtr=.2, flute=.55)}[name]
# o bumbo abre espaco para o resto (sidechain)
b, a = butter(1, 9 / (SR / 2)); env = lfilter(b, a, np.abs(ch['kick'])); env = np.clip(env / (env.max() + 1e-9), 0, 1)
duck = 1 - .5 * env
mix = np.zeros((total, 2)); send = np.zeros((total, 2))
for k, s in ch.items():
    s = s * VOL[k]
    if k in ('bass', 'pad', 'gtr', 'arp'): s = s * duck
    p = PAN.get(k, 0); l, r = s * np.cos((p + 1) * np.pi / 4) * 1.414, s * np.sin((p + 1) * np.pi / 4) * 1.414
    if k in ('pad', 'lead', 'gtr'):                      # largura: copia atrasada e trocada de lado
        d = int(.013 * SR); l = l + .35 * np.concatenate([np.zeros(d), r[:-d]]); r = r + .35 * np.concatenate([np.zeros(d + 190), l[:-d - 190]])
    st = np.stack([l, r], 1); mix += st; send += st * REV.get(k, 0)
# eco em colcheia pontuada
d = int(G['STEP'] * 3 * SR); den = np.zeros(d + 1); den[0] = 1; den[d] = -.42
eco = np.stack([lfilter([1], den, send[:, c]) - send[:, c] for c in range(2)], 1)
eco[:, 1] = np.roll(eco[:, 1], int(.011 * SR)); mix += eco * .55
rng = np.random.RandomState(5); n = int(1.7 * SR); t = np.arange(n) / SR
bh, ah = butter(2, 260 / (SR / 2), 'high'); bl, al = butter(1, 6500 / (SR / 2))
for c in range(2):
    ir = lfilter(bl, al, rng.randn(n)) * np.exp(-t / .42); ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
    mix[:, c] += lfilter(bh, ah, fftconvolve(send[:, c], ir)[:total]) * .5
mix /= np.percentile(np.abs(mix), 99.7) * 1.25
mix = np.tanh(mix * 1.15) * .86
base = {'cidade': 4, 'chefe': 4}[name]; loop = nb - 2 - base
end = int((nb - 1) * BAR * SR) + int(.4 * SR); mix = mix[:end]
raw = os.path.join(OUT, name + '.raw'); open(raw, 'wb').write((mix * 32000).clip(-32767, 32767).astype('<i2').tobytes())
ff = shutil.which('ffmpeg') or 'C:/yt-dlp/ffmpeg.exe'
subprocess.run([ff, '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', raw, '-b:a', '160k', os.path.join(OUT, name + '.mp3')], check=True)
os.remove(raw)
L = [(base + 1) * BAR, (nb - 1) * BAR]                    # volta para o mesmo ponto, com as caudas ja soando
i0, i1 = int(L[0] * SR), int(L[1] * SR); w = int(.3 * SR)
dif = np.sqrt(((mix[i0:i0 + w] - mix[i1:i1 + w]) ** 2).mean()) / np.sqrt((mix[i0:i0 + w] ** 2).mean())
print(json.dumps({name: [round(v, 5) for v in L]}), 'duracao', round(end / SR, 1), 'diferenca na emenda', round(float(dif), 3))
