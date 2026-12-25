"""Gera os atlas do jogo a partir da arte original: python build_assets.py
Unidade do jogo (u): o Dante em pe tem 130 u e a tela mostra 720 u de altura.
Saida: assets/img/*.webp e assets/atlas.json {nome: [atlas, x, y, w, h, ax, ay, u_por_px]}"""
import json
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
import cut as C
import sky as SKY

OUT = os.path.join(C.HERE, '..', 'assets')
IMG = os.path.join(OUT, 'img')
META, GROUPS = {}, {}


def add(group, name, im, u_px, ax=None, ay=None):
    """im: RGBA; u_px: unidades por pixel do atlas; ancora em pixels (padrao: meio, embaixo)."""
    GROUPS.setdefault(group, []).append((name, im, u_px, im.width / 2 if ax is None else ax, im.height if ay is None else ay))


def sprite(group, name, rgb, al, u_src, tex, anchor='foot', flip=False):
    """u_src: unidades por pixel da folha; tex: pixels do atlas por unidade."""
    rgb, al = C.trim(rgb, al)
    sc = min(1.0, u_src * tex)
    im = C.to_img(rgb, al, sc)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    ax, ay = None, None
    if anchor == 'head':                       # centro do cabelo: o corpo nao pula entre os quadros
        a = np.array(im)[..., 3]
        xs = np.nonzero((a[:max(1, int(im.height * 0.3))] > 90).any(0))[0]
        ax = (xs[0] + xs[-1]) / 2
    elif anchor == 'center':
        ax, ay = im.width / 2, im.height / 2
    add(group, name, im, u_src / sc, ax, ay)


def poses(group, path, u_src, names, tex=2.0, anchor='foot'):
    cs = C.comps(path)
    for i, nm in names.items():
        an = anchor
        if isinstance(nm, tuple):
            nm, an = nm
        sprite(group, nm, *C.grab(path, cs[i]), u_src, tex, an)


def boxed(group, name, path, b, u_src, tex=2.0, anchor='foot', holes=()):
    sprite(group, name, *C.box(path, *b, holes=holes), u_src, tex, anchor)


def seamless(a, blend):
    """Faixa que repete na horizontal."""
    w = a.shape[1] - blend
    out = a[:, :w].copy()
    t = np.linspace(0, 1, blend)[None, :, None]
    out[:, :blend] = a[:, w:] * (1 - t) + a[:, :blend] * t
    return out


# ================================================================ personagens
D = 130 / 311.0                       # folhas 1376 do Dante
poses('dante', 'f1/dante_base.jpg', D, {0: 'idle', 1: 'run0', 2: 'run2', 3: 'run1', 4: 'run3', 5: 'jump'}, anchor='head')
CB = 'lote2/org/dante_combate_b.jpg'
poses('dante', CB, D, {0: 'jab', 1: 'med', 2: 'big', 4: 'slide'}, anchor='head')
boxed('dante', 'dash', CB, (790, 255, 968, 545), D, anchor='head', holes=[(928, 440, 970, 545), (880, 495, 970, 545)])
boxed('dante', 'tuck', CB, (1140, 145, 1330, 402), D, anchor='center')
poses('dante', 'lote3/dante_chutes.jpg', D, {0: 'kick0', 1: 'kick1', 2: 'sweep0', 3: 'sweep1', 4: 'airk', 5: 'leap'}, anchor='head')
poses('dante', 'lote2/org/dante_derrotado_a.jpg', D, {1: 'knock', 2: ('ko', 'foot'), 3: ('dizzy', 'foot'), 4: 'sit', 5: 'kneel'}, anchor='head')
poses('dante', 'lote2/org/dante_derrotado_b.jpg', D, {0: 'hurt'}, anchor='head')
for i, n in enumerate(range(6, 12)):
    poses('dante', 'aura.jpg', 130 / 598.0, {n: 'aura%d' % i}, anchor='head')
boxed('dante', 'dance0', 'jamal_new3.png', (28, 40, 190, 310), 124 / 242.0, anchor='head')
poses('dante', 'jamal_new3.png', 124 / 242.0, {1: 'dance1', 2: 'dance2'}, anchor='head')
poses('dante', 'f8/dante_comendo.jpg', 118 / 321.0, {0: 'eat0', 1: 'eat1', 2: 'eat2', 3: 'eat3'}, anchor='head')
poses('dante', 'f8/dante_pote.jpg', D, {2: 'pote_yay', 4: 'pote_sad'}, anchor='head')
CE = 'lote2/org/cena_poses_a.jpg'

