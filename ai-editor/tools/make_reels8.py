#!/usr/bin/env python3
"""Reels 56-60: the shop's OWN process footage (pours, heat gun, painting) cut together with the
finished-product photos. Bright true colours, mixed transitions.
Raw clips are read from CLIPS (downloaded from the shared Drive folder; not committed - too big).
Usage: python3 make_reels8.py [56 57 ...]"""
import importlib.util, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('R4', os.path.join(HERE, 'make_reels4.py'))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
W, H, FPS = R.W, R.H, R.FPS
CLIPS = os.environ.get('CLIPS', '/tmp/claude-0/s/365562832092/scratchpad/drive/ep')
OUT = R.OUT
T = 0.3
POST = 'unsharp=5:5:0.5,eq=contrast=1.03:saturation=1.08,format=yuv420p'

C = {  # friendly names for the process clips
    'board':   '17263Kpb64XA53acyFi_ZbgtOLoixd5uO',   # ocean serving board, pour -> finished
    'tray':    '1g099Z5rwt-KBBIT37HlsbYxJN-wSHweh',   # ocean pour on wooden tray
    'coaster': '1z_y5JQjLULtdsHg6YoSFJFc-cPYHNocJ',   # round ocean coasters
    'canvas':  '1Yxsc5oueayat54ubx2tNHcBfXbexwdbB',   # small beach canvas
    'pen':     '1wU3m5_6s2nqCNH4dPcNd9jasw3_-4Ddc',   # pen + bookmark pour
    'pendant': '1xA3Wqu0T1o1X5TTfCxFSo2ucDkR4Pkz2',   # ocean pendants
    'bowl':    '1la6if6lRu1ur3v34JOUyojK1BP9h1t0w',   # pink bowl
    'palm':    '1IE3YmYiVFRYeiVpE94wrGSBCtzC0gRU5',   # palm-leaf painting
    'gold':    '1PkXjlAHUwHA5NpKde3T4puz0oua6JlEW',   # gold panel
    'photo':   '1SVxFMEd6xggW50BKBWVMgrV9JjtbWbZu',   # photo tray w/ dried flowers
    'heat':    '171yUMI6Yyf8iu0q0aufW2td3oug25iXl',   # heat gun, long
    'heat2':   '19h7w0wf8k8gQzSEsYXTI2_8xeUncCJlB',
    'black':   '14-XHDcNTnOXPW5e5iHrpXmHD__yy4UCP',
    'blue':    '1XnK3uFQOGmxT4e8-n1oeCzLRtqmKev96',
}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-800:]); raise SystemExit(1)


def vid(key, ss, out, speed=1.0, x=0.5, label=None, hook=None, mood=''):
    return dict(kind='v', src=os.path.join(CLIPS, C[key] + '.mov'), ss=ss, out=out, speed=speed, x=x, layer=hook or (R.pill(label, 1400, 64) if label else None), mood=mood)


def pho(name, out, label=None, motion='in', end=None):
    return dict(kind='p', name=name, out=out, motion=motion, layer=end or (R.pill(label, 1400, 64) if label else None))


def seg(tmp, i, s, length):
    o = os.path.join(tmp, 's%02d.mp4' % i); fr = int(round(length * FPS))
    lay = None
    if s['layer'] is not None:
        lay = os.path.join(tmp, 'l%02d.png' % i); s['layer'].save(lay)
    if s['kind'] == 'v':
        base = ('fps=30,setpts=PTS/%.3f,scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d:(iw-%d)*%.2f:(ih-%d)/2,'
                'eq=contrast=1.03:saturation=1.1%s,setsar=1,format=yuv420p' % (s['speed'], W, H, W, H, W, s['x'], H, s['mood']))
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(s['ss']), '-t', '%.3f' % (length * s['speed'] + 0.5), '-i', s['src']]
        inputs = 1
    else:
        im = R.source(s['name'], (W, H)); p = os.path.join(tmp, 'p%02d.png' % i); im.save(p)
        z = {'in': "z='1+0.09*on/%d'" % fr, 'out': "z='1.09-0.09*on/%d'" % fr}[s['motion']]
        base = ("zoompan=%s:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=%d:s=%dx%d:fps=30,format=yuv420p" % (z, fr, W, H))
        cmd = ['ffmpeg', '-v', 'error', '-y', '-i', p]; inputs = 1
    if lay:
        cmd += ['-loop', '1', '-framerate', '30', '-t', '%.3f' % length, '-i', lay]
        fc = '[0:v]%s[b];[1:v]format=rgba,fade=in:st=0.15:d=0.25:alpha=1[o];[b][o]overlay=0:0:format=auto,format=yuv420p[v]' % base
    else:
        fc = '[0:v]%s[v]' % base
    cmd += ['-filter_complex', fc, '-map', '[v]', '-frames:v', str(fr), '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-an', o]
    run(cmd); return o


