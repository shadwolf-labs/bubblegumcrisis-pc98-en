"""Pictures. Three formats, found from their drawing routines in the program (0300:30E4, 20BA, 2A39):
ANIM (command D0): file = word table of items; item = loops, frames, word per frame (from the item's start); frame = runs until a 0:
     count, screen address (C000h + line*80 + column), then count x (blue, red, green) byte, going down one line each time.
SPR (command C8): word table of items; item = width (columns), height, then until FF: C8h.. = go right by n-C7h columns and back to the top,
     smaller = go down n lines, then a count and that many cells going down: FF b r g (solid) or or-mask b-, r-, g-and (see through).
STILL (command C5): in the same table as ANIM items; item = width (columns), height, then fills: pattern number, steps, FF, next pattern ... FF FF,
     then details: steps, FF. Step = C8h.. go right n-C7h columns and to the top, else go down n lines, then a count (fills: that many lines
     of the pattern; details: that many b r g bytes); reaching the bottom moves on to the next column by itself. Black background.
  python -X utf8 tools/pics.py      every file that reads as one of them -> work/pics/*.png and a list"""
import os, struct, sys
import numpy as np
from PIL import Image
import disk, game
PAL = [0x37, 0x15, 0x26, 0x04]
def w(d, o): return d[o] | d[o + 1] << 8
def anim_frame(d, o):
    """-> ([(screen offset, [(b, r, g), ...]), ...], end)"""
    runs = []
    while d[o]:
        n = d[o]; a = w(d, o + 1) - 0xC000; o += 3
        if not 0 <= a < 16000 + 80 or a + (n - 1) * 80 >= 16400 or o + 3 * n > len(d): raise ValueError
        runs.append((a, [tuple(d[o + 3 * k:o + 3 * k + 3]) for k in range(n)])); o += 3 * n
    return runs, o + 1
def table(d):
    n = w(d, 0) // 2
    if not 0 < n < 129 or w(d, 0) & 1: raise ValueError
    t = [w(d, 2 * k) for k in range(n)]
    if any(x >= len(d) or x < 2 * n for x in t): raise ValueError
    return t
def pattern(prog, c):
    c, b = divmod(c, 5); g, r = divmod(c, 6); return [prog[o + 4 * k:o + 4 * k + 4] for o, k in ((0x2d39, b), (0x2d4d, r), (0x2d65, g))]
def still(d, o, prog):
    """-> (planes [3, height, width], end)"""
    W, H = d[o], d[o + 1]; o += 2
    if not 0 < W <= 80 or not 0 < H <= 200: raise ValueError
    scr = np.zeros((3, H, W), np.uint8)
    for fill in (1, 0):
        while 1:
            if fill:
                if d[o] == 0xff: o += 1; break
                pat = pattern(prog, d[o]); o += 1
            x = y = 0
            while d[o] != 0xff:
                c = d[o]; o += 1
                if c >= 0xc8: x += c - 0xc7; y = 0; continue
                y += c; n = d[o]; o += 1
                if x >= W or y + n > H or not n: raise ValueError
                for k in range(n):
                    if fill: scr[:, y + k, x] = [p[(y + k) & 3] for p in pat]
                    else: scr[:, y + k, x] = list(d[o:o + 3]); o += 3
                y += n
                if y == H: x += 1; y = 0
            o += 1
            if not fill: break
    return scr, o
def items(d, prog):
    """-> [('still', planes, end) or ('anim', loops, [(offset, runs, end), ...])]"""
    out = []
    for o in table(d):
        try: out.append(('still', *still(d, o, prog))); continue
        except (ValueError, IndexError): pass
        try:
            loops, n = d[o], d[o + 1]
            if not loops or not n or n > 60: raise ValueError
            out.append(('anim', loops, [(o + w(d, o + 2 + 2 * k), *anim_frame(d, o + w(d, o + 2 + 2 * k))) for k in range(n)]))
        except (ValueError, IndexError): out.append(('?', o))
    if all(x[0] == '?' for x in out): raise ValueError
    return out
