#!/usr/bin/env python3
"""Build Instagram reels (1080x1920) and mood boards (1080x1350) from the shop photos.

Usage:  python3 make_reels.py [slug ...]      (no slug = every theme)
Needs:  Pillow and ffmpeg.  Photos come from images/real/full/.
Reels go to ai-editor/final-results/, mood boards to ai-editor/references/.
Reels are silent: add a trending or licensed sound inside Instagram.
"""
import os, subprocess, sys, tempfile, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
IMG = os.path.join(ROOT, 'images', 'real', 'full')
OUT_V = os.path.join(ROOT, 'ai-editor', 'final-results')
OUT_M = os.path.join(ROOT, 'ai-editor', 'references')
W, H = 1080, 1920
FPS = 30
T = 0.5          # transition length, seconds
HANDLE = '@resincraftcode'
F = {
    'serif_bold': '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',
    'serif_italic': '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf',
    'sans_bold': '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    'sans': '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
}

THEMES = [
    dict(slug='ocean-waves', n=4, title='THE SEA,\nIN RESIN', dark=(6, 28, 66), accent=(150, 210, 235),
         font='serif_bold', trans=['fade', 'slideleft', 'dissolve', 'smoothleft'],
         keywords=['Ocean', 'Foam', 'Sand', 'Calm'], music='soft acoustic guitar, calm beach, light waves',
         caption='The sea, poured into resin. Every wave is made by hand in Phuket. Which shore is yours?',
         tags='#resinart #oceanresin #handmadeinphuket #resincraftcode #oceanart #beachdecor #epoxyart',
         items=[('canvas-beach', 'Every wave poured by hand'), ('g-canvas', 'Deep blue, soft foam'),
                ('g-sea-wide', 'A shoreline you can keep'), ('g-sea-wide-2', 'No two waves alike'),
                ('g-sea-shells', 'Shells, sand and sea'), ('g-beach-lounger', 'Your beach, any day')]),
    dict(slug='beach-on-your-table', n=1, title='A BEACH ON\nYOUR TABLE', dark=(40, 28, 16), accent=(240, 200, 140),
         font='serif_italic', trans=['wipeleft', 'fade', 'circleopen', 'slideup'],
         keywords=['Wood', 'Starfish', 'Blue', 'Warm'], music='warm lo-fi, relaxed acoustic, summer afternoon',
         caption='Coasters, trays and boards with the sea inside. Handmade resin and wood from Phuket.',
         tags='#resincoasters #oceancoasters #homedecor #handmade #beachhouse #resincraftcode #starfish',
         items=[('g-coaster-sea', 'Ocean coasters'), ('g-coaster-sea-2', 'Wooden rim, resin sea'),
                ('g-coaster-sea-3', 'A starfish on every shore'), ('g-woodtray', 'Serve with a sea view'),
                ('g-wood-ocean-stand', 'Tea light by the water'), ('g-platter', 'Sea-blue serving dish')]),
    dict(slug='your-initial', n=3, title='YOUR INITIAL,\nYOUR COLOURS', dark=(20, 40, 70), accent=(255, 214, 140),
         font='sans_bold', trans=['slideleft', 'fade', 'smoothright', 'dissolve'],
         keywords=['Letters', 'Tassels', 'Gold', 'Starfish'], music='upbeat light pop instrumental, bright, playful',
         caption='Pick your letter, pick your colours, pick your tassel. Handmade resin keychains. DM us your initial!',
         tags='#resinkeychain #personalisedgift #initialkeychain #giftideas #handmade #resincraftcode #phuket',
         items=[('g-key-es', 'Letter keychains'), ('g-key-e', 'Pick your letter'),
                ('g-key-es-2', 'Pick your tassel'), ('g-key-k', 'Clear and shimmering'),
                ('g-key-w', 'Charms with a story'), ('g-key-tail', 'A tiny whale tail')]),
    dict(slug='pink-copper-sand', n=2, title='PINK, COPPER\nAND SAND', dark=(70, 32, 36), accent=(250, 200, 190),
         font='serif_bold', trans=['fade', 'slideright', 'dissolve', 'wiperight'],
         keywords=['Rose', 'Copper', 'Blush', 'Wood'], music='soft piano and strings, dreamy, slow build',
         caption='Rose, copper and sand, set in resin on warm wood. Boards and coasters made to be shown off.',
         tags='#resinboard #charcuterieboard #rosegold #copperdecor #homestyle #handmade #resincraftcode',
         items=[('g-pinkboard-2', 'Rose-gold waves on wood'), ('g-pinkboard-4', 'Boards made for sharing'),
                ('g-copper', 'Warm copper tides'), ('g-coaster-stone', 'Terracotta stone swirl'),
                ('g-coffee-art', 'A coaster with character'), ('g-plum', 'Plum and blush swirl')]),
    dict(slug='after-dark', n=5, title='AFTER\nDARK', dark=(14, 12, 40), accent=(190, 170, 255),
         font='serif_bold', trans=['fadeblack', 'dissolve', 'circleopen', 'fade'],
         keywords=['Galaxy', 'Violet', 'Midnight', 'Glow'], music='dreamy ambient synth, night, slow and spacious',
         caption='Night sky, set in resin. Deep purples, midnight blues and a little glow.',
         tags='#galaxyresin #nightsky #resinart #purpleaesthetic #moodydecor #handmade #resincraftcode',
         items=[('g-night-round', 'Night sky, set in resin'), ('g-night-coaster', 'A galaxy in your hand'),
                ('lamp', 'A little light'), ('g-purple-plate', 'Purple dusk'),
                ('g-tealight', 'Soft light, ocean glow'), ('abs-purple', 'Painted in layers')]),
    dict(slug='gifts-she-will-keep', n=6, title='GIFTS SHE\nWILL KEEP', dark=(28, 40, 80), accent=(255, 224, 170),
         font='serif_italic', trans=['slideleft', 'fade', 'smoothleft', 'dissolve'],
         keywords=['Personal', 'Pretty', 'Handmade', 'Boxed'], music='gentle ukulele, happy, light and warm',
         caption='Birthday, thank you or just because. Handmade resin gifts you can personalise.',
         tags='#giftideas #birthdaygift #personalisedgifts #resinjewelry #handmadegifts #resincraftcode #phuket',
         items=[('g-birthday-canvas', 'A canvas for the birthday'), ('g-bookmark', 'A bookmark with a tassel'),
                ('g-mosaic-bookmark', 'Mosaic bookmarks'), ('g-hairpin', 'Hair pins in ocean blue'),
                ('g-round-pendant', 'Ocean pendants'), ('g-saeed', 'Personalised with a name')]),
    dict(slug='games-and-gold', n=7, title='GAMES\n& GOLD', dark=(20, 20, 24), accent=(240, 205, 120),
         font='sans_bold', trans=['wipeleft', 'fadeblack', 'slideup', 'fade'],
         keywords=['Chess', 'Gold', 'Black', 'Sand'], music='smooth jazzy lo-fi, relaxed, stylish',
         caption='Resin chess boards, dominoes and bowls with real presence. Handmade to order.',
         tags='#resinchess #chessboard #homedecor #luxurydecor #handmade #resincraftcode #giftforhim',
         items=[('g-chess-sand', 'Chess by the sea'), ('g-gold-chess', 'Gold and black'),
                ('g-gold-chess-2', 'Resin chess boards'), ('g-domino', 'Domino sets'),
                ('g-fruit-bowl', 'Bowls that hold the colour'), ('g-nuts-dish', 'Dishes for the table')]),
    dict(slug='made-by-hand', n=8, title='MADE\nBY HAND', dark=(36, 36, 44), accent=(200, 220, 255),
         font='serif_bold', trans=['fade', 'dissolve', 'slideright', 'smoothleft'],
         keywords=['Slow', 'Careful', 'Layered', 'Real'], music='quiet piano, warm and personal, gentle',
         caption='Small pieces, made one at a time. This is what handmade looks like. Thank you for supporting a small studio!',
         tags='#handmade #smallbusiness #behindthescenes #resinartist #madewithlove #resincraftcode #phuket',
         items=[('g-pen-blue', 'Pens you can write with'), ('g-pen-ink', 'Slow work, careful lines'),
                ('g-coaster-hand', 'One piece at a time'), ('g-feather', 'A feather set in resin'),
                ('g-pinkboard', 'Finished by hand'), ('g-collage', 'A collage of memories')]),
]


