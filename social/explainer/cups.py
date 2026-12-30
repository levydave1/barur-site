"""Gremlin cup game: the gremlin hides under one of 3 cups, they shuffle,
viewers double-tap when their cup lights up (= like), then reveal + punch + CTA.
usage: python3 cups.py out.mp4 [seed]
"""
import sys, math, subprocess, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dkengine import F, text_img, paste, rounded, ease, back, prog, clamp, NAVY, TQ, TQL, TQD, PAPER, STONE, LOGO

W, H, FPS = 1080, 1920, 30
UP = '/mnt/user-data/uploads/'
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TTS = REPO + '/social/tts/out/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/cups.mp4'
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 7
LEVEL = int(os.environ.get('LEVEL', 1)); GAME = int(os.environ.get('GAME', 1))
LEVEL_COLORS = {1: (38, 166, 84), 2: (232, 178, 20), 3: (238, 120, 28), 4: (214, 48, 48), 5: (112, 48, 168)}
CUP_COLORS = {1: (17, 151, 138), 2: (38, 108, 204), 3: (214, 160, 36), 4: (206, 66, 58), 5: (126, 72, 188)}
LCOL = LEVEL_COLORS[LEVEL]; CCOL = CUP_COLORS[GAME]
# per-episode: punch VO, its 3 on-screen lines, when lines 2/3 start inside the VO, cup the gremlin ends under (1=right)
EPISODES = {
    (1, 1): dict(vo='cups-punch2', lines=('תפסתם אותו? יפה.', 'אבל גם הבנק יודע להחביא...', 'בעיקר את העלות האמיתית.'), p2=2.35, p3=4.55, target=3),
    (1, 2): dict(vo='cups-p12', lines=('מצאתם? כל הכבוד.', 'בבנק...', 'את הכוס הזאת אף אחד לא מרים.'), p2=2.5, p3=3.63, target=1),
    (1, 3): dict(vo='cups-p13', lines=('ניצחתם? יופי.', 'רק שבבנק...', 'הכוסות מסתובבות שלושים שנה.'), p2=2.42, p3=3.74, target=2),
    (1, 4): dict(vo='cups-p14', lines=('קל, נכון?', 'עכשיו תנסו למצוא אותו...', 'בתוך שלושה מסלולים.'), p2=1.6, p3=3.55, target=3),
    (1, 5): dict(vo='cups-p15', lines=('סיימתם את רמה 1.', 'הבנק?', 'הוא עוד לא התחיל לערבב.'), p2=1.95, p3=2.92, target=1),
}
EP = EPISODES[(LEVEL, GAME)]
def mixc(c, o, f): return tuple(int(a * (1 - f) + b * f) for a, b in zip(c, o))
PREVIEW = os.environ.get('PREVIEW')
YEL = (255, 214, 64); RED = (235, 60, 60); WHITE = (255, 255, 255)

def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)

# ---------------- assets ----------------
def keyed(path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = g - np.maximum(r, b)
    al = 1 - np.clip((d - 25) / 70, 0, 1)
    g2 = np.where(d > 0, np.maximum(r, b) + d * 0.15, g)
    out = np.dstack([r, g2, b, al * 255]).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(out, 'RGBA'); im = im.crop(im.getbbox())
    return im

GREM = keyed(UP + 'b2602a2e-___________________________.png')   # peeking over an edge
GREM = GREM.resize((350, int(GREM.height * 350 / GREM.width)), Image.LANCZOS)

def outlined(t, size, color, w=700, stroke=10):
    f = F(size, w); d = ImageDraw.Draw(Image.new('L', (1, 1)))
    b = d.textbbox((0, 0), t, font=f, direction='rtl', language='he', stroke_width=stroke)
    im = Image.new('RGBA', (b[2] - b[0] + 24, b[3] - b[1] + 24), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12 - b[0], 12 - b[1]), t, font=f, fill=color + (255,), direction='rtl', language='he',
                            stroke_width=stroke, stroke_fill=(12, 22, 38, 255))
    return im

