#!/usr/bin/env python3
"""Reels 45-49: creative transitions, inspired by the user's third batch of references
('5 simple transitions' tutorial, macro fly-through, whip / twist / match cut).
Own photos only. Usage: python3 make_reels6.py [45 ...]"""
import importlib.util, os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('R4', os.path.join(HERE, 'make_reels4.py'))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
M, W, H, P = R.M, R.W, R.H, R.P
POST = 'unsharp=5:5:0.6,vignette=PI/4,noise=alls=5:allf=t,format=yuv420p'


def label(n, name, small=None):
    im = R.layer(); d = ImageDraw.Draw(im)
    d.text((W / 2, 150), 'Transition #%d' % n, font=M.font('sans_bold', 44), fill=(255, 255, 255, 230), anchor='mt', stroke_width=3, stroke_fill=(0, 0, 0, 170))
    f = M.font('sans_bold', 124)
    R.shadow_text(d, (W / 2, 215), name, f, (255, 255, 255, 255), stroke=7, anchor='mt')
    R.add_handle(im); return im


def v(name, motion, **kw):
    d = dict(panels=P(name, motion)); d.update(kw); return d


def r45():
    pairs = [(('g-coaster-sea-2', 'g-sea-wide-2'), 'the Twist'), (('g-key-es', 'g-gold-chess'), 'the Whip'),
             (('g-round', 'g-night-round'), 'Match Cut'), (('g-tealight', 'g-purple-plate'), 'Zoom Through'),
             (('g-pinkboard-2', 'g-canvas'), 'the Flash')]
    c = [(v('g-coaster-sea-2', 'in', layer=R.hook(['5 SIMPLE', 'TRANSITIONS', 'for your next reel'], 330, 118, accent=(255, 214, 150, 255)), layer_at=0.0), 2.2, 'fade', 0.3)]
    for k, ((a, b), nm) in enumerate(pairs, 1):
        lay = label(k, nm)
        if nm == 'the Twist': A, B, tr, T = dict(spin=0.5), dict(spin=0.5), 'fade', 0.5
        elif nm == 'the Whip': A, B, tr, T = {}, {}, 'hblur', 0.3
        elif nm == 'Match Cut': A, B, tr, T = {}, {}, 'fade', 0.05
        elif nm == 'Zoom Through': A, B, tr, T = {}, {}, 'fade', 0.3
        else: A, B, tr, T = {}, {}, 'fadewhite', 0.25
        mo = 'pp' if nm == 'Zoom Through' else (('focus', .5, .5, 1.12) if nm == 'Match Cut' else 'in')
        mo2 = mo if nm != 'the Whip' else 'left'
        c.append((v(a, mo, layer=lay, layer_at=0.0, **A), 1.8, tr, T))
        c.append((v(b, mo2, layer=lay, layer_at=0.0, **B), 1.8, 'fadeblack' if k < 5 else 'fade', 0.35 if k < 5 else 0.2))
    c.append((v('g-sea-wide-3', 'in', layer=R.end_layer('Which one is your favourite?', 'Follow @resincraftcode'), sweep=True), 2.8, 'fade', 0.2))
    R.render('5-simple-transitions', 45, c, POST)


def seq_reel(slug, num, items, tr, T, dur, title, motions=None, extra=None, end=('Handmade in Phuket', 'Message us to order')):
    c = []
    for k, nm in enumerate(items):
        mo = motions[k % len(motions)] if motions else 'in'
        sp = v(nm, mo, **(extra or {}))
        if k == 0: sp['layer'] = title; sp['layer_at'] = 0.0
        c.append((sp, dur, tr, T))
    c.append((v('g-sea-wide-3', 'in', layer=R.end_layer(*end), sweep=True), 2.6, 'fade', 0.2))
    R.render(slug, num, c, POST)


def r46():
    seq_reel('twist-transitions', 46, ['g-coaster-sea-2', 'g-key-es', 'g-gold-chess', 'g-canvas', 'g-pinkboard-2', 'g-night-round', 'g-tree-3'],
             'fade', 0.5, 1.7, R.hook(['THE TWIST'], 300, 150, accent=(255, 214, 150, 255)), ['in', 'out'], extra=dict(spin=0.5))


def r47():
    seq_reel('whip-transitions', 47, ['g-sea-wide-2', 'g-key-es', 'g-gold-chess', 'g-coaster-sea-3', 'g-platter', 'g-pinkboard-2', 'g-canvas'],
             'hblur', 0.3, 1.4, R.hook(['THE WHIP'], 300, 150, accent=(150, 225, 255, 255)), ['left', 'right'])


def r48():
    c = []
    items = [('g-round', 1.1), ('g-purple-plate', 1.0), ('g-plum', 1.05), ('g-night-round', 1.05), ('g-coaster-ink', 1.5), ('g-night-coaster', 1.3), ('g-round-pendant', 1.5)]
    for k, (nm, z) in enumerate(items):
        sp = v(nm, ('focus', .5, .5, z))
        if k == 0: sp['layer'] = R.hook(['MATCH CUT'], 300, 140, accent=(255, 214, 150, 255)); sp['layer_at'] = 0.0
        c.append((sp, 1.0, 'fade', 0.05))
    c.append((v('g-coaster-sea-2', 'in', layer=R.end_layer('Round and round', 'Message us to order'), sweep=True), 2.6, 'fade', 0.2))
    R.render('match-cut-circles', 48, c, POST)


def r49():
    seq_reel('zoom-through', 49, ['g-tealight', 'g-round', 'g-coaster-sea-2', 'g-night-round', 'g-purple-plate', 'g-coaster-ink'],
             'fade', 0.3, 1.9, R.hook(['ZOOM', 'THROUGH'], 300, 150, accent=(150, 225, 255, 255)), ['pp'])


ALL = {'45': r45, '46': r46, '47': r47, '48': r48, '49': r49}
if __name__ == '__main__':
    for k in (sys.argv[1:] or sorted(ALL)): ALL[k]()
