"""python dump.py <tools_dir> <out.pkl> item1 item2 ...  -> {item: (pal, {nome: idx})}"""
import os
import pickle
import sys
import time

GAME = r'C:\Users\Valter Kobayashi\Downloads\oHeroz\oheroz-claude-code\oheroz-snes'
tools = os.path.abspath(sys.argv[1])
OUT = os.path.abspath(sys.argv[2])
sys.path.insert(0, tools)
os.chdir(GAME)
import build_snes as B  # noqa
os.chdir(GAME)
import outfits as OF  # noqa
import stage3 as F3, stage5 as F5, stage6 as F6, stage7 as F7, stage8 as F8  # noqa

order = B.DANTE_ORDER
_ep = []


def epal():
    if not _ep:
        _ep.append(B.build_energy()[0])
    return _ep[0]


ITEMS = {
    'dante': lambda: B.build_dante(),
    'pirata': lambda: OF.build_pirate(order)[:2],
    'megaman': lambda: OF.build_megaman(order, epal())[:2],
    'dragonball': lambda: OF.build_dragonball(order, epal())[:2],
    'loiro': lambda: OF.build_ssj(order),
    'chapolin': lambda: OF.build_chapolin(order)[:2],
    'treinador': lambda: OF.build_trainer(order)[:2],
    'mae': lambda: F8.build_parent('mae', order)[:2],
    'pai': lambda: F8.build_parent('pai', order)[:2],
    'retratos': lambda: (lambda r: (r[0], {('P%02d' % i): f for i, f in enumerate(r[1])}))(B.build_portraits()),
    'pos67': lambda: F8.boss67(),
    'skibidi': lambda: F6.skibidi(),
    'skibidi_p': lambda: F8.skibidi(),
    'virus_a': lambda: F8.virus()[0],
    'virus_b': lambda: F8.virus()[1],
    'bluey_n': lambda: F3.bluey()['n'],
    'bluey_r': lambda: F3.bluey()['r'],
    'bluey_p': lambda: F8.bluey(),
    'raptor': lambda: F5.raptor_ptero(),
    'enemies5p': lambda: F8.enemies5(),
    'trex': lambda: F5.trex(),
    'trex_p': lambda: F8.trex(),
    'sahur': lambda: F7.sahur(),
    'sahur_p': lambda: F8.sahur(),
    'mae_cut': lambda: F8.mae_cut(8),
}
out = {}
for n in sys.argv[3:]:
    t = time.time()
    out[n] = ITEMS[n]()
    print(n, '%.1fs' % (time.time() - t), flush=True)
pickle.dump(out, open(OUT, 'wb'))
