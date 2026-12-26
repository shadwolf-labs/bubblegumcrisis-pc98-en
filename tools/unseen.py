"""Which texts the explorer has not seen on screen yet: python -X utf8 tools/unseen.py [FILE]   (counts per script file, or the paragraphs of one file)"""
import os, pickle, sys
import english, game, scenes
def main(only=None):
    A = pickle.load(open(os.path.join(game.WORK, 'explore', 'archive.pkl'), 'rb')); rows, ids = scenes.everything(); en = english.load(); tot = done = 0; seen = {}
    for f, p in A['texts']: seen.setdefault(f, set()).add(p)
    for n, s, i, d, t, vis, runs in rows:
        f = (n - 1, i); miss = []; al = 0
        for r in runs:
            k = ids.get(tuple(t[x][0] for x in r))
            if k is None or k not in en: continue
            al += 1; ok = any(x in seen.get(f, ()) for x in r)
            if not ok: miss.append((k, hex(r[0] - 1)))
        tot += al; done += al - len(miss)
        if only is None and miss: print(f'file {i}: {len(miss)} of {al} not seen:', ' '.join('P%d' % k for k, _ in miss[:14]))
        if only == i:
            for k, a in miss: print(f'P{k} at {a}: {en[k][:150]}')
    print(f'{done} of {tot} places with text seen')
if __name__ == '__main__': main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
