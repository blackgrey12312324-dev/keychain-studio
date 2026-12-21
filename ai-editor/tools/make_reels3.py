#!/usr/bin/env python3
"""Blend reels (similar looks flowing together with showy transitions) and step-by-step tutorials.

Usage:  python3 make_reels3.py [slug ...]
Reels go to ai-editor/final-results/, mood boards to ai-editor/references/.
Tutorial text is general resin advice (see captions file for sources). Always follow your own resin's instructions.
"""
import importlib.util, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('M', os.path.join(HERE, 'make_reels.py'))
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
W, H, FPS = M.W, M.H, M.FPS


def render(outp, cards, trans, T=0.8):
    """cards = [(PIL image, seconds, zoom)] ; zoom is 'in', 'out' or None"""
    tmp = tempfile.mkdtemp(prefix='r3_')
    clips = []
    for i, (img, dur, zoom) in enumerate(cards):
        p = os.path.join(tmp, 'c%d.png' % i); img.save(p)
        frames = int((dur + T) * FPS); v = os.path.join(tmp, 'c%d.mp4' % i)
        if zoom:
            z = "1+0.0006*on" if zoom == 'in' else "1.06-0.0006*on"
            vf = "scale=2160:3840,zoompan=z='%s':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=%d:s=%dx%d:fps=%d,format=yuv420p" % (z, frames, W, H, FPS)
        else:
            vf = 'format=yuv420p'
        M.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', p, '-vf', vf,
               '-frames:v', str(frames), '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', v])
        clips.append((v, dur))
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for v, _ in clips: cmd += ['-i', v]
    parts, last, off = [], '[0:v]', 0.0
    for i in range(1, len(clips)):
        off += clips[i - 1][1]
        out = '[x%d]' % i
        parts.append('%s[%d:v]xfade=transition=%s:duration=%s:offset=%.2f%s' % (last, i, trans[(i - 1) % len(trans)], T, off, out))
        last = out
    cmd += ['-filter_complex', ';'.join(parts), '-map', last, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
            '-pix_fmt', 'yuv420p', '-r', str(FPS), '-movflags', '+faststart', '-an', outp]
    M.run(cmd)
    print('reel', outp)


def clean_card(th, name, hook=None, end=False):
    im = M.load(name)
    base = M.bg_from(im, th['dark'], blur=50, strength=0.45).convert('RGBA')
    s = min(990 / im.width, 1400 / im.height)
    fg = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    fx, fy = (W - fg.width) // 2, 150 + (1400 - fg.height) // 2
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((fx, fy + 24, fx + fg.width, fy + fg.height + 24), 46, fill=(0, 0, 0, 160))
    base = Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(30)))
    base.alpha_composite(M.rounded(fg, 46).convert('RGBA'), (fx, fy))
    d = ImageDraw.Draw(base)
    d.text(((W - d.textlength(M.HANDLE, font=M.font('sans_bold', 36))) / 2, 1840), M.HANDLE, font=M.font('sans_bold', 36), fill=(255, 255, 255, 220))
    if hook:
        band = Image.new('RGBA', (W, 420), (0, 0, 0, 0))
        bd = ImageDraw.Draw(band)
        for yy in range(420): bd.line((0, yy, W, yy), fill=th['dark'] + (int(215 * (1 - yy / 420)),))
        base.alpha_composite(band, (0, 1500))
        d = ImageDraw.Draw(base)
        M.text_centered(d, 1565, hook, M.font(th['font'], 84), (255, 255, 255, 255), spacing=12)
    if end:
        band = Image.new('RGBA', (W, 420), (0, 0, 0, 0))
        bd = ImageDraw.Draw(band)
        for yy in range(420): bd.line((0, yy, W, yy), fill=th['dark'] + (int(225 * (1 - yy / 420)),))
        base.alpha_composite(band, (0, 1500))
        d = ImageDraw.Draw(base)
        M.text_centered(d, 1590, 'Handmade in Phuket', M.font(th['font'], 70), (255, 255, 255, 255))
        M.text_centered(d, 1690, 'Message us to order yours', M.font('sans', 42), th['accent'] + (255,))
    return base.convert('RGB')


