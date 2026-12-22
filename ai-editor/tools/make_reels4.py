#!/usr/bin/env python3
"""Reels 33-38: styles inspired by the user's reference clips (result-first serif titles, bold how-to hook,
fast showcase with caption pills, story-time pills, golden light sweep, dual split-screen).
Full-bleed photos with per-cut transitions, light sweep, vignette and film grain.

Usage: python3 make_reels4.py [slug ...]   -> ai-editor/final-results/
Only the shop's own photos are used; the reference videos are style inspiration only (not reused).
"""
import importlib.util, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('M', os.path.join(HERE, 'make_reels.py'))
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
W, H, FPS = 1080, 1920, 30
HANDLE = M.HANDLE
OUT = M.OUT_V
S = 1.5  # source oversize for zoompan


# ---------- sources ----------
def cover(im, size):
    return ImageOps.fit(im, size, Image.LANCZOS, centering=(0.5, 0.5))


def source(name, size, mode='auto'):
    if name.endswith('!'): name, mode = name[:-1], 'cover'
    im = M.load(name); w, h = size
    if mode == 'auto': mode = 'cover' if im.width / im.height <= 0.8 else 'fit'
    sw, sh = int(w * S), int(h * S)
    if mode == 'cover': return cover(im, (sw, sh))
    bg = cover(im, (sw, sh)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new('RGB', (sw, sh), (10, 10, 14)), 0.45)
    k = sw / im.width; fg = im.resize((sw, int(im.height * k)), Image.LANCZOS)
    bg.paste(fg, (0, (sh - fg.height) // 2)); return bg


# ---------- text layers ----------
def layer():
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))


def shadow_text(d, xy, txt, fnt, fill, stroke=0, anchor=None):
    x, y = xy
    d.text((x + 3, y + 4), txt, font=fnt, fill=(0, 0, 0, 140), stroke_width=stroke, stroke_fill=(0, 0, 0, 140), anchor=anchor)
    d.text((x, y), txt, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0, 200) if stroke else None, anchor=anchor)


def serif_title(txt, y=190, size=118):
    im = layer(); d = ImageDraw.Draw(im); f = M.font('serif_italic', size)
    if y > 1000:  # soft dark gradient so light photos keep the text readable
        band = layer(); bd = ImageDraw.Draw(band)
        for yy in range(620): bd.line((0, yy, W, yy), fill=(0, 0, 0, int(170 * yy / 620)))
        im.alpha_composite(band, (0, H - 620)); d = ImageDraw.Draw(im)
    shadow_text(d, (W / 2, y), txt, f, (255, 255, 255, 255), stroke=2, anchor='mt')
    return im


def pill(txt, y=1360, size=60, bg=(255, 255, 255, 245), fg=(25, 22, 30, 255), font='serif_bold', maxw=880, handle=True):
    im = layer(); d = ImageDraw.Draw(im); f = M.font(font, size)
    lines = M.wrap(d, txt, f, maxw).split('\n')
    lw = max(d.textlength(l, font=f) for l in lines); lh = size + 14
    pw, ph = lw + 90, lh * len(lines) + 46
    x0, y0 = (W - pw) / 2, y
    sh = layer(); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 10, x0 + pw, y0 + ph + 10), 34, fill=(0, 0, 0, 110))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), 34, fill=bg)
    for i, l in enumerate(lines):
        d.text((W / 2, y0 + 23 + i * lh), l, font=f, fill=fg, anchor='mt')
    if handle: add_handle(im)
    return im


def hook(lines, y=330, size=130, fill=(255, 255, 255, 255), accent=None):
    im = layer(); d = ImageDraw.Draw(im); f = M.font('sans_bold', size)
    for i, l in enumerate(lines):
        col = accent if (accent and i == len(lines) - 1) else fill
        shadow_text(d, (W / 2, y + i * (size + 22)), l, f, col, stroke=7, anchor='mt')
    add_handle(im); return im


