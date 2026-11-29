"""63: Dirseğini dilinle yalayabilir misin?"""
import sys, math
sys.path.insert(0, '/home/claude/sk')
from sk import *

W = '/home/claude/v63'
SHIRT, SHIRT_SH = RED, mix(RED, NAVY, 0.35)
TONGUE = hx('D98A8F')


def tongue(c, x, y, L=1.0):
    c.save(); c.translate(x, y)
    rrect(c, -28, -10, 56, 50 + 30 * L, 26); col(c, TONGUE); c.fill()
    c.move_to(0, 10); c.line_to(0, 30 + 20 * L); c.set_line_width(4); col(c, mix(TONGUE, NAVY, 0.3)); c.stroke()
    c.restore()


def arm(c, sx, sy, ang_up, ang_fore, Lu=430, Lf=380, w=150):
    """omuz (sx,sy); üst kol açısı, ön kol açısı (radyan, 0 = sağa). Dirsek noktasını döndürür."""
    ex, ey = sx + Lu * math.cos(ang_up), sy + Lu * math.sin(ang_up)
    hx_, hy_ = ex + Lf * math.cos(ang_fore), ey + Lf * math.sin(ang_fore)
    col(c, SHIRT); capsule(c, sx, sy, ex, ey, w)
    col(c, SHIRT_SH); capsule(c, ex, ey, hx_, hy_, w * 0.9)
    for k in range(3):                                   # ekose çizgileri
        q = (k + 1) / 4
        c.arc(sx + (ex - sx) * q, sy + (ey - sy) * q, w * 0.46, 0, 6.283); c.set_line_width(6); col(c, NAVY, 0.25); c.stroke()
    c.arc(hx_, hy_, w * 0.42, 0, 6.283); col(c, SKIN); c.fill()
    c.arc(ex, ey, w * 0.5, 0, 6.283); col(c, mix(SHIRT, NAVY, 0.15)); c.fill()   # dirsek
    return ex, ey


def big_head(c, x, y, R, st=None, brow=0.0, look=(0, 0), tongue_out=True, blink=0.0, smile=0.4):
    c.save(); c.translate(x, y)
    if (st or vec.ABI)['cap']:
        vec.cap_brim_back(c, R)
    head(c, R, blink=blink, look=look, brow=brow, smile=smile, st=st or vec.ABI, mouth=0.35 if tongue_out else 0)
    c.restore()
    if tongue_out:
        tongue(c, x, y + R * 0.55, 1.0)


def sc_try(c, t, d, gap0=260, gap1=150, title=False, strain=False, label_cm=False):
    bg(c, glow=(720, 1150), a=0.26)
    hx_, hy_, R = 500, 880, 250
    big_head(c, hx_, hy_, R, brow=0.7 if strain else 0.2, look=(1, 0.6), blink=shots.blink_at(t, 3.1))
    p = ease(t / max(d, 0.1))
    gap = gap0 + (gap1 - gap0) * p
    if strain:
        gap = gap1 + 25 * abs(math.sin(t * 5))
    # dirsek hedefi: dilin ucunun sağı
    tx, ty = hx_ + 30, hy_ + R * 0.55 + 85
    ex_t, ey_t = tx + gap, ty + 40
    sx, sy = 1220, 1500
    # omuzdan dirseğe üst kol, dirsekten yukarı ön kol
    ang_up = math.atan2(ey_t - sy, ex_t - sx)
    Lu = math.hypot(ex_t - sx, ey_t - sy)
    arm(c, sx, sy, ang_up, -0.55, Lu=Lu, Lf=340)
    if label_cm or strain:
        line_draw(c, [(tx + 40, ty + 45), (ex_t - 70, ey_t)], 1, 5, SA, 0.95, dash=[12, 12])
        label(c, '? cm', tx - 60, ty + 230, 'sbig', SA, 'c', fin(t, 0.2))
    if title:
        top_title(c, [('Dirseğini dilinle', SL), ('yalayabilir misin?', SA)], y0=380)


def sc_count(c, t, d):
    sc_try(c, t, d, strain=True)
    ring_timer(c, t, d, cy=420)


def sc_bones(c, t, d):
    bg(c, glow=(720, 1100), a=0.22)
    # üst kol vs dil uzanması: iki çubuk
    x0 = 260
    for k, (nm, L, rgb) in enumerate([('üst kol', 900, SL), ('dilin uzanabildiği', 250, SA)]):
        y = 820 + k * 330
        a = fin(t, 0.3 + k * 0.5, 0.6)
        rrect(c, x0, y - 40, max(10, L * a), 80, 40); col(c, rgb, 0.92); c.fill()
        label(c, nm, x0, y - 105, 'ssmall', SL, 'l', a)


