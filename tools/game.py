import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DISKS = [os.path.join(ROOT, 'DISK', f'Bubblegum_Crisis_{n}.d88') for n in (1, 2)]     # originals: never written
SHA1 = ['a05c3f1c2eed25e53a7515cf6fdef759d6d1b880', '0ecd62301fb6104062e9304b2dcc1483e663ee5d']
WORK = os.path.join(ROOT, 'work')
FONT = os.path.join(ROOT, 'np2', 'font.bmp')