def add_handle(im):
    d = ImageDraw.Draw(im); f = M.font('sans_bold', 38)
    d.text((W / 2 + 2, 1832), HANDLE, font=f, fill=(0, 0, 0, 150), anchor='mt')
    d.text((W / 2, 1830), HANDLE, font=f, fill=(255, 255, 255, 235), anchor='mt')


def end_layer(line1='Handmade in Phuket', line2='Message us to order'):
    im = layer(); band = layer(); bd = ImageDraw.Draw(band)
    for yy in range(520): bd.line((0, yy, W, yy), fill=(0, 0, 0, int(190 * yy / 520)))
    im.alpha_composite(band, (0, H - 520)); d = ImageDraw.Draw(im)
    shadow_text(d, (W / 2, 1480), line1, M.font('serif_italic', 96), (255, 255, 255, 255), anchor='mt')
    shadow_text(d, (W / 2, 1620), line2, M.font('sans_bold', 46), (255, 220, 160, 255), anchor='mt')
    add_handle(im); return im


def sweep_png(path):
    import math
    band = Image.new('RGBA', (520, H + 800), (0, 0, 0, 0)); px = band.load()
    for x in range(520):
        al = int(95 * max(0.0, math.sin(math.pi * x / 520)) ** 2)
        for y in range(H + 800): px[x, y] = (255, 244, 220, al)
    canvas = Image.new('RGBA', (1200, H + 800), (0, 0, 0, 0)); canvas.paste(band, (340, 0))
    canvas = canvas.rotate(-14, resample=Image.BICUBIC)
    canvas.crop((0, 400, 1200, 400 + H)).save(path)


# ---------- motion ----------
def zp(motion, F, size):
    w, h = size
    c = "x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2'"
    p = 'on/%d' % F
    e = '(1-cos(PI*%s))/2' % p
    if motion == 'in': z, pos = "1+0.14*%s" % p, c
    elif motion == 'out': z, pos = "1.16-0.14*%s" % p, c
    elif motion == 'left': z, pos = '1.16', "x='(iw-iw/zoom)*(1-%s)':y='(ih-ih/zoom)/2'" % p
    elif motion == 'right': z, pos = '1.16', "x='(iw-iw/zoom)*%s':y='(ih-ih/zoom)/2'" % p
    elif motion == 'up': z, pos = '1.16', "x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*(1-%s)'" % p
    elif motion == 'down': z, pos = '1.16', "x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*%s'" % p
    elif motion == 'pp':
        q1, q2 = '(%s/0.35)' % p, '((%s-0.7)/0.3)' % p
        z = ("if(lt(%s,0.35),2.4-1.35*(1-cos(PI*%s))/2,if(lt(%s,0.7),1.05+0.1*(%s-0.35)/0.35,1.15+2.1*(1-cos(PI*%s))/2))" % (p, q1, p, p, q2))
        pos = c
    else:  # ('focus', fx, fy, zend)
        _, fx, fy, ze = motion
        z, pos = "1+%.2f*%s" % (ze - 1, e), "x='(iw-iw/zoom)*%.2f':y='(ih-ih/zoom)*%.2f'" % (fx, fy)
    return "zoompan=z='%s':%s:d=%d:s=%dx%d:fps=%d" % (z, pos, F, w, h, FPS)


