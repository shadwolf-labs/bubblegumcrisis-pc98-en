"""Checks the built disks against the originals: python -X utf8 tools/verify.py. Every script file must be the same outside its text slots
(apart from the few cursor bytes of pictures.py, the credit routine and the day 2 fix of build.py); every other changed file must be one we meant to change; same sizes; originals untouched."""
import hashlib, os
import disk, extract, game
MOVED = {(1, 0, 60): {0x82b}, (1, 0, 50): {0x35a, 0x365}, (2, 0, 128): {0x8b4}, (2, 0, 155): {0x3c2, 0x3c3, 0x3c4}, (2, 0, 145): {0x62c}, (1, 1, 1): {0x7f, 0x80, *range(0x1640, 0x1660)}, (2, 1, 71): {0x641}, (2, 1, 117): {0x1674, 0x167f}}
PICTURES = {(1, 0, 44), (1, 1, 11), (2, 1, 129), (2, 1, 130), *((2, 1, i) for i in range(108, 117))}
def main():
    O = {n: disk.Disk(n) for n in (1, 2)}; bad = []; same = scripts = 0; seen = set()
    E = {n: disk.Disk(n, open(os.path.join(game.WORK, 'test', f'bgc_en_{n}.d88'), 'rb').read()) for n in (1, 2)}
    for n in O: assert hashlib.sha1(open(game.DISKS[n - 1], 'rb').read()).hexdigest() == game.SHA1[n - 1] and len(O[n].raw) == len(E[n].raw)
    for n, s, i, d, t in extract.scripts():
        e = E[n].read(s, i); ok = set(MOVED.get((n, s, i), ()))
        for p, (_, end) in t.items(): ok |= set(range(p, end - 1))
        diff = [hex(k) for k in range(len(d)) if d[k] != e[k] and k not in ok]; seen.add((n, s, i)); scripts += 1
        if diff: bad.append(((n, s, i), diff[:8]))
    allowed = {n: set() for n in O}
    for n in O:
        for s in (0, 1):
            assert O[n].index(s) == E[n].index(s)
            for i, (l, c) in O[n].index(s).items():
                if (n, s, i) in seen or (n, s, i) in PICTURES: allowed[n] |= {O[n].where(s, l + k) for k in range(c)}
    allowed[1] |= {(t, r) for t in (*range(110, 152),) for r in range(1, 27)} | {(50, 25), (50, 26), (51, 1), (51, 2), (51, 3)}
    for n in O:
        for t, r in O[n].pos:
            if O[n].get(t, r) != E[n].get(t, r):
                if (t, r) not in allowed[n]: bad.append((n, 'unexpected change', t, r))
    print(scripts, 'scripts checked;', bad or 'all fine')
if __name__ == '__main__': main()
