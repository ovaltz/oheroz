"""Bot simples e utilitarios de captura para o oHeroz."""
import os
from harness import *

ST = ('phase', 'cur_stage', 'cur_area', 'px', 'py', 'p_hp', 'p_lives', 'et_hp', 'et_state', 'say_on', 'in_room', 'cam_x', 'checkpoint')


class Log:
    def __init__(self, path):
        self.f = open(path, 'w', encoding='utf-8')

    def __call__(self, *a):
        s = ' '.join(str(x) for x in a)
        print(s)
        self.f.write(s + '\n')
        self.f.flush()


def boot_to_title(e):
    e.run(120)


def title_start_new(e):
    """titulo -> START -> COMECAR"""
    e.press(START, 2, 40)
    e.press(A, 2, 60)


def title_code(e, code):
    """titulo -> START -> CODIGO -> digita os 10 numeros -> A"""
    e.press(START, 2, 40)
    e.press(DOWN, 2, 8)
    e.press(DOWN, 2, 8)
    e.press(A, 2, 30)
    for i, ch in enumerate(code):
        d = int(ch)
        for _ in range(d):
            e.press(UP, 2, 4)
        if i < 9:
            e.press(RIGHT, 2, 4)
    e.press(A, 2, 120)


class Bot:
    """anda para a direita, soca e pula quando fica preso. Fecha caixas de fala com A."""

    def __init__(self, e, log=None, shotdir=None, every=60, tag='x', right=True):
        self.e = e
        self.log = log or print
        self.shotdir = shotdir
        self.every = every
        self.tag = tag
        self.right = right
        self.last_px = None
        self.stuck = 0
        self.t = 0
        self.same = 0
        self.last_hash = None
        self.freezes = []
        self.shots = []

    def snap(self, name=None):
        if not self.shotdir:
            return None
        p = os.path.join(self.shotdir, name or '%s_%06d.png' % (self.tag, self.e.frames))
        self.e.shot(p)
        self.shots.append(p)
        return p

    def tick(self, extra=0):
        e = self.e
        t = self.t
        btn = RIGHT if self.right else LEFT
        if e.r16('say_on') == 1:
            btn = A if (t % 16) < 2 else 0
        else:
            if (t % 12) < 2:
                btn |= Y
            px = e.r16('px', True)
            if self.last_px is not None and abs(px - self.last_px) < 1:
                self.stuck += 1
            else:
                self.stuck = 0
            self.last_px = px
            if self.stuck > 10 and (t % 30) < 14:
                btn |= B
        btn |= extra
        e.step(btn)
        h = e.fhash()
        if h == self.last_hash:
            self.same += 1
            if self.same == 240:
                self.freezes.append(e.frames)
                self.log('  !! quadro identico ha 240 frames em', e.frames, e.state(*ST))
                self.snap('%s_freeze_%06d.png' % (self.tag, e.frames))
        else:
            self.same = 0
        self.last_hash = h
        if self.every and (t % self.every) == 0:
            self.snap()
        self.t += 1

    def run(self, n, until=None, extra=0, logevery=300):
        for i in range(n):
            self.tick(extra)
            if logevery and (i % logevery) == 0:
                self.log('  f%d' % self.e.frames, self.e.state(*ST))
            if until and until(self.e):
                return True
        return False


def sheet(paths, out, cols=4, w=256, h=224):
    from PIL import Image, ImageDraw
    paths = list(paths)
    rows = (len(paths) + cols - 1) // cols
    s = Image.new('RGB', (w * cols, h * rows))
    d = ImageDraw.Draw(s)
    for i, p in enumerate(paths):
        im = Image.open(p).resize((w, h))
        s.paste(im, ((i % cols) * w, (i // cols) * h))
        d.text(((i % cols) * w + 2, (i // cols) * h + 2), os.path.basename(p)[-14:-4], fill=(255, 255, 0))
    s.save(out)
    return out
