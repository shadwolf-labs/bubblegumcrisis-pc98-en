"""Automatic player on top of sim.py: stops whenever the game waits for the player, knows the story variables, can save and restore the whole
game in memory. Used by explore.py. Keys are put into the game's own key table (cs:34ED, 0 = pressed), as its keyboard routine does."""
import os, random, struct, sys, zlib
import numpy as np
import disk, game, script, sim
from unicorn import *
from unicorn.x86_const import *
CS = 0x3000; V = 0x1C000                                       # program segment; variables: flags C000, bytes C010, words C0C0
# Exploration only: how the mini-game and the fights end. script file: (main loop, [(new place, b(6a) or None, weight)]): win, lose, transformation
ENDS = {(1, 134): (0xd166, [(0xd51f, 6, 9), (0xd51f, 5, 1)]), (1, 144): (0xd1d9, [(0xd908, 6, 7), (0xdf3b, None, 1), (0xd8ed, 5, 2)]),
        (1, 164): (0xd1ee, [(0xdf1c, None, 9), (0xdb51, None, 1)]), (1, 165): (0xd269, [(0xd7a9, None, 9), (0xdc12, None, 1)]), (1, 166): (0xd276, [(0xd818, None, 9), (0xdc9a, None, 1)])}
class Stuck(Exception): pass
class Play(sim.Sim):
    def __init__(s, d1, d2):
        super().__init__(d1, d2); s.files = {}; s.shown = []; s.stop = None; s.skip = 0; s.cheat = False
        for a, k in ((0x1e98, 'W'), (0x1e79, 'K'), (0x1c43, 'N')): s.u.hook_add(UC_HOOK_CODE, s.hit, k, CS + a, CS + a)
        s.u.hook_add(UC_HOOK_CODE, s.command, None, CS + 0x1646, CS + 0x1646); s.u.hook_add(UC_HOOK_CODE, s.load, None, CS + 0x3365, CS + 0x3365)
    def hit(s, u, a, n, k):
        if s.stop is None: s.stop = k; u.emu_stop()
    def command(s, u, a, n, _):
        ip = int.from_bytes(u.mem_read(CS + 0x14e7, 2), 'little'); op = u.mem_read(0x10000 + ip, 1)[0]
        base = int.from_bytes(u.mem_read(CS + 0x14d9, 2), 'little'); f = s.files.get(base); s.at = (f, ip)
        if s.cheat and f in ENDS and ip - base == ENDS[f][0] - 0xd000:
            to, n6a, _ = random.choices(ENDS[f][1], [e[2] for e in ENDS[f][1]])[0]; u.mem_write(CS + 0x14e7, struct.pack('<H', to - 0xd000 + base))
            if n6a is not None: u.mem_write(V + 0x10 + 0x6a, bytes([n6a]))
            return
        if op == 0xc0: s.shown.append((f, ip - base + 1))
        if f == (0, 39) and ip in (0xd627, 0xd642): u.mem_write(V + 0xc0 + (16 if ip == 0xd627 else 18), b'\0\0')    # skip the walking delay
        if ip == 0xd111 and f == (0, 39) and s.stop is None: 
            if s.skip: s.skip -= 1
            else: s.stop = 'S'; u.emu_stop()
    def load(s, u, a, n, _):
        bx = u.reg_read(UC_X86_REG_BX) & 0xffff; ax = u.reg_read(UC_X86_REG_AX) & 255; s.files[bx] = (ax, u.reg_read(UC_X86_REG_CX) >> 8 & 255)
    def b(s, n): return s.u.mem_read(V + 0x10 + n, 1)[0]
    def w(s, n): return int.from_bytes(s.u.mem_read(V + 0xc0 + 2 * n, 2), 'little')
    def peek(s, a, n=1): return bytes(s.u.mem_read(0x10000 + a, n))
    def flags(s): return bytes(s.u.mem_read(V, 16))
    def keys(s, *bits):
        t = bytearray(b'\xff' * 11)
        for row, bit in bits: t[row] &= ~(1 << bit)
        s.u.mem_write(CS + 0x34ed, bytes(t))
    def go(s, limit=1500):
        """run on until the game waits: W = page mark, K = any key, N = number, S = street, waiting for a move; None = nothing within limit"""
        s.stop = None
        for _ in range(limit):
            s.frame(1, 200000)
            if s.fault: raise Stuck(s.fault)
            if s.stop: return s.stop
        return None
    def space(s):
        k = s.stop
        if k == 'K': s.u.mem_write(CS + 0x34fa, b'\x01'); s.stop = 'x'; s.step(400)
        else: s.keys((9, 6)); s.stop = 'x'; s.step(400)
        s.keys(); return s.go()
    def number(s, n): s.keys((0, n) if n < 8 else (1, n - 8)); s.stop = 'x'; s.step(3000); s.keys(); return s.go()
    def snap(s):
        ctx = s.u.context_save() if False else [s.u.reg_read(r) for r in REGS]
        return zlib.compress(bytes(s.u.mem_read(0, 0x20000)) + bytes(s.u.mem_read(0xa0000, 0x20000)), 1), ctx, s.pc, list(s.pal), dict(s.files), s.stop, s.at
    def restore(s, z):
        m = zlib.decompress(z[0]); s.u.mem_write(0, m[:0x20000]); s.u.mem_write(0xa0000, m[0x20000:])
        for r, v in zip(REGS, z[1]): s.u.reg_write(r, v)
        s.pc, s.pal, s.files, s.stop, s.at = z[2], list(z[3]), dict(z[4]), z[5], z[6]; s.shown = []; s.fault = None
    # --- the street: walking, doors, people
    def street(s): return bool(s.flags()[0x64 >> 3] >> (0x64 & 7) & 1)          # scrolling street; otherwise a room: one screen of 40 columns from w(10) on
    def pos(s): return s.w(0x11)
    def tile(s, x, row): return s.peek(0xea00 + (x + 1 + row * 400) % 0x1600)[0] if 0 <= x < 400 else 255
    def people(s): n = s.peek(0x4404)[0]; d = s.peek(0x4406, 3 * n); return [(d[3 * i] | d[3 * i + 1] << 8, d[3 * i + 2]) for i in range(n)]
    def hold(s, key):
        """one step of the street loop with a key held"""
        s.keys(*key); s.stop = 'x'; s.step(60); r = s.go(150); s.keys(); return r
    def jump(s, x):
        """test shortcut: restart the street at x, but only along open pavement (nothing solid or special in between)"""
        if not s.street(): return
        p = s.pos(); d = 1 if x > p else -1; q = p
        while q != x and all(4 <= s.tile(q + d * k, 12) <= 0x19 for k in range(5)) and 2 < q + d < 396: q += d
        if abs(q - p) < 12 or s.stop != 'S' or s.b(0x74) != 12: return
        s.u.mem_write(V + 0xc0 + 0x20, struct.pack('<HH', 0xffff, q)); s.u.mem_write(CS + 0x14e7, b'\0\xd0'); s.u.mem_write(CS + 0x14d9, b'\0\xd0'); s.stop = 'x'; s.u.reg_write(UC_X86_REG_SP, 0xfe)
        s.u.reg_write(UC_X86_REG_CS, 0x300); s.pc = CS + 0x1646; s.step(60); s.go(300)
    LEFT, RIGHT, UP, DOWN, TALK = [(0, 4)], [(0, 6)], [(1, 0)], [(0, 2)], [(9, 6)]
REGS = [UC_X86_REG_AX, UC_X86_REG_BX, UC_X86_REG_CX, UC_X86_REG_DX, UC_X86_REG_SI, UC_X86_REG_DI, UC_X86_REG_BP, UC_X86_REG_SP, UC_X86_REG_CS, UC_X86_REG_DS,
        UC_X86_REG_ES, UC_X86_REG_SS, UC_X86_REG_IP, UC_X86_REG_EFLAGS]
def new(saves=False):
    return Play(*(disk.Disk(n, open(os.path.join(game.WORK, 'test', f), 'rb').read()) for n, f in ((1, 'bgc_en_1_saves.d88' if saves else 'bgc_en_1.d88'), (2, 'bgc_en_2.d88'))))