poses('foes', 'f1/minion_b.jpg', 124 / 645.0, {0: 'mn_idle', 1: 'mn_w0', 2: 'mn_w1', 3: 'mn_w2', 4: 'mn_hurt', 5: ('mn_ko', 'foot')}, anchor='head')
poses('foes', 'f1/minion.jpg', 124 / 318.0, {1: 'mn_rage', 2: ('mn_fly', 'center'), 3: 'mn_stomp', 4: 'mn_run'}, anchor='head')
boxed('foes', 'mn_kick', 'f1/minion.jpg', (268, 200, 492, 560), 124 / 318.0, anchor='head')
E = 142 / 604.0
poses('foes', 'f1/et_b.jpg', E, {0: 'et_idle', 1: 'et_w0', 2: 'et_w1', 3: 'et_shoot', 4: 'et_hurt', 5: ('et_ko', 'foot')}, anchor='head')
poses('foes', 'f8/et_abertura.jpg', 142 / 302.0, {0: 'et_jump', 1: 'et_crouch', 2: 'et_punch', 3: 'et_grab', 4: 'et_run0', 5: 'et_run1'}, anchor='head')
U = 230 / 220.0
poses('foes', 'f1/ufo_b.jpg', U, {0: ('ufo0', 'center'), 1: ('ufo1', 'center'), 2: ('ufo_tilt', 'center'), 3: ('ufo2', 'center'), 4: ('ufo_ko', 'center'), 6: ('bomb', 'center')})
K = 560 / 443.0
poses('foes', 'f1/croc_b.jpg', K, {0: ('croc0', 'center'), 1: ('croc1', 'center'), 5: ('croc_hit', 'center'), 7: ('croc_fall', 'center')}, tex=1.4)
poses('foes', 'f1/sahur.jpg', 135 / 252.0, {0: 'sahur', 1: 'sahur_run'})
V = 172 / 341.0
poses('foes', 'f1/valtz.jpg', V, {0: 'vz_idle', 1: 'vz_run', 2: 'vz_jump', 3: 'vz_land', 4: 'vz_charge', 5: 'vz_blast', 6: 'vz_talk', 7: 'vz_thumb'}, anchor='head')

poses('foes', 'Gemini_Generated_Image_th3rftth3rftth3r.jpg', 118 / 600.0, {0: 'kid0', 1: 'kid1', 2: 'kid2'}, anchor='head')

G = 62 / 241.0
for nm, p, ids in (('cinza', 'lote2/org/gato_cinza.jpg', (7, 1, 2, 4)), ('laranja', 'lote2/org/gato_laranja_a.jpg', (5, 1, 2, 3)),
                   ('preto', 'lote2/org/gato_preto.jpg', (4, 1, 2, 5)), ('pb', 'lote2/org/gato_preto_branco.jpg', (7, 1, 2, 3))):
    k = G if nm != 'laranja' else 62 / 200.0
    poses('foes', p, k, {ids[0]: 'cat_%s_sit' % nm, ids[1]: 'cat_%s_r0' % nm, ids[2]: 'cat_%s_r1' % nm, ids[3]: 'cat_%s_r2' % nm}, tex=1.8)

# ==================================================================== efeitos
F = 0.5
for i, nm in ((0, 'fx_spark'), (1, 'fx_fist0'), (2, 'fx_fist1'), (3, 'fx_burst')):
    poses('fx', 'fx_fist.jpg', F, {i: (nm, 'center')})
