"""Test disk with story points of the explorer in its five save slots, for the real emulator (loading starts at that day's office):
python -X utf8 tools/testsave.py OUT.d88 STEP[:FLAGS[:PLAYED]] ...   STEP = story step b(0) (hex), FLAGS = flags that must be set, e.g. 1f+20"""
import os, pickle, sys, zlib
import build, disk, game
def main(out, *want):
    A = pickle.load(open(os.path.join(game.WORK, 'explore', 'archive.pkl'), 'rb')); D = disk.Disk(1, open(os.path.join(game.WORK, 'test', 'bgc_en_1.d88'), 'rb').read())
    for (t, r), w in zip(build.SAVES, want):
        st, fl, pl = (w + '::').split(':')[:3]; st = int(st, 16); fl = [int(x, 16) for x in fl.split('+') if x]
        ok = lambda c: c[4] == st and all(bytes.fromhex(c[6])[x >> 3] >> (x & 7) & 1 for x in fl) and (not pl or c[5] == int(pl))
        c = max((c for c in A['cells'] if ok(c)), key=lambda c: (c[0] == 'N' and c[1] == (0, 60), A['order'].get((c[4], *c[6:]), 0)))
        m = zlib.decompress(A['cells'][c][0][0])[0x1c000:0x1c100]; D.put(t, r, m); print(w, '->', c, 'byte 16 =', m[16])
    open(os.path.join(game.WORK, 'test', out), 'wb').write(D.raw)
if __name__ == '__main__': main(*sys.argv[1:])