def render(slug, num, items):
    """items: (segment, transition_after)"""
    tmp = tempfile.mkdtemp(prefix='r8_'); files = []
    for i, (s, tr) in enumerate(items):
        files.append(seg(tmp, i, s, s['out'] + (T if i < len(items) - 1 else 0.2)))
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for f in files: cmd += ['-i', f]
    parts, last, off = [], '[0:v]', 0.0
    for i in range(1, len(files)):
        off += items[i - 1][0]['out']
        parts.append('%s[%d:v]xfade=transition=%s:duration=%.2f:offset=%.2f[x%d]' % (last, i, items[i - 1][1], T, off, i)); last = '[x%d]' % i
    parts.append('%s%s[fin]' % (last, POST))
    tmpout = os.path.join(tmp, 'raw.mp4')
    cmd += ['-filter_complex', ';'.join(parts), '-map', '[fin]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-r', '30', '-an', tmpout]
    run(cmd)
    outp = os.path.join(OUT, '%02d-%s-reel.mp4' % (num, slug))
    run(['ffmpeg', '-v', 'error', '-y', '-i', tmpout, '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-maxrate', '6M', '-bufsize', '12M',
         '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', outp])
    print('reel', outp)


def end(line1='Handmade in Phuket', line2='Message us to order'):
    return pho('g-sea-wide-3', 2.6, end=R.end_layer(line1, line2))


def hk(lines, size=112, accent=(255, 214, 150, 255)):
    return R.hook(lines, 300, size, accent=accent)


def r56():  # ocean board process
    render('ocean-board-process', 56, [
        (vid('board', 0, 5.0, 1.6, hook=hk(['WATCH IT', 'BECOME', 'A BEACH'], 104)), 'fade'),
        (vid('tray', 0.5, 5.0, 2.4, 0.5, label='Pour the waves'), 'slideleft'),
        (pho('g-woodtray', 1.7, 'Ocean trays'), 'circleopen'),
        (pho('g-wood-ocean-stand', 1.7, 'Boards with a view', 'out'), 'zoomin'),
        (pho('g-platter', 1.7, 'Serving boards'), 'fadewhite'),
        (end('Every wave is different'), 'fade')][:-1] + [(end('Every wave is different'), 'fade')])


def r57():  # coasters + canvas
    render('coasters-and-canvas', 57, [
        (vid('coaster', 0, 6.0, 2.6, 0.5, hook=hk(['ONE POUR', 'AT A TIME'], 112)), 'wipeleft'),
        (pho('g-coaster-sea-2', 1.6, 'Ocean coasters'), 'slideright'),
        (pho('g-night-coaster', 1.6, 'Every pour is unique', 'out'), 'fade'),
        (vid('canvas', 0, 5.5, 2.4, label='Tiny beach, in resin'), 'smoothleft'),
        (pho('canvas-beach', 1.7, 'Beach canvas'), 'circleopen'),
        (pho('g-canvas', 1.7, 'Made to hang', 'out'), 'fade'),
        (end('Little pieces of the sea'), 'fade')])


def r58():  # tiny pours
    render('tiny-pours-made-by-hand', 58, [
        (vid('pen', 0, 4.4, 1.5, hook=hk(['MADE', 'BY HAND'], 130)), 'slideleft'),
        (pho('g-pen-blue', 1.6, 'Pens you can write with'), 'zoomin'),
        (vid('pendant', 0.5, 5.0, 2.2, 0.35, label='Pendants'), 'circleopen'),
        (pho('g-round-pendant', 1.6, 'Wear a little ocean'), 'wipeleft'),
        (vid('bowl', 0, 5.0, 2.2, label='Bowls'), 'fadewhite'),
        (pho('g-ruffle-bowl', 1.6, 'Bowl with a view', 'out'), 'fade'),
        (end('Small things, made slowly'), 'fade')])


def r59():  # art in motion
    render('art-in-motion', 59, [
        (vid('palm', 2, 6.0, 2.6, hook=hk(['ART IN', 'MOTION'], 130)), 'smoothleft'),
        (pho('g-feather', 1.7, 'Palm leaf'), 'circleopen'),
        (vid('gold', 0, 5.0, 2.4, label='Gold, layer by layer'), 'slideleft'),
        (pho('g-copper', 1.7, 'Copper and gold', 'out'), 'fade'),
        (vid('photo', 4.2, 4.2, 1.0, 0.5, label='Your photos, in resin'), 'wipeleft'),
        (pho('g-collage', 1.8, 'Keepsakes'), 'fade'),
        (end('Made one at a time'), 'fade')])


def r60():  # heat gun
    render('heat-gun-magic', 60, [
        (vid('heat', 1, 2.6, 2.0, 0.5, hook=hk(['THE HEAT GUN', 'DOES THE MAGIC'], 92)), 'fade'),
        (vid('black', 1, 3.0, 2.0, 0.5, label='Pour'), 'slideleft'),
        (vid('heat', 18, 2.4, 2.0, 0.5, label='Heat'), 'circleopen'),
        (vid('heat2', 0.5, 3.0, 1.6, 0.5, label='Pop the bubbles'), 'wipeleft'),
        (vid('blue', 0, 3.4, 0.7, 0.5, label='Slow pour'), 'fadewhite'),
        (vid('heat', 32, 2.4, 2.0, 0.5, label='Watch it flow'), 'fade'),
        (end('Satisfying every time'), 'fade')])


ALL = {56: r56, 57: r57, 58: r58, 59: r59, 60: r60}
if __name__ == '__main__':
    for n in ([int(a) for a in sys.argv[1:]] or ALL): ALL[n]()
