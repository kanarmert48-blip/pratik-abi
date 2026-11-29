"""64: Bunu aynı anda yapabilir misin? (başa vur + karın ov)"""
import sys, math
sys.path.insert(0, '/home/claude/sk')
from sk import *

W = '/home/claude/v64'
S, FX, FY = 1.75, FW / 2, 1540
R = 60 * S


def guy(c, t, swap=False, mode='ok', brow=0.0, smile=0.6, st=None):
    """mode: ok (doğru), mixed (iki el aynı hareket)"""
    w1, w2 = 2 * math.pi * 2.2, 2 * math.pi * 0.9
    pat = -2.93 + 0.1 * math.sin(t * w1)                            # başa vurma (yukarı)
    rub = -0.56 + 0.12 * math.sin(t * w2)                           # karında daire
    if mode == 'mixed':
        rub = -0.56 + 0.16 * math.sin(t * w1)
    aa, ab = -rub, -pat          # öndeki kol karında, arkadaki kol başta; değişimde ayna
    character(c, FX, FY, S, t, pose='stand', helmet=False, outfit='shirt', st=st or dict(vec.ABI), arms=(aa, ab), flip=swap,
              brow=brow, smile=smile, blink=shots.blink_at(t), look=(0, -0.2))


def motion_marks(c, t, swap=False):
    # baş tarafı: yukarı-aşağı kısa çizgiler; karın: dönen yay
    hxs = 1 if not swap else -1
    hx_, hy_ = FX + hxs * 1.5 * R, FY - 6.2 * R
    for k in range(2):
        y = hy_ - 40 + k * 60 + 10 * math.sin(t * 14)
        c.move_to(hx_ + hxs * 40, y); c.line_to(hx_ + hxs * 90, y); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); col(c, SA, 0.9); c.stroke()
    bx, by = FX + (-0.15 * R if not swap else 0.15 * R), FY - 2.35 * R
    a0 = t * 2 * math.pi * 0.9
    c.arc(bx, by, 95, a0, a0 + 4.3); c.set_line_width(6); col(c, SA, 0.9); c.stroke()
    ex, ey = bx + 95 * math.cos(a0 + 4.3), by + 95 * math.sin(a0 + 4.3)
    tg = a0 + 4.3 + math.pi / 2
    for da in (2.5, -2.5):
        c.move_to(ex, ey); c.line_to(ex + 26 * math.cos(tg + da), ey + 26 * math.sin(tg + da))
    c.stroke()


def sc_main(c, t, d, title=False, marks=True, swap=False, timer=False):
    bg(c, glow=(720, 1250), a=0.26)
    guy(c, t, swap=swap)
    if marks:
        motion_marks(c, t, swap)
    if title:
        top_title(c, [('Bunu aynı anda', SL), ('yapabilir misin?', SA)], y0=380)
    if timer:
        ring_timer(c, t, d, cy=420)


def sc_mixed(c, t, d):
    bg(c, glow=(720, 1250), a=0.26)
    guy(c, t, mode='mixed', brow=0.9, smile=0.0)
    for k in range(3):                                            # karışıklık işaretleri
        a = t * 3 + k * 2.1
        x, y = FX + 300 * math.cos(a) * 0.6, FY - 7.3 * R + 40 * math.sin(a)
        label(c, '?', x, y, 'sbig', SA, 'c', 0.9)


def sc_brain(c, t, d):
    bg(c, glow=(720, 1100), a=0.24)
    cx, cy = FW / 2, 700
    for sx in (-1, 1):
        c.save(); c.translate(cx + sx * 135, cy); c.scale(150, 190); c.arc(0, 0, 1, 0, 6.283); c.restore()
        col(c, mix(SM, SL, 0.25)); c.fill()
    c.rectangle(cx - 12, cy - 120, 24, 240); col(c, SA, 0.9 * fin(t, 0.3)); c.fill()   # iki yarıyı bağlayan köprü
    # iki el için aynı dalga
    for k, x0 in enumerate((220, 820)):
        p = fin(t, 0.6 + k * 0.2, 0.8)
        pts = [(x0 + i * 4, 1300 + 70 * math.sin(i * 0.09 + t * 5)) for i in range(100)]
        line_draw(c, pts, p, 7, SL, 0.95)
        label(c, 'sol el' if k == 0 else 'sağ el', x0 + 200, 1150, 'ssmall', SL, 'c', p)
    arrow(c, cx - 140, cy + 210, 420, 1180, fin(t, 0.4, 0.5), SA, 5, 0.15)
    arrow(c, cx + 140, cy + 210, 1020, 1180, fin(t, 0.5, 0.5), SA, 5, -0.15)


def sc_learn(c, t, d):
    bg(c, glow=(720, 1250), a=0.3, gcol=SA)
    guy(c, t, smile=1.0)
    motion_marks(c, t)
    p = fin(t, 0.8, 0.5)
    pts = [(1080, 520), (1140, 585), (1270, 430)]
    line_draw(c, pts, p, 14, SA, 1.0)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'audio':
        marks, total = assemble(W, [('ses/A.wav', "Bunu aynı anda yapabilir misin? Bir elinle başına vur, diğer elinle karnını daire çizerek ov."),
                                    ('gap', 3.2),
                                    ('ses/B.wav', "Şimdi elleri değiştir."),
                                    ('gap', 2.8),
                                    ('ses/C.wav', "Eller karıştı mı? Çünkü beynin, iki elini aynı hareketi yapmaya çekiyor. Biraz pratik yaparsan, beynin bu iki hareketi tek bir hareket gibi öğreniyor. Sen ilk denemede yapabildin mi? Yorumlara yaz.")])
        words, wv = word_times(W, marks)
        json.dump(words, open(f'{W}/words.json', 'w'), ensure_ascii=False)
        print(total); [print(round(a, 2), w) for w, a, b in words]
        sys.exit()
    MK = json.load(open(f'{W}/marks.json')); words = json.load(open(f'{W}/words.json')); total = MK['total']
    T = lambda w, k=0: [a for x, a, b in words if x.startswith(w)][k]
    P = MK['pieces']
    CUTS = [(0.0, sc_main, {'title': True, 'marks': False}),
            (T('Bir') - 0.1, sc_main, {}),
            (P[1]['s'], sc_main, {'timer': True, 'cam': 'static'}),
            (P[2]['s'] - 0.05, sc_main, {'swap': True, 'marks': False, 'cam': 'in'}),
            (P[3]['s'], sc_main, {'swap': True, 'timer': True, 'cam': 'static'}),
            (P[4]['s'] - 0.05, sc_mixed, {}),
            (T('Çünkü') - 0.1, sc_brain, {}),
            (T('Biraz') - 0.1, sc_learn, {}),
            (T('Sen') - 0.1, sc_main, {'marks': True})]
    SUBS = make_subs(words, skip_until=T('Bir') - 0.15)
    ticks = [(P[1]['s'] + 0.2 + k * 1.0, 0.1) for k in range(3)] + [(P[3]['s'] + 0.2 + k * 0.9, 0.1) for k in range(3)]
    if mode == 'frames':
        for x in sys.argv[2].split(','):
            make_frame(float(x), CUTS, SUBS, total).convert('RGB').save(f'{W}/f_{float(x):05.2f}.jpg', quality=88)
    elif mode == 'mix':
        mix_audio(W, sys.argv[2], total, ticks=ticks)
    elif mode == 'render':
        render(W, CUTS, SUBS, total); qc(W); print('render bitti', total)
