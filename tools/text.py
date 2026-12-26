"""The game's text code <-> readable text.
10-62 hiragana, 63-B8 katakana, B9-D2 first half of a kanji (Shift-JIS lead byte 81-9A), D3-E4 signs.
Control: 0C clear window, 0D new line, 01 wait for a key (then clears), 02 a waiting mark, any other byte below 10 = end.
Markup used in the .tsv files: <CLS> / <K> <W>. English lines (ours) are stored as E5 ascii E5, see english.asm."""
import re, struct
SIGNS = '、。．・？！゛々（）《》「」『』　ー'
CTRL = {0x0c: '<CLS>', 0x0d: '/', 1: '<K>', 2: '<W>'}
def decode(d, i):
    """string at i -> (text, position after its end mark, number of characters, bad codes)"""
    o = ''; n = bad = 0
    while i < len(d):
        c = d[i]; i += 1
        if c < 0x10:
            if c not in CTRL: return o, i, n, bad
            o += CTRL[c]; continue
        if c < 0x63: w = struct.pack('>H', 0x828f + c)
        elif c < 0xb9: w = struct.pack('>H', 0x82dd + c)
        elif c < 0xd3: w = bytes([c - 0x38]) + d[i:i + 1]; i += 1
        elif c < 0xe5: o += SIGNS[c - 0xd3]; n += 1; continue
        else: bad += 1; o += f'[{c:02x}]'; continue
        try: o += w.decode('cp932')
        except UnicodeDecodeError: o += '\ufffd'; bad += 1
        n += 1
    return o, i, n, bad + 1
def english(s):
    out = b''
    for p in re.split(r'(<CLS>|<K>|<W>|/)', s):
        if p in CTRL.values(): out += bytes([next(k for k, v in CTRL.items() if v == p)])
        elif p: out += b'\xe5' + p.encode('ascii') + b'\xe5'
    return out + b'\0'
