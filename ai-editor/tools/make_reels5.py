#!/usr/bin/env python3
"""Reels 39-44: dark, moody, cinematic edits inspired by the user's second batch of reference clips
(low-key light, extreme macro detail cuts, rack focus, flicker, condensed title cards, fast beat cuts).
Uses only the shop's own photos. Usage: python3 make_reels5.py [39 ...]"""
import importlib.util, os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('R4', os.path.join(HERE, 'make_reels4.py'))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
M, W, H = R.M, R.W, R.H
P = R.P

POST = 'unsharp=5:5:0.6,vignette=PI/3.8,noise=alls=7:allf=t,format=yuv420p'
DARK = 'eq=contrast=1.22:brightness=-0.04:saturation=1.12'
COLD = DARK + ',colorbalance=bs=.10:rs=-.06'
WARM = 'eq=contrast=1.18:brightness=-0.03:saturation=1.1,colorbalance=rs=.10:bs=-.10'
SMOKE = 'eq=contrast=1.4:brightness=-0.25'


def cond_title(lines, y=760, size=190, sub=None, color=(235, 235, 235, 255), tracking=10):
    im = R.layer(); d = ImageDraw.Draw(im)
    f = M.font('sans_bold', size)
    for i, l in enumerate(lines):
        tw = int(sum(d.textlength(c, font=f) + tracking for c in l))
        t = Image.new('RGBA', (tw + 20, size + 60), (0, 0, 0, 0)); td = ImageDraw.Draw(t); x = 10
        for c in l:
            td.text((x, 0), c, font=f, fill=color); x += td.textlength(c, font=f) + tracking
        t = t.resize((int(t.width * 0.66), t.height))  # condense
        im.alpha_composite(t, ((W - t.width) // 2, y + i * (size + 10)))
    if sub:
        d.text((W / 2, y + len(lines) * (size + 10) + 40), sub, font=M.font('sans', 40), fill=(200, 200, 200, 235), anchor='mt')
    R.add_handle(im); return im


def card(lines, sub=None, y=760, size=190):
    return dict(panels=P('swirl-gray!', 'in'), layer=cond_title(lines, y, size, sub), grade=SMOKE, layer_at=0.05)


def v(name, motion, grade=DARK, **kw):
    d = dict(panels=P(name, motion), grade=grade); d.update(kw); return d


def r39():
    c = [(v('g-night-round', 'out', COLD, rack=1.0), 2.4, 'fadeblack', 0.35)]
    for nm, fx, fy, z in [('g-sea-wide-2', .3, .7, 2.0), ('g-coaster-sea-3', .7, .35, 2.1), ('g-canvas', .5, .6, 1.9), ('g-night-coaster', .5, .5, 1.6)]:
        c.append((v(nm, ('focus', fx, fy, z), COLD), 1.0, 'fade', 0.12))
    c.append((card(['RESINCRAFT'], 'HANDMADE IN PHUKET', 800, 170), 1.8, 'fadeblack', 0.4))
    c.append((v('g-sea-wide-3', 'in', COLD, rack=1.2, layer=R.end_layer('Poured by hand', 'Message us to order')), 3.0, 'fade', 0.2))
    R.render('night-pour', 39, c, POST)


def r40():
    c = [(v('g-gold-chess', 'in', WARM, rack=1.0, flicker=True), 2.4, 'fadeblack', 0.35)]
    for nm, fx, fy, z in [('g-gold-chess-2', .3, .4, 2.4), ('g-gold-chess-2', .7, .6, 2.4), ('g-gold-chess', .5, .3, 2.7), ('g-platter', .5, .5, 1.7)]:
        c.append((v(nm, ('focus', fx, fy, z), WARM, flicker=True), 1.1, 'fade', 0.12))
    c.append((card(['GOLD', 'HOUR'], 'POURED BY HAND', 640, 230), 1.9, 'fadeblack', 0.4))
    c.append((v('g-gold-chess-2', 'out', WARM, rack=1.2, flicker=True, layer=R.end_layer('Made to catch the light', 'Message us to order')), 3.0, 'fade', 0.2))
    R.render('gold-hour', 40, c, POST)


def r41():
    seq = [('g-tealight', 'in'), ('lamp', 'out'), ('g-night-coaster', ('focus', .5, .5, 1.5)), ('g-night-round', 'in'), ('g-tealight', ('focus', .5, .55, 1.9))]
    c = []
    for k, (nm, mo) in enumerate(seq):
        c.append((v(nm, mo, WARM, flicker=True, rack=0.9 if k % 2 == 0 else None) if k % 2 == 0 else v(nm, mo, WARM, flicker=True), 2.2, 'fadeblack' if k % 2 else 'dissolve', 0.6))
    c.append((card(['LIGHT', 'IT UP'], '@resincraftcode', 700, 220), 1.8, 'fadeblack', 0.4))
    c.append((v('g-tealight', 'out', WARM, flicker=True, rack=1.0, layer=R.end_layer('Handmade in Phuket', 'Message us to order')), 3.0, 'fade', 0.2))
    R.render('candle-glow', 41, c, POST)


def r42():
    seq = [('g-pinkboard-2', ('focus', .3, .3, 1.7)), ('canvas-sea', ('focus', .6, .5, 1.6)), ('g-coaster-sea-2', ('focus', .4, .6, 1.8)),
           ('g-sea-wide', ('focus', .5, .5, 1.6)), ('abs-purple', ('focus', .6, .4, 1.7))]
    c = []
    for k, (nm, mo) in enumerate(seq):
        c.append((v(nm, mo, DARK, rack=1.1), 2.4, 'dissolve', 0.7))
    c.append((v('g-sea-wide-3', 'in', DARK, rack=1.0, layer=R.end_layer('Slow, careful, handmade', 'Message us to order')), 3.2, 'fade', 0.2))
    R.render('macro-slow', 42, c, POST)


def r43():
    seq = [('g-coaster-sea-2', 'in'), ('g-key-es', ('focus', .5, .45, 2.0)), ('g-gold-chess', 'in'), ('g-sea-wide-2', 'left'), ('g-night-round', 'out'),
           ('g-pinkboard-2', 'right'), ('g-canvas', ('focus', .4, .6, 1.8)), ('g-platter', 'in'), ('g-tree-3', 'up'), ('g-coaster-hand', ('focus', .5, .5, 1.8)),
           ('abs-plum', 'in'), ('g-wood-ocean-stand', 'out'), ('g-tail', 'down'), ('g-round', 'in')]
    trs = ['slideleft', 'fade', 'wipeleft', 'fade', 'slideright', 'fadewhite', 'fade', 'slideup', 'fade', 'wiperight', 'fade', 'slidedown', 'fadewhite']
    c = []
    for k, (nm, mo) in enumerate(seq):
        tr = trs[k % len(trs)]
        c.append((v(nm, mo, DARK if k % 3 else COLD), 0.62, tr, 0.12 if tr in ('fade', 'fadewhite') else 0.18))
    c.append((card(['HANDMADE'], 'RESIN ART · PHUKET', 800, 190), 1.7, 'fadeblack', 0.4))
    c.append((v('g-sea-wide-3', 'in', COLD, rack=1.0, layer=R.end_layer('Resincraftcode', 'Message us to order')), 2.8, 'fade', 0.2))
    R.render('fast-beat-edit', 43, c, POST)


def r44():
    words = ['POUR', 'CURE', 'SHINE', 'GIVE']
    clips_ = [('g-coaster-ink', ('focus', .5, .5, 1.7)), ('g-tealight', ('focus', .5, .55, 1.8)), ('g-gold-chess-2', ('focus', .4, .45, 2.2)), ('g-key-es', ('focus', .5, .45, 1.9))]
    c = []
    for w, (nm, mo) in zip(words, clips_):
        c.append((card([w + '.'], None, 800, 260), 0.9, 'fade', 0.12))
        c.append((v(nm, mo, DARK, rack=0.7), 1.5, 'fade', 0.12))
    c.append((card(['RESINCRAFT'], 'HANDMADE IN PHUKET', 800, 170), 1.8, 'fadeblack', 0.4))
    c.append((v('g-coaster-sea-2', 'in', COLD, rack=1.0, layer=R.end_layer('Made with care', 'Message us to order')), 3.0, 'fade', 0.2))
    R.render('pour-cure-shine-give', 44, c, POST)


ALL = {'39': r39, '40': r40, '41': r41, '42': r42, '43': r43, '44': r44}
if __name__ == '__main__':
    for k in (sys.argv[1:] or sorted(ALL)): ALL[k]()
