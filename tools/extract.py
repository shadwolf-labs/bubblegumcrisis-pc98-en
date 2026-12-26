"""All dialogue -> work/script.tsv (disk, side, file, position, slot bytes, Japanese) and work/unique.tsv (Japanese, times used)."""
import collections, os
import disk, game, script
SCRIPT_MIN = 1
def scripts():
    """(disk, side, file, data, texts) for every file that is a script: decompiles cleanly and does something"""
    for n in (1, 2):
        D = disk.Disk(n)
        for s in (0, 1):
            for i in D.index(s):
                d = D.read(s, i); t, seen, bad = script.walk(d)
                if not bad and len(seen) > 15: yield n, s, i, d, t
if __name__ == '__main__':
    os.makedirs(game.WORK, exist_ok=True); rows = []; files = set(); u = collections.Counter()
    for n, s, i, d, t in scripts():
        files.add((n, s, i))
        for p, (x, e) in sorted(t.items()):
            if x: rows.append((n, s, i, p, e - p, x)); u[x] += 1
    for name, r in (('script.tsv', rows), ('unique.tsv', u.items())):
        open(os.path.join(game.WORK, name), 'w', encoding='utf-8').write('\n'.join('\t'.join(map(str, x)) for x in r) + '\n')
    print(len(files), 'script files,', len(rows), 'texts;', len(u), 'different ones,', sum(map(len, u)), 'characters with control marks')
    print('texts whose slot is too small for a bank reference (under 4 bytes):', sorted({r[5] for r in rows if r[4] < 4}))
