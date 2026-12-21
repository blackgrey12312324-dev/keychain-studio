#!/usr/bin/env python3
"""More reel FLOWS built from the shop photos (see make_reels.py for the basics).

Flows:  beat     fast hard cuts with a punch-in and a flash on every cut
        grid     a photo wall that builds tile by tile, then lights up one by one
        polaroid polaroids drop onto a pile, slightly tilted
        list     numbered cards that slide up ("5 ways to ...")
        pick     "A or B?" two photos on screen, built to get comments

Usage:  python3 make_reels2.py [slug ...]
Reels go to ai-editor/final-results/, mood boards to ai-editor/references/.
"""
import importlib.util, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('M', os.path.join(HERE, 'make_reels.py'))
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
W, H, FPS = M.W, M.H, M.FPS


def ease(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def back(p):
    p = max(0.0, min(1.0, p)); c = 1.4
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2


class Writer:
    def __init__(self, outp):
        self.p = subprocess.Popen(
            ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H),
             '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
             '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', outp], stdin=subprocess.PIPE)
        self.n = 0

    def put(self, img, count=1):
        b = img.convert('RGB').tobytes()
        for _ in range(count):
            self.p.stdin.write(b); self.n += 1

    def hold(self, img, secs):
        self.put(img, int(secs * FPS))

    def close(self):
        self.p.stdin.close(); self.p.wait()
        if self.p.returncode: raise RuntimeError('ffmpeg failed')


def hf_layer(th):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    M.header_footer(ImageDraw.Draw(lay), th)
    return lay


# ---------------------------------------------------------------- flows