BLENDS = [
    dict(slug='blend-blue-bliss', title='Blue, eight ways', dark=(6, 28, 66), accent=(150, 210, 235), font='serif_bold',
         trans=['circleopen', 'smoothleft', 'radial', 'zoomin', 'dissolve', 'smoothup', 'fadewhite'],
         keywords=['Blue', 'Foam', 'Calm', 'Deep'], music='soft cinematic piano, airy pads, slow build',
         caption='Blue, eight ways. Which wave pulls you in? Handmade resin from Phuket.',
         tags='#resinart #oceanresin #blueaesthetic #handmade #resincraftcode #oceandecor',
         items=['canvas-beach', 'g-canvas', 'g-sea-wide', 'canvas-sea', 'g-coaster-sea', 'g-round', 'g-sea-wide-3', 'g-sea-shells']),
    dict(slug='blend-warm-sunset', title='Sunset tones, set in resin', dark=(70, 32, 36), accent=(250, 200, 190), font='serif_italic',
         trans=['smoothright', 'circleclose', 'diagtl', 'fadeslow', 'radial', 'wipetl', 'dissolve'],
         keywords=['Rose', 'Copper', 'Sand', 'Glow'], music='warm lo-fi, soft keys, golden hour feeling',
         caption='Rose, copper and sand. Sunset tones set in resin. Which board is yours?',
         tags='#sunsettones #resinboard #copperdecor #handmade #resincraftcode #warmdecor',
         items=['g-pinkboard-2', 'g-pinkboard-4', 'g-copper', 'g-pinkboard-3', 'g-coaster-stone', 'g-coffee-art', 'g-plum', 'g-purple-plate']),
    dict(slug='blend-violet-dreams', title='Violet dreams', dark=(24, 14, 52), accent=(200, 180, 255), font='serif_bold',
         trans=['fadeblack', 'circleopen', 'smoothup', 'dissolve', 'radial', 'hblur', 'zoomin'],
         keywords=['Violet', 'Midnight', 'Stars', 'Glow'], music='dreamy ambient synth, slow shimmer, night',
         caption='Violet dreams, midnight skies. Handmade resin pieces for the night owls.',
         tags='#purpleaesthetic #galaxyresin #nightsky #resinart #handmade #resincraftcode',
         items=['abs-purple', 'g-purple-plate', 'g-night-coaster', 'g-night-round', 'g-purple-pen', 'g-plum', 'abs-plum', 'g-key-tail']),
    dict(slug='blend-autumn-glow', title='Autumn glow', dark=(60, 28, 14), accent=(250, 210, 150), font='serif_italic',
         trans=['smoothleft', 'fadewhite', 'wipeleft', 'dissolve', 'circlecrop', 'smoothdown', 'fadeslow'],
         keywords=['Amber', 'Rust', 'Warm', 'Cosy'], music='acoustic guitar and soft strings, cosy, warm',
         caption='Amber, rust and warm wood. Autumn glow, in resin.',
         tags='#autumnvibes #resinart #woodandresin #cozyhome #handmade #resincraftcode',
         items=['g-tree-2', 'g-tree-3', 'g-tree', 'g-lychee-bowl', 'g-coaster-stone', 'g-coffee-art', 'g-copper', 'g-fruit-bowl']),
    dict(slug='blend-gold-and-black', title='Gold & black', dark=(18, 18, 22), accent=(240, 205, 120), font='sans_bold',
         trans=['fadeblack', 'wipeleft', 'distance', 'dissolve', 'squeezeh', 'smoothleft', 'fadewhite'],
         keywords=['Gold', 'Black', 'Stone', 'Luxe'], music='smooth jazz lo-fi, sleek, confident',
         caption='Gold and black, handmade. Resin with real presence.',
         tags='#goldandblack #luxurydecor #resinart #chessboard #handmade #resincraftcode',
         items=['g-gold-chess', 'g-gold-chess-2', 'g-chess-sand', 'g-domino', 'g-ruffle-bowl', 'g-nuts-dish', 'g-fruit-bowl', 'g-night-round']),
    dict(slug='blend-sea-to-sunset', title='From sea to sunset', dark=(40, 40, 80), accent=(255, 205, 170), font='serif_italic',
         trans=['smoothleft', 'radial', 'fadewhite', 'circleopen', 'dissolve', 'smoothright', 'fadeslow'],
         keywords=['Blue', 'Rose', 'Dusk', 'Gold'], music='dreamy indie, warm synth, slow sunset',
         caption='From sea to sunset. Two moods, one handmade collection.',
         tags='#seatosunset #resinart #oceanresin #sunsetvibes #handmade #resincraftcode',
         items=['canvas-beach', 'g-sea-wide', 'g-coaster-sea', 'g-round', 'g-pinkboard-2', 'g-copper', 'g-plum', 'g-pinkboard-4']),
    dict(slug='blend-day-to-night', title='Day to night', dark=(14, 20, 50), accent=(190, 210, 255), font='serif_bold',
         trans=['smoothleft', 'fadewhite', 'dissolve', 'circleclose', 'fadeblack', 'radial', 'fadeslow'],
         keywords=['Light', 'Dusk', 'Stars', 'Glow'], music='gentle piano turning to ambient synth, day into night',
         caption='Day to night, handmade. Bright beaches fade to midnight skies.',
         tags='#daytonight #resinart #oceanresin #nightsky #handmade #resincraftcode',
         items=['g-beach-lounger', 'g-sea-wide-2', 'g-coaster-sea-3', 'g-round', 'g-plum', 'g-night-coaster', 'g-night-round', 'g-tealight']),
]


