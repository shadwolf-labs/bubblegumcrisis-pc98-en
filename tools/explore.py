"""Plays the English game by itself on all cores and keeps every state it has not seen before: python -X utf8 tools/explore.py SECONDS [fresh]
Results in work/explore/: archive.pkl (game states, how each was reached), pages.json (every different screen of text), report on the console."""
import collections, json, multiprocessing as mp, os, pickle, random, sys, time
import game, play
FAST = True; TOUR = float(os.environ.get('TOUR', .6)); FRONT = float(os.environ.get('FRONT', .65))      # FRONT = share of the work spent on the newest part of the story
OUT = os.path.join(game.WORK, 'explore'); TEMP = {0x00, 0x64, 0x77, 0x7d}    # flags the street engine uses for itself
COUNT = (4, 5, 7, 0xf, 0x14, 0x1f, 0x34, 0x35, 0x36)   # counters the story depends on (talked twice, places visited)
def story(g):
    f = bytearray(g.flags())
    for t in TEMP: f[t >> 3] &= ~(1 << (t & 7))
    return (g.b(3), g.b(0), g.b(0x2c), bytes(f).hex(), bytes(g.b(c) for c in COUNT).hex())
def cell(g):
    k = g.stop; return (k, g.files.get(0xd000), g.files.get(0xe000) if k == 'S' else g.at[1] if k else None) + story(g)
def moves(g):
    """the walking rules of the street engine (script file 39): f(x, row, direction) -> (x, row, does it trigger something)"""
    m = g.peek(0xea00, 0x1600); lo, hi = (1, 397) if g.street() else (g.w(0x10), g.w(0x10) + 0x25)
    def T(x, r): return m[(x + 1 + r * 400) % 0x1600]
    def hit(t): return t < 4 or 0x19 < t < 0x66
    def solid(t): return (t > 0x19) + (t > 0xf5)
    def f(x, r, d):
        if d in 'LR':
            q = x + (1 if d == 'R' else -1)
            if not lo <= q <= hi: return x, r, False
            t = T(q, r)
            if hit(t): return x, r, True
            if solid(t) == 2: return x, r, False
            if solid(t):
                if r > 0 and not solid(T(q, r - 1)): r -= 1
                elif not solid(T(q, r + 1)): r += 1
                else: return x, r, False
            x = q
        else:
            q = r + (1 if d == 'D' else -1)
            if d == 'D' and r >= 13: return x, r, False
            t = T(x, q)
            if hit(t): return x, r, True
            if solid(t) or d == 'U' and r == 0: return x, r, False
            r = q
        t = T(x, r); return x, r, hit(t) or 3 < t < 12 or r == 13
    return f
def routes(g):
    """{(x, row): way there} for every place that can be reached without triggering anything, and the triggers: {(x, row, direction): way}"""
    f = moves(g); p = (g.pos(), g.b(0x74)); way = {p: ''}; todo = collections.deque([p]); ev = {}
    while todo:
        p = todo.popleft()
        for d in 'LRUD':
            x, r, e = f(*p, d)
            if e: ev.setdefault((*p, d), way[p] + d)
            elif (x, r) not in way: way[x, r] = way[p] + d; todo.append((x, r))
    return way, ev
