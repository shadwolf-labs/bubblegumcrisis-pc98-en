"""text/*.txt (paragraph number | English) -> the English for every text slot, wrapped and checked against its window.
How the text files are read:
  /  new line     <W>  wait for a key, then a fresh page     #  comment
  Long lines are wrapped. A speech that starts with a name (Sylia: "...) gets its other lines indented by 4; so does a line or page starting with +
  A line that starts with blanks (indented by hand) keeps that indent when it is wrapped.
  <CLS>, <W>, <K> and new lines at the very start and end are copied from the Japanese and must not be written.
  A line starting with = is taken exactly as written, control marks included."""
import glob, os, re
import extract, game, scenes, script
MARK = r'(?:<CLS>|<W>|<K>|/)'
KEEP = re.compile(r'(?:<CLS>|<W>|<K>|/|　|[０-９])*')          # nothing to translate: marks, blanks, single digits
def load(files=None):
    en = {}
    for f in files or sorted(glob.glob(os.path.join(game.ROOT, 'text', '[0-9]_*.txt'))):
        for l in open(f, encoding='utf-8'):
            l = l.rstrip('\r\n')
            if not l or l.startswith('#'): continue
            n, _, e = l.partition('|'); assert int(n) not in en, ('twice', n); assert e.isascii(), ('not plain letters', l); en[int(n)] = e
    return en
def windows(rows, ids):
    """{paragraph number: (columns, lines)}, the smallest of all places where it is printed (window variables 6c-6f, cursor 70)"""
    out = {}
    for n, s, i, d, t, seen, runs in rows:
        first = {r[0]: r for r in runs}; v = {'6e': 31, '6f': 7, '70': 0}
        for p in sorted(seen):
            if seen[p] == 7:
                e, q = script.expr(d, p + 1); k = scenes.show(e); x = scenes.show(script.expr(d, q)[0])
                if k in v and re.fullmatch('[0-9a-f]+', x): v[k] = int(x, 16)
                if k == '6e': v['70'] = 0
            elif seen[p] == 0xC0 and p + 1 in first:
                k = ids.get(tuple(t[x][0] for x in first[p + 1]))
                w = (2 * (v['6e'] - (v['70'] if v['6e'] == 40 else 0)), v['6f'], v['6e'] == 40)     # 40 wide = placed freely: never wrapped
                if k: out[k] = min(out.get(k, w), w)
    for k in range(1150, 1161): out[k] = (54, 7, False)          # printed by a shared routine in either of two windows
    for k in (473, 481, 488, 492): out[k] = (52, 1, True)          # hospital: the cursor is set by a routine, column 14
    return out
ARTICLES = {1145, 1148}                                      # newspaper: only the first line of a paragraph is indented
def wrap(e, width, article=False):
    pages = []
    for page in e.split('<W>'):
        o = []; ind = 4 if page.startswith('+') else 0; page = page.lstrip('+')
        for k, l in enumerate(page.split('/')):
            hang = 4 if ind or re.match(r'[A-Z][a-z]+: "', l) else 1 if l.startswith('"') else 0
            if k == 0 and ind: l = ' ' * 4 + l
            elif ind and k: l = ' ' * 4 + l.lstrip()
            lead = re.match(' *', l)[0]; cur = lead
            if lead and not article: hang = len(lead)
            for w in re.findall(r'\S+ *', l[len(lead):]):
                if len((cur + w).rstrip()) > width and cur.strip(): o.append(cur.rstrip()); cur = ' ' * hang
                cur += w
            o.append(cur.rstrip())
        pages.append('/'.join(o))
    return '<W>'.join(pages)
def slots(files=None):
    """-> ({tuple of Japanese slots: [English per slot, None = leave the Japanese]}, problems)"""
    rows, ids = scenes.everything(); en = load(files); win = windows(rows, ids); out = {}; bad = []
    for k, n in ids.items():
        jp = ''.join(k)
        if n not in en:
            if not KEEP.fullmatch(jp): bad.append(f'P{n} not translated: {jp[:40]}')
            continue
        e = en[n]; w, h, free = win[n]; at = next(j for j, x in enumerate(k) if not re.fullmatch('(<CLS>)?', x) or len(k) == 1)
        if e.startswith('='): e = e[1:]
        else:
            body = ''.join(k[at:]); pre = re.match(f'{MARK}*', body)[0]; post = re.search(f'(?:/[/　]*(?=<))?{MARK}*$', body)[0].replace('　', '  ')      # blanks before the key mark place it
            e = pre + (e if free else wrap(e, w - 2 if w > 50 else w, n in ARTICLES)) + post
        for page in re.split('<CLS>|<W>|<K>', e):
            ls = page.split('/')
            if max(map(len, ls)) > w: bad.append(f'P{n} wider than {w}: {max(ls, key=len)}')
            if len(ls) > h and h < 20 and len(ls) > max(p.count('/') + 1 for p in re.split('<CLS>|<W>|<K>', jp)): bad.append(f'P{n}: {len(ls)} lines, window has {h}')
        out[k] = [None] * at + [e] + [''] * (len(k) - at - 1)
    bad += [f'P{n} does not exist' for n in set(en) - set(ids.values())]
    return out, bad
if __name__ == '__main__':
    out, bad = slots(); print(len(out), 'paragraphs translated'); print('\n'.join(bad) or 'no problems')