def flow_beat(th, w):
    w.hold(M.title_card(th), 1.3)
    hf = hf_layer(th)
    for i, (n, _) in enumerate(th['items']):
        im = M.load(n)
        bg = M.bg_from(im, th['dark'], blur=40, strength=0.5)
        fgb = M.rounded(ImageOps.fit(im, (1000, 1480), Image.LANCZOS), 38)
        for f in range(16):
            z = 1 + 0.08 * f / 15
            fg = fgb.resize((int(1000 * z), int(1480 * z)), Image.BILINEAR)
            fr = bg.convert('RGBA')
            fr.alpha_composite(fg, ((W - fg.width) // 2, (H - fg.height) // 2 - 20))
            fr.alpha_composite(hf)
            if f < 3:
                fl = Image.new('RGBA', (W, H), (255, 255, 255, int(150 * (1 - f / 3))))
                fr.alpha_composite(fl)
            w.put(fr)
    w.hold(M.outro_card(th), 2.0)


def flow_grid(th, w):
    items = th['items'][:6]
    tw, tht = 470, 480
    pos = [(50 + (i % 2) * (tw + 40), 215 + (i // 2) * (tht + 20)) for i in range(6)]
    tiles = [M.rounded(ImageOps.fit(M.load(n), (tw, tht), Image.LANCZOS), 30) for n, _ in items]
    dim = []
    for t in tiles:
        d = Image.alpha_composite(t, Image.new('RGBA', t.size, th['dark'] + (120,))); d.putalpha(t.split()[3]); dim.append(d)
    glow = Image.radial_gradient('L').resize((W, H)).point(lambda v: int((255 - v) * 0.35))
    light = tuple(min(255, int(c * 2.4 + 30)) for c in th['dark'])
    bg = Image.composite(Image.new('RGB', (W, H), light), Image.new('RGB', (W, H), th['dark']), glow)
    hf = hf_layer(th)
    tfont = M.font(th['font'], 54)
    start = 0.7; step = 0.42; hl0 = start + step * 6 + 0.5; hl = 0.8
    total = hl0 + hl * 6 + 0.4
    for f in range(int(total * FPS)):
        t = f / FPS
        fr = bg.convert('RGBA')
        d = ImageDraw.Draw(fr)
        title = th['title'].replace('\n', ' ')
        tw_ = d.textlength(title, font=tfont)
        d.text(((W - tw_) / 2 + 2, 142), title, font=tfont, fill=(0, 0, 0, 140))
        d.text(((W - tw_) / 2, 140), title, font=tfont, fill=(255, 255, 255, 255))
        k = int((t - hl0) // hl) if t >= hl0 else -1
        if k > 5: k = -1
        for i in range(6):
            p = ease((t - (start + step * i)) / 0.38)
            if p <= 0: continue
            src = dim[i] if (k >= 0 and i != k) else tiles[i]
            s = (0.65 + 0.35 * back(p)) if k < 0 or t < hl0 else 1.0
            if i == k: s = 1.0 + 0.05 * ease((t - hl0 - k * hl) / 0.2)
            sz = (max(1, int(tw * s)), max(1, int(tht * s)))
            tile = src.resize(sz, Image.BILINEAR)
            if p < 1:
                a = tile.split()[3].point(lambda v: int(v * p)); tile.putalpha(a)
            cx, cy = pos[i][0] + tw // 2, pos[i][1] + tht // 2
            fr.alpha_composite(tile, (cx - sz[0] // 2, cy - sz[1] // 2))
            if i == k:
                ImageDraw.Draw(fr).rounded_rectangle((cx - sz[0] // 2, cy - sz[1] // 2, cx + sz[0] // 2, cy + sz[1] // 2), 30, outline=th['accent'] + (255,), width=7)
        if k >= 0:
            cap = items[k][1]
            cf = M.font(th['font'], 58)
            cw = d.textlength(cap, font=cf)
            d.text(((W - cw) / 2 + 2, 1742), cap, font=cf, fill=(0, 0, 0, 150))
            d.text(((W - cw) / 2, 1740), cap, font=cf, fill=th['accent'] + (255,))
        fr.alpha_composite(hf)
        w.put(fr)
    w.hold(M.outro_card(th), 2.4)


def polaroid(im, caption, th, size=(800, 960)):
    card = Image.new('RGBA', size, (250, 247, 240, 255))
    ph = ImageOps.fit(im, (size[0] - 70, size[0] - 70), Image.LANCZOS)
    card.paste(ph, (35, 35))
    d = ImageDraw.Draw(card)
    f = M.font('serif_italic', 54)
    cw = d.textlength(caption, font=f)
    d.text(((size[0] - cw) / 2, size[0] - 35 + (size[1] - size[0]) // 2 - 36), caption, font=f, fill=(50, 45, 40, 255))
    return M.rounded(card, 14)


def flow_polaroid(th, w):
    rnd = random.Random(th['slug'])
    paper = tuple(min(255, int(c * 0.18 + 222)) for c in th['dark'])
    bg = Image.new('RGB', (W, H), paper)
    px = bg.load()
    for _ in range(9000):
        x, y = rnd.randrange(W), rnd.randrange(H); v = rnd.randint(-9, 9)
        c = px[x, y]; px[x, y] = tuple(max(0, min(255, a + v)) for a in c)
    dark = th['dark']
    # title
    t = bg.convert('RGBA'); d = ImageDraw.Draw(t)
    y = M.text_centered(d, 720, th['title'], M.font(th['font'], 110), dark + (255,), shadow=False, spacing=16)
    M.text_centered(d, y + 30, 'Handmade resin art, Phuket', M.font('sans', 46), tuple(int(c * 0.8) for c in dark) + (255,), shadow=False)
    M.text_centered(d, 1810, M.HANDLE, M.font('sans_bold', 38), dark + (255,), shadow=False)
    w.hold(t, 1.6)
    placed = []
    drop = 0.55; hold = 1.15
    for i, (n, cap) in enumerate(th['items'][:6]):
        card = polaroid(M.load(n), cap, th)
        ang = rnd.uniform(-7, 7)
        fx = (W - card.width) // 2 + rnd.randint(-40, 40)
        fy = (H - card.height) // 2 + rnd.randint(-70, 40)
        sh = Image.new('RGBA', (card.width + 80, card.height + 80), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((40, 54, 40 + card.width, 54 + card.height), 14, fill=(0, 0, 0, 120))
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        rot = card.rotate(ang, expand=True, resample=Image.BICUBIC)
        rsh = sh.rotate(ang, expand=True, resample=Image.BICUBIC)
        base_pile = bg.convert('RGBA')
        for (r_, s_, x_, y_) in placed:
            base_pile.alpha_composite(s_, (x_ - (s_.width - r_.width) // 2, y_ - (s_.height - r_.height) // 2 + 14)); base_pile.alpha_composite(r_, (x_, y_))
        for f in range(int((drop + hold) * FPS)):
            p = ease(f / FPS / drop)
            yy = int(-rot.height + (fy - (-rot.height)) * p)
            fr = base_pile.copy()
            ox = (rot.width - card.width) // 2; oy = (rot.height - card.height) // 2
            fr.alpha_composite(rsh, (fx - ox - (rsh.width - rot.width) // 2, yy - oy - (rsh.height - rot.height) // 2 + 14))
            fr.alpha_composite(rot, (fx - ox, yy - oy))
            w.put(fr)
        placed.append((rot, rsh, fx - (rot.width - card.width) // 2, fy - (rot.height - card.height) // 2))
    final = bg.convert('RGBA')
    for (r_, s_, x_, y_) in placed:
        final.alpha_composite(s_, (x_ - (s_.width - r_.width) // 2, y_ - (s_.height - r_.height) // 2 + 14)); final.alpha_composite(r_, (x_, y_))
    w.hold(final, 0.6)
    w.hold(M.outro_card(th), 2.2)


def number_badge(img, n, th):
    fr = img.convert('RGBA'); d = ImageDraw.Draw(fr)
    d.ellipse((50, 150, 220, 320), fill=th['accent'] + (255,))
    f = M.font('sans_bold', 118); s = str(n)
    tw_ = d.textlength(s, font=f)
    d.text((135 - tw_ / 2, 178), s, font=f, fill=th['dark'] + (255,))
    return fr.convert('RGB')


def flow_list(th, w):
    w.hold(M.title_card(th), 2.0)
    prev = M.title_card(th)
    items = th['items'][:5]
    for i, (n, cap) in enumerate(items):
        card = number_badge(M.photo_card(th, n, cap), i + 1, th)
        slide = 0.45
        for f in range(int(slide * FPS)):
            p = ease(f / FPS / slide)
            fr = prev.copy(); fr.paste(card, (0, int(H * (1 - p))))
            w.put(fr)
        w.hold(card, 1.75)
        prev = card
    w.hold(M.outro_card(th), 2.4)


def flow_pick(th, w):
    pairs = [(th['items'][i], th['items'][i + 1]) for i in range(0, 6, 2)]
    w.hold(M.title_card(th), 1.6)
    hf = hf_layer(th)
    qf = M.font(th['font'], 70)
    for r, ((a, la), (b, lb)) in enumerate(pairs):
        ia, ib = M.load(a), M.load(b)
        bg = M.bg_from(ia, th['dark'], blur=50, strength=0.7)
        ta = M.rounded(ImageOps.fit(ia, (940, 660), Image.LANCZOS), 36)
        tb = M.rounded(ImageOps.fit(ib, (940, 660), Image.LANCZOS), 36)
        dur = 3.4
        for f in range(int(dur * FPS)):
            t = f / FPS
            fr = bg.convert('RGBA')
            pa, pb = ease(t / 0.45), ease((t - 0.15) / 0.45)
            fr.alpha_composite(ta, (int(70 - (1 - pa) * 1100), 150))
            fr.alpha_composite(tb, (int(70 + (1 - pb) * 1100), 1020))
            d = ImageDraw.Draw(fr)
            for (cx, cy, lab, cap) in ((140, 190, 'A', la), (940, 1060, 'B', lb)):
                d.ellipse((cx - 60, cy - 60 + 20, cx + 60, cy + 60 + 20), fill=th['accent'] + (255,))
                f2 = M.font('sans_bold', 76); tw_ = d.textlength(lab, font=f2)
                d.text((cx - tw_ / 2, cy - 38 + 20), lab, font=f2, fill=th['dark'] + (255,))
            q = 'Which one is yours?'
            pulse = 1 + 0.03 * (1 if int(t * 3) % 2 == 0 else 0)
            qw = d.textlength(q, font=qf)
            d.text(((W - qw) / 2 + 3, 904), q, font=qf, fill=(0, 0, 0, 160))
            d.text(((W - qw) / 2, 900), q, font=qf, fill=(255, 255, 255, 255))
            cf = M.font('sans', 38)
            for cap, y in ((la, 820), (lb, 1688)):
                cw = d.textlength(cap, font=cf)
                d.text(((W - cw) / 2, y), cap, font=cf, fill=th['accent'] + (255,))
            fr.alpha_composite(hf)
            w.put(fr)
    end = M.outro_card(th).convert('RGBA'); d = ImageDraw.Draw(end)
    M.text_centered(d, 1500, 'Comment A or B', M.font(th['font'], 76), (255, 255, 255, 255))
    w.hold(end, 3.0)


FLOWS = dict(beat=flow_beat, grid=flow_grid, polaroid=flow_polaroid, list=flow_list, pick=flow_pick)

T2 = [
    dict(slug='ocean-fast-cuts', flow='beat', title='OCEAN,\nFAST', dark=(6, 28, 66), accent=(150, 210, 235), font='sans_bold',
         keywords=['Fast', 'Blue', 'Wave', 'Foam'], music='energetic summer beat, 120 BPM, bright and clean',
         caption='Twelve shores in twelve seconds. Which wave is your favourite? Handmade resin from Phuket.',
         tags='#resinart #oceanart #reels #beachvibes #handmade #resincraftcode #epoxyart',
         items=[('canvas-beach', ''), ('g-canvas', ''), ('g-sea-wide', ''), ('g-sea-wide-2', ''), ('g-sea-wide-3', ''), ('g-sea-shells', ''),
                ('g-beach-lounger', ''), ('canvas-sea', ''), ('g-coaster-sea', ''), ('g-round', ''), ('g-woodtray-2', ''), ('g-wood-ocean-stand', '')]),
    dict(slug='colour-rush', flow='beat', title='COLOUR\nRUSH', dark=(60, 20, 60), accent=(255, 200, 120), font='sans_bold',
         keywords=['Bold', 'Layered', 'Rich', 'Bright'], music='punchy upbeat pop beat, 124 BPM, fun',
         caption='A little burst of colour for your feed. Pick your favourite and tell us which one!',
         tags='#colourful #resinart #abstractart #handmade #resincraftcode #artreels #colorpop',
         items=[('abs-purple', ''), ('g-pinkboard-2', ''), ('abs-green', ''), ('g-coaster-stone', ''), ('g-purple-plate', ''), ('g-platter', ''),
                ('g-plum', ''), ('g-feather-canvas', ''), ('abs-plum', ''), ('g-lychee-bowl', ''), ('g-fruit-bowl', ''), ('g-coffee-art', '')]),
    dict(slug='keychain-wall', flow='grid', title='THE KEYCHAIN WALL', dark=(20, 40, 70), accent=(255, 214, 140), font='serif_bold',
         keywords=['Letters', 'Charms', 'Tassels', 'Gold'], music='playful light pop instrumental, claps, bright',
         caption='Letters, charms and tassels. Which one would you pick? DM us your initial.',
         tags='#resinkeychain #personalisedgift #initialkeychain #keychainwall #handmade #resincraftcode',
         items=[('g-key-es', 'E and S'), ('g-key-e', 'Gold tassel E'), ('g-key-k', 'Clear K'), ('g-key-w', 'W with a charm'),
                ('g-key-a-star', 'A with a star'), ('g-key-tail', 'Whale tail')]),
    dict(slug='coaster-collection', flow='grid', title='THE COASTER COLLECTION', dark=(36, 28, 24), accent=(240, 200, 150), font='serif_bold',
         keywords=['Round', 'Sea', 'Stone', 'Night'], music='warm acoustic, relaxed, gentle claps',
         caption='Sea, stone, ink and night sky. Which coaster is your style?',
         tags='#resincoasters #coasters #homedecor #handmade #resincraftcode #epoxyresin',
         items=[('g-coaster-sea', 'Ocean'), ('g-coaster-sea-2', 'Ocean on a tray'), ('g-coaster-sea-3', 'Ocean trio'),
                ('g-coaster-ink', 'Ink blue'), ('g-coaster-stone', 'Terracotta stone'), ('g-night-coaster', 'Night sky')]),
    dict(slug='summer-souvenirs', flow='polaroid', title='SUMMER\nSOUVENIRS', dark=(30, 70, 100), accent=(250, 220, 170), font='serif_italic',
         keywords=['Sunny', 'Sea', 'Shells', 'Memories'], music='dreamy indie acoustic, nostalgic, soft',
         caption='Little pieces of the shore to take home. Handmade in Phuket.',
         tags='#souvenir #phuket #summervibes #oceanresin #handmade #resincraftcode #thailand',
         items=[('g-sea-shells', 'Shells and sand'), ('g-beach-lounger', 'Beach day'), ('g-round-pendant', 'Ocean pendant'),
                ('g-woodtray-2', 'Starfish tray'), ('g-sea-wide-3', 'Deep blue'), ('g-round', 'Sea in a circle')]),
    dict(slug='gift-ideas-polaroid', flow='polaroid', title='GIFT\nIDEAS', dark=(70, 40, 50), accent=(250, 210, 200), font='serif_italic',
         keywords=['Small', 'Sweet', 'Handmade', 'Personal'], music='gentle ukulele and glockenspiel, cute, warm',
         caption='Small handmade gifts that feel personal. Which one would you give?',
         tags='#giftideas #handmadegifts #birthdaygift #personalisedgift #resincraftcode #smallgift',
         items=[('g-bookmark', 'Bookmark'), ('g-key-e', 'Letter keychain'), ('g-hairpin', 'Hair pin'),
                ('g-mosaic-bookmark', 'Mosaic bookmark'), ('g-saeed', 'Named coaster'), ('g-pen-red', 'Flower pen')]),
    dict(slug='five-ways-sea-home', flow='list', title='5 WAYS TO BRING\nTHE SEA HOME', dark=(6, 36, 76), accent=(150, 215, 240), font='serif_bold',
         keywords=['Wall', 'Table', 'Tray', 'Light'], music='calm acoustic with soft waves, hopeful',
         caption='5 ways to bring the sea home. Which one is going on your list? Save this for later!',
         tags='#homedecor #beachhouse #oceandecor #resinart #interiorideas #resincraftcode #decoratingideas',
         items=[('g-canvas', 'A wall canvas'), ('g-coaster-sea', 'Ocean coasters'), ('g-woodtray', 'A serving tray'),
                ('g-wood-ocean-stand', 'A tea light stand'), ('g-paddle', 'A paddle board for snacks')]),
    dict(slug='five-gifts-she-keeps', flow='list', title='5 GIFTS\nSHE WILL KEEP', dark=(64, 36, 60), accent=(255, 214, 190), font='serif_bold',
         keywords=['Thoughtful', 'Small', 'Pretty', 'Personal'], music='warm piano and soft strings, sentimental',
         caption='5 handmade gifts she will actually keep. Save this for the next birthday!',
         tags='#giftguide #birthdaygift #handmadegifts #giftforher #resincraftcode #giftideas',
         items=[('g-key-es-2', 'A letter keychain'), ('g-bookmark', 'A resin bookmark'), ('g-round-pendant', 'An ocean pendant'),
                ('g-birthday-canvas', 'A birthday canvas'), ('g-hairpin', 'A blue hair pin')]),
    dict(slug='pick-your-keychain', flow='pick', title='PICK YOUR\nKEYCHAIN', dark=(20, 40, 70), accent=(255, 214, 140), font='sans_bold',
         keywords=['Choose', 'Compare', 'Comment', 'Match'], music='snappy playful beat, game-show feel, light',
         caption='A or B? Three rounds, three choices. Tell us your picks in the comments!',
         tags='#thisorthat #resinkeychain #pickone #giftideas #resincraftcode #handmade',
         items=[('g-key-es', 'Blue E and S'), ('g-key-w', 'Charm W'), ('g-key-k', 'Clear K'), ('g-key-a-star', 'A with a star'),
                ('g-key-e', 'Gold tassel E'), ('g-key-tail', 'Tiny whale tail')]),
    dict(slug='pick-your-colour', flow='pick', title='WHICH COLOUR\nIS YOU?', dark=(50, 24, 64), accent=(255, 200, 150), font='sans_bold',
         keywords=['Blue', 'Pink', 'Night', 'Sand'], music='upbeat modern beat, confident, fun',
         caption='Ocean blue or plum pink? Sunset or midnight? Pick your colour in the comments.',
         tags='#thisorthat #colorpalette #resinart #handmade #pickone #resincraftcode #artlovers',
         items=[('canvas-sea', 'Ocean blue'), ('g-plum', 'Plum pink'), ('g-pinkboard-2', 'Rose and wood'), ('g-night-round', 'Midnight'),
                ('g-coaster-sea', 'Sea and sand'), ('abs-purple', 'Purple and gold')]),
]


def build(th, idx):
    outp = os.path.join(M.OUT_V, '%02d-%s-reel.mp4' % (idx + 12, th['slug']))
    w = Writer(outp)
    FLOWS[th['flow']](th, w)
    w.close()
    print('reel', outp, round(w.n / FPS, 1), 's')
    mb = dict(th); mb['items'] = th['items'][:6]
    M.build_moodboard(mb)


if __name__ == '__main__':
    want = set(sys.argv[1:])
    for i, th in enumerate(T2):
        if want and th['slug'] not in want: continue
        build(th, i)