def font(name, size):
    return ImageFont.truetype(F[name], size)


def load(name):
    return Image.open(os.path.join(IMG, name + '.jpg')).convert('RGB')


def rounded(im, r):
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0) + im.size, r, fill=255)
    out = im.copy(); out.putalpha(m); return out


def bg_from(im, dark, blur=45, strength=0.55):
    bg = ImageOps.fit(im, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur))
    return Image.blend(bg, Image.new('RGB', (W, H), dark), strength)


def text_centered(d, y, txt, fnt, fill, shadow=True, spacing=10):
    for line in txt.split('\n'):
        w = d.textlength(line, font=fnt)
        x = (W - w) / 2
        if shadow:
            d.text((x + 3, y + 3), line, font=fnt, fill=(0, 0, 0, 150))
        d.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def wrap(d, txt, fnt, maxw):
    words, lines, cur = txt.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=fnt) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    return '\n'.join(lines)


def header_footer(d, th):
    text_centered(d, 88, 'RESINCRAFTCODE  ·  PHUKET', font('sans', 32), th['accent'] + (255,), shadow=False)
    text_centered(d, 1810, HANDLE, font('sans_bold', 38), (255, 255, 255, 235), shadow=False)


def photo_card(th, name, caption):
    im = load(name)
    base = bg_from(im, th['dark']).convert('RGBA')
    s = min(930 / im.width, 1230 / im.height)
    fg = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    fx, fy = (W - fg.width) // 2, 175 + (1230 - fg.height) // 2
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((fx, fy + 22, fx + fg.width, fy + fg.height + 22), 40, fill=(0, 0, 0, 170))
    base = Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(26)))
    base.alpha_composite(rounded(fg, 40).convert('RGBA'), (fx, fy))
    d = ImageDraw.Draw(base)
    header_footer(d, th)
    cap_font = font(th['font'], 66)
    cap = wrap(d, caption, cap_font, 900)
    d.rounded_rectangle((W // 2 - 60, 1448, W // 2 + 60, 1454), 3, fill=th['accent'] + (255,))
    text_centered(d, 1490, cap, cap_font, (255, 255, 255, 255))
    return base.convert('RGB')


def title_card(th):
    im = load(th['items'][0][0])
    base = bg_from(im, th['dark'], blur=30, strength=0.6).convert('RGBA')
    d = ImageDraw.Draw(base)
    header_footer(d, th)
    d.rounded_rectangle((W // 2 - 70, 640, W // 2 + 70, 647), 3, fill=th['accent'] + (255,))
    y = text_centered(d, 700, th['title'], font(th['font'], 118), (255, 255, 255, 255), spacing=18)
    text_centered(d, y + 40, 'Handmade resin art, Phuket', font('sans', 46), th['accent'] + (255,))
    return base.convert('RGB')


def outro_card(th):
    im = load(th['items'][-1][0])
    base = bg_from(im, th['dark'], blur=30, strength=0.65).convert('RGBA')
    d = ImageDraw.Draw(base)
    header_footer(d, th)
    y = text_centered(d, 640, 'Made by hand\nin Phuket', font(th['font'], 104), (255, 255, 255, 255), spacing=16)
    d.rounded_rectangle((W // 2 - 70, y + 40, W // 2 + 70, y + 47), 3, fill=th['accent'] + (255,))
    y = text_centered(d, y + 100, 'Send us a message\nto order yours', font('sans', 56), (255, 255, 255, 255))
    text_centered(d, y + 50, HANDLE, font('sans_bold', 60), th['accent'] + (255,))
    return base.convert('RGB')


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])


def build_reel(th):
    tmp = tempfile.mkdtemp(prefix='reel_' + th['slug'] + '_')
    cards = [(title_card(th), 2.4)]
    cards += [(photo_card(th, n, c), 2.7) for n, c in th['items']]
    cards += [(outro_card(th), 2.8)]
    clips = []
    for i, (img, dur) in enumerate(cards):
        p = os.path.join(tmp, 'c%d.png' % i); img.save(p)
        frames = int((dur + T) * FPS)
        z = "1+0.0007*on" if i % 2 == 0 else "1.07-0.0007*on"
        v = os.path.join(tmp, 'c%d.mp4' % i)
        run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', p,
             '-vf', "scale=2160:3840,zoompan=z='%s':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=%d:s=%dx%d:fps=%d,format=yuv420p" % (z, frames, W, H, FPS),
             '-frames:v', str(frames), '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', v])
        clips.append((v, dur))
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for v, _ in clips: cmd += ['-i', v]
    parts, last, off = [], '[0:v]', 0.0
    for i in range(1, len(clips)):
        off += clips[i - 1][1]
        tr = th['trans'][(i - 1) % len(th['trans'])]
        out = '[x%d]' % i
        parts.append('%s[%d:v]xfade=transition=%s:duration=%s:offset=%.2f%s' % (last, i, tr, T, off, out))
        last = out
    outp = os.path.join(OUT_V, '%02d-%s-reel.mp4' % (THEMES.index(th) + 4, th['slug']))
    cmd += ['-filter_complex', ';'.join(parts), '-map', last, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
            '-pix_fmt', 'yuv420p', '-r', str(FPS), '-movflags', '+faststart', '-an', outp]
    run(cmd)
    print('reel', outp)


def palette(imgs, k=5):
    comp = Image.new('RGB', (64 * len(imgs), 64))
    for i, im in enumerate(imgs): comp.paste(im.resize((64, 64)), (64 * i, 0))
    q = comp.quantize(colors=16, method=Image.MEDIANCUT)
    pal = q.getpalette()[:48]
    import colorsys
    def score(cnt_idx):
        cnt, idx = cnt_idx
        c = pal[idx * 3: idx * 3 + 3]
        return cnt * (0.15 + colorsys.rgb_to_hsv(*[v / 255 for v in c])[1])
    counts = sorted(q.getcolors(), key=score, reverse=True)
    out = []
    for _, idx in counts:
        c = tuple(pal[idx * 3: idx * 3 + 3])
        lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        if lum < 22 or lum > 238: continue
        if all(sum(abs(a - b) for a, b in zip(c, o)) > 70 for o in out): out.append(c)
        if len(out) == k: break
    return out


def build_moodboard(th):
    imgs = [load(n) for n, _ in th['items']]
    pal = palette(imgs)
    base = Image.new('RGBA', (1080, 1350), tuple(min(255, int(v * 0.35 + 215)) for v in th['dark']) + (255,))
    d = ImageDraw.Draw(base)
    dark = th['dark'] + (255,)
    d.text((60, 52), 'MOOD BOARD', font=font('sans', 28), fill=dark)
    d.text((60, 92), th['title'].replace('\n', ' '), font=font(th['font'], 58), fill=dark)
    tw, th_h, gap, x0, y0 = 320, 330, 20, 60, 190
    for i, im in enumerate(imgs):
        t = ImageOps.fit(im, (tw, th_h), Image.LANCZOS)
        x, y = x0 + (i % 3) * (tw + gap), y0 + (i // 3) * (th_h + gap)
        base.alpha_composite(rounded(t, 26).convert('RGBA'), (x, y))
    y = y0 + 2 * th_h + gap + 38
    d.text((60, y), 'COLOURS', font=font('sans_bold', 26), fill=dark)
    for i, c in enumerate(pal):
        cx = 60 + i * 196
        d.ellipse((cx, y + 40, cx + 130, y + 170), fill=c + (255,))
        d.text((cx + 8, y + 178), '#%02X%02X%02X' % c, font=font('sans', 24), fill=dark)
    y2 = y + 228
    d.text((60, y2), 'FEELING', font=font('sans_bold', 26), fill=dark)
    d.text((60, y2 + 36), '  ·  '.join(th['keywords']), font=font(th['font'], 40), fill=dark)
    d.text((60, y2 + 110), 'MUSIC', font=font('sans_bold', 26), fill=dark)
    d.text((60, y2 + 146), wrap(d, th['music'], font('sans', 30), 960), font=font('sans', 30), fill=dark)
    d.text((800, 62), HANDLE, font=font('sans_bold', 26), fill=dark)
    outp = os.path.join(OUT_M, 'moodboard-%s.png' % th['slug'])
    base.convert('RGB').save(outp)
    print('moodboard', outp)


if __name__ == '__main__':
    os.makedirs(OUT_V, exist_ok=True); os.makedirs(OUT_M, exist_ok=True)
    want = set(sys.argv[1:])
    for th in THEMES:
        if want and th['slug'] not in want: continue
        build_moodboard(th)
        build_reel(th)
