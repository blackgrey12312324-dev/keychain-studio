#!/usr/bin/env python3
"""Reels 50-55: bright, true-colour reels grouped by PRODUCT, using the least-used photos
(keychains, pens/bookmarks, abstract art, boards/bowls, rounds, hidden gems) with mixed
transitions (twist, whip, match cut, zoom-through). No dark grading.
Usage: python3 make_reels7.py [50 ...]"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('R4', os.path.join(HERE, 'make_reels4.py'))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
P = R.P
POST = 'unsharp=5:5:0.6,vignette=PI/7,noise=alls=3:allf=t,format=yuv420p'
TRUE = 'eq=contrast=1.04:saturation=1.1'


def v(name, motion, label=None, **kw):
    d = dict(panels=P(name, motion), grade=TRUE)
    if label: d['layer'] = R.pill(label, 1400, 64); d['layer_at'] = 0.1
    d.update(kw); return d


def build(slug, num, title, items, end, accent=(255, 214, 150, 255)):
    """items: (photo, motion, label, transition_after, T, extra)"""
    c = []
    for k, (nm, mo, lab, tr, T, ex) in enumerate(items):
        sp = v(nm, mo, lab, **ex)
        if k == 0:
            sp['layer'] = R.hook(title, 300, 118 if max(map(len, title)) <= 12 else 92, accent=accent); sp['layer_at'] = 0.0
        c.append((sp, 1.7 if k else 2.2, tr, T))
    c.append((v('g-sea-wide-3', 'in', layer=R.end_layer(*end), sweep=True), 2.6, 'fade', 0.2))
    R.render(slug, num, c, POST)


TW = dict(spin=0.45)


def r50():  # keychains & charms: twist
    it = [('g-key-es-3', 'in', None, 'fade', .45, TW), ('g-key-a-star', 'out', 'Letter keychains', 'fade', .45, TW),
          ('g-key-w', 'in', 'Pick your initial', 'fade', .45, TW), ('g-key-k', 'out', None, 'fade', .45, TW),
          ('g-key-tail', 'in', 'Charms too', 'fade', .45, TW), ('g-key-e', 'out', 'Tassels, stars, shells', 'fade', .45, TW),
          ('g-key-es-2', 'in', None, 'fade', .4, TW), ('g-tail-2', 'out', 'Every one is different', 'fade', .4, TW)]
    build('keychains-and-charms', 50, ['LITTLE THINGS', 'BIG PERSONALITY'], it, ('Your initial, your colours', 'Message us to order'))


def r51():  # pens, bookmarks, hairpin: whip
    it = [('g-pen-red', 'left', None, 'hblur', .3, {}), ('g-pen', 'right', 'Pens with real flowers', 'hblur', .3, {}),
          ('g-purple-pen', 'left', 'Pens you can write with', 'hblur', .3, {}), ('g-pen-ink', 'right', None, 'hblur', .3, {}),
          ('g-mosaic-bookmark', 'left', 'Mosaic bookmarks', 'hblur', .3, {}), ('g-bookmark', 'right', 'Made for readers', 'hblur', .3, {}),
          ('g-hairpin', 'left', 'Hair pins', 'hblur', .3, {})]
    build('pens-bookmarks-pins', 51, ['WRITE IT.', 'READ IT.', 'WEAR IT.'], it, ('Small gifts, big smiles', 'Message us to order'), (150, 225, 255, 255))


def r52():  # abstract art: flash + colour
    it = [('abs-green', 'in', None, 'fadewhite', .25, {}), ('g-paint2', 'out', 'Abstract resin art', 'fadewhite', .25, {}),
          ('abs-copper', 'left', None, 'fadewhite', .25, {}), ('g-paint4', 'in', 'Colour you can feel', 'fadewhite', .25, {}),
          ('g-paint1', 'out', None, 'fadewhite', .25, {}), ('g-paint3', 'in', 'Touches of gold', 'fadewhite', .25, {}),
          ('g-feather-canvas', 'up', None, 'fadewhite', .25, {}), ('g-collage', 'in', 'One of a kind', 'fadewhite', .25, {})]
    build('colour-explosion-art', 52, ['COLOUR', 'EXPLOSION'], it, ('Art for your wall', 'Message us to order'), (255, 190, 220, 255))


def r53():  # boards, trays, bowls: zoom-through
    it = [('g-paddle', 'pp', None, 'fade', .3, {}), ('g-woodtray-2', 'pp', 'Serving boards', 'fade', .3, {}),
          ('g-lychee-bowl', 'pp', 'Bowls', 'fade', .3, {}), ('g-ruffle-bowl', 'pp', None, 'fade', .3, {}),
          ('g-nuts-dish', 'pp', 'Dishes for snacks', 'fade', .3, {}), ('g-pinkboard-3', 'pp', 'Boards with a view', 'fade', .3, {}),
          ('g-tree-2', 'pp', None, 'fade', .3, {})]
    build('boards-bowls-dishes', 53, ['SET THE', 'TABLE'], it, ('Handmade for your home', 'Message us to order'))


def r54():  # rounds: match cut
    it = [('g-saeed', ('focus', .5, .5, 1.05), 'Custom names', 'fade', .05, {}), ('g-coaster-stone', ('focus', .5, .5, 1.15), None, 'fade', .05, {}),
          ('g-plum', ('focus', .5, .5, 1.1), 'Round and round', 'fade', .05, {}), ('g-round-pendant', ('focus', .5, .5, 1.5), None, 'fade', .05, {}),
          ('g-coaster-hand', ('focus', .5, .5, 1.3), 'Coasters', 'fade', .05, {}), ('g-purple-plate', ('focus', .5, .5, 1.05), None, 'fade', .05, {}),
          ('g-coaster-ink', ('focus', .5, .5, 1.5), 'Every pour is unique', 'fade', .05, {})]
    build('rounds-match-cut', 54, ['ROUND', 'AND ROUND'], it, ('Round and round', 'Message us to order'))


def r55():  # hidden gems mix: all transitions
    it = [('g-tail', 'in', None, 'fade', .45, TW), ('g-domino', 'out', 'Domino game', 'hblur', .3, {}),
          ('g-chess-sand', 'in', 'Chess sets', 'fadewhite', .25, {}), ('g-birthday-canvas', 'left', 'Birthday gifts', 'hblur', .3, {}),
          ('g-feather', 'in', None, 'fade', .45, TW), ('g-woodtray-2', 'pp', 'Boards', 'fade', .3, {}),
          ('lamp', 'out', 'Glow lamp', 'fadewhite', .25, {}), ('g-beach-lounger', 'in', 'Beach in a frame', 'fade', .4, {}),
          ('g-tree-3', 'up', 'Autumn tree', 'hblur', .3, {})]
    build('hidden-gems-mix', 55, ['MORE THAN', 'COASTERS'], it, ('So many ways to use resin', 'Message us to order'))


ALL = {'50': r50, '51': r51, '52': r52, '53': r53, '54': r54, '55': r55}
if __name__ == '__main__':
    for k in (sys.argv[1:] or sorted(ALL)): ALL[k]()
