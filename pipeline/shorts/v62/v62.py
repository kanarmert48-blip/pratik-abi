"""62. Shorts: Gözlerin kapalı, parmaklarını birleştirebilir misin? (düz 2D vektör, 1440x2560)"""
import os, sys, math, random, json
os.environ.setdefault('PA_SCALE', str(4 / 3))
sys.path.insert(1, '/home/claude/shorts-oto/pro')
sys.path.insert(0, '/home/claude/mars')
import numpy as np
import cairo
import vec
from vec import mix, col, rrect, capsule, character, head, avatar, cap_brim_back, hx, WH, BK
import shots
from shots import label, fin, ease, line_draw, arrow, SIZES

FW, FH = 1440, 2560
# Shorts paleti
SD, SL, SM, SA = hx('121417'), hx('F2EFE8'), hx('3E8C7E'), hx('6FB7E0')   # turuncu yasak: vurgu buz mavisi
RED = hx('A8353A')
vec.A = RED                       # gömlek: kırmızı-lacivert ekose (turuncu yok)
SIZES.update({'stitle': ('barlow', 124), 'ssub': ('inter', 70), 'ssmall': ('inter', 46), 'snum': ('barlow', 230)})
ST = dict(vec.ABI)
SKIN, SKIN_SH = vec.SKIN, vec.SKIN_SH
SLEEVE = RED
SLEEVE_SH = mix(hx('0F1A24'), RED, 0.25)


def surf():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, FW, FH)
    return s, cairo.Context(s)


def bg(c, glow=(720, 1100), gcol=None, a=0.22):
    c.rectangle(0, 0, FW, FH)
    g = cairo.LinearGradient(0, 0, 0, FH)
    g.add_color_stop_rgb(0, *mix(SD, SM, 0.10)); g.add_color_stop_rgb(1, *mix(SD, BK, 0.25))
    c.set_source(g); c.fill()
    gc = gcol or SM
    r = cairo.RadialGradient(glow[0], glow[1], 0, glow[0], glow[1], 1100)
    r.add_color_stop_rgba(0, *gc, a); r.add_color_stop_rgba(1, *gc, 0)
    c.set_source(r); c.paint()


