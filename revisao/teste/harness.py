"""Harness libretro (ctypes) para testar o oHeroz sem GUI.

Uso basico:
    from harness import Emu, B, Y, SELECT, START, UP, DOWN, LEFT, RIGHT, A, X, L, R
    e = Emu()                       # carrega snes9x + oheroz.sfc
    e.run(120)                      # 120 quadros sem botao
    e.run(10, START)                # 10 quadros segurando START
    e.press(START)                  # toca START (2 quadros) e solta (4 quadros)
    e.shot('foo.png')               # salva o quadro atual
    e.r16('px'); e.w16('p_hp', 20)  # le/escreve WRAM pelo nome do oheroz.sym
    s = e.save(); e.load(s)         # save state em memoria

Variaveis de ambiente: OHEROZ_CORE (dll do core), OHEROZ_ROM (rom).
"""
import ctypes as C
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SNES = os.path.normpath(os.path.join(HERE, '..', '..', 'oheroz-snes'))
ROM = os.environ.get('OHEROZ_ROM', os.path.join(SNES, 'oheroz.sfc'))
SYM = os.environ.get('OHEROZ_SYM', os.path.join(SNES, 'oheroz.sym'))
CORE = os.environ.get('OHEROZ_CORE', r'C:\RetroArch-Win64\cores\snes9x_libretro.dll')

B, Y, SELECT, START, UP, DOWN, LEFT, RIGHT, A, X, L, R = [1 << i for i in range(12)]
NAMES = {'B': B, 'Y': Y, 'SELECT': SELECT, 'START': START, 'UP': UP, 'DOWN': DOWN,
         'LEFT': LEFT, 'RIGHT': RIGHT, 'A': A, 'X': X, 'L': L, 'R': R}

ENV_FN = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
VIDEO_FN = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
AUDIO_FN = C.CFUNCTYPE(None, C.c_int16, C.c_int16)
AUDIOB_FN = C.CFUNCTYPE(C.c_size_t, C.c_void_p, C.c_size_t)
POLL_FN = C.CFUNCTYPE(None)
INPUT_FN = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)


class GameInfo(C.Structure):
    _fields_ = [('path', C.c_char_p), ('data', C.c_void_p), ('size', C.c_size_t), ('meta', C.c_char_p)]


def load_syms(path=SYM):
    """nome -> offset na WRAM (0..0x1FFFF). So pega bancos 7E/7F (e 00:0000-1FFF)."""
    syms = {}
    with open(path, encoding='latin-1') as f:
        for ln in f:
            ln = ln.strip()
            if not ln or ln.startswith(';') or ln.startswith('['):
                continue
            parts = ln.split()
            if len(parts) < 2:
                continue
            try:
                a = int(parts[0], 16)
            except ValueError:
                continue
            bank, off = (a >> 16) & 0xFF, a & 0xFFFF
            if bank == 0x7E:
                syms.setdefault(parts[1], off)
            elif bank == 0x7F:
                syms.setdefault(parts[1], 0x10000 + off)
            elif bank == 0x00 and off < 0x2000 and parts[1] not in syms:
                syms[parts[1]] = off
    return syms


