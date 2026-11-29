"""67: Geceleri hangi tarafına yatıyorsun? (sola yatmak ve mide asidi)"""
import sys, math
sys.path.insert(0, '/home/claude/sk')
from sk import *

W = '/home/claude/v67'
PINK = hx('D98A8F')
ACID = hx('C8D98A')          # asit: soluk yeşil-sarı (turuncu değil)
BODY = mix(SD, SM, 0.4)


def bez(p0, p1, p2, p3, n=24):
    return [((1 - s) ** 3 * p0[0] + 3 * (1 - s) ** 2 * s * p1[0] + 3 * (1 - s) * s * s * p2[0] + s ** 3 * p3[0],
             (1 - s) ** 3 * p0[1] + 3 * (1 - s) ** 2 * s * p1[1] + 3 * (1 - s) * s * s * p2[1] + s ** 3 * p3[1]) for s in np.linspace(0, 1, n)]


# yerel koordinat: baş yukarı (-y), kişinin solu +x (önden bakışta izleyicinin sağı). birim = gövde ölçeği
STOM = (bez((0.10, -0.10), (0.30, -0.28), (0.62, -0.10), (0.52, 0.22)) + bez((0.52, 0.22), (0.44, 0.48), (0.12, 0.46), (0.02, 0.30))
        + bez((0.02, 0.30), (0.00, 0.22), (0.20, 0.25), (0.24, 0.12)) + bez((0.24, 0.12), (0.26, 0.02), (0.14, 0.02), (0.10, -0.10)))
ESO = [(0.0, -1.15), (0.02, -0.6), (0.06, -0.25), (0.10, -0.10)]


def tf(pts, cx, cy, s, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + s * (x * ca - y * sa), cy + s * (x * sa + y * ca)) for x, y in pts]


def poly(c, pts):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()


def torso(c, cx, cy, s, ang, t, acid_up=False, show_acid=True):
    # gövde silüeti
    sil = [(-0.55, -0.9), (0.55, -0.9), (0.62, 0.7), (-0.62, 0.7)]
    c.save(); c.translate(cx, cy); c.rotate(ang)
    rrect(c, -0.62 * s, -1.0 * s, 1.24 * s, 1.75 * s, 0.35 * s); col(c, BODY); c.fill()
    c.arc(0, -1.32 * s, 0.3 * s, 0, 6.283); col(c, BODY); c.fill()
    c.restore()
    eso = tf(ESO, cx, cy, s, ang)
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*eso[0])
    for p in eso[1:]:
        c.line_to(*p)
    c.set_line_width(0.09 * s); col(c, PINK); c.stroke(); c.restore()
    st = tf(STOM, cx, cy, s, ang)
    poly(c, st); col(c, PINK); c.fill()
    if show_acid:
        ys = [p[1] for p in st]
        lvl = max(ys) - 0.16 * s + 6 * math.sin(t * 2)
        c.save(); poly(c, st); c.clip()
        c.rectangle(0, lvl, FW, FH); col(c, ACID, 0.95); c.fill(); c.restore()
        if acid_up:
            for k in range(6):
                q = (t * 0.45 + k / 6) % 1
                i = int((1 - q) * (len(eso) - 1) * 0.999)
                a = eso[-1]; b = eso[0]
                px, py = a[0] + (b[0] - a[0]) * q * 0.7, a[1] + (b[1] - a[1]) * q * 0.7
                c.arc(px, py, 0.035 * s, 0, 6.283); col(c, ACID, 1 - q); c.fill()
    poly(c, st); c.set_line_width(4); col(c, mix(PINK, SD, 0.3)); c.stroke()


def bed(c, side, t, cx=FW / 2, cy=1150, smile=0.6, eyes=True):
    """side: 'left' kişi sol tarafına yatar (yüz izleyiciye), 'none' sırtüstü üstten"""
    rrect(c, cx - 560, cy - 40, 1120, 260, 40); col(c, mix(NAVY, SL, 0.12)); c.fill()      # yatak
    rrect(c, cx - 540, cy - 90, 300, 120, 50); col(c, SL); c.fill()                       # yastık
    c.save(); c.translate(cx - 390, cy - 150)
    head(c, 95, eyes_closed=eyes, smile=smile, st=dict(vec.ABI)); c.restore()
    rrect(c, cx - 300, cy - 150, 820, 200, 90); col(c, SM); c.fill()                      # battaniye
    for k in range(4):
        c.move_to(cx - 200 + k * 180, cy - 140); c.line_to(cx - 170 + k * 180, cy + 40); c.set_line_width(5); col(c, mix(SM, SD, 0.25)); c.stroke()
    if eyes:
        for k in range(3):
            a = (t * 0.6 + k / 3) % 1
            label(c, 'z', cx - 300 + a * 90 + k * 12, cy - 300 - a * 150, 'ssmall', SL, 'c', math.sin(a * math.pi) * 0.8)


def sc_hook(c, t, d, title=True):
    bg(c, glow=(720, 1150), a=0.26)
    bed(c, 'none', t)
    for k, (txt, x) in enumerate([('SOL', 340), ('SAĞ', 1100)]):
        a = fin(t, 0.3 + 0.2 * k, 0.4)
        rrect(c, x - 130, 1480 - 60, 260, 120, 60); col(c, SA if k == 0 and not title else mix(SD, SM, 0.5), a); c.fill()
        label(c, txt, x, 1480, 'ssmall', SL, 'c', a)
    if title:
        top_title(c, [('Geceleri hangi', SL), ('tarafına yatıyorsun?', SA)], y0=400)