def build_blend(th, idx):
    cards = []
    for i, n in enumerate(th['items']):
        hook = th['title'] if i == 0 else None
        cards.append((clean_card(th, n, hook=hook, end=(i == len(th['items']) - 1)), 2.2, 'in' if i % 2 == 0 else 'out'))
    outp = os.path.join(M.OUT_V, '%02d-%s-reel.mp4' % (idx + 22, th['slug']))
    render(outp, cards, th['trans'], T=0.9)
    mb = dict(th); mb['title'] = th['title']; mb['items'] = [(n, '') for n in th['items'][:6]]
    M.build_moodboard(mb)


# ------------------------------------------------------------ tutorials

def step_card(th, n, total, photo, head, body):
    im = M.load(photo)
    base = M.bg_from(im, th['dark'], blur=60, strength=0.72).convert('RGBA')
    d = ImageDraw.Draw(base)
    # progress bar
    d.rounded_rectangle((70, 70, W - 70, 82), 6, fill=(255, 255, 255, 70))
    d.rounded_rectangle((70, 70, 70 + int((W - 140) * n / total), 82), 6, fill=th['accent'] + (255,))
    # inset photo
    ph = M.rounded(ImageOps.fit(im, (940, 760), Image.LANCZOS), 40)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((70, 154, 1010, 914), 40, fill=(0, 0, 0, 150))
    base = Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(24)))
    base.alpha_composite(ph, (70, 130))
    d = ImageDraw.Draw(base)
    # number badge
    d.ellipse((70, 905, 230, 1065), fill=th['accent'] + (255,))
    f = M.font('sans_bold', 104); s = str(n)
    d.text((150 - d.textlength(s, font=f) / 2, 927), s, font=f, fill=th['dark'] + (255,))
    hf = M.font('serif_bold', 80)
    head_w = M.wrap(d, head, hf, 720)
    y = 915
    for line in head_w.split('\n'):
        d.text((262 + 3, y + 3), line, font=hf, fill=(0, 0, 0, 150)); d.text((262, y), line, font=hf, fill=(255, 255, 255, 255)); y += 92
    bf = M.font('sans', 56)
    body_w = M.wrap(d, body, bf, 910)
    y = max(y + 50, 1135)
    for line in body_w.split('\n'):
        d.text((90 + 2, y + 2), line, font=bf, fill=(0, 0, 0, 140)); d.text((90, y), line, font=bf, fill=(255, 255, 255, 255)); y += 78
    M.text_centered(d, 1840, M.HANDLE, M.font('sans_bold', 36), (255, 255, 255, 220), shadow=False)
    return base.convert('RGB')


