"""Readable scenes: work/scenes.txt = every script file with its conditions, door links and texts; texts that follow each other
without a break are one paragraph with a number (P123), the unit of translation (tools/build.py puts the English in its first slot).
The script language: b[n] = byte, w[n] = word, f[n] = flag; b3 = chapter (0-6), b1 = person next to the player, w11 = position in the
street, b2c = character played, b5b = speaker (0 Priss, 1 Nene, 2 Linna, 3 Sylia). Commands: 01 goto, 02 call, 03 return, 04 if..goto, 05 if..call, 07/08 set,
06 add to, D3 = walk through a door (file, from-to position), D5 = run another file."""
import os, struct
import extract, game, script
OP = {0x18: '*', 0x19: '/', 0x20: '+', 0x21: '-', 0x28: '==', 0x29: '!=', 0x2a: '<', 0x2b: '>', 0x2c: '<=', 0x2d: '>=', 0x30: '&', 0x38: '|', 0x39: '^', 0x42: ')', 0x41: '('}
NAME = {'b(3)': 'CHAPTER', 'b(1)': 'person', 'b(2c)': 'PLAYED', 'w(11)': 'pos'}
def show(e):
    o = ''; i = 0
    while i < len(e):
        c = e[i]; i += 1
        if c == 0xe3: o += f'{e[i]:x}'; i += 1
        elif c == 0xe4: o += f'{e[i] | e[i + 1] << 8:x}'; i += 2
        elif c in (0xe0, 0xe1, 0xe2): o += 'fbw'[c - 0xe0] + '('
        else: o += OP.get(c, f'<{c:02x}>')
    for a, b in NAME.items(): o = o.replace(a, b)
    return o
def targets(d, seen): return {d[p + 1] | d[p + 2] << 8 for p, op in seen.items() if op in (1, 2)} | {struct.unpack('<H', d[q:q + 2])[0] for p, op in seen.items() if op in (4, 5) for q in (script.expr(d, p + 1)[1],)}
def paragraphs(d, texts, seen):
    """-> [[text position, ...], ...]: runs of texts with no other command and no jump target between them; a run also ends at a wait mark"""
    t = targets(d, seen); runs = []; last = None
    for p in sorted(texts):
        x, e = texts[p]
        if last is not None and p - 1 == last[1] and p - 1 not in t and not last[0].endswith(('<W>', '<K>')) and not x.startswith('<CLS>'): runs[-1].append(p)
        else: runs.append([p])
        last = (x, e)
    return runs
def everything():
    """-> (rows of (disk, side, file, data, texts, seen, runs), {tuple of Japanese slots: paragraph number})"""
    rows = []; ids = {}
    for n, s, i, d, t in extract.scripts():
        seen = script.walk(d)[1]; runs = paragraphs(d, t, seen); rows.append((n, s, i, d, t, seen, runs))
        for r in runs:
            k = tuple(t[p][0] for p in r)
            if any(k): ids.setdefault(k, len(ids) + 1)
    return rows, ids
def listing():
    rows, ids = everything(); done = set(); out = []
    for n, s, i, d, t, seen, runs in rows:
        out.append(f'\n===== FILE {i} (disk {n} side {s})'); tg = targets(d, seen); first = {r[0]: r for r in runs}
        for p in sorted(seen):
            op = seen[p]; q = p + 1
            if p in tg: out.append(f'{p:x}:')
            if op == 0xC0:
                if p + 1 in first:
                    k = tuple(t[x][0] for x in first[p + 1])
                    if k in ids and k != ('<CLS>',): out.append(f' P{ids[k]} ' + ('(as before)' if ids[k] in done else '|'.join(x.replace('　　　　', '') for x in k))); done.add(ids[k])
            elif op in (1, 2): out.append(f" {('goto', 'call')[op - 1]} {d[q] | d[q + 1] << 8:x}")
            elif op == 3: out.append(' ret')
            elif op in (4, 5): e, q = script.expr(d, q); out.append(f" if {show(e)} {('goto', 'call')[op - 4]} {d[q] | d[q + 1] << 8:x}")
            elif op in (7, 8, 6, 0xD3, 0xD5):
                a = []
                if op in (7, 8):
                    e, _ = script.expr(d, q); a = ['bw'[op - 7] + show(e), show(script.expr(d, _)[0])]
                    if a[0] in ('b5b',): out.append('  speaker ' + a[1])
                    elif a[0][0] == 'b' and int(a[0][1:], 16) < 0x40: out.append(f'  {a[0]}={a[1]}')
                else:
                    for _ in range(script.ARGS[op]): e, q = script.expr(d, q); a.append(show(e))
                    out.append({6: '  add ', 0xD3: '  DOOR ', 0xD5: '  RUN '}[op] + ' '.join(a))
    return out, ids
if __name__ == '__main__':
    out, ids = listing(); open(os.path.join(game.WORK, 'scenes.txt'), 'w', encoding='utf-8').write('\n'.join(out))
    print(len(ids), 'different paragraphs,', sum(map(len, out)), 'characters')