def hand(c, x, y, s=1.0, flip=False, rot=0.0, curl=0.0):
    """Yandan görünen el: işaret parmağı ileri (sağa) uzanır. (x,y) = işaret parmağı ucu."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(-s if flip else s, s)
    # kol (gömlek kolu)
    c.move_to(-900, -95); c.line_to(-430, -105); c.line_to(-430, 150); c.line_to(-900, 170); c.close_path(); col(c, SLEEVE); c.fill()
    for k in range(4):
        c.rectangle(-880 + k * 120, -100, 22, 270); col(c, SLEEVE_SH, 0.45); c.fill()
    rrect(c, -470, -115, 70, 280, 18); col(c, mix(RED, SD, 0.2)); c.fill()          # manşet
    # avuç
    rrect(c, -420, -95, 270, 230, 95); col(c, SKIN); c.fill()
    # bükülü parmaklar (alt)
    for k in range(3):
        c.save(); c.translate(-185 + 0 * k, 40 + k * 0); c.restore()
    for k, yy in enumerate((20, 75, 125)):
        rrect(c, -230, yy - 28, 120 - k * 12, 60, 30); col(c, SKIN_SH if k % 2 else mix(SKIN, SKIN_SH, 0.5)); c.fill()
    # başparmak
    c.save(); c.translate(-300, -70); c.rotate(-0.35)
    rrect(c, 0, -32, 150, 64, 32); col(c, mix(SKIN, SKIN_SH, 0.3)); c.fill(); c.restore()
    # işaret parmağı
    L = 260 * (1 - curl * 0.5)
    rrect(c, -L - 10, -52, L + 30, 74, 37); col(c, SKIN); c.fill()
    c.save(); c.translate(-14, -15); c.scale(26, 18); c.arc(0, 0, 1, 0, 6.283); c.restore(); col(c, mix(SKIN, SL, 0.5)); c.fill()
    c.move_to(-L * 0.55, -48); c.line_to(-L * 0.55, -30); c.set_line_width(5); col(c, SKIN_SH); c.stroke()
    c.restore()


def top_title(c, lines, a=1.0, y0=430):
    for k, (txt, rgb) in enumerate(lines):
        label(c, txt, FW / 2, y0 + k * 150, 'stitle', rgb, 'c', a)


# ---------------------------------------------------------------- sahneler
def sc_hook(c, t, d, title=True):
    bg(c, glow=(720, 1250), a=0.28)
    gap = 120 + 60 * (0.5 + 0.5 * math.cos(t * 1.6))
    yy = 1250 + 10 * math.sin(t * 1.1)
    hand(c, FW / 2 - gap / 2, yy, 1.0)
    hand(c, FW / 2 + gap / 2, yy + 46, 1.0, flip=True)
    if title:
        top_title(c, [('Bu testi', SL), ('gözlerin kapalıyken', SL), ('yapabilir misin?', SA)])


def sc_arms(c, t, d, closed_at=1.2):
    bg(c, glow=(720, 1500))
    ec = t > closed_at
    p = ease((t - closed_at - 0.6) / 1.4)
    aa = -1.57 - 0.0 * p
    character(c, FW / 2, 1540, 1.75, t, pose='stand', helmet=False, outfit='shirt', st=ST,
              arms=(-1.57 + 1.0 * p, 1.57 - 1.0 * p), eyes_closed=ec, blink=0 if ec else shots.blink_at(t), smile=0.5)


def sc_count(c, t, d):
    bg(c, glow=(720, 1250), a=0.2)
    p = ease(t / max(d, 0.1))
    gap = 520 * (1 - p) + 40
    hand(c, FW / 2 - gap / 2, 1260 - 40 * (1 - p), 1.0, rot=0.05 * (1 - p))
    hand(c, FW / 2 + gap / 2, 1300 + 60 * (1 - p), 1.0, flip=True, rot=-0.08 * (1 - p))
    # ince halka sayaç
    left = max(0.0, d - t)
    n = min(3, max(1, int(math.ceil(left - 1e-6))))
    cx, cy, r = FW / 2, 560, 120
    c.arc(cx, cy, r, 0, 6.283); c.set_line_width(7); col(c, SL, 0.25); c.stroke()
    c.arc(cx, cy, r, -math.pi / 2 + 2 * math.pi * (t / d), 1.5 * math.pi); c.set_line_width(10); col(c, SA if left <= 1 else SL); c.stroke()
    label(c, str(n), cx, cy, 'snum', SL, 'c', 1)


def body_map(c, t, d):
    bg(c, glow=(720, 1200), a=0.25)
    # silüet
    sil = mix(SD, SM, 0.35)
    c.arc(720, 560, 130, 0, 6.283); col(c, sil); c.fill()
    rrect(c, 560, 690, 320, 640, 120); col(c, sil); c.fill()
    for sx in (-1, 1):
        col(c, sil); capsule(c, 720 + sx * 190, 760, 720 + sx * 430, 1260, 105)
        capsule(c, 720 + sx * 90, 1300, 720 + sx * 130, 2050, 125)
    # beyin
    c.save(); c.translate(720, 500); c.scale(80, 58); c.arc(0, 0, 1, 0, 6.283); c.restore(); col(c, SL, 0.9); c.fill()
    pts = [(720 + sx * x, y) for sx in (-1, 1) for (x, y) in ((260, 960), (400, 1230), (110, 1550), (125, 1820), (190, 790))]
    for k, (x, y) in enumerate(pts):
        a = fin(t, 0.2 + k * 0.12, 0.35)
        q = (t * 0.9 + k * 0.13) % 1
        line_draw(c, [(x, y), (720 + (x - 720) * 0.2, 640), (720, 540)], fin(t, 0.4 + k * 0.1, 0.7), 4, SM, 0.9)
        c.arc(x, y, 22, 0, 6.283); col(c, SA, a); c.fill()
        c.arc(x, y, 22 + 30 * q, 0, 6.283); c.set_line_width(4); col(c, SA, a * (1 - q)); c.stroke()
    label(c, 'propriosepsiyon', 720, 330, 'ssmall', SL, 'c', fin(t, 1.0, 0.4), dy=14)


def watch_legs(c, t, d):
    bg(c, glow=(720, 1500))
    x = 720
    character(c, x, 1540, 1.75, t, pose='walk', walk=t * 0.45, helmet=False, outfit='shirt', st=dict(vec.CREW1),
              look=(0.2, 1.0), brow=0.7, smile=0.1)
    arrow(c, 880, 960, 880, 1400, fin(t, 0.5, 0.5), SL, 6, -0.35)


def touch_glow(c, t, d):
    bg(c, glow=(720, 1250), a=0.24)
    hand(c, FW / 2 - 4, 1250, 1.0)
    hand(c, FW / 2 + 4, 1250, 1.0, flip=True)
    a = fin(t, 0.2, 0.4)
    r = cairo.RadialGradient(FW / 2, 1235, 0, FW / 2, 1235, 160)
    r.add_color_stop_rgba(0, *SL, 0.55 * a); r.add_color_stop_rgba(1, *SL, 0)
    c.set_source(r); c.paint()


def outcome(c, t, d):
    bg(c, glow=(720, 1250), a=0.24)
    touch = (t % 2.4) < 1.2
    gap = 0 if touch else 150
    yy = 1250
    hand(c, FW / 2 - (gap / 2 if not touch else 4), yy, 1.0)
    hand(c, FW / 2 + (gap / 2 if not touch else 4), yy + (0 if touch else 70), 1.0, flip=True)


SCENES = dict(touch=touch_glow, hook=sc_hook, arms=sc_arms, count=sc_count, body=body_map, legs=watch_legs, outcome=outcome)


from PIL import Image, ImageDraw
import rozet
from engine import u, soft_shadow


class ProRozet(rozet.Rozet):
    """Klasik Pratik Abi rozeti: sabit, ince orta ton halka."""
    def __init__(self, **kw):
        super().__init__(**kw)
        Sz, b = self.Sz, round(u(5))
        self.b = b
        ring = Image.new('RGBA', (Sz + 2 * b, Sz + 2 * b), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse([0, 0, Sz + 2 * b - 1, Sz + 2 * b - 1], fill=tuple(int(v * 255) for v in SM) + (255,))
        self.ring = ring
        self.sh, self.pad = soft_shadow(ring.width, ring.height, ring.width // 2, blur=round(u(10)), op=0.35)
        self._cache = {}

    def draw(self, im, t, level=0.0, alpha=1.0):
        img = self._img(t)
        im.alpha_composite(self.sh, (round(self.cx - img.width / 2 - self.pad), round(self.cy - img.height / 2 - self.pad + u(6))))
        im.alpha_composite(img, (round(self.cx - img.width / 2), round(self.cy - img.height / 2)))


ROZ = ProRozet(size=170, cx=150, cy=1745)


def finish(s, t):
    """cairo -> PIL, klasik rozet sol altta"""
    a = np.ndarray((FH, FW, 4), np.uint8, s.get_data())
    im = Image.fromarray(a[..., [2, 1, 0, 3]].copy(), 'RGBA')
    ROZ.draw(im, t)
    return im


def to_img(s):
    from PIL import Image
    a = np.ndarray((FH, FW, 4), np.uint8, s.get_data()).copy()
    return Image.fromarray(a[..., [2, 1, 0]], 'RGB')


def overlay(c, t, sub=None, level=0.0):
    if sub:
        label(c, sub, FW / 2, int(FH * 0.65), 'ssub', SL, 'c', 1)
    # avatar: sol alt, Shorts güvenli alanında (cy=1745 birim)
    avatar(c, 200, 2327, 108, mouth=level)



# ---------------------------------------------------------------- zaman çizelgesi
MK = json.load(open('/home/claude/s62/marks.json'))
TOTAL = MK['total']
CS = MK['C_start']
CUTS = [  # (başlangıç, sahne, kwargs)
    (0.0, 'hook', {}),
    (2.62, 'arms', {'closed_at': 2.62}),
    (8.62, 'count', {}),
    (CS, 'touch', {}),
    (14.45, 'body', {}),
    (19.32, 'legs', {}),
    (25.12, 'outcome', {}),
]
SUBS = [(3.0, 4.5, 'Kollarını iki yana aç,'), (4.55, 5.62, 'gözlerini kapat'), (5.66, 7.12, 've işaret parmaklarını'),
        (7.18, 8.55, 'tam önünde birleştir.'),
        (CS, 12.9, 'Bunu sana'), (12.95, 14.3, 'gizli bir duyu yaptırıyor.'),
        (14.5, 15.7, 'Kaslarındaki minik'), (15.72, 16.55, 'algılayıcılar,'), (16.58, 18.1, 'kolunun nerede olduğunu'),
        (18.12, 19.3, 'beynine anlatıyor.'), (19.44, 21.9, 'Bir adam bu duyuyu kaybetti.'), (21.98, 23.1, 'Yürümek için bile'),
        (23.12, 24.14, 'bacaklarına bakmak'), (24.16, 25.2, 'zorunda kaldı.'), (25.28, 26.55, 'Sen ilk denemede'),
        (26.58, 27.6, 'değdirebildin mi?'), (27.66, TOTAL - 0.2, 'Yorumlara yaz.')]
FPS = 30
MOVES = ['in', 'static', 'out', 'in', 'static', 'out', 'in']


def frame(t, mouth):
    k = max(i for i, x in enumerate(CUTS) if x[0] <= t)
    st, nm, kw = CUTS[k]
    en = CUTS[k + 1][0] if k + 1 < len(CUTS) else TOTAL
    lt, d = t - st, en - st
    s, c = surf()
    p = ease(lt / max(d, 0.1))
    z = {'in': 1 + 0.05 * p, 'out': 1.05 - 0.05 * p, 'static': 1.0}[MOVES[k]]
    c.save(); c.translate(FW / 2, FH * 0.48); c.scale(z, z); c.translate(-FW / 2, -FH * 0.48)
    SCENES[nm](c, lt, d, **kw)
    c.restore()
    for a, b, txt in SUBS:
        if a <= t < b:
            al = min(fin(t, a, 0.12), 1 - fin(t, b - 0.1, 0.1))
            label(c, txt, FW / 2, int(FH * 0.65), 'ssub', SL, 'c', al)
    i = min(len(mouth) - 1, int(t * FPS))
    s.flush()
    return s


def mouth_env():
    import soundfile as sf
    v, sr = sf.read('/home/claude/s62/voice.wav')
    env = np.array([np.sqrt(np.mean(v[int(f / FPS * sr):int((f + 1) / FPS * sr)] ** 2) + 1e-12) for f in range(int(TOTAL * FPS) + 2)])
    env = env / (np.percentile(env[env > 0.005], 95) + 1e-6)
    return np.convolve(np.clip(np.nan_to_num(env), 0, 1), np.ones(3) / 3, 'same')


if __name__ == '__main__':
    import subprocess, os
    mode = sys.argv[1]
    m = mouth_env()
    os.makedirs('/home/claude/s62/test', exist_ok=True)
    if mode == 'frames':
        for x in sys.argv[2].split(','):
            finish(frame(float(x), m), float(x)).convert('RGB').save(f'/home/claude/s62/test/f_{float(x):05.2f}.jpg', quality=90)
    else:
        vf = 'eq=saturation=0.93,vignette=angle=0.42,noise=alls=3:allf=t,format=yuv420p'
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{FW}x{FH}', '-r', str(FPS), '-i', '-',
                               '-i', '/home/claude/s62/mix.m4a', '-vf', vf, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                               '-c:a', 'copy', '-shortest', '-movflags', '+faststart', '/home/claude/s62/video.mp4'], stdin=subprocess.PIPE)
        for f in range(int(TOTAL * FPS)):
            ff.stdin.write(finish(frame(f / FPS, m), f / FPS).tobytes())
        ff.stdin.close(); ff.wait(); print('render bitti')
