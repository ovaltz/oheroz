"""Ferramentas comuns dos mockups do menu de pausa (desenho em 256x224, cores arredondadas para BGR555)."""
import numpy as np
from PIL import Image
import snesgfx as G
import assets as AS
import stage_bg

A = AS.load()
C = lambda h: G.snes_rgb((int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)))

# paleta neo-noir (todas ja em BGR555)
NAVY0 = C('#06061a'); NAVY1 = C('#0e1434'); NAVY2 = C('#1c2a5c'); NAVY3 = C('#2c4488')
CYAN = C('#38e8f8'); CYAND = C('#1878a8'); MAG = C('#f830c0'); MAGD = C('#781058'); PINK = C('#f890e0')
WHITE = C('#f8f8f8'); GRAY = C('#8890a8'); DGRAY = C('#383850'); YEL = C('#f8d040'); BLACK = (0, 0, 0)

# estado de exemplo: meio do jogo
ST = dict(outfits=[1, 1, 1, 1, 0, 0], energy=[16, 12, 16, 6, 0, 0], sel=3,
          powers=[1, 1, 1, 0, 0], letters=[1, 1, 0, 1, 0, 0], hearts=[1, 1, 1, 0, 0],
          lives=3, code='4821 0937 15', back=True)
OF_NAME = ['NORMAL', 'TREINADOR', 'PIRATA', 'MEGA MAN', 'DRAGON BALL', 'CHAPOLIN']
OF_X = ['PASSINHO DE DANÇA', 'BOLA - SAI UM GATO', 'SOCO QUE ESTICA', 'TIRO DE ÁGUA', 'KI', 'MARRETA EM ARCO']
OF_C = ['SOCO DE ENERGIA', '3 BOLAS, 3 GATOS', 'RAJADA DE SOCOS', 'JATO QUE ATRAVESSA', 'FICA LOIRO POR 10 S', 'GIRO COM A MARRETA']
PW_NAME = ['SIX SEVEN', 'DASH', 'PULO DUPLO', 'PULO NA CABEÇA', 'PISÃO']
BAR_COL = [CYAN, C('#f85050'), C('#f8a020'), C('#40a8f8'), C('#f87818'), C('#e83030')]


def new():
    return np.zeros((224, 256, 3), np.uint8)


def stage(cam_x=320, sky=True, dante=True):
    """quadro congelado da fase 1 com o Dante parado na calcada (sky=False: BG2 virou o painel, fica o fundo)"""
    img = stage_bg.render(cam_x, with_sky=sky, backdrop=None if sky else C('#202850'))
    if dante:
        blit(img, A['dante'][0], 150, 146)
    return img


def blit(img, rgba, x, y, dim=None):
    h, w = rgba.shape[:2]
    for yy in range(h):
        Y = y + yy
        if not 0 <= Y < 224:
            continue
        for xx in range(w):
            X = x + xx
            if 0 <= X < 256 and rgba[yy, xx, 3]:
                img[Y, X] = rgba[yy, xx, :3]


