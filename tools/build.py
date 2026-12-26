"""English disks: text/english.tsv (Japanese <tab> English) -> work/test/bgc_en_1.d88 and _2.d88.
Every text slot keeps its size and gets "E6 number" (3-byte slots: "E7 number") instead of the Japanese; the English goes to a bank on the free tracks
115-151 of disk 1, loaded into memory at 20000h at start-up. english.asm needs nasm; without it the ready-made
tools/english.bin is used, so rebuild that file after every change of english.asm."""
import os, re, shutil, struct, subprocess, sys
import disk, extract, game, text
WIDTH = 62     # the dialogue window: 62 half-width columns, 7 lines. Letters beyond it are never cleared off the screen
def main(tsv=None):
    en = {}
    for l in open(tsv or os.path.join(game.ROOT, 'text', 'english.tsv'), encoding='utf-8'):
        if l.strip() and not l.startswith('#'): j, e = l.rstrip('\n').split('\t')[:2]; en[j] = e
    long = [x for e in en.values() for x in re.split('<CLS>|<K>|<W>|/', e) if len(x) > WIDTH]
    assert not long, ('wider than the window', long[:5])
    D = {1: disk.Disk(1), 2: disk.Disk(2)}; entries = []; ids = {}; used = set(); small = set()
    todo = list(extract.scripts())
    for *_, t in todo:                                          # 3-byte slots need a number below 256: hand those out first
        for p, (x, e) in t.items():
            if x in en and e - p == 3: ids.setdefault((x, 3), len(ids))
    assert len(ids) < 256
    for n, s, i, d, t in todo:
        d = bytearray(d); ch = False
        for p, (x, e) in t.items():
            if x not in en: continue
            slot = e - p
            if slot < 3: small.add(x); continue
            k = ids.setdefault((x, slot), len(ids)); d[p:e - 1] = bytes([0xe7, k]) if slot == 3 else (b'\xe6' + struct.pack('<H', k)).ljust(slot - 1, b'\0'); ch = True; used.add(x)
        if ch: D[n].write(s, i, bytes(d))
    head = bytearray(); body = bytearray(); base = -(-len(ids) * 4 // 16)
    for x, slot in ids:
        body += b'\0' * (-len(body) % 16); head += struct.pack('<HH', base + len(body) // 16, slot); body += text.english(en[x])
    bank = bytes(head).ljust(base * 16, b'\0') + bytes(body); bank += b'\0' * (-len(bank) % 256); sec = len(bank) // 256
    free = D[1].free_tracks(); need = -(-sec // 26); assert free[:need] == list(range(115, 115 + need)), 'bank does not fit'
    for k in range(sec): D[1].put(115 + k // 26, k % 26 + 1, bank[k * 256:k * 256 + 256])
    os.makedirs(os.path.join(game.WORK, 'test'), exist_ok=True); o = os.path.join(game.WORK, 'english.bin')
    if not shutil.which('nasm'): o = os.path.join(game.ROOT, 'tools', 'english.bin'); print('nasm not found: using the ready-made english.bin')
    else: subprocess.check_call(['nasm', '-f', 'bin', '-o', o, os.path.join(game.ROOT, 'tools', 'english.asm')])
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
    print(len(used), 'of', len(en), 'lines used,', len(ids), 'bank strings, bank', len(bank), 'bytes on', need, 'tracks')
    if small: print('slot too small:', small)
    if set(en) - used - small: print('not found in the game:', list(set(en) - used - small)[:5])
if __name__ == '__main__': main(*sys.argv[1:])