poses('fx', 'fx_katana.jpg', F, {3: ('fx_slash', 'center'), 4: ('fx_shards', 'center')})
poses('fx', 'lote5/faisca_impacto.png', 0.42, {2: ('fx_hit0', 'center'), 3: ('fx_hit1', 'center')})
boxed('fx', 'fx_hit2', 'lote5/faisca_impacto.png', (700, 220, 1040, 550), 0.42, anchor='center')
poses('fx', 'lote5/icones_fraqueza.png', 0.35, {0: ('ic_excl', 'center'), 1: ('ic_shield', 'center'), 3: ('ic_tink', 'center')})
IT = 0.22
poses('fx', 'lote2/org/itens_c.jpg', IT, {1: 'it_bowl', 2: 'it_choco', 3: 'it_shake', 4: 'it_heart', 7: 'holo_base', 8: 'it_twinkle'}, tex=2.4)
poses('fx', 'lote2/org/itens_c.jpg', 0.36, {5: 'chest0', 6: 'chest1'})
poses('fx', 'lote2/org/itens_guarana_vidaextra.jpg', 0.13, {1: 'it_guarana', 3: 'it_cup'}, tex=2.4)
poses('fx', 'lote2/org/bau_holograma.jpg', 0.46, {3: 'holo0', 4: 'holo1', 5: 'holo2', 6: 'holo3'}, tex=1.8)
# particula redonda macia, risco e fumaca (desenhados)
yy, xx = np.mgrid[0:64, 0:64]
d = np.hypot(xx - 31.5, yy - 31.5) / 32
g = (np.clip(1 - d, 0, 1) ** 2 * 255).astype(np.uint8)
add('fx', 'glow', Image.fromarray(np.dstack([np.full((64, 64, 3), 255, np.uint8), g])), 1.0, 32, 32)
add('fx', 'dot', Image.fromarray(np.dstack([np.full((64, 64, 3), 255, np.uint8), ((d < 0.92) * 255).astype(np.uint8)])).resize((16, 16), Image.LANCZOS), 1.0, 8, 8)
rs = np.random.RandomState(4)
n = ndi.zoom(rs.rand(9, 9), 64 / 9, order=3)[:64, :64]
s = np.clip((1 - d * 1.05) * 1.5, 0, 1) * np.clip(0.35 + n, 0, 1)
add('fx', 'smoke', Image.fromarray(np.dstack([np.full((64, 64, 3), 255, np.uint8), (np.clip(s, 0, 1) * 255).astype(np.uint8)])), 1.0, 32, 32)
add('fx', 'px', Image.new('RGBA', (8, 8), (255, 255, 255, 255)), 1.0, 4, 4)

# ==================================================================== cenario
S = 0.42                              # folha 2752 das fachadas
FA = 'f1/facades.jpg'
poses('city', FA, S, {0: 'lanches', 1: 'farmacia', 2: 'sobrado', 3: 'banca'}, tex=1.7)
rgb, al = C.matte(FA)


def piece(name, x0, y0, x1, y1, u=S, tex=1.7):
    im = C.to_img(rgb[y0:y1, x0:x1], np.ones((y1 - y0, x1 - x0), np.float32), u * tex)
    add('city', name, im, u * (x1 - x0) / im.width)


X0, X1 = 1448, 2038                   # corpo do sobrado
piece('andar', X0, 372, X1, 762)      # janela + sacada + laje de baixo
piece('terreo', X0, 762, X1, 1220)
piece('cornija', X0 - 18, 722, X1 + 14, 766)
# andar com a janela apagada
u = rgb[372:762, X0:X1].copy()
hot = (u[..., 0] > 190) & (u[..., 1] > 110) & (u[..., 0] > u[..., 2] + 50)
hot = ndi.binary_dilation(hot, iterations=2)
u[hot] = u[hot] * np.array([0.16, 0.2, 0.42]) + np.array([14, 16, 34])
im = C.to_img(u, np.ones(u.shape[:2], np.float32), S * 1.7)
add('city', 'andar_off', im, S * (X1 - X0) / im.width)
u = rgb[762:1220, X0:X1].copy()
hot = ndi.binary_dilation((u[..., 0] > 190) & (u[..., 1] > 110) & (u[..., 0] > u[..., 2] + 50), iterations=2)
u[hot] = u[hot] * np.array([0.16, 0.2, 0.42]) + np.array([14, 16, 34])
im = C.to_img(u, np.ones(u.shape[:2], np.float32), S * 1.7)
add('city', 'terreo_off', im, S * (X1 - X0) / im.width)

