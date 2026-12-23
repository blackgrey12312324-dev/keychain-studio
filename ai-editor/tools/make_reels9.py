#!/usr/bin/env python3
"""Reels 61-65: v2 of the process reels. NEW text style (tilted colour "tape" strips in Inter ExtraBold that
slide in) and dynamic camera: eased zoom-ins / zoom-outs on every shot plus speed ramps (slow -> fast -> slow).
Usage: python3 make_reels9.py [61 62 ...]"""
import importlib.util, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('R8', os.path.join(HERE, 'make_reels8.py'))
R8 = importlib.util.module_from_spec(spec); spec.loader.exec_module(R8)
R = R8.R
W, H, FPS = R.W, R.H, R.FPS
OUT = R.OUT; C = R8.C; CLIPS = R8.CLIPS
T = 0.3
POST = 'unsharp=5:5:0.5,eq=contrast=1.03:saturation=1.08,format=yuv420p'
INTER = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
CORAL, SUN, WHITE, TEAL, INK = (255, 92, 84), (255, 214, 10), (255, 255, 255), (0, 170, 170), (28, 24, 34)


# ---------------- text: tilted colour tape strips ----------------
def tape(txt, y, size=72, bg=CORAL, fg=WHITE, angle=-3, cx=W / 2, maxw=960):
    txt = txt.upper()
    while True:
        f = ImageFont.truetype(INTER, size)
        tw = ImageDraw.Draw(Image.new('L', (4, 4))).textlength(txt, font=f)
        if tw + 80 <= maxw or size < 30: break
        size -= 4
    pw, ph = int(tw + 80), int(size * 1.45)
    st = Image.new('RGBA', (pw + 40, ph + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
    sh = Image.new('RGBA', st.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((26, 30, 26 + pw, 30 + ph), 14, fill=(0, 0, 0, 120))
    st.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(st); d.rounded_rectangle((20, 20, 20 + pw, 20 + ph), 14, fill=bg + (255,))
    d.text((20 + pw / 2, 20 + ph / 2 + 2), txt, font=f, fill=fg + (255,), anchor='mm')
    st = st.rotate(angle, expand=True, resample=Image.BICUBIC)
    im = R.layer(); im.alpha_composite(st, (int(cx - st.width / 2), int(y - st.height / 2))); return im


def handle_layer():
    im = R.layer(); R.add_handle(im); return im


def hook_layers(lines, y=330, size=104):
    cols = [(CORAL, WHITE), (SUN, INK), (WHITE, INK), (TEAL, WHITE)]
    out = []
    for i, l in enumerate(lines):
        bg, fg = cols[i % len(cols)]
        out.append((tape(l, y + i * (size * 1.5), size, bg, fg, (-3, 2, -2)[i % 3], cx=W / 2 + (-30, 30, -10)[i % 3]), 0.1 + 0.2 * i))
    return out


def label_layers(txt, k=0):
    bg, fg = [(WHITE, INK), (SUN, INK), (TEAL, WHITE), (CORAL, WHITE)][k % 4]
    return [(tape(txt, 1420, 66, bg, fg, -2 if k % 2 else 2), 0.3)]


def end_layers(line):
    return [(tape(line, 1240, 60, SUN, INK, -2), 0.2), (tape('Handmade in Phuket', 1400, 78, CORAL, WHITE, 2), 0.5),
            (tape('Message us to order', 1550, 56, WHITE, INK, -1.5), 0.8)]


# ---------------- camera: eased zoom + speed ramps ----------------
def piece(tmp, name, src, kind, ss, srcdur, speed, z0, z1, fx=0.5, fy=0.5, cx=0.5):
    """one shot piece -> mp4 (1080x1920); out duration = srcdur / speed"""
    out = srcdur / speed; N = int(round(out * FPS)); o = os.path.join(tmp, name + '.mp4')
    ez = "(on/%d)*(on/%d)*(3-2*on/%d)" % (N, N, N)
    zp = ("zoompan=z='%.3f+(%.3f-%.3f)*%s':x='(iw-iw/zoom)*%.2f':y='(ih-ih/zoom)*%.2f':d=%d:s=%dx%d:fps=30"
          % (z0, z1, z0, ez, fx, fy, 1 if kind == 'v' else N, W, H))
    if kind == 'v':
        slow = 'minterpolate=fps=30:mi_mode=blend,' if speed < 0.9 else ''
        vf = ('setpts=PTS/%.3f,%sfps=30,scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880:(iw-1620)*%.2f:(ih-2880)/2,%s,'
              'format=yuv420p' % (speed, slow, cx, zp))
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', '%.3f' % (srcdur + 0.4), '-i', src]
    else:
        im = R.source(src, (W, H)); p = os.path.join(tmp, name + '.png'); im.save(p)
        vf = zp + ',format=yuv420p'; cmd = ['ffmpeg', '-v', 'error', '-y', '-i', p]
    cmd += ['-vf', vf, '-frames:v', str(N), '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-an', o]
    R8.run(cmd); return o, out


def V(key, *pieces, text=None, cx=0.5):
    """pieces: (ss, srcdur, speed, z0, z1[, fx, fy])"""
    return dict(src=os.path.join(CLIPS, C[key] + '.mov'), kind='v', pieces=pieces, text=text or [], cx=cx)


def Ph(name, out, z0, z1, fx=0.5, fy=0.5, text=None):
    return dict(src=name, kind='p', pieces=[(0, out, 1.0, z0, z1, fx, fy)], text=text or [], cx=0.5)


def build_seg(tmp, i, s, tail):
    files, total = [], 0.0
    for k, pc in enumerate(s['pieces']):
        ss, sd, sp, z0, z1 = pc[:5]; fx, fy = (pc[5], pc[6]) if len(pc) > 5 else (0.5, 0.5)
        f, o = piece(tmp, 's%02d_%d' % (i, k), s['src'], s['kind'], ss, sd, sp, z0, z1, fx, fy, s['cx']); files.append(f); total += o
    # extra tail so xfade has material; hold last frame
    lst = os.path.join(tmp, 'c%02d.txt' % i); open(lst, 'w').write(''.join("file '%s'\n" % f for f in files))
    base = os.path.join(tmp, 'b%02d.mp4' % i)
    R8.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-vf', 'tpad=stop_mode=clone:stop_duration=%.2f' % tail, '-c:v', 'libx264',
            '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-r', '30', '-an', base])
    layers = [(handle_layer(), 0.0)] + s['text']
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', base]; fc = []; last = '[0:v]'
    for k, (im, t0) in enumerate(layers):
        p = os.path.join(tmp, 'l%02d_%d.png' % (i, k)); im.save(p)
        cmd += ['-loop', '1', '-framerate', '30', '-t', '%.2f' % (total + tail), '-i', p]
        if k == 0:
            fc.append('%s[1:v]overlay=0:0:format=auto[a0]' % last)
        else:
            fc.append("[a%d][%d:v]overlay=x='-pow(1-min(1,max(0,(t-%.2f)/0.3)),2)*1300':y=0:format=auto[a%d]" % (k - 1, k + 1, t0, k))
        last = '[a%d]' % k
    o = os.path.join(tmp, 'f%02d.mp4' % i)
    cmd += ['-filter_complex', ';'.join(fc), '-map', last, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-r', '30', '-an', o]
    R8.run(cmd); return o, total


def render(slug, num, items):
    """items: (segment, transition_after)"""
    tmp = tempfile.mkdtemp(prefix='r9_'); files, durs = [], []
    for i, (s, tr) in enumerate(items):
        f, d = build_seg(tmp, i, s, T + 0.2 if i < len(items) - 1 else 0.2); files.append(f); durs.append(d)
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for f in files: cmd += ['-i', f]
    parts, last, off = [], '[0:v]', 0.0
    for i in range(1, len(files)):
        off += durs[i - 1]
        parts.append('%s[%d:v]xfade=transition=%s:duration=%.2f:offset=%.2f[x%d]' % (last, i, items[i - 1][1], T, off - T * 0 - 0.0, i)); last = '[x%d]' % i
    parts.append('%s%s[fin]' % (last, POST))
    raw = os.path.join(tmp, 'raw.mp4')
    cmd += ['-filter_complex', ';'.join(parts), '-map', '[fin]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-r', '30', '-an', raw]
    R8.run(cmd)
    outp = os.path.join(OUT, '%02d-%s-reel.mp4' % (num, slug))
    R8.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-maxrate', '6M', '-bufsize', '12M',
            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', outp])
    print('reel', outp)


def end(line):
    return Ph('g-sea-wide-3', 2.8, 1.3, 1.0, 0.5, 0.5, end_layers(line))


# ---------------- reels ----------------
def r61():  # ocean board process
    render('ocean-board-process-v2', 61, [
        (V('board', (0, 1.6, 0.8, 1.0, 1.3, .5, .4), (1.6, 4.5, 3.0, 1.3, 1.0), (6.1, 2.0, 1.0, 1.0, 1.2, .5, .6),
           text=hook_layers(['WATCH IT', 'BECOME', 'A BEACH'], 330, 108)), 'slideleft'),
        (V('tray', (0.5, 3.0, 3.0, 1.0, 1.3, .3, .5), (3.5, 2.0, 0.8, 1.3, 1.55, .35, .5), (5.5, 8.0, 4.0, 1.55, 1.0, .5, .5),
           text=label_layers('Pour the waves', 0), cx=0.4), 'circleopen'),
        (Ph('g-woodtray', 1.8, 1.0, 1.3, .5, .6, label_layers('Ocean trays', 1)), 'zoomin'),
        (Ph('g-wood-ocean-stand', 1.8, 1.4, 1.0, .4, .5, label_layers('Boards with a view', 2)), 'fadewhite'),
        (Ph('g-platter', 1.6, 1.0, 1.25, .6, .4, label_layers('Serving boards', 3)), 'fade'),
        (end('Every wave is different'), 'fade')])


def r62():  # coasters + canvas
    render('coasters-and-canvas-v2', 62, [
        (V('coaster', (0, 2.0, 0.8, 1.0, 1.3, .5, .3), (2.0, 12.0, 4.0, 1.3, 1.0), (14.0, 3.0, 1.5, 1.0, 1.25, .5, .5),
           text=hook_layers(['ONE POUR', 'AT A TIME'], 330, 116)), 'wipeleft'),
        (Ph('g-coaster-sea-2', 1.7, 1.0, 1.3, .5, .5, label_layers('Ocean coasters', 1)), 'slideright'),
        (Ph('g-night-coaster', 1.7, 1.4, 1.0, .5, .5, label_layers('Every pour is unique', 2)), 'fade'),
        (V('canvas', (0, 3.0, 1.0, 1.0, 1.2, .5, .5), (3.0, 9.0, 3.0, 1.2, 1.0), (12.4, 2.6, 1.0, 1.0, 1.3, .5, .4),
           text=label_layers('Tiny beach in resin', 3)), 'smoothleft'),
        (Ph('canvas-beach', 1.7, 1.0, 1.3, .4, .5, label_layers('Beach canvas', 0)), 'circleopen'),
        (Ph('g-canvas', 1.7, 1.3, 1.0, .5, .5, label_layers('Made to hang', 1)), 'fade'),
        (end('Little pieces of the sea'), 'fade')])


def r63():  # tiny pours
    render('tiny-pours-v2', 63, [
        (V('pen', (0, 1.5, 0.6, 1.0, 1.35, .5, .3), (1.5, 6.0, 3.0, 1.35, 1.0), (7.5, 2.5, 1.0, 1.0, 1.2, .5, .5),
           text=hook_layers(['MADE', 'BY HAND'], 330, 136)), 'slideleft'),
        (Ph('g-pen-blue', 1.6, 1.35, 1.0, .5, .5, label_layers('Pens you can write with', 1)), 'zoomin'),
        (V('pendant', (0.3, 6.0, 3.0, 1.0, 1.3, .4, .5), (6.3, 3.0, 1.0, 1.3, 1.0, .4, .5), (10.0, 2.2, 1.0, 1.0, 1.2, .5, .4),
           text=label_layers('Pendants', 2), cx=0.35), 'circleopen'),
        (Ph('g-round-pendant', 1.6, 1.0, 1.3, .5, .5, label_layers('Wear a little ocean', 3)), 'wipeleft'),
        (V('bowl', (0, 5.0, 2.5, 1.0, 1.3, .5, .5), (5.0, 4.0, 1.6, 1.3, 1.0), (9.3, 4.4, 1.4, 1.0, 1.25, .5, .5),
           text=label_layers('Bowls', 0)), 'fadewhite'),
        (Ph('g-ruffle-bowl', 1.7, 1.3, 1.0, .5, .5, label_layers('Bowl with a view', 1)), 'fade'),
        (end('Small things, made slowly'), 'fade')])


def r64():  # art in motion
    render('art-in-motion-v2', 64, [
        (V('palm', (0, 2.0, 0.8, 1.0, 1.3, .5, .4), (2.0, 14.0, 4.5, 1.3, 1.0), (16.0, 3.0, 1.5, 1.0, 1.2, .5, .5),
           text=hook_layers(['ART IN', 'MOTION'], 330, 136)), 'smoothleft'),
        (Ph('g-feather', 1.7, 1.0, 1.3, .5, .5, label_layers('Palm leaf', 1)), 'circleopen'),
        (V('gold', (0, 2.5, 1.0, 1.0, 1.3, .5, .5), (2.5, 12.0, 4.0, 1.3, 1.0), (15.0, 3.0, 1.0, 1.0, 1.3, .5, .5),
           text=label_layers('Gold, layer by layer', 2)), 'slideleft'),
        (Ph('g-copper', 1.7, 1.4, 1.0, .5, .5, label_layers('Copper and gold', 3)), 'fade'),
        (V('photo', (4.2, 4.2, 1.0, 1.0, 1.2, .5, .5), text=label_layers('Your photos in resin', 0)), 'wipeleft'),
        (Ph('g-collage', 1.8, 1.25, 1.0, .5, .5, label_layers('Keepsakes', 1)), 'fade'),
        (end('Made one at a time'), 'fade')])


def r65():  # heat gun
    render('heat-gun-magic-v2', 65, [
        (V('heat', (1, 6.0, 3.0, 1.0, 1.4, .5, .5), text=hook_layers(['THE HEAT GUN', 'DOES THE MAGIC'], 330, 84)), 'fade'),
        (V('black', (1, 4.0, 1.2, 1.0, 1.3, .5, .5), text=label_layers('Pour', 1)), 'slideleft'),
        (V('heat', (18, 6.0, 3.0, 1.4, 1.0), text=label_layers('Heat', 3)), 'circleopen'),
        (V('heat2', (0.5, 3.0, 0.8, 1.0, 1.35, .5, .5), text=label_layers('Pop the bubbles', 2)), 'wipeleft'),
        (V('blue', (0, 2.0, 0.5, 1.0, 1.4, .5, .5), text=label_layers('Slow pour', 0)), 'fadewhite'),
        (V('heat', (32, 9.0, 3.5, 1.3, 1.0), text=label_layers('Watch it flow', 1)), 'fade'),
        (end('Satisfying every time'), 'fade')])


ALL = {61: r61, 62: r62, 63: r63, 64: r64, 65: r65}
if __name__ == '__main__':
    for n in ([int(a) for a in sys.argv[1:]] or ALL): ALL[n]()