def make_clip(tmp, i, spec, length):
    """spec: dict(panels=[(name,size,motion)], layer=PIL|None, sweep=bool)"""
    F = int(length * FPS) + 1
    ins, fc, k = [], [], 0
    outs = []
    for n, (name, size, motion) in enumerate(spec['panels']):
        p = os.path.join(tmp, 'c%d_p%d.png' % (i, n)); source(name, size).save(p)
        ins += ['-loop', '1', '-framerate', str(FPS), '-i', p]
        fc.append('[%d:v]%s,format=yuv420p[p%d]' % (n, zp(motion, F, size), n)); outs.append('[p%d]' % n)
        k += 1
    if len(outs) > 1:
        fc.append('%svstack=inputs=%d[base]' % (''.join(outs), len(outs)))
    else:
        fc.append('%scopy[base]' % outs[0])
    last = '[base]'
    if spec.get('spin'):  # twist transition: rotate + zoom during the first/last D seconds
        D = spec['spin']
        expr = "-1.3*pow(max(0,1-t/%.2f),1.4)+1.3*pow(max(0,(t-%.2f)/%.2f),1.4)" % (D, length - D, D)
        fc.append("%ssplit[sa][sb];[sb]scale=iw*2.0:-2,rotate=a='%s':ow=iw:oh=ih:c=black,crop=1080:1920[sp];"
                  "[sa][sp]overlay=0:0:enable='lt(t,%.2f)+gt(t,%.2f)'[spn]" % (last, expr, D, length - D)); last = '[spn]'
    if spec.get('grade'):
        fc.append('%s%s[gr]' % (last, spec['grade'])); last = '[gr]'
    if spec.get('rack'):  # rack focus: starts blurred, sharpens
        d = spec['rack']
        fc.append('%ssplit[ra][rb];[rb]gblur=sigma=22[rbl];[ra][rbl]blend=all_expr=\'A*min(1,T/%.2f)+B*(1-min(1,T/%.2f))\'[rk]' % (last, d, d)); last = '[rk]'
    if spec.get('flicker'):
        fc.append("%seq=brightness='0.05*sin(t*23)+0.04*sin(t*9.7)+0.02*sin(t*41)':eval=frame[fl]" % last); last = '[fl]'
    if spec.get('layer') is not None:
        lp = os.path.join(tmp, 'c%d_l.png' % i); spec['layer'].save(lp)
        ins += ['-loop', '1', '-framerate', str(FPS), '-i', lp]
        st = spec.get('layer_at', 0.2)
        fc.append('[%d:v]format=rgba,fade=t=in:st=%.2f:d=0.35:alpha=1[lay]' % (k, st)); k += 1
        fc.append('%s[lay]overlay=0:0:format=auto[ov]' % last); last = '[ov]'
    if spec.get('divider'):
        fc.append('%sdrawbox=x=0:y=%d:w=1080:h=6:color=white@0.9:t=fill[dv]' % (last, H // 2 - 3)); last = '[dv]'
    if spec.get('sweep'):
        ins += ['-loop', '1', '-framerate', str(FPS), '-i', SWEEP]
        fc.append("%s[%d:v]overlay=x='-w+(1080+w)*min(1,t/%.2f)':y=0:format=auto[sw]" % (last, k, length * 0.9)); last = '[sw]'; k += 1
    v = os.path.join(tmp, 'c%d.mp4' % i)
    M.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', last, '-frames:v', str(F),
           '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', v])
    return v


SWEEP = os.path.join(tempfile.gettempdir(), 'sweep_r4.png')


def render(slug, num, clips, post=None):
    """clips: list of (spec, seconds, transition_after, T)"""
    if not os.path.exists(SWEEP): sweep_png(SWEEP)
    tmp = tempfile.mkdtemp(prefix='r4_'); files = []
    for i, (spec, dur, tr, T) in enumerate(clips):
        files.append(make_clip(tmp, i, spec, dur + (T if i < len(clips) - 1 else 0.2)))
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for f in files: cmd += ['-i', f]
    parts, last, off = [], '[0:v]', 0.0
    for i in range(1, len(files)):
        _, dur_prev, tr, T = clips[i - 1]
        off += dur_prev
        parts.append('%s[%d:v]xfade=transition=%s:duration=%.2f:offset=%.2f[x%d]' % (last, i, tr, T, off, i)); last = '[x%d]' % i
    parts.append('%s%s[fin]' % (last, post or 'unsharp=5:5:0.7,vignette=PI/6,noise=alls=5:allf=t,format=yuv420p'))
    outp = os.path.join(OUT, '%02d-%s-reel.mp4' % (num, slug))
    cmd += ['-filter_complex', ';'.join(parts), '-map', '[fin]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
            '-r', str(FPS), '-movflags', '+faststart', '-an', outp]
    M.run(cmd); print('reel', outp)


