"""English disks: text/*.txt (read and wrapped by english.py) -> work/test/bgc_en_1.d88 and _2.d88.
Every text slot keeps its size and gets "E6 number" (3-byte slots: "E7 number") instead of the Japanese; the English goes to a bank on the free tracks
115-151 of disk 1, loaded into memory at 20000h at start-up. english.asm needs nasm; without it the ready-made
tools/english.bin is used, so rebuild that file after every change of english.asm."""
import glob, os, re, shutil, struct, subprocess, sys
import disk, english, game, scenes, text
CHUNK = 9 * 6656       # nine tracks go into each 64 KB of memory: a disk read must not cross a 64 KB line (english.asm)
def main(*files):
    en, bad = english.slots(files); assert not bad, bad[:9]
    rows, _ = scenes.everything(); D = {1: disk.Disk(1), 2: disk.Disk(2)}; ids = {}; small = set(); used = 0; todo = []
    for n, s, i, d, t, seen, runs in rows:                       # (disk, side, file, data, [(position, slot size, English)])
        w = []
        for r in runs:
            for p, e in zip(r, en.get(tuple(t[p][0] for p in r), ())):
                if e is None: continue
                slot = t[p][1] - p
                if slot >= 3: w.append((p, slot, e))
                elif e: small.add(e)
        todo.append((n, s, i, d, w))
    for *_, w in todo:                                           # 3-byte slots need a number below 256: hand those out first
        for p, slot, e in w:
            if slot == 3: ids.setdefault((e, slot), len(ids))
    assert len(ids) < 256 and not small, small
    for n, s, i, d, w in todo:
        d = bytearray(d)
        for p, slot, e in w:
            k = ids.setdefault((e, slot), len(ids)); used += 1
            d[p:p + slot - 1] = bytes([0xe7, k]) if slot == 3 else (b'\xe6' + struct.pack('<H', k)).ljust(slot - 1, b'\0')
        if w: D[n].write(s, i, bytes(d))
    head = bytearray(); body = bytearray(); base = -(-len(ids) * 4 // 16); at = {}
    for x, slot in ids:
        if x not in at:
            e = text.english(x); body += b'\0' * (-len(body) % 16); o = base * 16 + len(body)
            if o // CHUNK != (o + len(e) - 1) // CHUNK: body += b'\0' * (CHUNK - o % CHUNK); o = base * 16 + len(body)
            at[x] = o // CHUNK * 0x1000 + o % CHUNK // 16; body += e
        head += struct.pack('<HH', at[x], slot)
    bank = bytes(head).ljust(base * 16, b'\0') + bytes(body); bank += b'\0' * (-len(bank) % 256); sec = len(bank) // 256
    free = D[1].free_tracks(); need = -(-sec // 26); assert free[:need] == list(range(115, 115 + need)), 'bank does not fit'
    for k in range(sec): D[1].put(115 + k // 26, k % 26 + 1, bank[k * 256:k * 256 + 256])
    os.makedirs(os.path.join(game.WORK, 'test'), exist_ok=True); o = os.path.join(game.WORK, 'english.bin')
    nasm = shutil.which('nasm') or next(iter(glob.glob(os.path.join(game.WORK, 'nasm', '*', 'nasm.exe'))), None)
    if not nasm: o = os.path.join(game.ROOT, 'tools', 'english.bin'); print('nasm not found: using the ready-made english.bin')
    else: subprocess.check_call([nasm, '-f', 'bin', '-o', o, os.path.join(game.ROOT, 'tools', 'english.asm')])
    code = bytearray(open(o, 'rb').read()); code[0xc:0xe] = struct.pack('<H', sec)
    P = bytearray(D[1].program()); assert D[1].program()[0x101:] and not any(P[0x3500:0x37fe]) and len(code) <= 0x2fe
    P[0x3500:0x3500 + len(code)] = code
    def patch(a, old, to, op):
        old = bytes.fromhex(old); assert P[a:a + len(old)] == old, hex(a)
        P[a:a + len(old)] = (bytes([op]) + struct.pack('<h', to - a - 3)).ljust(len(old), b'\x90')
    patch(0x100, 'e91b14', 0x3500, 0xe9)          # start-up
    patch(0x1d10, '8a0547', 0x3503, 0xe8)         # read a text byte
    patch(0x1eac, '8a1547', 0x3506, 0xe8)         # second byte of a kanji
    patch(0x1d45, '2cd302c0', 0x3509, 0xe9)       # codes D3 and up
    D[1].put_program(bytes(P))
    for n in (1, 2): open(os.path.join(game.WORK, 'test', f'bgc_en_{n}.d88'), 'wb').write(D[n].raw)
    print(used, 'slots,', len(ids), 'bank entries, bank', len(bank), 'bytes on', need, 'tracks')
if __name__ == '__main__': main(*sys.argv[1:])
