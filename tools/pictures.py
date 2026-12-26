"""English in the pictures: puts the lettering of art/*.png into the game's own pictures and packs them again to their old file size.
Called by build.py. Only the changed dots differ from the original (checked here); formats: pics.py; list of all Japanese pictures: NOTES.md."""
import hashlib, os
import numpy as np
from PIL import Image
import game, pics
LABEL = ['51c626c1f2e9', '50088a490436']        # fingerprints of the two tiles of the label
def art(name): return np.asarray(Image.open(os.path.join(game.ROOT, 'art', name + '.png')).convert('L')) > 128
def bits(scr): return np.unpackbits(scr, axis=2).astype(bool)                    # (3 planes b r g, lines, dots)
def pack(b): return np.packbits(b, axis=2)
def steps(cells):
    """[(x, y, n, bytes)] sorted -> the step code shared by fills and details (see pics.py); needs H of the picture"""
    def code(H):
        o = bytearray(); x = y = 0
        for cx, cy, n, extra in cells:
            while cx != x: k = min(cx - x, 55); o.append(0xc7 + k); x += k; y = 0
            assert cy >= y and cy - y < 0xc8 and 0 < n < 256
            o += bytes([cy - y, n]) + extra; y = cy + n
            if y == H: x += 1; y = 0
        return o + b'\xff'
    return code
def pack_still(scr, prog):
    """planes -> STILL item. Per column: cheapest mix of nothing (black), pattern runs (2 bytes) and details (2 + 3 a line)"""
    _, H, W = scr.shape; pats = np.array([[list(p) for p in pics.pattern(prog, c)] for c in range(240)], np.uint8)   # [colour, plane, line & 3]
    fills = {}; details = []
    for x in range(W):
        col = scr[:, :, x]; fit = np.stack([(pats[:, :, y & 3] == col[:, y]).all(1) for y in range(H)])           # [line, colour]
        fit[:, 0] = (col == 0).all(0)
        cur = {0: (0, ())}                                  # now in black (0), colour c or detail (-1): (bytes so far, where each part began)
        for y in range(H):
            new = {}; base = min(cur.values(), key=lambda v: v[0])
            for c in np.flatnonzero(fit[y]):
                c = int(c); a = cur.get(c); open_ = 0 if c == 0 else 2.01
                if a is None or base[0] + open_ < a[0]: new[c] = (base[0] + open_, base[1] + ((c, y),))
                else: new[c] = a
            a = cur.get(-1)
            new[-1] = (a[0] + 3, a[1]) if a and a[0] <= base[0] + 2 else (base[0] + 5, base[1] + ((-1, y),))
            cur = new
        way = min(cur.values(), key=lambda v: v[0])[1]; way = way if way and way[0][1] == 0 else ((0, 0),) + way
        for (c, y0), y1 in zip(way, [q[1] for q in way[1:]] + [H]):
            if y1 == y0 or c == 0: continue
            if c == -1: details.append((x, y0, y1 - y0, col[:, y0:y1].T.tobytes()))
            else: fills.setdefault(c, []).append((x, y0, y1 - y0, b''))
    # a colour needs a section of its own (2 bytes): not worth it for a run or two that are very short
    for c in list(fills):
        if sum(3 * n for _, _, n, _ in fills[c]) <= 2:
            for x, y, n, _ in fills.pop(c): details.append((x, y, n, scr[:, y:y + n, x].T.tobytes()))
    join = []
    for d in sorted(details):
        if join and join[-1][0] == d[0] and join[-1][1] + join[-1][2] == d[1]: join[-1] = (d[0], join[-1][1], join[-1][2] + d[2], join[-1][3] + d[3])
        else: join.append(d)
    o = bytearray([W, H])
    for c, cells in sorted(fills.items()): o += bytes([c]) + steps(cells)(H)
    o += b'\xff' + steps(join)(H); back, e = pics.still(bytes(o), 0, prog); assert e == len(o) and (back == scr).all()
    return bytes(o)
def replace(d, new, prog):
    """file with some STILL items replaced ({number: planes}); same file size, all other items keep their bytes"""
    it = pics.items(d, prog); t = pics.table(d); at = {}; o = bytearray(2 * len(t))
    for k, (x, a) in enumerate(zip(it, t)):
        if a in at and k not in new: o[2 * k:2 * k + 2] = at[a].to_bytes(2, 'little'); continue
        end = x[2] if x[0] == 'still' else max(f[2] for f in x[2]); b = pack_still(new[k], prog) if k in new else d[a:end]
        old = pack_still(x[1], prog) if x[0] == 'still' and k not in new else None
        if old and len(old) < len(b): b = old
        at[a] = len(o); o[2 * k:2 * k + 2] = len(o).to_bytes(2, 'little'); o += b
    assert len(o) <= len(d), ('picture file too big', len(o), len(d)); o = bytes(o).ljust(len(d), b'\0')
    for k, (x, y) in enumerate(zip(it, pics.items(o, prog))):
        assert x[0] == y[0]
        if x[0] == 'still': assert (y[1] == new.get(k, x[1])).all()
        else: assert x[1] == y[1] and [f[1] for f in x[2]] == [f[1] for f in y[2]]
    return o