def rect(img, x, y, w, h, c):
    img[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = c


def hline(img, x, y, w, c):
    rect(img, x, y, w, 1, c)


def frame(img, x, y, w, h, c, fill=None):
    if fill is not None:
        rect(img, x, y, w, h, fill)
    rect(img, x, y, w, 1, c); rect(img, x, y + h - 1, w, 1, c)
    rect(img, x, y, 1, h, c); rect(img, x + w - 1, y, 1, h, c)


def text(img, x, y, s, ink=WHITE, shadow=NAVY0):
    """fonte do jogo (font4): tinta = cor 1, sombra = cor 2"""
    for i, ch in enumerate(s):
        g = A['font'].get(ch, A['font'][' '])
        for yy in range(8):
            for xx in range(8):
                v = g[yy, xx]
                X = x + i * 8 + xx; Y = y + yy
                if 0 <= X < 256 and 0 <= Y < 224:
                    if v == 1:
                        img[Y, X] = ink
                    elif v == 2 and shadow is not None:
                        img[Y, X] = shadow


def tcenter(img, cx, y, s, **k):
    text(img, cx - len(s) * 4, y, s, **k)


def bar(img, x, y, val, mx=16, col=CYAN, empty=NAVY2, edge=CYAND, unit=3, h=6, locked=False):
    """barra horizontal estilo Mega Man X: tracinhos de 2 px com 1 px de folga"""
    w = mx * unit + 3
    frame(img, x, y, w, h, DGRAY if locked else edge, NAVY0)
    for k in range(mx):
        X = x + 2 + k * unit
        if locked:
            continue
        rect(img, X, y + 2, unit - 1, h - 4, col if k < val else empty)
    return w


def dim_stage(img, f=(6, 4, 0), half=True, scan=True):
    """modo subtrai com metade: (cor - fixa) / 2, por linha (HDMA no COLDATA faz as linhas)"""
    a = (img.astype(np.int16) >> 3)
    out = np.zeros_like(a)
    for y in range(224):
        ff = np.array(f)
        if scan and y & 1:
            ff = ff + np.array([2, 2, 1])
        v = np.clip(a[y] - ff, 0, 31)
        if half:
            v = v >> 1
        out[y] = v
    return (out << 3).astype(np.uint8)


def scanlines(img, x, y, w, h, c0, c1):
    """fundo do painel = cor 0 (fundo) trocada por HDMA a cada linha"""
    for yy in range(y, y + h):
        rect(img, x, yy, w, 1, c0 if (yy & 1) == 0 else c1)


def glitch(img, rows, seed=3):
    """linhas deslocadas (HDMA no BG1HOFS) com um tom magenta (HDMA no COLDATA)"""
    rng = np.random.RandomState(seed)
    for (y0, h, dx) in rows:
        for y in range(y0, y0 + h):
            img[y] = np.roll(img[y], dx, axis=0)
            img[y] = np.clip(img[y].astype(np.int16) + np.array([40, 0, 32]), 0, 248).astype(np.uint8)
    return img


def save(img, path):
    im = Image.fromarray(img)
    im.save(path + '.png')
    im.resize((768, 672), Image.NEAREST).save(path + '_3x.png')


# ---------------------------------------------- icones provisorios dos 5 poderes (16x16, a arte nova vem do Nano Banana)
def _icon(rows, cmap):
    a = np.zeros((16, 16, 4), np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.':
                a[y, x, :3] = cmap[ch]; a[y, x, 3] = 255
    return a

_CM = {'k': C('#100818'), 'c': CYAN, 'd': CYAND, 'm': MAG, 'w': WHITE, 'y': YEL, 'o': C('#f88018'), 'g': GRAY}
PW_ART = [
    ['................', '..k.....k...k...', '.kyk...kyk.kyk..', '.kyyk.kyyykyyk..', '..kyykkyyyyyk...',
     '.kkkkkkkkkkkkkk.', 'kwwwwwkkwwwwwwk.', 'kwkkkkk.kkkkwwk.', 'kwwwwwk....kwwk.', 'kwkkkwk...kwwk..',
     'kwk.kwk...kwk...', 'kwwwwwk..kwwk...', '.kkkkk...kkkk...', '..kooooooook....', '...kkkkkkkk.....', '................'],
    ['................', '................', '.........kk.....', '.........kck....', '.kkkkk...kcck...',
     '.......kkkkccck..', '.kkkkkkkwwwwwcck.', '......kwwwwwwwcck', '.kkkkkkkwwwwwcck.', '.......kkkkccck..',
     '.kkkkk...kcck...', '.........kck....', '.........kk.....', '................', '................', '................'],
    ['.......kk.......', '......kcck......', '.....kcwwck.....', '....kcwkkwck....', '...kcwk..kwck...',
     '...kkk.kk.kkk...', '.......kk.......', '......kcck......', '.....kcwwck.....', '....kcwkkwck....',
     '...kcwk..kwck...', '...kkk....kkk...', '................', '..kkkkkkkkkkkk..', '..kddddddddddk..', '..kkkkkkkkkkkk..'],
    ['....kkkkkk......', '...kwwwwwwk.....', '...kwkkkkwk.....', '...kwwwwwwkk....', '....kkkkkkkk....',
     '.......kk.......', '......kmmk......', '......kmmk......', '....kkkmmkkk....', '.....kmmmmk.....',
     '......kmmk......', '....kkkkkkkk....', '...kggggggggk...', '..kgwgggggwggk..', '..kggggggggggk..', '...kkkkkkkkkk...'],
    ['.....kkkkkk.....', '.....kcwwck.....', '.....kcwwck.....', '.....kcwwck.....', '..kkkkcwwckkkk..',
     '...kcwwwwwwck...', '....kcwwwwck....', '.....kcwwck.....', '......kcck......', '.......kk.......',
     '................', 'kk...........kk.', 'kck.kk...kk.kck.', '.kckcck.kcckck..', '..kk.kckck.kk...', '......kkk.......'],
]
PW_ICON = [_icon([r.ljust(16, '.')[:16] for r in rows], _CM) for rows in PW_ART]


def gray_icon(rgba):
    """versao apagada (paleta 'faltando'): so o contorno em cinza escuro"""
    out = rgba.copy()
    m = out[..., 3] > 0
    lum = out[..., :3].astype(int).sum(2)
    out[m & (lum > 120), :3] = DGRAY
    out[m & (lum <= 120), :3] = NAVY1
    return out