def sc_stomach(c, t, d):
    bg(c, glow=(720, 1100), a=0.24)
    torso(c, FW / 2, 1150, 520, 0.0, t, show_acid=True)
    p = fin(t, 0.8, 0.5)
    arrow(c, 1250, 650, FW / 2 + 0.42 * 520, 1150 + 0.05 * 520, p, SA, 5, -0.2)
    label(c, 'mide (senin solunda)', 1080, 560, 'ssmall', SL, 'c', p)
    label(c, 'yemek borusu', 360, 640, 'ssmall', SL, 'c', fin(t, 1.3))
    arrow(c, 360, 690, FW / 2 - 10, 820, fin(t, 1.4, 0.5), SL, 4, 0.2)


def sc_side(c, t, d, side='right'):
    bg(c, glow=(720, 1150), a=0.24, gcol=SM)
    ang = -math.pi / 2 if side == 'right' else math.pi / 2
    torso(c, FW / 2 + (120 if side == 'right' else -120), 1150, 470, ang, t, acid_up=(side == 'right'))
    c.rectangle(80, 1150 + 470 * 0.85, FW - 160, 10); col(c, SL, 0.35); c.fill()         # zemin çizgisi
    label(c, 'sağına yatınca' if side == 'right' else 'soluna yatınca', FW / 2, 520, 'sbig', SL if side == 'right' else SA, 'c', fin(t, 0.1))


def sc_chart(c, t, d):
    bg(c, glow=(720, 1150), a=0.22)
    base = 1450
    for k, (nm, hgt, rgb) in enumerate([('sağa yatınca', 640, SL), ('sola yatınca', 120, SA)]):
        x = 400 + k * 640
        p = ease((t - 0.3 - k * 0.4) / 0.9)
        rrect(c, x - 140, base - hgt * p, 280, hgt * p, 24); col(c, rgb, 0.92); c.fill()
        label(c, nm, x, base + 80, 'ssmall', SL, 'c', fin(t, 0.2 + k * 0.4))
    c.rectangle(160, base, FW - 320, 6); col(c, SL, 0.5); c.fill()
    label(c, 'asidin yemek borusunda kalma süresi', FW / 2, 560, 'ssmall', SL, 'c', fin(t, 0.1))
    label(c, '2022 çalışması', FW / 2, 650, 'ssmall', SM, 'c', fin(t, 0.4))


def sc_left_sleep(c, t, d):
    bg(c, glow=(720, 1150), a=0.3, gcol=SA)
    bed(c, 'left', t, smile=1.0)
    p = fin(t, 0.4, 0.6)
    label(c, 'sola dön', FW / 2, 560, 'sbig', SA, 'c', fin(t, 0.8))


if __name__ == '__main__':
    mode = sys.argv[1]
    TXT = ("Geceleri hangi tarafına yatıyorsun? Bu seçim miden için önemli. Miden vücudunun sol tarafında, kıvrık bir torba gibi duruyor. "
           "Sağ tarafına yattığında mide, yemek borusunun üstünde kalıyor. Asit yukarı daha kolay kaçıyor. Sol tarafına yatınca mide aşağıda kalıyor. "
           "2022'de yapılan bir çalışmada, sola yatanlarda asidin yemek borusunda kalma süresi daha kısa çıktı. Yani akşam ağır bir şey yediysen, sola dön. "
           "Sen hangi tarafına yatarak uyuyorsun? Yorumlara yaz.")
    if mode == 'audio':
        marks, total = assemble(W, [('ses/A.wav', TXT)])
        words, wv = word_times(W, marks)
        json.dump(words, open(f'{W}/words.json', 'w'), ensure_ascii=False)
        print(total); [print(round(a, 2), w) for w, a, b in words]
        sys.exit()
    MK = json.load(open(f'{W}/marks.json')); words = json.load(open(f'{W}/words.json')); total = MK['total']
    T = lambda w, k=0: [a for x, a, b in words if x.startswith(w)][k]
    CUTS = [(0.0, sc_hook, {}),
            (T('Bu') - 0.1, sc_hook, {'title': False, 'cam': 'in'}),
            (T('Miden') - 0.1, sc_stomach, {}),
            (T('Sağ') - 0.1, sc_side, {'side': 'right'}),
            (T('Sol') - 0.1, sc_side, {'side': 'left'}),
            (T('2022') - 0.1, sc_chart, {'cam': 'static'}),
            (T('Yani') - 0.1, sc_left_sleep, {}),
            (T('Sen') - 0.1, sc_hook, {'title': False})]
    SUBS = make_subs(words, skip_until=T('Bu') - 0.15)
    if mode == 'frames':
        for x in sys.argv[2].split(','):
            make_frame(float(x), CUTS, SUBS, total).convert('RGB').save(f'{W}/f_{float(x):05.2f}.jpg', quality=88)
    elif mode == 'mix':
        mix_audio(W, sys.argv[2], total)
    elif mode == 'render':
        render(W, CUTS, SUBS, total); qc(W); print('render bitti', total)