def sprite(d, o):
    """-> (width, height, [(x, y, offset, mask or None, (b, r, g))])"""
    W, H = d[o], d[o + 1]; o += 2; x = y = 0; cells = []
    if not 0 < W <= 80 or not 0 < H <= 200: raise ValueError
    while d[o] != 0xff:
        c = d[o]; o += 1
        if c >= 0xc8: x += c - 0xc7; y = 0; continue
        y += c; n = d[o]; o += 1
        for _ in range(n):
            if x >= W or y >= H or o + 4 > len(d): raise ValueError
            cells.append((x, y, o, None if d[o] == 0xff else d[o], tuple(d[o + 1:o + 4]))); o += 4; y += 1
    return W, H, cells, o + 1
def frames(d, b=0):
    """table of sprites at b; empty entries are 0"""
    n = w(d, b) // 2
    if not 0 < n < 129 or w(d, b) & 1: raise ValueError
    return [sprite(d, b + w(d, b + 2 * k)) for k in range(n) if w(d, b + 2 * k)]
def sprites(d):
    """a plain table, or the people of a place: word 1 = table of such tables"""
    try: return frames(d)
    except (ValueError, IndexError): pass
    b = w(d, 2); n = w(d, b) // 2
    if not 4 <= b < 200 or not 0 < n < 60: raise ValueError
    return [x for k in range(n) for x in frames(d, b + w(d, b + 2 * k))]
def rle(d, o):
    """command D2: n < 80h = the next byte n times, else n-80h bytes as they are; 0 ends"""
    r = bytearray()
    while d[o]:
        c = d[o]
        if c < 0x80: r += bytes([d[o + 1]]) * c; o += 2
        else: r += d[o + 1:o + 1 + c - 0x80]; o += 1 + c - 0x80
    return bytes(r)
def street(m, ts):
    """background of a place: map of 400 x 14 tile numbers (rle), tile set = 256 byte translation, then 48 bytes a tile (16 x 8 dots, b r g)"""
    scr = np.zeros((3, 112, 800), np.uint8)
    for k, c in enumerate(m):
        y, x = divmod(k, 400); v = ts[c]
        if v < 0xc6: t = np.frombuffer(ts[256 + v * 48:304 + v * 48].ljust(48, b'\0'), np.uint8).reshape(3, 8, 2)
        else:                                                    # plain colours: 0, half or full of each
            v -= 0xc6; v, g = divmod(v, 9)[0], v % 9; b, r = v, g // 3; g %= 3; t = np.zeros((3, 8, 2), np.uint8)
            for p, q in enumerate((b, r, g)): t[p, ::2] = [0, 0x55, 0xff][q]; t[p, 1::2] = [0, 0xaa, 0xff][q]
        scr[:, y * 8:y * 8 + 8, x * 2:x * 2 + 2] = t
    return scr
def colours(pal=PAL):
    p = np.zeros((8, 3), np.uint8)
    for v, (hi, lo) in zip(pal, ((3, 7), (1, 5), (2, 6), (0, 4))):
        for i, c in ((hi, v >> 4), (lo, v & 15)): p[i] = [255 * (c >> 1 & 1), 255 * (c >> 2 & 1), 255 * (c & 1)]
    return p
def image(planes, pal=PAL):
    b = [np.unpackbits(p, axis=1) for p in planes]; return np.repeat(colours(pal)[b[0] + 2 * b[1] + 4 * b[2]], 2, axis=0)