OA, OB = 'f1/objects_a.jpg', 'f1/objects_b.jpg'
poses('city', OA, 0.42, {4: 'poste'}, tex=1.7)
poses('city', OB, 0.30, {0: 'ponto', 1: 'cacamba', 2: 'caixotes', 3: 'carrinho', 5: 'mureta'}, tex=2.0)
cs = C.comps(OB)
r_, a_ = C.grab(OB, cs[0])            # vidro do ponto: o fundo magenta aparecia por tras, vira vidro escuro
k = np.minimum(r_[..., 0], r_[..., 2]) - r_[..., 1]
gl = np.clip((k - 60) / 50, 0, 1)[..., None]
r_ = r_ * (1 - gl) + (np.array([70, 92, 130]) + (r_.mean(2, keepdims=True) - 130) * 0.8) * gl
GROUPS['city'] = [t for t in GROUPS['city'] if t[0] != 'ponto']
sprite('city', 'ponto', r_.clip(0, 255), a_ * (1 - gl[..., 0] * 0.55), 0.30, 2.0)
# onibus da pintura (recorte por poligono)
nc = Image.open(os.path.join(C.REF, 'f1/night_city.jpg')).convert('RGB')
bx = (1300, 838, 2226, 1158)
pm = Image.new('L', (bx[2] - bx[0], bx[3] - bx[1]))
ImageDraw.Draw(pm).polygon([(x_ - bx[0], y_ - bx[1]) for x_, y_ in ((1322, 900), (1334, 884), (1580, 878), (1606, 856), (1960, 856), (1984, 880), (2180, 888), (2204, 906), (2212, 990), (2214, 1136), (2196, 1148), (1318, 1148), (1312, 1130), (1312, 960))], fill=255)
im = nc.crop(bx).convert('RGBA'); im.putalpha(pm.filter(ImageFilter.GaussianBlur(1)))
im = im.crop(im.getbbox()); k_ = 0.62
im2 = im.resize((round(im.width * 0.9), round(im.height * 0.9)), Image.LANCZOS)
add('city', 'onibus', im2, k_ / 0.9)
c = cs[2]                             # um caixote so (o de baixo da pilha)
boxed('city', 'caixote', OB, (c[0], c[1] + 255, c[2], c[3]), 0.30)
poses('city', 'f8/casa_dante.jpg', 0.47, {0: 'casa'}, tex=2.0)
poses('city', 'f2/silh.jpg', 0.62, {0: 'arvore', 3: 'varal'}, tex=1.6)
poses('city', 'lote2/org/pecas_fase_a.jpg', 0.52, {0: 'porta0', 1: 'porta1', 2: 'totem0', 3: 'totem1', 4: 'espinho', 5: 'pedra0', 6: 'pedra1'}, tex=1.9)
poses('city', 'lote2/org/pecas_fase_a.jpg', 0.52, {8: 'fogo0', 9: 'fogo1', 10: 'fogo2'}, tex=1.9)
poses('city', 'f2/walls_b.jpg', 0.42, {0: 'mural', 2: 'muro_tijolo'}, tex=1.9)

# ============================================================ texturas que repetem
g = np.array(Image.open(os.path.join(C.REF, 'f1/ground_a.jpg')).convert('RGB')).astype(np.float32)
H = 232                               # u de altura do chao inteiro (calcada + rua)
sc = H * 1.6 / 1024
gs = np.array(Image.fromarray(g.astype(np.uint8)).resize((round(4128 * sc), round(H * 1.6)), Image.LANCZOS)).astype(np.float32)
gs = seamless(gs, 120)[:, :1024 - 0] if gs.shape[1] - 120 >= 1024 else seamless(gs, 120)
gs = seamless(np.array(Image.fromarray(g.astype(np.uint8)).resize((round(4128 * sc), round(H * 1.6)), Image.LANCZOS)).astype(np.float32), 140)
Image.fromarray(gs.clip(0, 255).astype(np.uint8)).save(os.path.join(IMG, 't_rua.webp'), quality=90, method=6)
META['t_rua'] = [gs.shape[1] / 1.6, H]


def tile(name, path, b, w_u, tex=1.6, dark=1.0, blend=0.18):
    """Textura quadrada que repete nos dois eixos."""
    p = os.path.join(C.REF, path)
    a = np.array(Image.open(p).convert('RGB').crop(b)).astype(np.float32) * dark
    bl = int(a.shape[1] * blend)
    a = seamless(a, bl)
    a = seamless(a.transpose(1, 0, 2), int(a.shape[0] * blend)).transpose(1, 0, 2)
    n = round(w_u * tex)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((n, round(n * a.shape[0] / a.shape[1])), Image.LANCZOS)
    im.save(os.path.join(IMG, name + '.webp'), quality=88, method=6)
    META[name] = [w_u, w_u * a.shape[0] / a.shape[1]]


