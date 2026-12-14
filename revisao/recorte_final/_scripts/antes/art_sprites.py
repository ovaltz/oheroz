"""Pixel art dos sprites do oHeroz (Game Boy Color).

Cada quadro e desenhado em ASCII. '.' = transparente.
Dante usa duas camadas de cor (6 cores no total):
  camada A: K contorno, H cabelo, S pele
  camada B: R vermelho (moletom), B azul (bermuda), W branco (tenis/hashi)
"""

# ----------------------------------------------------------------- paletas
# 3 cores visiveis por paleta (a cor 0 e transparente)
SPR_PALS = [
    [(34, 22, 44), (128, 72, 40), (255, 216, 172)],    # 0 Dante A: K H S
    [(228, 60, 52), (52, 100, 212), (250, 250, 242)],  # 1 Dante B: R B W
    [(242, 246, 250), (244, 190, 150), (40, 30, 60)],  # 2 inimigo: W S K
    [(255, 255, 255), (255, 232, 96), (255, 150, 48)], # 3 efeitos: W Y O
    [(190, 198, 214), (104, 236, 120), (34, 34, 68)],  # 4 disco voador: G N K
    [(226, 50, 58), (255, 240, 196), (44, 26, 44)],    # 5 lamen/coracao: R C K
]
MAP_A = {'K': 1, 'H': 2, 'S': 3}
MAP_B = {'R': 1, 'B': 2, 'W': 3}
MAP_ENEMY = {'W': 1, 'S': 2, 'K': 3}
MAP_FX = {'W': 1, 'Y': 2, 'O': 3}
MAP_UFO = {'G': 1, 'N': 2, 'K': 3}
MAP_FOOD = {'R': 1, 'C': 2, 'K': 3}


def shift_x(rows, dx):
    out = []
    for r in rows:
        if dx > 0:
            assert set(r[-dx:]) <= {'.'}, r
            out.append('.' * dx + r[:-dx])
        elif dx < 0:
            assert set(r[:-dx]) <= {'.'}, r
            out.append(r[-dx:] + '.' * (-dx))
        else:
            out.append(r)
    return out


def compose(*parts, pad_top=0):
    rows = ['.' * 16] * pad_top
    for p in parts:
        rows = rows + list(p)
    assert len(rows) == 16, len(rows)
    for r in rows:
        assert len(r) == 16, (r, len(r))
    return rows


# ------------------------------------------------------------------- Dante
HEAD = [
    "....KKK.KKK.....",
    "..KKHHHKHHHKK...",
    ".KHHHHHHHHHHHK..",
    "KHHKHHHHHKHHHHK.",
    "KHHHHHHSSSSHKHK.",
    ".KHHKHSSSSSSHHK.",
    "KHHHHSSKSSSKSHK.",
    "KHKHHSSKSSSKSK..",
    ".KHHKSSSSSSSSK..",
    "..KKKKSSSSSKK...",
]
HEAD_HURT = [
    "....KKK.KKK.....",
    "..KKHHHKHHHKK...",
    ".KHHHHHHHHHHHK..",
    "KHHKHHHHHKHHHHK.",
    "KHHHHHHSSSSHKHK.",
    ".KHHKHSSSSSSHHK.",
    "KHHHHSKSKSKSKHK.",
    "KHKHHSSKSSSKSK..",
    ".KHHKSSSSKKSSK..",
    "..KKKKSSSSSKK...",
]
TORSO_IDLE = [
    "...KRRRRRRRK....",
    "..KSRRRRRRRSK...",
    "...KRRRRRRRK....",
]
TORSO_RUN_A = [
    "..KSRRRRRRRK....",
    "...KRRRRRRRK....",
    "...KRRRRRRRSK...",
]
TORSO_RUN_B = [
    "...KRRRRRRRSK...",
    "...KRRRRRRRK....",
    "..KSRRRRRRRK....",
]
TORSO_JUMP = [
    "..KSRRRRRRRSK...",
    "...KRRRRRRRK....",
    "...KRRRRRRRK....",
]
TORSO_FALL = [
    ".KSKRRRRRRRKSK..",
    "..KKRRRRRRRKK...",
    "...KRRRRRRRK....",
]
LEGS_IDLE = [
    "...KBBBBBBBK....",
    "...KBBKKKBBK....",
    "..KKWWK.KWWKK...",
]
LEGS_SQUASH = [
    "...KBBKKKBBK....",
    "..KKWWK.KWWKK...",
]
LEGS_CONTACT = [
    "..KBBBKKKBBBK...",
    ".KWWKK...KKWWK..",
]
LEGS_PASS_A = [
    "...KBBBBBBBK....",
    "....KBBKBBWK....",
    "....KWWK.KK.....",
]
LEGS_PASS_B = [
    "...KBBBBBBBK....",
    "...KWBBKBBK.....",
    "....KK.KWWK.....",
]
LEGS_JUMP = [
    "...KBBBBBBBK....",
    "...KBBK.KBBK....",
    "...KWWK.KWWK....",
]
LEGS_FALL = [
    "...KBBBBBBBK....",
    "..KBBKK.KKBBK...",
    "..KWWK...KWWK...",
]
# ataque: bracos levantam o hashi (palitinho) e descem num golpe
ATK0 = [
    "....KKK.KKK..W..",
    "..KKHHHKHHHKKW..",
    ".KHHHHHHHHHHHW..",
    "KHHKHHHHHKHHHWK.",
    "KHHHHHHSSSSHKSK.",
    ".KHHKHSSSSSSHSK.",
    "KHHHHSSKSSSKSRK.",
    "KHKHHSSKSSSKRK..",
    ".KHHKSSSSSSSRK..",
    "..KKKKSSSSSKK...",
    "...KRRRRRRRK....",
    "..KSRRRRRRRK....",
    "...KRRRRRRRK....",
    "...KBBBBBBBK....",
    "..KBBKK.KKBBK...",
    "..KWWK...KWWK...",
]
ATK1_TOP = shift_x(HEAD, 1)
ATK1 = ATK1_TOP + [
    "...KRRRRRRRRKK..",
    "..KSRRRRRRRRSWWW",
    "...KRRRRRRRKK...",
    "...KBBBBBBBK....",
    "..KBBBKKKBBBK...",
    ".KWWKK...KKWWK..",
]