def draw(runs, scr=None):
    scr = np.zeros((3, 206, 80), np.uint8) if scr is None else scr
    for a, v in runs:
        for k, c in enumerate(v): scr[:, (a + 80 * k) // 80, a % 80] = c
    return scr
def crop(im):
    m = im.any(2); r = np.flatnonzero(m.any(1)); c = np.flatnonzero(m.any(0))
    return im[r[0]:r[-1] + 1, c[0]:c[-1] + 1] if len(r) else im[:2, :2]
def sheet(ims, fn, width=1600, gap=6):
    x = y = h = 0; pos = []
    for im in ims:
        if x and x + im.shape[1] > width: x = 0; y += h + gap; h = 0
        pos.append((x, y)); x += im.shape[1] + gap; h = max(h, im.shape[0])
    s = np.full((y + h, width, 3), (70, 0, 90), np.uint8)
    for (x, y), im in zip(pos, ims): s[y:y + im.shape[0], x:x + im.shape[1]] = im[:, :width - x]
    Image.fromarray(s).save(fn)
def places():
    """-> {(map file, map number, tile set side/file): [script files]} from the scripts themselves"""
    import extract, scenes, script
    out = {}
    for n, s, i, d, t in extract.scripts():
        seen = script.walk(d)[1]; m = None; got = None
        for p in sorted(seen):
            if seen[p] not in (0xd2, 0xd7): continue
            q = p + 1; a = []
            for _ in range(script.ARGS[seen[p]]): e, q = script.expr(d, q); a.append(scenes.show(e))
            try: a = [sum(int(x, 16) for x in v.split('+')) for v in a]
            except ValueError: continue
            if seen[p] == 0xd7 and a[2] == 0x1c00 and a[0] == 0 and 31 <= a[1] <= 38: m = a[1]
            elif seen[p] == 0xd2 and a[1] == 0xea00 and m: got = (m, a[0])
            elif seen[p] == 0xd7 and a[2] == 0 and got: out.setdefault((*got, a[0], a[1]), []).append(i); got = None
    return out
if __name__ == '__main__':
    out = os.path.join(game.WORK, 'pics'); os.makedirs(out, exist_ok=True); same = {}; prog = disk.Disk(1).program()
    for n in (1, 2):
        D = disk.Disk(n)
        for s in (0, 1):
            for i in sorted(D.index(s)):
                d = D.read(s, i)
                if d in same: print(n, s, i, 'same as', same[d]); continue
                same[d] = f'{n}{s}_{i}'; kind = '-'
                for k, f in (('pic', lambda d: items(d, prog)), ('spr', sprites)):
                    try: r = f(d)
                    except (ValueError, IndexError): continue
                    kind = k; ims = []
                    if k == 'pic':
                        for x in r:
                            if x[0] == 'still': ims.append(image(x[1]))
                            elif x[0] == 'anim':
                                scr = None
                                for _, runs, _ in x[2]: scr = draw(runs, scr)
                                ims += [crop(image(draw(runs))) for _, runs, _ in x[2][:3]] + [crop(image(scr))]
                    else:
                        for W, H, cells, _ in r:
                            scr = np.zeros((3, H, W), np.uint8)
                            for x, y, _, m, c in cells: scr[:, y, x] = c if m is None else [m & v for v in c]
                            ims.append(image(scr))
                    sheet(ims, os.path.join(out, f'{same[d]}_{k}.png')); break
                print(n, s, i, len(d), kind, ' '.join(x[0] for x in r) if kind == 'pic' else len(r) if kind == 'spr' else d[:12].hex(' '))
    D = {n: disk.Disk(n) for n in (1, 2)}
    for (mf, k, s, ts), who in sorted(places().items()):
        d = D[1].read(0, mf); m = rle(d, w(d, 2 * k)); im = image(street(m, D[1].read(0, ts) if s == 0 else D[2].read(1, ts)))
        used = [x for x in range(400) if any(m[x + 400 * y] != m[399 + 400 * y] for y in range(14))]; im = im[:, :(max(used, default=0) + 2) * 16]
        rows = [im[:, x:x + 1600] for x in range(0, im.shape[1], 1600)]; sheet(rows, os.path.join(out, f'place_{who[0]:03}.png')); print('place', who, mf, k, s, ts, im.shape[1])
