"""The game's disks. No file system: the boot sector loads the program from tracks 110-113, everything else goes through an index.
Each PC-98 disk holds two PC-88 disks ("sides"): side 0 starts at track 2, side 1 at track 60.
Index of a side = 256 entries of 3 bytes (a, b, sectors) at a=4Fh, b=0Eh; first sector of a file = 16*a + b - 1, counted
from the side's first track, 26 sectors of 256 bytes a track. Tracks are numbered cylinder*2 + head."""
import hashlib, struct
import game

class Disk:
    def __init__(self, n, raw=None):
        self.n = n; self.raw = bytearray(raw or open(game.DISKS[n - 1], 'rb').read())
        if raw is None: assert hashlib.sha1(self.raw).hexdigest() == game.SHA1[n - 1], 'not the expected disk image'
        self.pos = {}
        for t, o in enumerate(struct.unpack('<164I', self.raw[0x20:0x20 + 656])):
            if not o or o >= len(self.raw): continue
            for _ in range(struct.unpack('<H', self.raw[o + 4:o + 6])[0]):
                ln = struct.unpack('<H', self.raw[o + 14:o + 16])[0]
                self.pos[t, self.raw[o + 2]] = (o + 16, ln); o += 16 + ln
    def get(self, t, r): o, n = self.pos[t, r]; return bytes(self.raw[o:o + n])
    def put(self, t, r, b): o, n = self.pos[t, r]; assert len(b) == n; self.raw[o:o + n] = b
    def track(self, t): return b''.join(self.get(t, r) for r in range(1, 27))
    @staticmethod
    def where(side, lin): return lin // 26 + 2 + 58 * side, lin % 26 + 1
    def index(self, side):
        t = b''.join(self.get(*self.where(side, 16 * 0x4f + 0xe - 1 + k)) for k in range(3)); d = {}
        for i in range(256):
            a, b, c = t[i * 3:i * 3 + 3]
            if c and a < 0x50 and 1 <= b <= 16: d[i] = (16 * a + b - 1, c)
        return d
    def read(self, side, i):
        l, c = self.index(side)[i]; return b''.join(self.get(*self.where(side, l + k)) for k in range(c))
    def write(self, side, i, data):
        l, c = self.index(side)[i]; assert len(data) == c * 256
        for k in range(c): self.put(*self.where(side, l + k), data[k * 256:k * 256 + 256])
    def program(self): return b''.join(self.track(t) for t in range(110, 114))
    def put_program(self, b):
        assert len(b) == 4 * 6656
        for k in range(104): self.put(110 + k // 26, k % 26 + 1, b[k * 256:k * 256 + 256])
    def free_tracks(self): return [t for t in range(115, 154) if set(self.track(t)) == {0x40}]
