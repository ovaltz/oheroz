"""Roda uma fase do mapa com o bot.

python run_stage.py <quadro> [frames] [--god] [--code 1234567890] [--every 120] [--tag nome] [--state arquivo.bin]

quadro: 0 Escola, 1 Praia, 2 Espaco, 3 Parque, 4 Shopping, 5 Minecraft, 6 Matrix (precisa do codigo com fase final liberada)
--god : mantem a vida cheia (escreve p_hp = p_max todo quadro) para o bot chegar no chefe
--code: entra pelo menu CODIGO do titulo (senao usa SELECT no titulo = atalho para o mapa)
Saidas: shots/<tag>/*.png, log_<tag>.txt e save states st_<tag>_aNN.bin (inicio de cada area), st_<tag>_boss.bin.
"""
import sys
from bot import *

GRID = {0: (0, 0), 1: (1, 0), 2: (2, 0), 3: (0, 1), 4: (1, 1), 5: (2, 1)}


def goto_stage(e, idx, code=None):
    boot_to_title(e)
    if code:
        title_code(e, code)
        e.run(60)
    else:
        e.press(SELECT, 2, 90)
    e.run(60)
    if idx == 6:
        pass  # com a fase final liberada o cursor ja comeca no meio
    else:
        if code and code_has_fin(code):
            # sai do meio (6) para o quadro 4 e depois anda
            e.press(DOWN, 2, 10)
            cx, cy = 1, 1
        else:
            cx, cy = 0, 0
        tx, ty = GRID[idx]
        while cy < ty:
            e.press(DOWN, 2, 10); cy += 1
        while cy > ty:
            e.press(UP, 2, 10); cy -= 1
        while cx < tx:
            e.press(RIGHT, 2, 10); cx += 1
        while cx > tx:
            e.press(LEFT, 2, 10); cx -= 1
    e.run(10)
    e.shot('shots/_mapa_antes_%d.png' % idx)
    e.press(A, 2, 120)


FIN_CODES = set()


def code_has_fin(code):
    return code in FIN_CODES


class BossBot(Bot):
    """no chefe: anda na direcao do chefe e soca; pula de vez em quando"""

    def tick(self, extra=0):
        e = self.e
        if e.r16('phase') == 3 and e.r16('say_on') != 1:
            bx = e.r16('et_x', True)
            px = e.r16('px', True) >> 4
            d = bx - (px + 16)
            self.right = d > 0
            if abs(d) < 30:
                extra |= 0
            if (self.t % 50) < 6:
                extra |= B
        elif e.r16('phase') == 14 and e.r16('say_on') != 1:
            ax = e.r16('award_x', True)
            px = e.r16('px', True) >> 4
            self.right = (ax - (px + 16)) > 0
        else:
            self.right = True
        Bot.tick(self, extra)


def main():
    a = sys.argv[1:]
    idx = int(a[0])
    n = int(a[1]) if len(a) > 1 and a[1].isdigit() else 12000
    god = '--god' in a
    code = a[a.index('--code') + 1] if '--code' in a else None
    every = int(a[a.index('--every') + 1]) if '--every' in a else 120
    tag = a[a.index('--tag') + 1] if '--tag' in a else 'st%d' % idx
    state = a[a.index('--state') + 1] if '--state' in a else None
    if '--fin' in a and code:
        FIN_CODES.add(code)
    os.makedirs('shots/' + tag, exist_ok=True)
    log = Log('log_%s.txt' % tag)
    e = Emu()
    if state:
        e.load_file(state)
    else:
        goto_stage(e, idx, code)
    b = BossBot(e, log, 'shots/' + tag, every=every, tag=tag)
    seen = {'area': None, 'phase': None}
    still = [0, None]

    def until(e):
        if god:
            e.w16('p_hp', e.r16('p_max'))
        ar, ph = e.r16('cur_area'), e.r16('phase')
        if ar != seen['area']:
            seen['area'] = ar
            log('== area', ar, 'f', e.frames, e.state(*ST))
            e.save_file('st_%s_a%02d.bin' % (tag, ar))
            b.snap('%s_area%02d_%06d.png' % (tag, ar, e.frames))
        if ph != seen['phase']:
            log('== phase', seen['phase'], '->', ph, 'f', e.frames, e.state(*ST))
            seen['phase'] = ph
            if ph == 3:
                e.save_file('st_%s_boss.bin' % tag)
            b.snap('%s_ph%02d_%06d.png' % (tag, ph, e.frames))
        px = e.r16('px')
        if ph in (1, 3) and px == still[1] and e.r16('say_on') != 1:
            still[0] += 1
            if still[0] == 600:
                log('  !! personagem parado ha 600 frames', e.state(*ST))
                b.snap('%s_preso_%06d.png' % (tag, e.frames))
        else:
            still[0] = 0
        still[1] = px
        if e.r16('stage_done') == 1:
            log('stage_done=1 (fase encerrada) em', e.frames)
            e.run(240)
            b.snap('%s_depois_%06d.png' % (tag, e.frames))
            return True
        return False

    b.run(n, until=until, logevery=600)
    log('fim', e.frames, e.state(*ST), 'freezes', b.freezes)
    e.save_file('st_%s_end.bin' % tag)


if __name__ == '__main__':
    main()