def sc_joint(c, t, d):
    bg(c, glow=(720, 1150), a=0.22)
    sx, sy, ex, ey = 300, 1350, 860, 1350
    bend = 2.55 * ease(t / 1.6)                           # ön kol yukarı katlanır (~146°)
    fa = math.pi - (math.pi - bend)                      # ön kol açısı (0 = sağa, eksi = yukarı)
    fx, fy = ex + 400 * math.cos(-bend), ey + 400 * math.sin(-bend)
    col(c, SHIRT); capsule(c, sx, sy, ex, ey, 150)
    col(c, SHIRT_SH); capsule(c, ex, ey, fx, fy, 135)
    c.arc(fx, fy, 62, 0, 6.283); col(c, SKIN); c.fill()
    c.arc(ex, ey, 78, 0, 6.283); col(c, mix(SHIRT, NAVY, 0.15)); c.fill()
    line_draw(c, [(ex + 240 * math.cos(-s), ey + 240 * math.sin(-s)) for s in np.linspace(0, bend, 40)], 1, 5, SA, 0.9, dash=[10, 10])
    label(c, 'en fazla bu kadar bükülür', FW / 2, 820, 'ssmall', SL, 'c', fin(t, 1.3))


def sc_shrug(c, t, d):
    bg(c, glow=(720, 1450), a=0.26)
    character(c, FW / 2, 1540, 1.75, t, pose='stand', helmet=False, outfit='shirt', st=dict(vec.ABI),
              arms=(-1.9 - 0.1 * math.sin(t * 3), 1.9 + 0.1 * math.sin(t * 3)), brow=0.8, smile=0.2, blink=shots.blink_at(t))


def sc_rare(c, t, d):
    bg(c, glow=(720, 1150), a=0.28, gcol=SA)
    hx_, hy_, R = 500, 880, 250
    big_head(c, hx_, hy_, R, st=dict(vec.CREW2), brow=0.4, look=(1, 0.6), smile=0.6)
    p = ease(t / 1.2)
    tx, ty = hx_ + 30, hy_ + R * 0.55 + 85
    gap = 160 * (1 - p) + 20
    arm(c, 1220, 1500, math.atan2(ty + 40 - 1500, tx + gap - 1220), -0.55, Lu=math.hypot(tx + gap - 1220, ty + 40 - 1500), Lf=330)
    if p >= 1:
        for k in range(6):
            a_ = k * math.pi / 3 + t
            r1, r2 = 120, 150 + 15 * math.sin(t * 6)
            c.move_to(tx + 60 + r1 * math.cos(a_), ty + r1 * math.sin(a_)); c.line_to(tx + 60 + r2 * math.cos(a_), ty + r2 * math.sin(a_))
        c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); col(c, SA); c.stroke()


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'audio':
        marks, total = assemble(W, [('ses/A.wav', "Dirseğini dilinle yalayabilir misin? Kolunu bük ve dirseğini ağzına doğru çek. Hadi, dene."),
                                    ('gap', 2.8),
                                    ('ses/C.wav', "Olmuyor, değil mi? Sorun esnekliğin değil. Üst kolun, dilinin uzanabileceğinden çok daha uzun. Dirsek eklemin de o kadar bükülemiyor. Yani vücudun buna göre yapılmamış. Çok nadir, aşırı esnek bazı insanlar bunu başarabiliyor. Sen dirseğine kaç santim yaklaştın? Yorumlara yaz.")])
        words, wv = word_times(W, marks)
        json.dump(words, open(f'{W}/words.json', 'w'), ensure_ascii=False)
        print(total); [print(round(a, 2), w) for w, a, b in words]
        sys.exit()
    MK = json.load(open(f'{W}/marks.json')); words = json.load(open(f'{W}/words.json')); total = MK['total']
    T = lambda w, k=0: [a for x, a, b in words if x.startswith(w)][k]
    g = MK['pieces'][1]['s']
    CUTS = [(0.0, sc_try, {'title': True, 'gap0': 300, 'gap1': 300}),
            (T('Kolunu') - 0.1, sc_try, {'gap0': 320, 'gap1': 170}),
            (g, sc_count, {'cam': 'static'}),
            (T('Olmuyor') - 0.1, sc_try, {'strain': True, 'cam': 'in'}),
            (T('Üst') - 0.1, sc_bones, {}),
            (T('Dirsek') - 0.1, sc_joint, {}),
            (T('Yani') - 0.1, sc_shrug, {}),
            (T('Çok') - 0.1, sc_rare, {}),
            (T('Sen') - 0.1, sc_try, {'gap0': 200, 'gap1': 200, 'label_cm': True})]
    SUBS = make_subs(words, skip_until=T('Kolunu') - 0.15)
    if mode == 'frames':
        for x in sys.argv[2].split(','):
            make_frame(float(x), CUTS, SUBS, total).convert('RGB').save(f'{W}/f_{float(x):05.2f}.jpg', quality=88)
    elif mode == 'mix':
        mix_audio(W, sys.argv[2], total, ticks=[(g + 0.05 + k * 0.93, 0.1 if k < 2 else 0.14) for k in range(3)])
    elif mode == 'render':
        render(W, CUTS, SUBS, total); qc(W); print('render bitti', total)