DANTE_FRAMES = [
    ('IDLE0', compose(HEAD, TORSO_IDLE, LEGS_IDLE)),
    ('IDLE1', compose(HEAD, TORSO_IDLE, LEGS_SQUASH, pad_top=1)),
    ('RUN0', compose(HEAD, TORSO_RUN_A, LEGS_CONTACT, pad_top=1)),
    ('RUN1', compose(HEAD, TORSO_IDLE, LEGS_PASS_A)),
    ('RUN2', compose(HEAD, TORSO_RUN_B, LEGS_CONTACT, pad_top=1)),
    ('RUN3', compose(HEAD, TORSO_IDLE, LEGS_PASS_B)),
    ('JUMP', compose(HEAD, TORSO_JUMP, LEGS_JUMP)),
    ('FALL', compose(HEAD, TORSO_FALL, LEGS_FALL)),
    ('ATK0', compose(ATK0)),
    ('ATK1', compose(ATK1)),
    ('HURT', compose(HEAD_HURT, TORSO_FALL, LEGS_FALL)),
]

# ------------------------------------------------- inimigo: privada ambulante
TOILET0 = [
    "................",
    ".......KKKKK....",
    ".KKK..KKKKKKK...",
    "KWWWK.KKSSSSK...",
    "KWWWK.KSKSSKK...",
    "KWWWK.KSKSSKK...",
    "KWWWK.KSSWWSK...",
    "KWWWKKKKKKKKKKK.",
    "KWWWKWWWWWWWWWWK",
    "KWWWKKKKKKKKKKK.",
    "KWWWK.KWWWWWWWK.",
    "KWWWK.KWWWWWWK..",
    ".KKK...KWWWWK...",
    "........KWWK....",
    "......KKWWWWKK..",
    "......KKKKKKKK..",
]
TOILET1 = [
    "................",
    "................",
    ".KKK...KKKKK....",
    "KWWWK.KKKKKKK...",
    "KWWWK.KKSSSSK...",
    "KWWWK.KSKSSKK...",
    "KWWWK.KSSWWSK...",
    "KWWWKKKKKKKKKKK.",
    "KWWWKWWWWWWWWWWK",
    "KWWWKKKKKKKKKKK.",
    "KWWWK.KWWWWWWWK.",
    "KWWWK.KWWWWWWK..",
    ".KKK...KWWWWK...",
    "........KWWK....",
    "......KKWWWWKK..",
    "......KKKKKKKK..",
]
TOILET_FRAMES = [TOILET0, TOILET1]

# ----------------------------------------------------------------- efeitos
SLASH0 = [
    "..WW............",
    "...WWWW.........",
    ".....YWWW.......",
    ".......YWWW.....",
    "........YWWW....",
    ".........YWWW...",
    ".........OYWWW..",
    "..........YWWW..",
    "..........YWWW..",
    ".........OYWWW..",
    ".........YWWW...",
    "........YWWW....",
    ".......YWWW.....",
    ".....YWWW.......",
    "...WWWW.........",
    "..WW............",
]
SLASH1 = [
    "................",
    "....YY..........",
    "......YY........",
    "........YY......",
    "..........Y.....",
    "...........YW...",
    "............W...",
    "............WW..",
    "............WW..",
    "............W...",
    "...........YW...",
    "..........Y.....",
    "........YY......",
    "......YY........",
    "....YY..........",
    "................",
]
POOF0 = [
    "................",
    "................",
    "......W..W......",
    "...W..WWWW..W...",
    "....WWWYYWWW....",
    "....WYYYYYYW....",
    "..WWWYYOOYYWWW..",
    "...WYYOOOOYYW...",
    "...WYYOOOOYYW...",
    "..WWWYYOOYYWWW..",
    "....WYYYYYYW....",
    "....WWWYYWWW....",
    "...W..WWWW..W...",
    "......W..W......",
    "................",
    "................",
]
POOF1 = [
    ".......W........",
    "..W....W....W...",
    "...W........W...",
    "....W......W....",
    "................",
    "................",
    "......Y..Y......",
    "WWW..........WWW",
    "................",
    "......Y..Y......",
    "................",
    "....W......W....",
    "...W........W...",
    "..W....W....W...",
    ".......W........",
    "................",
]

