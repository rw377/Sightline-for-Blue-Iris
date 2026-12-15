import sys
from PIL import Image, ImageDraw
RAW = 'raw'; OUT = sys.argv[1]
BG, RIM, BEZ = (22, 26, 32), (58, 64, 74), (11, 13, 16)
def rounded_mask(size, r):
    m = Image.new('L', size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=r, fill=255); return m
def phones(names, out):
    W, H = 1922, 1340; c = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(c)
    for i, n in enumerate(names):
        x, y, pw, ph = 63 + i * 614, 63, 566, 1213
        d.rounded_rectangle([x, y, x + pw, y + ph], radius=66, fill=RIM)
        d.rounded_rectangle([x + 7, y + 7, x + pw - 7, y + ph - 7], radius=60, fill=BEZ)
        sw, sh = pw - 30, ph - 30
        im = Image.open(f'{RAW}/{n}.png').convert('RGB')
        im = im.resize((sw, round(im.height * sw / im.width)), Image.LANCZOS)
        if im.height > sh: im = im.crop((0, 0, sw, sh))
        scr = Image.new('RGB', (sw, sh), BEZ); scr.paste(im, (0, 0))
        c.paste(scr, (x + 15, y + 15), rounded_mask((sw, sh), 52))
    c.save(f'{OUT}/{out}.png', optimize=True)
def desk(name, out):
    im = Image.open(f'{RAW}/{name}.png').convert('RGB').resize((1600, 1000), Image.LANCZOS); im.save(f'{OUT}/{out}.png', optimize=True)
phones(['p-live', 'p-alerts', 'p-player'], 'hero')
phones(['p-alerts-xl', 'p-more', 'p-clips'], 'features')
phones(['p-settings', 'p-settings2', 'p-about'], 'settings')
for n, o in (('d-live', 'desktop-live'), ('d-player', 'desktop-player'), ('d-group', 'desktop-group'), ('d-alerts', 'desktop-alerts'), ('d-popup', 'desktop-popup'), ('d-automax', 'desktop-automax')): desk(n, o)