def P(name, motion='in', size=(W, H)):
    return [(name, size, motion)]


# ---------- reels ----------
def r33():  # result first, serif titles
    c = []
    c.append((dict(panels=P('g-coaster-sea-2', 'in'), layer=serif_title('The result')), 2.3, 'circleopen', 0.5))
    for nm, fx, fy in [('g-sea-wide-2', .2, .75), ('g-coaster-sea-3', .75, .3), ('g-tree', .5, .55)]:
        sp = dict(panels=P(nm, ('focus', fx, fy, 1.9)))
        if nm == 'g-sea-wide-2': sp['layer'] = serif_title('The details')
        c.append((sp, 1.3, 'zoomin' if nm != 'g-tree' else 'fadewhite', 0.35))
    c.append((dict(panels=P('g-wood-ocean-stand', 'out'), layer=serif_title('The piece')), 2.0, 'smoothleft', 0.5))
    c.append((dict(panels=P('g-sea-wide-3', 'in'), layer=end_layer(), sweep=True), 3.0, 'fade', 0.2))
    render('result-first-serif', 33, c)


def r34():  # how-to hook
    steps = [('g-coaster-hand', '1  Pick your colours', 'slideleft'), ('g-coaster-ink', '2  Pour the base layer', 'wipeup'),
             ('g-sea-wide', '3  Add the waves', 'pixelize'), ('g-coaster-sea-3', '4  Pop the bubbles', 'radial'),
             ('g-coaster-stone', '5  Let it cure', 'slideup'), ('g-coaster-sea', '6  Enjoy your coaster!', 'fade')]
    c = [(dict(panels=P('g-coaster-sea', ('focus', .5, .4, 1.5)), layer=hook(['HOW TO MAKE', 'AN OCEAN', 'COASTER'], 300, 108, accent=(150, 225, 255, 255)), layer_at=0.0), 2.4, 'wipeleft', 0.4)]
    motions = ['in', 'right', ('focus', .3, .6, 1.5), 'out', 'left', 'in']
    for (nm, t, tr), mo in zip(steps, motions):
        c.append((dict(panels=P(nm, mo), layer=pill(t, 1330, 62)), 1.8, tr, 0.4))
    c.append((dict(panels=P('g-sea-wide-3', 'in'), layer=end_layer('Save this for later', 'General tips: follow your own resin\'s instructions'), sweep=True), 2.6, 'fade', 0.2))
    render('how-to-ocean-coaster-hook', 34, c)


def r35():  # fast showcase
    items = [('g-coaster-sea', 'Coasters'), ('g-key-es', 'Keychains'), ('g-pen-blue', 'Pens'), ('g-bookmark', 'Bookmarks'),
             ('g-woodtray', 'Boards & trays'), ('g-gold-chess', 'Chess sets'), ('g-canvas', 'Wall art'), ('g-ruffle-bowl', 'Bowls'),
             ('g-hairpin', 'Hair pins'), ('g-round-pendant', 'Pendants')]
    trs = ['fadewhite', 'slideleft', 'fadewhite', 'wipeleft', 'fadewhite', 'slideright', 'fadewhite', 'circleopen', 'fadewhite']
    motions = ['in', 'out', 'right', 'in', 'left', 'out', 'in', 'up', 'down', 'in']
    c = [(dict(panels=P(items[0][0], 'in'), layer=hook(['RESIN CAN', 'BE ANYTHING'], 280, 120, accent=(255, 214, 150, 255)), layer_at=0.0), 1.9, 'fadewhite', 0.15)]
    for k, (nm, t) in enumerate(items[1:], 0):
        c.append((dict(panels=P(nm, motions[k]), layer=pill(t, 1400, 66), layer_at=0.05), 1.1, trs[k % len(trs)], 0.15 if 'white' in trs[k % len(trs)] else 0.3))
    c.append((dict(panels=P('g-coaster-sea-2', 'in'), layer=pill('Which is your favourite?\nTell us below', 1340, 62), sweep=True), 2.6, 'fade', 0.2))
    render('showcase-resin-can-be-anything', 35, c)


