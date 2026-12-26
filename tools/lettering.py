"""Draws the English lettering for the pictures -> art/*.png (black = empty, white = ink; one dot = one PC-98 dot, 640 x 200 screen, so
everything looks flattened). Only needed again if the wording changes; uses fonts of Windows. build.py needs only art/*.png."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import game
ART = os.path.join(game.ROOT, 'art')
def ink(text, font, size, w, h, spread=0, limit=110, stretch=1.0):
    """text in at most w x h dots; spread = extra dots between letters"""
    f = ImageFont.truetype(font, size * 4); im = Image.new('L', (w * 24, size * 8)); d = ImageDraw.Draw(im); x = 8
    for c in text: d.text((x, size * 2), c, font=f, fill=255); x += f.getlength(c) + spread * 4
    b = im.getbbox(); im = im.crop(b); W = min(w, round(im.width / 4 * stretch)); H = round(im.height / 8)
    assert W <= w and H <= h, (text, W, H, w, h)
    return np.asarray(im.resize((W, H), Image.BOX)) > limit
def save(name, a): Image.fromarray(np.where(a, 255, 0).astype(np.uint8)).convert('1').save(os.path.join(ART, name + '.png'))
if __name__ == '__main__':
    save('vagrant', ink('Another Old Man Dies Alone', 'trebucbd.ttf', 33, 294, 15, 5, 115, .62))
    save('k2', ink('What Is K2, Ruler of the Underworld?', 'trebucbd.ttf', 33, 444, 15, 5, 115, .70))
    # warning: 13 cells of 32 dots, three letters in each
    a = np.zeros((16, 13 * 32), bool)
    for first, t in ((0, 'DISTRICT 13 - BLOCK B'), (8, 'BOOMER SIGHTED')):
        for k, c in enumerate(t):
            if c == ' ': continue
            g = ink(c, 'consola.ttf', 36, 10, 14, 0, 90, .56); x = first * 32 + k // 3 * 32 + (0, 11, 22)[k % 3]; y = 13 - g.shape[0] if c != '-' else 7
            a[y:y + g.shape[0], x + (10 - g.shape[1]) // 2:][:, :g.shape[1]] |= g
    save('warning', a)
    D = ['1111110 0111110 1100011', '1100011 1100011 1100011', '1100011 1100011 1100011', '1100011 1100011 0110110', '1100011 1111111 0011100',
         '1100011 1100011 0001100', '1100011 1100011 0001100', '1100011 1100011 0001100', '1100011 1100011 0001100', '1111110 1100011 0001100']
    save('day_bar', np.array([[c == '1' for c in '000'.join(r.split())] for r in D]))
    B = ['111111111100', '111111111110', '111100011111', '111100001111', '111100001111', '111100001111', '111100001111', '111100001111',
         '111100001111', '111100001111', '111100011111', '111111111110', '111111111100']
    A = ['000111111000', '001111111100', '011110011110', '111100001111', '111100001111', '111100001111', '111111111111', '111111111111',
         '111100001111', '111100001111', '111100001111', '111100001111', '111100001111']
    Y = ['111100001111', '111100001111', '111100001111', '111100001111', '011110011110', '001111111100', '000111111000', '000011110000',
         '000011110000', '000011110000', '000011110000', '000011110000', '000011110000']
    save('day_map', np.array([[c == '1' for c in '00000'.join(r)] for r in zip(B, A, Y)]))
    # price labels: two tiles of 16 x 8, side by side or one above the other
    F = dict(H='101 101 101 111 101 101', O='111 101 101 101 101 111', T='111 010 010 010 010 010', D='110 101 101 101 101 110', E='111 100 110 100 100 111',
             A='010 101 101 111 101 101', L='100 100 100 100 100 111')
    t = np.zeros((8, 32), bool)
    for w, x in (('HOT', 2), ('DEAL', 16)):
        for c in w:
            for y, r in enumerate(F[c].split()):
                for i, v in enumerate(r): t[y + 1, x + i] |= v == '1'
            x += 4
    save('hotdeal', t)
    print({f: Image.open(os.path.join(ART, f)).size for f in sorted(os.listdir(ART))})