def title_tutorial(th):
    im = M.load(th['steps'][0][0])
    base = M.bg_from(im, th['dark'], blur=34, strength=0.62).convert('RGBA')
    d = ImageDraw.Draw(base)
    M.header_footer(d, th)
    ph = M.rounded(ImageOps.fit(M.load(th['hero']), (860, 760), Image.LANCZOS), 44)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((110, 214, 970, 974), 44, fill=(0, 0, 0, 160))
    base = Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(26)))
    base.alpha_composite(ph, (110, 190))
    d = ImageDraw.Draw(base)
    y = M.text_centered(d, 1040, th['title'], M.font(th['font'], 96), (255, 255, 255, 255), spacing=14)
    d.rounded_rectangle((W // 2 - 70, y + 26, W // 2 + 70, y + 32), 3, fill=th['accent'] + (255,))
    M.text_centered(d, y + 70, th['sub'], M.font('sans', 48), th['accent'] + (255,))
    return base.convert('RGB')


def end_tutorial(th):
    im = M.load(th['hero'])
    base = M.bg_from(im, th['dark'], blur=34, strength=0.68).convert('RGBA')
    d = ImageDraw.Draw(base)
    M.header_footer(d, th)
    y = M.text_centered(d, 560, th['end'], M.font('serif_bold', 100), (255, 255, 255, 255), spacing=16)
    d.rounded_rectangle((W // 2 - 70, y + 30, W // 2 + 70, y + 36), 3, fill=th['accent'] + (255,))
    y = M.text_centered(d, y + 90, 'Save this for later', M.font('sans_bold', 60), th['accent'] + (255,))
    f = M.font('sans', 38)
    note = M.wrap(d, 'General advice only. Always follow the instructions for your own resin.', f, 820)
    M.text_centered(d, y + 90, note, f, (255, 255, 255, 215), shadow=False, spacing=8)
    M.text_centered(d, 1500, 'Handmade in Phuket', M.font('serif_bold', 64), (255, 255, 255, 255))
    return base.convert('RGB')


TUTORIALS = [
    dict(slug='tutorial-ocean-coaster', title='HOW TO MAKE AN\nOCEAN COASTER', sub='7 steps, save this', end='Now make\nyour own', hero='g-coaster-sea',
         dark=(6, 28, 66), accent=(150, 210, 235), font='serif_bold', music='light acoustic, curious and calm',
         caption='How to make an ocean resin coaster in 7 steps. Save this for your next project, and tell us what you want to see next!',
         tags='#resintutorial #resincoasters #oceanresin #resinforbeginners #diyresin #handmade #resincraftcode',
         steps=[('g-pinkboard', 'Prep your space', 'Cover the table, wear gloves and safety glasses, and open a window. A warm, dust-free room helps.'),
                ('g-pen-blue', 'Measure exactly', 'Most art resins mix 1:1 or 2:1. Check your bottle, and measure the way it says: by volume or by weight.'),
                ('g-pen-ink', 'Stir slowly', 'Mix for about 3 minutes, scraping the sides and bottom, until clear. Slow stirring means fewer bubbles.'),
                ('g-coaster-sea-2', 'Layer the sea', 'Start with the sand, add the blues, and place white along the wave line to make the foam.'),
                ('g-sea-wide', 'Shape the foam', 'Use gentle heat from a heat gun, a few inches away, to stretch the white into lacy waves.'),
                ('g-round', 'Pop the bubbles', 'One quick pass with a heat gun or torch. Keep it moving and do not overheat.'),
                ('g-coaster-sea-3', 'Let it cure', 'Cover it from dust and leave it alone. Many resins need 24 to 72 hours, so check your brand.')]),
    dict(slug='tutorial-ocean-waves', title='THE WAVE EFFECT\nIN 5 STEPS', sub='ocean resin, made simple', end='Your turn,\nmake a wave', hero='g-canvas',
         dark=(8, 36, 80), accent=(160, 220, 245), font='serif_bold', music='gentle cinematic piano, waves, uplifting',
         caption='The wave effect in 5 steps. Sand, blues, a clear line, white foam, gentle heat. Save it and try it!',
         tags='#resinwaves #oceanart #resintutorial #resinforbeginners #diyart #handmade #resincraftcode',
         steps=[('g-sea-shells', 'Make the sand', 'Pour a thin layer and add sand on top. Let it cure before the next step.'),
                ('g-canvas', 'Pour the blues', 'Go from deep blue to light blue as the water gets close to the shore.'),
                ('g-sea-wide-2', 'Draw a clear line', 'Pour a thin stripe of clear resin where the wave will sit. It keeps the white from muddying the blue.'),
                ('canvas-beach', 'Add white foam', 'Pour a thin band of white along the line, touching the clear resin and the sand.'),
                ('g-sea-wide-3', 'Add gentle heat', 'Hold a heat gun a few inches away and make light passes to pull the white into lace. Too much movement blends it into the blue.')]),
    dict(slug='tutorial-resin-safety', title='RESIN SAFETY\n5 RULES', sub='for beginners, save this', end='Stay safe,\nkeep creating', hero='g-pen-blue',
         dark=(36, 36, 44), accent=(255, 214, 140), font='sans_bold', music='calm modern instrumental, clear and friendly',
         caption='Resin safety in 5 rules. Great for beginners. Save this and send it to a friend who wants to start!',
         tags='#resinsafety #resintips #resinforbeginners #diyresin #resintutorial #resincraftcode',
         steps=[('g-pen-ink', 'Wear gloves', 'Always wear gloves when you handle epoxy. Wash any skin contact right away.'),
                ('g-pen-blue', 'Let fresh air in', 'Work in a ventilated space. Heating resin can release fumes.'),
                ('g-hairpin', 'Protect your eyes', 'Wear safety glasses, especially when you pour, torch and heat.'),
                ('g-coaster-ink', 'Mix only what you need', 'Curing resin can get hot in a cup. Never mix more than you can use quickly.'),
                ('g-pen', 'Read the label', 'Ratios and cure times differ between brands. Your bottle is the final word.')]),
    dict(slug='tutorial-resin-care', title='HOW TO LOOK AFTER\nRESIN PIECES', sub='5 simple habits', end='Love it,\nlook after it', hero='g-coaster-sea',
         dark=(40, 30, 24), accent=(240, 205, 150), font='serif_bold', music='soft acoustic, warm and relaxed',
         caption='5 simple habits to keep your resin pieces looking beautiful. Save this and share it with the person you gifted one to!',
         tags='#resincare #resincoasters #homedecor #handmade #careguide #resincraftcode',
         steps=[('g-coaster-sea-2', 'Wipe gently', 'Use a soft, damp cloth. Skip rough scrubbers that can scratch the shine.'),
                ('g-woodtray', 'Skip harsh cleaners', 'Strong chemicals can dull the surface. Mild soap and water is enough.'),
                ('g-wood-ocean-stand', 'Keep it out of strong sun', 'Long hours in direct sunlight can change some resins over time.'),
                ('g-platter', 'Avoid very hot pans', 'A hot cup is fine for most coasters, but do not set a pan straight from the stove on resin.'),
                ('g-round-pendant', 'Store it flat and cool', 'Keep pieces flat and away from heat so they hold their shape and shine.')]),
]


def build_tutorial(th, idx):
    cards = [(title_tutorial(th), 3.0, None)]
    n = len(th['steps'])
    for i, (ph, head, body) in enumerate(th['steps']):
        cards.append((step_card(th, i + 1, n, ph, head, body), 4.6, None))
    cards.append((end_tutorial(th), 3.4, None))
    outp = os.path.join(M.OUT_V, '%02d-%s-reel.mp4' % (idx + 22 + len(BLENDS), th['slug']))
    render(outp, cards, ['slideleft'], T=0.45)
    mb = dict(th); mb['keywords'] = ['Learn', 'Save', 'Try', 'Share']
    mb['items'] = [(s[0], '') for s in th['steps'][:6]]
    while len(mb['items']) < 6: mb['items'].append((th['hero'], ''))
    M.build_moodboard(mb)


if __name__ == '__main__':
    want = set(sys.argv[1:])
    for i, th in enumerate(BLENDS):
        if want and th['slug'] not in want: continue
        build_blend(th, i)
    for i, th in enumerate(TUTORIALS):
        if want and th['slug'] not in want: continue
        build_tutorial(th, i)