# background: navy stage + spotlight + table
def make_bg():
    y = np.linspace(0, 1, H)[:, None]
    top = np.array([22, 52, 86]); bot = np.array([8, 22, 40])
    bg = (top * (1 - y) + bot * y)[..., None].repeat(1, 2) if False else None
    arr = np.zeros((H, W, 3), np.float32)
    for c in range(3): arr[..., c] = top[c] * (1 - y) + bot[c] * y
    yy, xx = np.mgrid[0:H, 0:W]
    spot = np.exp(-(((xx - W / 2) / 520) ** 2 + ((yy - 1150) / 620) ** 2))
    arr += spot[..., None] * np.array([30, 110, 100]) * 0.55
    back_ = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert('RGBA')
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # table (perspective)
    d.polygon([(-40, 1500), (W + 40, 1500), (W - 60, 1180), (60, 1180)], fill=(236, 230, 216))
    d.rectangle([0, 1500, W, 1560], fill=TQ)
    for yy in range(1560, H):
        f = (yy - 1560) / (H - 1560); d.line([(0, yy), (W, yy)], fill=(int(10 + 8 * (1 - f)), int(70 * (1 - f) + 30), int(66 * (1 - f) + 40)))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([0, 1500, W, 1520], fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    return back_, im
_bg = Image.open(os.path.dirname(os.path.abspath(__file__)) + '/assets/bankbg.jpg').convert('RGB')
_bg = _bg.resize((W, int(_bg.height * W / _bg.width)), Image.LANCZOS).crop((0, 0, W, H))
_bg = Image.blend(_bg, Image.new('RGB', (W, H), (8, 16, 30)), 0.22 + 0.08 * (LEVEL - 1))
if LEVEL > 1:   # each level: darker edges + more red-gold from the vault
    _yy, _xx = np.mgrid[0:H, 0:W]
    _v = np.clip(((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H * 0.45) / (H * 0.6)) ** 2, 0, 1)[..., None]
    _a = np.asarray(_bg).astype(np.float32)
    _a *= 1 - _v * 0.18 * (LEVEL - 1)
    _a[..., 0] *= 1 + 0.05 * (LEVEL - 1); _a[..., 2] *= 1 - 0.05 * (LEVEL - 1)
    _bg = Image.fromarray(_a.clip(0, 255).astype(np.uint8))
BG = _bg.convert('RGBA'); TABLE = Image.new('RGBA', (W, H), (0, 0, 0, 0))

# banker: keyed, cut just below the paws with a soft fade
_b = keyed(os.path.dirname(os.path.abspath(__file__)) + '/assets/banker1.jpg')
BW = 700
_b = _b.resize((BW, int(_b.height * BW / _b.width)), Image.LANCZOS)
CUT = int(_b.height * 0.86)
_b = _b.crop((0, 0, BW, CUT))
_fa = np.asarray(_b.getchannel('A')).astype(np.float32)
_fa[-40:] *= np.linspace(1, 0, 40)[:, None]
_b.putalpha(Image.fromarray(_fa.astype(np.uint8)))
BANKER = _b
BANKER_BOTTOM = 1352

CW, CH = 280, 330   # cup bottom-rim width, height
def make_cup(glow=False, base=None):
    base = base or CCOL
    S = 2; w, h = (CW + 80) * S, (CH + 80) * S
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = w / 2; rim = h - 40 * S; top = rim - CH * S
    bw, tw_ = CW * S / 2, CW * S * 0.36
    # body gradient
    body = Image.new('RGBA', (w, h), (0, 0, 0, 0)); bd = ImageDraw.Draw(body)
    for i in range(int(2 * bw)):
        xx = cx - bw + i; f = i / (2 * bw)
        shade = 0.55 + 0.75 * math.exp(-((f - 0.33) / 0.22) ** 2) * 0.6 + 0.25 * (1 - abs(f - 0.5) * 2)
        col = tuple(int(clamp(c * shade, 0, 255)) for c in (base if not glow else mixc(base, (255, 255, 255), 0.3)))
        bd.line([(xx, 0), (xx, h)], fill=col + (255,))
    m = Image.new('L', (w, h), 0); md = ImageDraw.Draw(m)
    md.polygon([(cx - bw, rim), (cx + bw, rim), (cx + tw_, top), (cx - tw_, top)], fill=255)
    md.ellipse([cx - bw, rim - 22 * S, cx + bw, rim + 22 * S], fill=255)
    md.ellipse([cx - tw_, top - 16 * S, cx + tw_, top + 16 * S], fill=255)
    im.paste(body, (0, 0), m)
    d = ImageDraw.Draw(im)
    d.ellipse([cx - tw_, top - 16 * S, cx + tw_, top + 16 * S], fill=mixc(base, (255, 255, 255), 0.55) + (255,))   # top (closed bottom of cup)
    # rings
    for k, yy in enumerate([0.22, 0.30]):
        y0 = top + (rim - top) * yy; hw = tw_ + (bw - tw_) * yy
        d.arc([cx - hw, y0 - 14 * S, cx + hw, y0 + 14 * S], 0, 180, fill=mixc(base, (0, 0, 0), 0.55) + (255,), width=5 * S)
    d.arc([cx - bw, rim - 22 * S, cx + bw, rim + 22 * S], 0, 180, fill=mixc(base, (255, 255, 255), 0.62) + (255,), width=8 * S)
    # highlight
    hl = Image.new('RGBA', (w, h), (0, 0, 0, 0)); hd = ImageDraw.Draw(hl)
    hd.polygon([(cx - bw * 0.62, rim - 30 * S), (cx - bw * 0.42, rim - 30 * S), (cx - tw_ * 0.35, top + 30 * S), (cx - tw_ * 0.6, top + 30 * S)], fill=(255, 255, 255, 80))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(6 * S)))
    im = im.resize((w // S, h // S), Image.LANCZOS)
    return im   # anchor: center-x, rim at (h-40)
CUP = make_cup(); CUP_G = make_cup(True)
CUP_RIM_OFF = CUP.height - 40

SHADOW = Image.new('RGBA', (CW + 120, 90), (0, 0, 0, 0))
ImageDraw.Draw(SHADOW).ellipse([10, 15, CW + 110, 75], fill=(0, 0, 0, 110)); SHADOW = SHADOW.filter(ImageFilter.GaussianBlur(10))
HOLE = Image.new('RGBA', (CW + 20, 70), (0, 0, 0, 0))
ImageDraw.Draw(HOLE).ellipse([0, 0, CW + 20, 70], fill=(30, 22, 18, 255)); HOLE = HOLE.filter(ImageFilter.GaussianBlur(2))

def heart(size, color=(254, 44, 85)):
    S = 4; s = size * S; im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = []
    for i in range(200):
        t = 2 * math.pi * i / 200
        x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((s / 2 + x * s / 36, s / 2 - y * s / 36 + s * 0.04))
    d.polygon(pts, fill=color + (255,))
    return im.resize((size, size), Image.LANCZOS)
def hand_icon(size=230):
    S = 4; w = h = size * S; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def shapes(dr, grow, col):
        g = grow * S
        dr.rounded_rectangle([0.36 * w - g, 0.02 * h - g, 0.52 * w + g, 0.62 * h + g], radius=0.08 * w + g, fill=col)   # index finger
        dr.rounded_rectangle([0.30 * w - g, 0.40 * h - g, 0.86 * w + g, 0.92 * h + g], radius=0.16 * w + g, fill=col)   # palm
        for i, fx in enumerate((0.52, 0.64, 0.76)):
            dr.rounded_rectangle([fx * w - g, (0.36 + 0.02 * i) * h - g, (fx + 0.13) * w + g, 0.62 * h + g], radius=0.06 * w + g, fill=col)
        dr.rounded_rectangle([0.14 * w - g, 0.50 * h - g, 0.42 * w + g, 0.66 * h + g], radius=0.08 * w + g, fill=col)  # thumb
    shapes(d, 9, (12, 22, 38, 255)); shapes(d, 0, (255, 255, 255, 255))
    for fx in (0.52, 0.64, 0.76):
        d.line([(fx * w + 2, 0.50 * h), (fx * w + 2, 0.62 * h)], fill=(170, 180, 195, 255), width=3 * S)
    return im.resize((size, size), Image.LANCZOS)
HAND = hand_icon()

XS = {0: 868, 1: 540, 2: 212}      # position index -> x  (1 = right, numbered RTL)
RIM_Y = 1462
NUMS = {i: outlined(str(i + 1), 120, WHITE, stroke=10) for i in range(3)}
SLOTNUM = {i: text_img(str(i + 1), 50, (226, 196, 150), 700) for i in range(3)}

# ---------------- timeline ----------------
T_INTRO = 3.4
def gen_swaps(seed):
    random.seed(seed)
    sw = []; t = T_INTRO + 0.15; dur = 0.62; pos = 1   # gremlin starts center
    pairs = [(0, 1), (1, 2), (0, 2)]; last = None
    for k in range(10):
        a, b = random.choice([pp for pp in pairs if pp != last]); last = (a, b)
        sw.append((t, dur, a, b)); t += dur + 0.06
        if pos == a: pos = b
        elif pos == b: pos = a
        dur = max(0.30, dur * 0.9)
    return sw, pos, t
SEED = 7 if (LEVEL, GAME) == (1, 1) else LEVEL * 1000 + GAME * 37
while True:
    swaps, GPOS, t = gen_swaps(SEED)
    if GPOS == EP['target'] - 1: break
    SEED += 1
T_SHUF_END = t + 0.1
T_CHOOSE = T_SHUF_END            # instruction
T_CYCLE = T_CHOOSE + 3.3         # highlights start
HL = 1.45
T_LOCK = T_CYCLE + 3 * HL
T_REVEAL = T_LOCK + 0.9
empties = [i for i in (0, 1, 2) if i != GPOS]
LIFTS = {empties[0]: T_REVEAL, empties[1]: T_REVEAL + 0.6, GPOS: T_REVEAL + 1.6}
T_PUNCH = T_REVEAL + 2.6
T_CRAZY = T_PUNCH + 2.0          # cups drop + crazy shuffle under "spin much faster"
T_END = T_PUNCH + 5.0
END_VO_SKIP = 4.22
TOTAL = T_END + 7.0

def cup_state(cup, t):
    """cup = id (identity, starts at position id). returns (x, yoff, scale, depth)"""
    p = cup; x = XS[p]; yo = 0; sc = 1; dep = 0
    for (t0, d, a, b) in swaps:
        if t < t0: break
        if p not in (a, b): continue
        other = b if p == a else a
        if t >= t0 + d: p = other; continue
        f = ease_io((t - t0) / d)
        x = XS[p] + (XS[other] - XS[p]) * f
        sgn = 1 if p == a else -1
        yo = sgn * 55 * math.sin(math.pi * f); sc = 1 + sgn * 0.08 * math.sin(math.pi * f); dep = sgn
        return x, yo, sc, dep, p
    return XS[p], 0, 1, 0, p

def crazy_state(cup, t):
    """fast fake shuffle (punch section): cups orbit"""
    tt = t - T_CRAZY
    ph = tt * 7.5 + cup * 2 * math.pi / 3
    amp = 300 * ease(prog(tt, 0, 0.4))
    return 540 + amp * math.sin(ph), -50 * math.cos(ph) * ease(prog(tt, 0, 0.4)), 1 - 0.08 * math.cos(ph)

def lift_y(pos, t):
    # intro: all lifted, drop at 2.4
    if t < T_INTRO:
        if t < 2.4: return -150
        f = prog(t, 2.4, 0.35); return -150 * (1 - f ** 2) + (0 if f < 1 else -18 * math.sin(math.pi * prog(t, 2.75, 0.2)))
    if pos in LIFTS and t >= LIFTS[pos]:
        f = ease(prog(t, LIFTS[pos], 0.4))
        down = ease(prog(t, T_CRAZY - 0.35, 0.3)) if t < T_END else 1
        return -150 * f * (1 - down)
    return 0

# ---------------- text ----------------
TITLE_S = outlined('שדון הריבית', 58, YEL, stroke=7)
def make_banner():
    t = text_img(f'רמה {LEVEL}  •  משחקון {GAME}', 66, WHITE, 700)
    pw, ph = t.width + 110, 196
    b = rounded(pw, ph, ph // 2, LCOL + (255,), shadow=True)
    hi = Image.new('RGBA', b.size, (0, 0, 0, 0))
    ImageDraw.Draw(hi).rounded_rectangle([30 + 14, 30 + 8, 30 + pw - 14, 30 + 70], 40, fill=(255, 255, 255, 40))
    b.alpha_composite(hi)
    ImageDraw.Draw(b).rounded_rectangle([30, 30, 30 + pw, 30 + ph], ph // 2, outline=(255, 255, 255, 230), width=5)
    paste(b, t, b.width / 2, 30 + 62)
    return b
def dot(on, done):
    im = Image.new('RGBA', (60, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if on: d.ellipse([4, 4, 56, 56], fill=WHITE + (255,))
    elif done: d.ellipse([12, 12, 48, 48], fill=(255, 255, 255, 200))
    else: d.ellipse([12, 12, 48, 48], outline=(255, 255, 255, 150), width=4)
    return im
DOTS = [dot(i + 1 == GAME, i + 1 < GAME) for i in range(5)]
BANNER = make_banner()
for _i in range(5): paste(BANNER, DOTS[_i].resize((44, 44), Image.LANCZOS), BANNER.width / 2 + (2 - _i) * 52, 30 + 148)
CHIP_T = text_img(f'רמה {LEVEL} · {GAME}/5', 36, WHITE, 700)
CHIP = rounded(CHIP_T.width + 44, 60, 30, LCOL + (235,)); paste(CHIP, CHIP_T, CHIP.width / 2, CHIP.height / 2 - 2)
TITLE = outlined('משחק הכוסות', 116, WHITE, stroke=11)
FOLLOW = outlined('עקבו אחרי השדון', 84, WHITE, stroke=9)
I1 = outlined('הקישו פעמיים', 104, YEL, stroke=10)
I2 = outlined('כשהכוס שלכם נדלקת', 78, WHITE, stroke=9)
LOCK = outlined('ננעל!', 130, YEL, stroke=12)
EMPTY = outlined('ריק', 70, WHITE, stroke=8)
FOUND = outlined('הנה הוא!', 110, YEL, stroke=11)
P1 = outlined(EP['lines'][0], 86, WHITE, stroke=9)
P2 = outlined(EP['lines'][1], 72 if len(EP['lines'][1]) > 14 else 84, YEL, stroke=9)
P3 = outlined(EP['lines'][2], 80 if len(EP['lines'][2]) < 24 else 72, YEL, stroke=10)

LOGO_END = Image.open(f'{LOGO}/logo-horizontal-color.png').convert('RGBA')
LOGO_END = LOGO_END.resize((560, int(LOGO_END.height * 560 / LOGO_END.width)), Image.LANCZOS)
E1 = text_img('העלויות הנסתרות במשכנתה', 64, NAVY, 700)
E2 = text_img('לא תמיד נראות לעין.', 64, NAVY, 700)
E3 = text_img('אבל אנחנו יודעים איפה לחפש.', 58, TQ, 700)
E4 = text_img('כתבו בתגובות: איזו כוס נעלתם?', 50, NAVY, 600)
E5 = text_img('בדיקה ב-2 דקות · הקישור בפרופיל', 42, STONE, 500)
PILL = rounded(E4.width + 70, 96, 48, (255, 255, 255, 255), shadow=True)

def tap_fx(im, x, y, tt):
    """double tap ripple + heart around (x,y); tt = time since highlight start"""
    for k, t0 in enumerate((0.35, 0.55)):
        q = prog(tt, t0, 0.45)
        if 0 < q < 1:
            r = 40 + 130 * ease(q); a = int(230 * (1 - q))
            ImageDraw.Draw(im, 'RGBA').ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, a), width=10)
    # hand: fingertip at (x, y); presses at each tap
    press = 0
    for t0 in (0.30, 0.50):
        press = max(press, math.sin(math.pi * clamp((tt - t0) / 0.14)))
    al = ease(prog(tt, 0.0, 0.2)) * (1 - prog(tt, HL - 0.2, 0.2))
    sc = 1 - 0.12 * press
    paste(im, HAND, x + HAND.width * 0.06 * sc, y + HAND.height * 0.48 * sc + 12 * press, scale=sc, alpha=al)

def banker_pose(t):
    """x offset, y offset, angle, scale"""
    dx = 0; dy = 6 * math.sin(t * 3.1); ang = 1.5 * math.sin(t * 1.7); sc = 1
    for (t0, d, a_, b_) in swaps:
        if t0 - 0.1 <= t < t0 + d + 0.1:
            f = math.sin(math.pi * clamp((t - t0) / d))
            mid = (XS[a_] + XS[b_]) / 2 - 540
            dx = mid * 0.25 * f; ang = -mid / 300 * 6 * f + 3 * math.sin(t * 14) * f; dy -= 10 * f
    if T_CRAZY <= t < T_END:
        k = ease(prog(t, T_CRAZY, 0.3)); dx = 40 * math.sin((t - T_CRAZY) * 7.5) * k; ang = 6 * math.sin((t - T_CRAZY) * 7.5) * k
    if T_REVEAL - 0.1 <= t < T_PUNCH:          # jolt when the gremlin is exposed
        q = prog(t, LIFTS[GPOS], 0.5)
        if 0 < q < 1: dy += -30 * math.sin(math.pi * q); ang += 4 * math.sin(q * 25) * (1 - q)
    return dx, dy, ang, sc

def draw_banker(im, t):
    if t >= T_END + 0.4: return
    dx, dy, ang, sc = banker_pose(t)
    b = BANKER.rotate(ang, resample=Image.BICUBIC, expand=True, center=(BW / 2, CUT)) if abs(ang) > 0.2 else BANKER
    a = ease(prog(t, 0.0, 0.4))
    paste(im, b, 540 + dx, BANKER_BOTTOM - b.height / 2 + dy + 60 * (1 - a), alpha=a)

# ---------------- frame ----------------
def frame(t):
    im = BG.copy()
    draw_banker(im, t)
    im.alpha_composite(TABLE)
    for i in range(3): paste(im, SLOTNUM[i], XS[i], 1572)
    crazy = T_CRAZY <= t < T_END
    # cups
    items = []
    for c in range(3):
        if crazy:
            x, yo, sc = crazy_state(c, t); dep = -math.cos((t - T_CRAZY) * 7.5 + c * 2 * math.pi / 3); p = None
            ly = 0
        else:
            x, yo, sc, dep, p = cup_state(c, t)
            ly = lift_y(p, t)
        items.append((dep, c, x, yo, sc, p, ly))
    # gremlin (under its cup, drawn before cups). visible when its cup lifted.
    gx = XS[GPOS] if t >= T_SHUF_END else (cup_state(1, t)[0])
    show_g = (t < T_INTRO) or (T_REVEAL <= t < T_CRAZY) or t >= T_END
    if show_g and t < T_END:
        hole_x = gx
        glift = -lift_y(GPOS if t >= T_INTRO else 1, t)
        paste(im, HOLE, hole_x, RIM_Y - 4, scale=0.88, alpha=clamp(glift / 120))
        g = GREM
        if t < T_INTRO:
            q = prog(t, 0.45, 0.4); rise = back(q) if q < 1 else 1
            rise *= 1 - ease(prog(t, 2.35, 0.2))
            wig = math.sin(t * 9) * 4
        else:
            q = prog(t, LIFTS[GPOS] + 0.15, 0.4); rise = back(q) if q < 1 else 1
            wig = math.sin(t * 9) * 4
        if rise > 0.02:
            gh = int(g.height * min(1.05, rise)); top = RIM_Y + 8 - gh
            crop = g.crop((0, 0, g.width, gh)) if False else g
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            layer.alpha_composite(g, (int(hole_x - g.width / 2 + wig), int(RIM_Y + 8 - g.height * rise)))
            clip = Image.new('L', (W, H), 0); ImageDraw.Draw(clip).rectangle([0, 0, W, RIM_Y + 6], fill=255)
            a = Image.fromarray((np.asarray(layer.getchannel('A')).astype(np.uint16) * np.asarray(clip) // 255).astype(np.uint8))
            layer.putalpha(a); im.alpha_composite(layer)
    # highlight index
    hl = None
    if T_CYCLE <= t < T_LOCK:
        hl = int((t - T_CYCLE) // HL)
    for dep, c, x, yo, sc, p, ly in sorted(items):
        paste(im, SHADOW, x, RIM_Y + 8 + yo * 0.3, scale=sc, alpha=1 - min(1, -ly / 150))
        cup = CUP
        if hl is not None and p == hl: cup = CUP_G
        cup_a = 1 - clamp(-ly / 150)
        lift_lock = (T_LOCK <= t < T_REVEAL)
        s = sc
        cw, chh = cup.width * s, cup.height * s
        cy = RIM_Y + yo + ly - (CUP_RIM_OFF - cup.height / 2) * s
        if hl is not None and p == hl:
            tt = t - T_CYCLE - hl * HL
            glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(glow).ellipse([x - 200, cy - 230, x + 200, cy + 200], fill=(255, 230, 120, int(120 * (0.8 + 0.2 * math.sin(tt * 12)))))
            im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
            s *= 1 + 0.05 * back(prog(tt, 0, 0.25)) * (1 - prog(tt, HL - 0.2, 0.2))
        paste(im, cup, x, cy, scale=s, alpha=cup_a)
    # ---- overlays ----
    if t < T_END:
        a = 1 - ease(prog(t, T_INTRO - 0.4, 0.3))
        paste(im, TITLE_S, W / 2, 225, alpha=ease(prog(t, 0.0, 0.3)) * a)
        paste(im, TITLE, W / 2, 318, scale=0.6 + 0.4 * back(prog(t, 0.05, 0.4)), alpha=ease(prog(t, 0.05, 0.3)) * a)
        q = prog(t, 0.35, 0.4)
        paste(im, BANNER, W / 2, 465, scale=(0.5 + 0.5 * back(q)) * (1 + 0.02 * math.sin(t * 7)), alpha=ease(q) * a)
    if T_INTRO - 0.4 <= t < T_END:
        q = prog(t, T_INTRO - 0.2, 0.35); paste(im, CHIP, W - 40 - CHIP.width / 2, 215, alpha=ease(q) * (1 - prog(t, T_END - 0.3, 0.3)))
    if T_INTRO - 0.2 <= t < T_SHUF_END:
        q = prog(t, T_INTRO - 0.2, 0.35); paste(im, FOLLOW, W / 2, 360, scale=0.7 + 0.3 * back(q), alpha=ease(q) * (1 - prog(t, T_SHUF_END - 0.3, 0.3)))
    if T_CHOOSE <= t < T_LOCK:
        a = 1 - prog(t, T_LOCK - 0.2, 0.2)
        q = prog(t, T_CHOOSE, 0.35); paste(im, I1, W / 2, 330, scale=0.6 + 0.4 * back(q), alpha=ease(q) * a)
        q = prog(t, T_CHOOSE + 0.4, 0.35); paste(im, I2, W / 2, 450, alpha=ease(q) * a)
    if hl is not None:
        tt = t - T_CYCLE - hl * HL
        x = XS[hl]
        paste(im, NUMS[hl], x, 1035, scale=0.5 + 0.5 * back(prog(tt, 0, 0.3)), alpha=ease(prog(tt, 0, 0.2)) * (1 - prog(tt, HL - 0.15, 0.15)))
        tap_fx(im, x, RIM_Y - 190, tt)
    if T_LOCK <= t < T_REVEAL + 0.3:
        q = prog(t, T_LOCK, 0.3); paste(im, LOCK, W / 2, 380, scale=0.5 + 0.5 * back(q), alpha=ease(q) * (1 - prog(t, T_REVEAL, 0.3)))
    if T_REVEAL <= t < T_PUNCH:
        for e in empties:
            q = prog(t, LIFTS[e] + 0.25, 0.25)
            paste(im, EMPTY, XS[e], RIM_Y - 80, scale=0.7 + 0.3 * back(q), alpha=ease(q) * (1 - prog(t, T_PUNCH - 0.3, 0.3)))
        q = prog(t, LIFTS[GPOS] + 0.3, 0.3)
        paste(im, FOUND, W / 2, 380, scale=0.5 + 0.5 * back(q), alpha=ease(q) * (1 - prog(t, T_PUNCH - 0.2, 0.2)))
        if LIFTS[GPOS] <= t < LIFTS[GPOS] + 0.15:
            im.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(150 * (1 - (t - LIFTS[GPOS]) / 0.15)))))
    if T_PUNCH <= t < T_END:
        a = 1 - prog(t, T_END - 0.25, 0.25)
        q = prog(t, T_PUNCH + 0.05, 0.3); paste(im, P1, W / 2, 300, scale=0.7 + 0.3 * back(q), alpha=ease(q) * a)
        q = prog(t, PUNCH2, 0.3); paste(im, P2, W / 2, 425, alpha=ease(q) * a)
        q = prog(t, PUNCH3, 0.3); paste(im, P3, W / 2, 540, scale=0.7 + 0.3 * back(q), alpha=ease(q) * a)
    if t >= T_END:
        im = endcard(t - T_END, im)
    return im

def endcard(tt, under):
    im = Image.new('RGBA', (W, H), PAPER + (255,))
    a = ease(prog(tt, 0, 0.35))
    if a < 1:
        under = under.copy(); under.alpha_composite(Image.new('RGBA', (W, H), PAPER + (int(255 * a),))); im = under
    for img, y, t0 in ((E1, 640, E_T[0]), (E2, 730, E_T[1]), (E3, 850, E_T[2])):
        q = prog(tt, t0, 0.35); paste(im, img, W / 2, y + 20 * (1 - ease(q)), alpha=ease(q))
    q = prog(tt, E_T[3], 0.45); paste(im, LOGO_END, W / 2, 1080, scale=0.9 + 0.1 * ease(q), alpha=ease(q))
    q = prog(tt, E_T[3] + 0.4, 0.35)
    paste(im, PILL, W / 2, 1290, scale=0.8 + 0.2 * back(q), alpha=ease(q)); paste(im, E4, W / 2, 1290, scale=0.8 + 0.2 * back(q), alpha=ease(q))
    q = prog(tt, E_T[3] + 0.8, 0.35); paste(im, E5, W / 2, 1420, alpha=ease(q))
    return im

# ---------------- audio ----------------
SR = 44100
def load_mp3(p, skip=0):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(skip), '-i', p, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(out, np.int16).astype(np.float32) / 32768

def dur_of(p, skip=0): return len(load_mp3(p, skip)) / SR

VO = [('cups-intro.mp3', 0.75, 0), ('cups-choose.mp3', None, 0), ('cups-punch.mp3', None, 0)]
have_vo = all(os.path.exists(TTS + v) for v in ('cups-intro.mp3', 'cups-choose.mp3', EP['vo'] + '.mp3', 'cups-end2.mp3'))
VO[1] = ('cups-choose.mp3', T_CHOOSE + 0.05, 0); VO[2] = (EP['vo'] + '.mp3', T_PUNCH + 0.05, 0)
# punch sync: "tafastem oto? yafe." then "babank..." -- approximate split points (refined from silence detection)
PUNCH2, PUNCH3 = T_PUNCH + 1.6, T_PUNCH + 2.7
E_T = [0.2, 1.4, 2.8, 4.3]

def silences(x, thr=0.02, min_len=0.12):
    env = np.convolve(np.abs(x), np.ones(441) / 441, 'same'); quiet = env < thr; res = []; i = 0
    n = len(x)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            if (j - i) / SR >= min_len: res.append((i / SR, j / SR))
            i = j
        else: i += 1
    return res

if have_vo:
    pv = load_mp3(TTS + EP['vo'] + '.mp3')
    PUNCH2 = T_PUNCH + 0.05 + EP['p2']; PUNCH3 = T_PUNCH + 0.05 + EP['p3']
    T_CRAZY = PUNCH2 - 0.1
    T_END = T_PUNCH + 0.05 + len(pv) / SR + 0.5
    END_VO_SKIP = 0
    ev = load_mp3(TTS + 'cups-end2.mp3')
    E_T = [0.15, 1.9, 4.15, 6.9]
    TOTAL = T_END + len(ev) / SR + 2.0

def tone(f, d, vol=0.3, decay=8, shape='sine'):
    n = int(d * SR); tt = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * tt) if shape == 'sine' else np.sign(np.sin(2 * np.pi * f * tt)) * 0.5
    return w * np.exp(-tt * decay) * vol
def noise(d, vol=0.3, lo=300, hi=3000, env=None):
    n = int(d * SR); x = np.random.randn(n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR); X[(fr < lo) | (fr > hi)] = 0; x = np.fft.irfft(X, n)
    x /= np.abs(x).max() + 1e-9
    e = env(np.arange(n) / n) if env else np.ones(n)
    return x * e * vol

def build_audio(path):
    n = int((TOTAL + 0.5) * SR); mix = np.zeros(n, np.float32); vo = np.zeros(n, np.float32)
    def add(buf, x, t, target=None):
        target = mix if target is None else target
        i = int(t * SR); x = x[:max(0, len(target) - i)]; target[i:i + len(x)] += x
    # music: soft bouncy loop (bass + pluck), 120 bpm
    beat = 0.5; notes = [196, 247, 294, 247, 220, 262, 330, 262]
    t = 0; k = 0
    while t < T_END + 0.3:
        add(None, tone(notes[k % 8] / 2, 0.45, 0.16, 6), t)
        add(None, tone(notes[(k + 2) % 8] * 2, 0.25, 0.05, 14), t + 0.25)
        t += beat; k += 1
    # sfx
    add(None, tone(880, 0.25, 0.25, 18) + tone(1320, 0.25, 0.12, 18), 0.5)            # pop
    add(None, noise(0.25, 0.35, 60, 400, lambda u: np.exp(-u * 8)), 2.72)             # drop thud
    for (t0, d, a, b) in swaps:
        add(None, noise(d, 0.16, 800, 5000, lambda u: np.sin(np.pi * u) ** 2), t0)    # whoosh
    for i in range(3):
        t0 = T_CYCLE + i * HL
        add(None, tone(660 + 110 * i, 0.3, 0.18, 10), t0)
        for dt in (0.35, 0.55): add(None, noise(0.05, 0.25, 1500, 6000, lambda u: np.exp(-u * 30)), t0 + dt)
    add(None, tone(523, 0.5, 0.25, 5) + tone(784, 0.5, 0.15, 5), T_LOCK)               # lock ding
    for e in empties: add(None, tone(220, 0.3, 0.2, 9), LIFTS[e] + 0.1)
    dr = noise(1.0, 0.2, 100, 1200, lambda u: (0.4 + 0.6 * u) * (0.6 + 0.4 * np.sin(u * 2 * np.pi * 18)))
    add(None, dr, LIFTS[GPOS] - 1.0)
    add(None, tone(523, 0.6, 0.25, 4) + tone(659, 0.6, 0.2, 4) + tone(784, 0.6, 0.2, 4), LIFTS[GPOS] + 0.1)
    for k in range(int((T_END - T_CRAZY) / 0.14)):
        add(None, noise(0.12, 0.08, 1000, 5000, lambda u: np.sin(np.pi * u) ** 2), T_CRAZY + k * 0.14)
    # vo
    if have_vo:
        for name, t0, sk in VO: add(None, load_mp3(TTS + name, sk) * 1.0, t0, vo)
        add(None, load_mp3(TTS + 'cups-end2.mp3'), T_END + 0.15, vo)
    env = np.convolve((np.abs(vo) > 0.01).astype(np.float32), np.ones(int(0.25 * SR)) / (0.25 * SR), 'same')
    duck = 1 - 0.6 * np.clip(env * 3, 0, 1)
    fade = np.ones(n); fe = int((T_END + 0.6) * SR); fade[int(T_END * SR):fe] = np.linspace(1, 0.25, fe - int(T_END * SR))[:len(fade[int(T_END * SR):fe])]; fade[fe:] = 0.25
    out = mix * duck * fade + vo
    out = np.clip(out / max(1, np.abs(out).max() / 0.95), -1, 1)
    with open(path, 'wb') as f: f.write((out * 32767).astype(np.int16).tobytes())

# ---------------- render ----------------
if __name__ == '__main__':
    print(f'gremlin ends at position {GPOS + 1}; total {TOTAL:.1f}s; vo={have_vo}')
    if PREVIEW:
        for i, tt in enumerate([0.3, 1.2, 2.0, 3.0, swaps[3][0] + 0.2, T_CHOOSE + 1.0, T_CYCLE + 0.8, T_CYCLE + HL + 0.7,
                                T_LOCK + 0.4, LIFTS[GPOS] + 0.7, T_PUNCH + 1.0, T_CRAZY + 1.0, T_END + 2.0, T_END + 5.5]):
            frame(tt).convert('RGB').save(f'/home/claude/cprev_{i:02d}.jpg', quality=85)
        sys.exit()
    build_audio('/home/claude/cups_audio.raw')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '/home/claude/cups_audio.raw',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                          '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        p.stdin.write(frame(i / FPS).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('done', OUT)
