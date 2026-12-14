"""Escreve modulos Impulse Tracker (.it) simples, no formato que o smconv (SNESMOD) aceita:
modo instrumento, amostras 16 bits sem compressao, ate 8 canais."""
import struct

import numpy as np


class Sample:
    def __init__(self, name, data, rate, loop=None, vol=64):
        """data: float -1..1; loop: (inicio, fim) em amostras ou None."""
        self.name = name
        self.data = np.clip(np.asarray(data, np.float64), -1, 1)
        self.rate = int(rate)
        self.loop = loop
        self.vol = vol


class Instrument:
    def __init__(self, name, sample, env=None, fade=0):
        """env: lista de (tick, volume 0-64) do envelope de volume, ou None."""
        self.name = name
        self.sample = sample          # indice (0..) da amostra
        self.env = env
        self.fade = fade


def _str(s, n):
    b = s.encode('latin-1')[:n]
    return b + b'\0' * (n - len(b))


def _env_bytes(env):
    out = bytearray(82)
    if env:
        out[0] = 1                    # ligado
        out[1] = len(env)
        out[2] = out[3] = 0
        out[4] = out[5] = 0
        for i, (tick, v) in enumerate(env[:25]):
            out[6 + i * 3] = v
            struct.pack_into('<H', out, 7 + i * 3, tick)
    else:
        out[1] = 2
        out[6] = 64
        out[9] = 64
        struct.pack_into('<H', out, 10, 100)
    return bytes(out)


def _instrument(ins, nsamples):
    h = bytearray(554)
    h[0:4] = b'IMPI'
    h[4:16] = _str(ins.name[:12], 12)
    h[0x11] = 0                       # NNA cut
    struct.pack_into('<H', h, 0x14, ins.fade)
    h[0x18] = 128                     # volume global
    h[0x19] = 32 | 128                # pan padrao desligado
    struct.pack_into('<H', h, 0x1C, 0x0214)
    h[0x1E] = 1
    h[0x20:0x3A] = _str(ins.name, 26)
    h[0x3A] = 0
    h[0x3B] = 0
    for n in range(120):
        h[0x40 + n * 2] = n
        h[0x41 + n * 2] = ins.sample + 1
    h[0x130:0x130 + 82] = _env_bytes(ins.env)
    pe = bytearray(82)
    h[0x182:0x182 + 82] = pe
    h[0x1D4:0x1D4 + 82] = pe
    return bytes(h)


def _sample_header(s, ptr):
    h = bytearray(0x50)
    h[0:4] = b'IMPS'
    h[4:16] = _str(s.name[:12], 12)
    h[0x11] = 64                      # volume global
    flg = 1 | 2                       # tem amostra, 16 bits
    if s.loop:
        flg |= 16
    h[0x12] = flg
    h[0x13] = s.vol
    h[0x14:0x14 + 26] = _str(s.name, 26)
    h[0x2E] = 1                       # com sinal
    h[0x2F] = 32
    struct.pack_into('<I', h, 0x30, len(s.data))
    lb, le = s.loop if s.loop else (0, 0)
    struct.pack_into('<I', h, 0x34, lb)
    struct.pack_into('<I', h, 0x38, le)
    struct.pack_into('<I', h, 0x3C, s.rate)
    struct.pack_into('<I', h, 0x48, ptr)
    return bytes(h)


def _pattern(rows, nch):
    """rows: lista de linhas; cada linha e um dict canal -> (nota, instr, vol, cmd, val)
    (qualquer campo pode ser None). nota: 0-119, 254 corta, 255 solta."""
    data = bytearray()
    for row in rows:
        for c in sorted(row):
            note, ins, vol, cmd, val = (list(row[c]) + [None] * 5)[:5]
            mask = 0
            if note is not None:
                mask |= 1
            if ins is not None:
                mask |= 2
            if vol is not None:
                mask |= 4
            if cmd is not None:
                mask |= 8
            if not mask:
                continue
            data.append((c + 1) | 0x80)
            data.append(mask)
            if mask & 1:
                data.append(note)
            if mask & 2:
                data.append(ins + 1)
            if mask & 4:
                data.append(vol)
            if mask & 8:
                data.append(cmd)
                data.append(val or 0)
        data.append(0)
    return struct.pack('<HH4x', len(data), len(rows)) + bytes(data)


def write_it(path, name, samples, instruments, patterns, orders, speed=6, tempo=125,
             chvol=None, chpan=None, message=''):
    nch = 8
    chvol = chvol or [64] * nch
    chpan = chpan or [32] * nch
    ords = list(orders) + [255]
    if len(ords) % 2:
        ords.append(255)
    msg = message.replace('\n', '\r').encode('latin-1') + b'\0' if message else b''
    head = bytearray(0xC0)
    head[0:4] = b'IMPM'
    head[4:30] = _str(name, 26)
    struct.pack_into('<H', head, 0x1E, 0x1004)
    struct.pack_into('<8H', head, 0x20, len(ords), len(instruments), len(samples), len(patterns),
                     0x0214, 0x0214, 1 | 4 | 8, 1 if msg else 0)
    head[0x30] = 128                  # volume global
    head[0x31] = 48                   # mixagem
    head[0x32] = speed
    head[0x33] = tempo
    head[0x34] = 128
    head[0x35] = 0
    for i in range(64):
        head[0x40 + i] = chpan[i] if i < nch else 32 | 128
        head[0x80 + i] = chvol[i] if i < nch else 0
    off = 0xC0 + len(ords) + 4 * (len(instruments) + len(samples) + len(patterns))
    msg_off = off
    off += len(msg)
    struct.pack_into('<HI', head, 0x36, len(msg), msg_off if msg else 0)
    ins_off, ins_data = [], b''
    for ins in instruments:
        ins_off.append(off + len(ins_data))
        ins_data += _instrument(ins, len(samples))
    off += len(ins_data)
    smp_hdr_off = [off + i * 0x50 for i in range(len(samples))]
    off += 0x50 * len(samples)
    pat_off, pat_data = [], b''
    for p in patterns:
        pat_off.append(off + len(pat_data))
        pat_data += _pattern(p, nch)
    off += len(pat_data)
    smp_hdr, smp_data = b'', b''
    for s in samples:
        smp_hdr += _sample_header(s, off + len(smp_data))
        smp_data += (np.round(s.data * 32000).astype('<i2')).tobytes()
    out = bytes(head) + bytes(ords)
    out += struct.pack('<%dI' % len(instruments), *ins_off)
    out += struct.pack('<%dI' % len(samples), *smp_hdr_off)
    out += struct.pack('<%dI' % len(patterns), *pat_off)
    out += msg + ins_data + smp_hdr + pat_data + smp_data
    open(path, 'wb').write(out)
    return len(out)