def triggers(g):
    """one representative (x, row, direction) for each run of neighbouring triggers"""
    ev = sorted(routes(g)[1], key=lambda e: (e[2], e[1], e[0])); o = []; run = []
    for e in ev + [None]:
        if run and (e is None or e[1:] != run[-1][1:] or e[0] != run[-1][0] + 1 or len(run) > 30): o.append(run[len(run) // 2]); run = []
        run.append(e)
    return o
def actions(g):
    k = g.stop
    if k == 'N': return [('n', i) for i in ((0, 1, 2, 3) if g.at[1] == 0xd123 else range(10))]      # office menu: saving and loading are tested elsewhere
    if k == 'S':
        lo, hi = (0, 399) if g.street() else (g.w(0x10), g.w(0x10) + 38)
        return [('go', *e) for e in triggers(g)] + [('talk', i) for i, p in enumerate(g.people()) if lo <= p[0] <= hi] + [('passer', 0), ('esc', 0)]
    return [('any', i) for i in range(12)]
class Run:
    def __init__(s): s.g = play.new(); s.boot(); s.g.cheat = True; s.pages = {}; s.texts = set()
    def boot(s): g = s.g; g.keys((9, 6)); g.go(900); g.keys()           # past the intro; also loads the English text bank
    def page(s):
        g = s.g; new = [t for t in g.shown if t[0]]; g.shown = []
        fresh = [t for t in new if t not in s.texts]; s.texts.update(new)
        if new:
            t = '\n'.join(g.shot()); 
            if t not in s.pages: s.pages[t] = (g.files.get(0xd000), g.files.get(0xe000), g.b(3), g.b(0), g.b(0x2c), [list(map(str, x)) for x in fresh])
    def settle(s):
        """turn pages until the game wants a decision"""
        for _ in range(400):
            s.page()
            if s.g.stop not in ('W', 'K'): return
            s.g.space()
    def walk(s, goal):
        """goal = (x, row) or (x, row, direction): walk there and, for a trigger, into it"""
        g = s.g; area = g.files.get(0xe000)
        for _ in range(12):
            if g.stop != 'S' or g.files.get(0xe000) != area: return False
            way, ev = routes(g); path = ev.get(goal) if len(goal) == 3 else way.get(goal)
            if path is None: return False
            n = len(path) - len(path.lstrip(path[0])) if path else 0
            if FAST and n > 16 and path[0] in 'LR' and g.b(0x74) == 12:
                q = g.pos(); g.jump(q + (n - 1 if path[0] == 'R' else 1 - n))
                if g.stop != 'S': return False
                if g.pos() != q: continue
            f = moves(g); p = (g.pos(), g.b(0x74)); ok = True
            for i, d in enumerate(path):
                x, r, e = f(*p, d); g.hold(dict(L=g.LEFT, R=g.RIGHT, U=g.UP, D=g.DOWN)[d]); p = (g.pos(), g.b(0x74))
                if g.stop != 'S' or g.files.get(0xe000) != area or e: return len(goal) == 3
                if p != (x, r): ok = False; break
            if ok: return True
        return False
    def act(s, a):
        g = s.g; k, v = a[:2]
        if k == 'n': g.number(v)
        elif k == 'any': g.keys((9, 6) if v == 10 else (9, 7) if v == 11 else (0, v) if v < 8 else (1, v - 8)); g.go(60); g.keys(); g.go(60) if not g.stop else 0
        elif k == 'go': s.walk(tuple(a[1:]))
        elif k == 'talk':
            q = g.people()
            if v < len(q):
                way = routes(g)[0]; near = [p for p in way if abs(p[0] - q[v][0]) <= 1 and 0 <= p[1] - 1 - q[v][1] <= 6]
                if near and s.walk(min(near, key=lambda p: len(way[p]))):
                    for _ in range(3):                                          # many people say something else the second time
                        a = g.files.get(0xe000), g.pos(); g.hold([])      # the game notes the new position one step late
                        if g.stop == 'S': g.hold(g.TALK); s.settle()
                        if g.stop != 'S' or a != (g.files.get(0xe000), g.pos()): break
        elif k == 'esc': g.hold([(9, 7)])
        elif k == 'passer':
            for i in range(250):
                if g.stop != 'S': break
                p, x = g.pos(), g.w(0)
                if g.b(0x46) and abs(p - x) <= 2:
                    g.hold(g.TALK); break
                g.hold([] if not g.b(0x46) else g.RIGHT if x > p else g.LEFT)
        s.settle()
def policy(A, target, rnd):
    """the way to an area from every place, learned from the moves made so far: {place: action}"""
    back = collections.defaultdict(list)
    for (p, a), q in A['ways'].items():
        if p != q and rnd.random() > .1: back[q].append((p, a))
    way = {}; todo = collections.deque([target]); seen = {target}
    while todo:
        q = todo.popleft(); rnd.shuffle(back[q])
        for p, a in back[q]:
            if p not in seen: seen.add(p); way[p] = a; todo.append(p)
    return way
R = None
def task(a):
    global R
    if R is None: R = Run()
    z, tried, seed, steps, tour = a; rnd = random.Random(seed); g = R.g; R.pages = {}; R.texts = set(); out = []; did = []; ways = []; err = None
    if z is None:
        R.g = g = play.new(); R.boot(); R.settle()
    else: g.restore(z)
    try:
        c = cell(g)
        if z is None: out.append((c, g.snap(), None, None))
        def do(act):
            nonlocal c
            did.append((c, act)); R.act(act); c2 = cell(g); ways.append((c[:3], act, c2[:3]))
            if c2 != c: out.append((c2, g.snap(), c, act))
            c = c2
        if tour:                                                                # go to one area, talk to everybody there
            for i in range(30):
                if c[:3] == tour[0] or c[:3] not in tour[1]: break
                do(tour[1][c[:3]])
            if c[:3] == tour[0]:
                for v in range(len(g.people())):
                    for _ in range(2):
                        if c[:3] == tour[0] and v < len(g.people()): do(('talk', v))
            steps = 3
        for i in range(steps):
            acts = actions(g); free = [x for x in acts if x not in tried.get(c, ())] if i == 0 and not tour else acts
            do(rnd.choice(free or acts))
    except play.Stuck as e: err = (str(e), c, did[-1:])
    except Exception as e: err = (repr(e), c, did[-1:])
    return out, did, R.pages, R.texts, err, ways
def main(seconds, fresh=False):
    os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, 'archive.pkl')
    A = {} if fresh or not os.path.exists(p) else pickle.load(open(p, 'rb'))
    A.setdefault('order', {}); A.setdefault('cells', {}); A.setdefault('pages', {}); A.setdefault('texts', set()); A.setdefault('tried', {}); A.setdefault('visits', collections.Counter()); A.setdefault('err', collections.Counter()); A.setdefault('gain', collections.Counter())
    if 'ways' not in A: A['ways'] = {(v[1][:3], v[2]): c[:3] for c, v in A['cells'].items() if v[1]}
    A.setdefault('tours', collections.Counter()); end = time.time() + seconds; last = saved = time.time(); n = 0
    with mp.Pool(12) as pool:
        jobs = []; seed = random.randrange(1 << 30)
        def start():
            nonlocal seed; seed += 1; z = None; t = {}; tour = None
            if A['cells']:
                hi = max(k[4] for k in A['cells']); new_ = set(sorted(A['order'], key=lambda q: (q[0], A['order'][q]))[-6:])
                pool_ = [k for k in A['cells'] if (k[4], *k[6:]) in new_] if random.random() < FRONT else list(A['cells'])
                ks = random.sample(pool_, min(60, len(pool_)))
                c = max(ks, key=lambda k: random.random() * (1 + (k[0] == 'S')) * (1 + A['gain'][k]) / (1 + A['visits'][k]) ** 1.2 * (3 if k[4] >= hi - 1 else 1))
                z = A['cells'][c][0]; A['visits'][c] += 1; t = {c: A['tried'].get(c, set())}
                if random.random() < TOUR:
                    ks = sorted(A['order'], key=lambda q: (q[0], A['order'][q]))[-6:]; areas = {q for q in A['ways'].values() if q[0] == 'S'}
                    from_ = {}
                    for k in A['cells']:
                        if (k[4], *k[6:]) in ks and k[0] in ('S', 'N') and k[5] < 4: from_.setdefault(((k[4], *k[6:]), k[5]), []).append(k)
                    if from_ and areas:
                        w, q = min(((w, q) for w in from_ for q in areas), key=lambda e: (A['tours'][e] - .8 * (ks.index(e[0][0]) / len(ks)), random.random()))
                        A['tours'][w, q] += 1; c = random.choice(from_[w]); z = A['cells'][c][0]; t = {}; tour = (q, policy(A, q, random))
            jobs.append(pool.apply_async(task, ((z, t, seed, 1 if z is None else 6, tour),)))
        start()
        while jobs:
            for j in [j for j in jobs if j.ready()]:
                jobs.remove(j); out, did, pages, texts, err, ways = j.get(); n += 1; new = texts - A['texts']
                for c, a in did: A['tried'].setdefault(c, set()).add(a)
                for c, z, par, act in out:
                    if c not in A['cells']: A['cells'][c] = (z, par, act)
                    A['order'].setdefault((c[4], *c[6:]), len(A['order']))
                    if new: A['gain'][c] += 1
                A['texts'] |= texts
                for p_, a_, q_ in ways: A['ways'][p_, a_] = q_
                for t, v in pages.items(): A['pages'].setdefault(t, v)
                if err: A['err'][str(err)[:300]] += 1
            if time.time() < end and A['cells'] or n == 0 and not jobs:
                while len(jobs) < 16: start()
            time.sleep(.004)
            if time.time() - saved > 60: saved = time.time(); save(A, p)
            if time.time() - last > 15: last = time.time(); print(f"{seconds - end + last:.0f}s runs {n} states {len(A['cells'])} texts {len(A['texts'])} pages {len(A['pages'])} step {max(k[4] for k in A['cells']) if A['cells'] else 0}", flush=True)
    save(A, p); print('errors', A['err'].most_common(5)); return A
def save(A, p):
    pickle.dump(A, open(p + '.new', 'wb')); os.replace(p + '.new', p); json.dump([[t, *map(str, v)] for t, v in A['pages'].items()], open(os.path.join(OUT, 'pages.json'), 'w', encoding='utf-8'), ensure_ascii=False)
if __name__ == '__main__': main(float(sys.argv[1]), 'fresh' in sys.argv)