class Emu:
    def __init__(self, core=CORE, rom=ROM):
        self.lib = C.CDLL(core)
        self.buttons = 0
        self.frame_buf = None
        self.w = self.h = 0
        self.fmt = 0                  # 0 = 0RGB1555, 1 = XRGB8888, 2 = RGB565
        self.frames = 0
        self.syms = load_syms()
        self._sysdir = C.create_string_buffer(os.path.join(HERE, 'sys').encode())
        os.makedirs(os.path.join(HERE, 'sys'), exist_ok=True)
        self._env = ENV_FN(self._env_cb)
        self._video = VIDEO_FN(self._video_cb)
        self._audio = AUDIO_FN(lambda l, r: None)
        self._audiob = AUDIOB_FN(lambda d, n: n)
        self._poll = POLL_FN(lambda: None)
        self._input = INPUT_FN(self._input_cb)
        L_ = self.lib
        L_.retro_set_environment(self._env)
        L_.retro_init()
        L_.retro_set_video_refresh(self._video)
        L_.retro_set_audio_sample(self._audio)
        L_.retro_set_audio_sample_batch(self._audiob)
        L_.retro_set_input_poll(self._poll)
        L_.retro_set_input_state(self._input)
        data = open(rom, 'rb').read()
        self._rom = C.create_string_buffer(data, len(data))
        gi = GameInfo(rom.encode(), C.cast(self._rom, C.c_void_p), len(data), None)
        if not L_.retro_load_game(C.byref(gi)):
            raise RuntimeError('retro_load_game falhou')
        L_.retro_get_memory_data.restype = C.c_void_p
        L_.retro_get_memory_size.restype = C.c_size_t
        L_.retro_serialize_size.restype = C.c_size_t
        L_.retro_serialize.argtypes = [C.c_void_p, C.c_size_t]
        L_.retro_unserialize.argtypes = [C.c_void_p, C.c_size_t]
        L_.retro_serialize.restype = C.c_bool
        L_.retro_unserialize.restype = C.c_bool
        L_.retro_set_controller_port_device(0, 1)
        self._ram = None
        self.ram_size = 0

    @property
    def ram(self):
        # alguns cores (bsnes) so expoem a WRAM depois do primeiro retro_run
        if self._ram is None:
            ptr = self.lib.retro_get_memory_data(2)
            size = self.lib.retro_get_memory_size(2)
            if not ptr or not size:
                self.step(0)
                ptr = self.lib.retro_get_memory_data(2)
                size = self.lib.retro_get_memory_size(2)
            if not ptr:
                raise RuntimeError('core nao expoe a WRAM')
            self.ram_size = size
            self._ram = (C.c_uint8 * size).from_address(ptr)
        return self._ram

    # ---------------- callbacks
    def _env_cb(self, cmd, data):
        cmd &= 0xFFFF
        if cmd == 10:   # SET_PIXEL_FORMAT
            self.fmt = C.cast(data, C.POINTER(C.c_int))[0]
            return True
        if cmd in (9, 31):  # GET_SYSTEM_DIRECTORY / GET_SAVE_DIRECTORY
            C.cast(data, C.POINTER(C.c_void_p))[0] = C.addressof(self._sysdir)
            return True
        if cmd == 3:    # GET_CAN_DUPE
            C.cast(data, C.POINTER(C.c_bool))[0] = True
            return True
        if cmd == 15:   # GET_VARIABLE
            return False
        if cmd == 17:   # GET_VARIABLE_UPDATE
            C.cast(data, C.POINTER(C.c_bool))[0] = False
            return True
        return False

    def _video_cb(self, data, w, h, pitch):
        if not data:
            return  # dupe: mantem o anterior
        bpp = 4 if self.fmt == 1 else 2
        buf = C.string_at(data, pitch * h)
        a = np.frombuffer(buf, dtype=np.uint8).reshape(h, pitch)[:, :w * bpp]
        if bpp == 4:
            px = a.reshape(h, w, 4)
            rgb = px[:, :, [2, 1, 0]].copy()
        else:
            v = a.copy().view('<u2').reshape(h, w).astype(np.uint32)
            if self.fmt == 2:
                r = (v >> 11) & 31; g = (v >> 5) & 63; b = v & 31
                rgb = np.dstack([(r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2)]).astype(np.uint8)
            else:
                r = (v >> 10) & 31; g = (v >> 5) & 31; b = v & 31
                rgb = np.dstack([(r << 3) | (r >> 2), (g << 3) | (g >> 2), (b << 3) | (b >> 2)]).astype(np.uint8)
        self.frame_buf = rgb
        self.w, self.h = w, h

    def _input_cb(self, port, device, index, id_):
        if port != 0 or device != 1:
            return 0
        if id_ == 256:  # JOYPAD_MASK
            return self.buttons
        return 1 if (self.buttons >> id_) & 1 else 0

    # ---------------- controle
    def step(self, buttons=0):
        self.buttons = buttons
        self.lib.retro_run()
        self.frames += 1

    def run(self, n, buttons=0, every=None, cb=None):
        for i in range(n):
            self.step(buttons)
            if every and cb and (i % every) == 0:
                cb(self, i)

    def press(self, buttons, hold=2, release=6):
        self.run(hold, buttons)
        self.run(release, 0)

    # ---------------- imagem
    def image(self):
        return Image.fromarray(self.frame_buf) if self.frame_buf is not None else None

    def shot(self, path, scale=2):
        im = self.image()
        if im is None:          # logo depois de load(): ainda nao houve quadro
            return None
        if scale != 1:
            im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        im.save(path)
        return path

    def fhash(self):
        return hash(self.frame_buf.tobytes()) if self.frame_buf is not None else 0

    # ---------------- memoria
    def addr(self, name):
        if isinstance(name, int):
            return name
        if '+' in name:
            n, k = name.split('+')
            return self.syms[n] + int(k, 0)
        return self.syms[name]

    def r8(self, name):
        return self.ram[self.addr(name)]

    def r16(self, name, signed=False):
        a = self.addr(name)
        v = self.ram[a] | (self.ram[a + 1] << 8)
        if signed and v >= 0x8000:
            v -= 0x10000
        return v

    def w8(self, name, v):
        self.ram[self.addr(name)] = v & 0xFF

    def w16(self, name, v):
        a = self.addr(name)
        v &= 0xFFFF
        self.ram[a] = v & 0xFF
        self.ram[a + 1] = v >> 8

    def state(self, *names):
        return {n: self.r16(n, signed=True) for n in names}

    # ---------------- save states
    def save(self):
        n = self.lib.retro_serialize_size()
        buf = C.create_string_buffer(n)
        assert self.lib.retro_serialize(buf, n)
        return buf.raw

    def load(self, raw):
        buf = C.create_string_buffer(raw, len(raw))
        assert self.lib.retro_unserialize(buf, len(raw))

    def save_file(self, path):
        open(path, 'wb').write(self.save())

    def load_file(self, path):
        self.load(open(path, 'rb').read())


# ---------------- codigo de save (copia de pw_words/pw_make do main.c)
def pw_code(beaten=0, abil=0, letters=0, hearts=0, fin_done=0, fin_unl=0):
    def chk(w0, lo):
        return (w0 * 13 + lo * 7 + 0x2B) & 0xFF
    w0 = (beaten & 0x3F) | ((abil & 0x1F) << 6) | ((letters & 0x1F) << 11)
    lo = ((letters >> 5) & 1) | ((hearts & 0x1F) << 1)
    w1 = lo | ((fin_done & 1) << 6) | ((fin_unl & 1) << 7) | (chk(w0 & 0xFFFF, lo) << 8)
    w0 ^= 0x9E37
    w1 ^= 0x5B3C
    num = ((w1 & 0xFFFF) << 16) | (w0 & 0xFFFF)
    s = '%010d' % num
    return s