def r36():  # story-time pills
    st = [('g-coaster-ink', 'Slow mornings.'), ('g-pen-ink', 'Careful hands.'), ('g-coaster-hand', 'A little patience.'),
          ('g-tealight', 'Days to cure.'), ('g-night-coaster', 'Worth the wait.'), ('g-coaster-sea-3', 'Finally ready.')]
    trs = ['dissolve', 'fadeblack', 'smoothright', 'dissolve', 'fadewhite']
    motions = ['in', 'right', 'out', ('focus', .5, .5, 1.45), 'left', 'in']
    c = []
    for k, (nm, t) in enumerate(st):
        lay = pill(t, 300, 70) if k < len(st) - 1 else end_layer('Finally ready.', 'Handmade in Phuket')
        c.append((dict(panels=P(nm, motions[k]), layer=lay, sweep=(k % 2 == 0), layer_at=0.3), 2.3 if k < 5 else 3.0, trs[k % len(trs)] if k < 5 else 'fade', 0.7 if k < 5 else 0.2))
    render('story-time-pills', 36, c)


def r37():  # golden glow
    items = [('g-gold-chess', 'Gold'), ('g-copper', 'Copper'), ('g-hairpin', 'Shimmer'), ('g-night-round', 'Glow'), ('g-platter', 'Shine'), ('g-gold-chess-2', 'Gold')]
    trs = ['fadewhite', 'radial', 'smoothup', 'fadewhite', 'circlecrop']
    motions = ['in', 'right', 'out', ('focus', .6, .4, 1.5), 'left', 'in']
    c = []
    for k, (nm, t) in enumerate(items):
        lay = serif_title(t, 1500, 130) if k < len(items) - 1 else end_layer('Made to catch the light', 'Message us to order')
        c.append((dict(panels=P(nm, motions[k]), layer=lay, sweep=True, layer_at=0.25), 2.0 if k < 5 else 3.0, trs[k % len(trs)] if k < 5 else 'fade', 0.6 if k < 5 else 0.2))
    render('golden-glow', 37, c)


def r38():  # dual split-screen
    pairs = [(('g-coaster-sea', 'g-night-coaster'), 'Day & night'), (('g-key-es', 'g-key-k'), 'Initials'),
             (('g-paint1', 'g-paint3'), 'Colour play'), (('g-pinkboard', 'g-purple-plate'), 'Pink & purple'),
             (('g-tree', 'g-feather'), 'Nature')]
    trs = ['wipeup', 'slideleft', 'wipedown', 'smoothleft']
    HS = (W, H // 2)
    ma = [('right', 'left'), ('up', 'down'), ('in', 'out'), ('left', 'right'), ('down', 'up')]
    c = []
    for k, ((a, b), t) in enumerate(pairs):
        sp = dict(panels=[(a, HS, ma[k][0]), (b, HS, ma[k][1])], layer=pill(t, 880, 62, handle=True), divider=True, layer_at=0.1)
        c.append((sp, 2.1, trs[k % len(trs)], 0.5))
    c.append((dict(panels=P('g-sea-wide-2', 'in'), layer=end_layer('Two sides of handmade', 'Message us to order'), sweep=True), 2.8, 'fade', 0.2))
    render('dual-split-screen', 38, c)


ALL = {'33': r33, '34': r34, '35': r35, '36': r36, '37': r37, '38': r38}

if __name__ == '__main__':
    for k in (sys.argv[1:] or sorted(ALL)):
        ALL[k]()
