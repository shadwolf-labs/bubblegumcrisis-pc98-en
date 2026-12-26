"""English disks: text/*.txt (read and wrapped by english.py) -> work/test/bgc_en_1.d88 and _2.d88 (and bgc_en_1_saves.d88 for tests).
Every text slot keeps its size and gets "E6 number" (3-byte slots: "E7 number") instead of the Japanese; the English goes to a bank on the free tracks
115-151 of disk 1, loaded into memory at 20000h at start-up. english.asm needs nasm; without it the ready-made
tools/english.bin is used, so rebuild that file after every change of english.asm."""
import glob, os, re, shutil, struct, subprocess, sys
import disk, english, game, pictures, scenes, text
SAVES = (50, 25), (50, 26), (51, 1), (51, 2), (51, 3)     # track, sector of the five save slots on disk 1
CREDIT = 'Translation by shadwolf-labs', 14, 19   # text, column (of 16 dots), line: on the first screen, below the maker's logo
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
    # the one change to the game itself (asked for by the user): on day 2 the drunk (file 155) sets flag b only if the clue about the vagrant, flag a, is known.
    # Before, talking to him too early blocked the story for good (NOTES, "Dead ends"). "flag b = -1, return" becomes a jump to "flag b = f(a), return", which is
    # one byte longer and stands in the unused rest of the text slot before it (the English is in the bank): nothing moves
    d = bytearray(D[2].read(0, 155)); assert d[0x3c2:0x3cb] == bytes.fromhex('06e30b4021e3014003') and d[0x38b:0x38d] == b'\xc0\xe6' and not any(d[0x38f:0x3c2])
    d[0x3c2:0x3c5] = b'\x01' + struct.pack('<H', 0x3b0); d[0x3b0:0x3ba] = bytes.fromhex('06e30b40e0e30a424003'); D[2].write(0, 155, bytes(d))
    # credit: a small routine in the unused bytes after the last command of the intro script; the wait call of the logo screen goes through it
    d = bytearray(D[1].read(1, 1)); k = ids.setdefault((CREDIT[0], 4), len(ids)); assert d[0x7e:0x81] == b'\x02\x9a\x15' and d[0x1634] == 0xd5
    r = bytes([7, 0xe3, 0x70, 0x40, 0xe3, CREDIT[1], 0x40, 7, 0xe3, 0x71, 0x40, 0xe3, CREDIT[2], 0x40, 0xc0, 0xe6]) + struct.pack('<H', k) + b'\0\x01\x9a\x15'
    d[0x7f:0x81] = struct.pack('<H', 0x1640); d[0x1640:0x1640 + len(r)] = r; D[1].write(1, 1, bytes(d))
    head = bytearray(); body = bytearray(); base = -(-len(ids) * 4 // 16); at = {}
    for x, slot in ids:
        if x not in at:
            e = text.english(x); body += b'\0' * (-len(body) % 16); o = base * 16 + len(body)
            if o // CHUNK != (o + len(e) - 1) // CHUNK: body += b'\0' * (CHUNK - o % CHUNK); o = base * 16 + len(body)
            at[x] = o // CHUNK * 0x1000 + o % CHUNK // 16; body += e
        head += struct.pack('<HH', at[x], slot)
    bank = bytes(head).ljust(base * 16, b'\0') + bytes(body); bank += b'\0' * (-len(bank) % 256); sec = len(bank) // 256
    pictures.apply(D)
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
    def out(name, n): open(os.path.join(game.WORK, 'test', name), 'wb').write(D[n].raw)
    out('bgc_en_1_saves.d88', 1); out('bgc_en_2.d88', 2)     # for testing: with the five saves found on the original disk 1
    for t, r in SAVES: D[1].put(t, r, bytes(256))              # the real disk 1: five empty slots (byte 16 = 0 means empty)
    out('bgc_en_1.d88', 1)
    print(used, 'slots,', len(ids), 'bank entries, bank', len(bank), 'bytes on', need, 'tracks')
if __name__ == '__main__': main(*sys.argv[1:])