# ---------------------------------------------------------- HUD e objetos
HEART_FULL = [
    ".KK..KK.",
    "KRRKKRRK",
    "KRCRRRRK",
    "KRRRRRRK",
    ".KRRRRK.",
    "..KRRK..",
    "...KK...",
    "........",
] + ["........"] * 8
HEART_EMPTY = [
    ".KK..KK.",
    "K..KK..K",
    "K......K",
    "K......K",
    ".K....K.",
    "..K..K..",
    "...KK...",
    "........",
] + ["........"] * 8

UFO = [
    "............KKKKKKKK............",
    "..........KKNNNNNNNNKK..........",
    ".........KNNNWNNNNNNNNK.........",
    "........KNNWNNKNNNKNNNNK........",
    "........KNNNNNKNNNKNNNNK........".replace('W', 'N'),
    ".....KKKKKKKKKKKKKKKKKKKKKK.....",
    "...KKGGGGGGGGGGGGGGGGGGGGGGKK...",
    ".KKGGGGGGGGGGGGGGGGGGGGGGGGGGKK.",
    "KGGGNNGGGGNNGGGGGGNNGGGGNNGGGGGK",
    ".KKGGGGGGGGGGGGGGGGGGGGGGGGGGKK.",
    "...KKKGGGGGGGGGGGGGGGGGGGGKKK...",
    "......KKKKKKKKKKKKKKKKKKKK......",
    "..........KGGK....KGGK..........",
    "...........KK......KK...........",
    "................................",
    "................................",
]
UFO = [r.replace('W', 'G') for r in UFO]

LAMEN = [
    "................",
    ".....C...C......",
    "....C...C...C...",
    ".....C...C.C....",
    "......C.C...C...",
    "................",
    "..KKKKKKKKKKKK..",
    ".KCCCCCCCCCCCCK.",
    ".KRCCRCCCRCCRRK.",
    ".KRRRRRRRRRRRRK.",
    "..KRRRRRRRRRRK..",
    "..KRRCCRRCCRRK..",
    "...KRRRRRRRRK...",
    "....KRRRRRRK....",
    ".....KKKKKK.....",
    "................",
]


def render_layers(art, layers):
    """Devolve imagem RGBA (lista de linhas) usando [(mapa, paleta_idx)]."""
    h, w = len(art), len(art[0])
    out = [[(0, 0, 0, 0)] * w for _ in range(h)]
    for y in range(h):
        assert len(art[y]) == w, (art[y], w)
        for x in range(w):
            ch = art[y][x]
            if ch == '.':
                continue
            ok = False
            for cmap, pal in layers:
                if ch in cmap:
                    out[y][x] = SPR_PALS[pal][cmap[ch] - 1] + (255,)
                    ok = True
            assert ok, ('char sem cor', ch, art[y])
    return out


SHEET = (
    [(n, a, [(MAP_A, 0), (MAP_B, 1)]) for n, a in DANTE_FRAMES]
    + [('TOILET%d' % i, a, [(MAP_ENEMY, 2)]) for i, a in enumerate(TOILET_FRAMES)]
    + [('SLASH0', SLASH0, [(MAP_FX, 3)]), ('SLASH1', SLASH1, [(MAP_FX, 3)]),
       ('POOF0', POOF0, [(MAP_FX, 3)]), ('POOF1', POOF1, [(MAP_FX, 3)]),
       ('HEART', HEART_FULL, [(MAP_FOOD, 5)]), ('HEART_E', HEART_EMPTY, [(MAP_FOOD, 5)]),
       ('UFO', UFO, [(MAP_UFO, 4)]), ('LAMEN', LAMEN, [(MAP_FOOD, 5)])]
)


def preview(path, scale=8, bg=(200, 176, 144)):
    from PIL import Image
    pad = 4
    total_w = sum(len(a[0]) + pad for _, a, _ in SHEET) + pad
    img = Image.new('RGB', (total_w, 16 + 2 * pad), bg)
    x0 = pad
    for name, art, layers in SHEET:
        px = render_layers(art, layers)
        for y, row in enumerate(px):
            for x, c in enumerate(row):
                if c[3]:
                    img.putpixel((x0 + x, pad + y), c[:3])
        x0 += len(art[0]) + pad
    img = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    img.save(path)


if __name__ == '__main__':
    import sys
    preview(sys.argv[1], scale=int(sys.argv[2]) if len(sys.argv) > 2 else 8)