def day_map(b):
    """"n DAY-kanji" -> "DAY n" on a case map: background is a pattern of 8 x 4 dots, so moving the digit by 56 dots keeps it whole"""
    b = b.copy(); T, B = 8, 28; bg = np.tile(b[:, 36:40, 0:8], (1, 5, 7)); word = art('day_map')
    body = np.array([p.mean() > .5 for p in b[:, 14:22, 53:55]], bool); shade = np.array([p.mean() > .5 for p in b[:, 18:21, 71:73]], bool)
    digit = b[:, T:B, 16:48].copy(); b[:, T:B, 72:104] = digit; b[:, T:B, 16:72] = bg[:, :B - T]
    for dx, dy, col in ((2, 1, shade), (0, 0, body)):
        ys, xs = np.nonzero(word)
        for p in range(3): b[p, 12 + dy + ys, 21 + dx + xs] = col[p]
    return b
def headline(b, name, box, x):
    """box = (first line, last line + 1, first dot, last dot + 1): wiped to paper white; strokes green, outline magenta as in the original"""
    b = b.copy(); y0, y1, x0, x1 = box; a = art(name); b[:, y0:y1, x0:x1] = True; g = np.zeros(b.shape[1:], bool)
    y = y0 + (y1 - y0 - a.shape[0]) // 2; assert x > x0 and x + a.shape[1] < x1 and y > y0; g[y:y + a.shape[0], x:x + a.shape[1]] = a
    n = g.copy(); n[1:] |= g[:-1]; n[:-1] |= g[1:]; n[:, 1:] |= g[:, :-1]; n[:, :-1] |= g[:, 1:]
    b[2][n & ~g] = False; b[0][g] = False; b[1][g] = False
    return b
def constant(d, at, var, old, new):
    """script: 'byte variable = constant' at a known place gets another constant"""
    s = bytes([7, 0xe3, var, 0x40, 0xe3, old, 0x40]); assert d[at:at + 7] == s, hex(at); d[at + 5] = new
def apply(D):
    prog = D[1].program()
    def edit(n, s, i, f):
        d = D[n].read(s, i); D[n].write(s, i, replace(d, f([x[1] if x[0] == 'still' else None for x in pics.items(d, prog)]), prog))
    # top bar: the word now stands left of the number, so the number moves two characters to the right, with the area cleared for it
    def bar(it):
        b = bits(it[0]); b[:, 2:13, 304:338] = False; a = art('day_bar')
        for dx, col in ((1, (1, 0, 0)), (0, (1, 1, 1))):
            for p in range(3): v = b[p, 3:13, 285 + dx:285 + dx + a.shape[1]]; v[a] = col[p]
        return {0: pack(b)}
    edit(1, 0, 44, bar)
    for n, s, i, p in ((1, 0, 50, 0x355), (2, 0, 128, 0x8af), (2, 0, 145, 0x627), (2, 1, 71, 0x63c), (2, 1, 117, 0x166f)):
        for m, side in ((n, s),) + (((1, 1),) if s == 0 and n == 2 else ()):
            d = bytearray(D[m].read(side, i))
            if d[p:p + 3] != bytes([7, 0xe3, 0x70]): assert m == 1 and n == 2; continue      # disk 1 keeps other, unused copies
            constant(d, p, 0x70, 0x12, 0x14); f = p + 14
            if d[f] == 0xce: assert d[f + 1:f + 7] == bytes([0xe3, 0x24, 0x40, 0xe3, 4, 0x40]); d[f + 2] = 0x28
            D[m].write(side, i, bytes(d))
    d = bytearray(D[1].read(0, 60))                                              # "Residential" one character further left, like Downtown
    constant(d, 0x826, 0x70, 0x21, 0x20); D[1].write(0, 60, bytes(d))
    for i in range(108, 115): edit(2, 1, i, lambda it: {0: pack(day_map(bits(it[0])))})
    edit(2, 1, 115, lambda it: {0: pack(headline(bits(it[0]), 'vagrant', (12, 32, 238, 538), 241))})
    edit(2, 1, 116, lambda it: {0: pack(headline(bits(it[0]), 'k2', (40, 62, 86, 536), 88))})
    def warning(it):
        a = art('warning'); o = {}
        for k in range(13): b = np.zeros((3, 16, 32), bool); b[1] = a[:, 32 * k:32 * k + 32]; o[4 + k] = pack(b)
        return o
    edit(1, 1, 11, warning)
    a = art('hotdeal')                                                           # shop labels of Junk Town: blue on white, two tiles
    for i in (129, 130):
        d = bytearray(D[2].read(1, i)); done = 0
        for k, left in enumerate(LABEL):
            for v in range((len(d) - 256) // 48):
                o = 256 + 48 * v
                if hashlib.sha1(d[o:o + 48]).hexdigest()[:12] == left:
                    t = np.zeros((3, 8, 16), bool); t[:] = ~a[:, 16 * k:16 * k + 16]; t[0] = True; d[o:o + 48] = pack(t).tobytes(); done += 1
        assert done == 2, (i, done); D[2].write(1, i, bytes(d))
if __name__ == '__main__':
    import disk
    D = {n: disk.Disk(n) for n in (1, 2)}; prog = D[1].program()
    for n, s, i in ((1, 0, 44), (1, 1, 11), *((2, 1, k) for k in range(108, 117))):
        d = D[n].read(s, i); print(n, s, i, 'original', [x[2] - o for x, o in zip(pics.items(d, prog), pics.table(d)) if x[0] == 'still'],
                                   'packed here', [len(pack_still(x[1], prog)) for x in pics.items(d, prog) if x[0] == 'still'])