def tijolos():
    """Parede montada com tijolos da propria arte, sorteados, para nao repetir nem ter emenda."""
    src = Image.open(os.path.join(C.REF, 'f2/walls_b.jpg')).convert('RGB')
    rows = [(52, 1), (172, 1), (292, 1), (405, 1), (644, 1), (758, 1), (875, 1), (112, 0), (232, 0), (345, 0), (465, 0), (585, 0)]
    bs = []
    for y, b in rows:
        for x in ((512, 646) if b else (584,)):
            bs.append(src.crop((820 + x // 3, 300 + y // 3, 820 + x // 3 + 43, 300 + y // 3 + 17)))
    rng = np.random.default_rng(7)
    cw, ch, nx, ny = 46, 20, 8, 12
    im = Image.new('RGB', (cw * nx, ch * ny), (150, 108, 92))
    for r in range(ny):
        for c in range(nx):
            b = Image.fromarray((np.array(bs[rng.integers(len(bs))]).astype(np.float32) * rng.uniform(.74, 1.0)).clip(0, 255).astype(np.uint8))
            x = c * cw + (cw // 2 if r % 2 else 0) + 1
            for ox in (0, -cw * nx):
                im.paste(b, (x + ox, r * ch + 1))
    a = np.array(im).astype(np.float32) * .62
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    im.save(os.path.join(IMG, 't_tijolo.webp'), quality=88, method=6)
    META['t_tijolo'] = [im.width * .72, im.height * .72]


tijolos()
tile('t_pedra', 'lote2/org/pecas_fase_a.jpg', (46, 462, 258, 676), 150, dark=0.8)
tile('t_laje', 'f1/ground_a.jpg', (300, 40, 1500, 300), 420)

# =========================================================================== fundo
rgb_, al_ = SKY.skyline()
h, w = al_.shape
full = C.to_img(rgb_, al_, 1.0)
cab = Image.new('RGBA', (w * 2, h * 2))   # cabos da ponte estaiada
dr = ImageDraw.Draw(cab)
for i in range(13):
    t = i / 12
    dr.line([(2 * (800 - 6 * t), 2 * (100 + 120 * t)), (2 * (560 + 165 * t), 2 * 436)], fill=(66, 22, 62, 190), width=2)
    dr.line([(2 * (838 + 2 * t), 2 * (64 + 150 * t)), (2 * (1090 - 180 * t), 2 * 446)], fill=(66, 22, 62, 190), width=2)
cab = cab.resize((w, h), Image.LANCZOS)
cab.alpha_composite(full)
bridge = cab


def crop(x0, x1, y0=0):
    return bridge.crop((x0, y0, x1, h - 62))


# camada distante: ponte + blocos de predios recombinados (2400 px), sem repetir igual lado a lado
far = Image.new('RGBA', (2900, h - 62))
x = 0
for im in (bridge.crop((0, 0, w, h - 62)), crop(0, 335).transpose(Image.FLIP_LEFT_RIGHT), crop(918, 1184), crop(470, 565),
           crop(232, 330), crop(0, 232), crop(918, 1184).transpose(Image.FLIP_LEFT_RIGHT), crop(350, 450), crop(0, 335)):
    far.alpha_composite(im, (x, 0)) if x + im.width <= far.width else far.paste(im.crop((0, 0, far.width - x, im.height)), (x, 0))
    x += im.width - 6
    if x >= far.width:
        break
far.save(os.path.join(IMG, 'bg_far.webp'), quality=88, method=6)
META['bg_far'] = [far.width, far.height]
# camada media: predios maiores, mais escuros e azulados
mid = Image.new('RGBA', (2600, 700))
rs = np.random.RandomState(9)
x = -20
order = [(918, 1184, 1.75), (0, 90, 1.7), (232, 330, 1.9), (90, 232, 1.45), (470, 565, 2.0), (918, 1050, 1.6), (0, 232, 1.6), (1050, 1184, 1.9), (232, 330, 1.5)]
i = 0
while x < 2600:
    a, b, k = order[i % len(order)]
    im = crop(a, b)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    if i % 3 == 1:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    y = 700 - im.height + int(rs.randint(20, 150))
    lay = Image.new('RGBA', mid.size)
    lay.paste(im, (x, y))
    mid.alpha_composite(lay)
    x += im.width - 14 + int(rs.randint(0, 40))
    i += 1
a = np.array(mid).astype(np.float32)
lum = a[..., :3].mean(2, keepdims=True)
warm = np.clip((a[..., 0:1] - a[..., 2:3] - 20) / 90, 0, 1)
cool = a[..., :3] * np.array([0.42, 0.42, 0.62]) + np.array([6, 5, 16])
a[..., :3] = cool * (1 - warm) + a[..., :3] * np.array([0.85, 0.74, 0.62]) * warm
Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(os.path.join(IMG, 'bg_mid.webp'), quality=88, method=6)
META['bg_mid'] = [2600, 700]

# ======================================================= telas e retratos (HTML)
UI = os.path.join(OUT, 'ui')
os.makedirs(UI, exist_ok=True)
RT, RF = 'lote2/org/retratos.jpg', 'f8/retratos_final.jpg'
for p, mp in ((RT, {0: 'dante_bravo', 1: 'dante_choro', 2: 'dante_feliz', 3: 'valtz', 4: 'valtz_gota', 7: 'mae_brava', 8: 'mae_sorri', 9: 'mae_feliz'}),
              (RF, {0: 'dante_yay', 1: 'dante_duvida', 2: 'dante_triste'})):
    cs = C.comps(p)
    for i, nm in mp.items():
        r_, a_ = C.trim(*C.grab(p, cs[i]))
        C.to_img(r_, a_, 230 / a_.shape[0]).save(os.path.join(UI, nm + '.webp'), quality=90, method=6)
r_, a_ = C.trim(*C.grab('f1/et_b.jpg', C.comps('f1/et_b.jpg')[0]))
C.to_img(r_[:330], a_[:330], 230 / 330).save(os.path.join(UI, 'et.webp'), quality=90, method=6)
r_, a_ = C.trim(*C.grab('f1/sahur.jpg', C.comps('f1/sahur.jpg')[0]))
C.to_img(r_[:200], a_[:200], 230 / 200).save(os.path.join(UI, 'sahur.webp'), quality=90, method=6)
r_, a_ = C.trim(*C.grab('aura.jpg', C.comps('aura.jpg')[11]))
C.to_img(r_, a_, 1.0).save(os.path.join(UI, 'heroi.webp'), quality=92, method=6)
KD = 'Gemini_Generated_Image_th3rftth3rftth3r.jpg'
r_, a_ = C.trim(*C.grab(KD, C.comps(KD)[2]))
C.to_img(r_[:400], a_[:400], 230 / 400).save(os.path.join(UI, 'menino.webp'), quality=90, method=6)
Image.open(os.path.join(C.REF, 'capa.png')).convert('RGB').save(os.path.join(UI, 'capa.webp'), quality=88, method=6)


# ================================================================= empacotar
def pack(group, items, size=2048):
    items = sorted(items, key=lambda t: -t[1].height)
    pages, x, y, rowh = [Image.new('RGBA', (size, size))], 2, 2, 0
    for name, im, u, ax, ay in items:
        if x + im.width + 2 > size:
            x, y, rowh = 2, y + rowh + 4, 0
        if y + im.height + 2 > size:
            pages.append(Image.new('RGBA', (size, size)))
            x, y, rowh = 2, 2, 0
        pages[-1].paste(im, (x, y))
        META[name] = [group + str(len(pages) - 1), x, y, im.width, im.height, round(ax, 1), round(ay, 1), round(u, 5)]
        x += im.width + 4
        rowh = max(rowh, im.height)
    for i, p in enumerate(pages):
        bb = p.getbbox()
        p = p.crop((0, 0, size, min(size, (bb[3] + 3) // 4 * 4 + 4)))
        p.save(os.path.join(IMG, '%s%d.webp' % (group, i)), quality=90, method=5, alpha_quality=95)
        print(group, i, p.size, os.path.getsize(os.path.join(IMG, '%s%d.webp' % (group, i))) // 1024, 'KB')


for gname, its in GROUPS.items():
    pack(gname, its)
json.dump(META, open(os.path.join(OUT, 'atlas.json'), 'w'), separators=(',', ':'))
print(len(META), 'entradas;', sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(OUT) for f in fs) // 1024, 'KB no total')
