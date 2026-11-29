"""68: Hıçkırığı neden istediğin an durduramıyorsun?"""
import sys, math
sys.path.insert(0, '/home/claude/sk')
from sk import *

W = '/home/claude/v68'
LUNG = mix(hx('D98A8F'), SL, 0.25)
BODY = mix(SD, SM, 0.4)


def hic_jolt(t, period=1.6):
    q = (t % period) / period
    return math.exp(-((q - 0.15) ** 2) / 0.002), q


def sc_hook(c, t, d, title=True):
    bg(c, glow=(720, 1300), a=0.26)
    j, q = hic_jolt(t)
    character(c, FW / 2, 1540 - 40 * j, 1.75, t, pose='stand', helmet=False, outfit='shirt', st=dict(vec.ABI),
              brow=0.5 + 0.5 * j, smile=0.1, look=(0, -0.3), blink=shots.blink_at(t), arms=(-0.4 - 0.3 * j, 0.4 + 0.3 * j))
    label(c, 'hık!', FW / 2 + 330, 820, 'sbig', SA, 'c', max(0.0, min(1.0, j * 1.6)))
    if title:
        top_title(c, [('Hıçkırığı neden', SL), ('durduramıyorsun?', SA)], y0=380)


def chest(c, t, flat=0.0, label_d=True, air=0.0):
    cx, cy = FW / 2, 1100
    rrect(c, cx - 420, cy - 520, 840, 980, 200); col(c, BODY); c.fill()
    c.arc(cx, cy - 650, 150, 0, 6.283); col(c, BODY); c.fill()
    ex = 1 + 0.08 * flat
    for sx in (-1, 1):
        c.save(); c.translate(cx + sx * 190, cy - 140); c.scale(150 * ex, 290 * ex); c.arc(0, 0, 1, 0, 6.283); c.restore()
        col(c, LUNG); c.fill()
    col(c, LUNG); capsule(c, cx, cy - 560, cx, cy - 360, 50)
    # diyafram: kubbe -> düz
    h = 170 * (1 - flat)
    pts = [(cx - 400 + 800 * s, cy + 230 - h * math.sin(math.pi * s)) for s in np.linspace(0, 1, 50)]
    line_draw(c, pts, 1, 22, SA, 1)
    if label_d:
        label(c, 'diyafram', cx, cy + 340, 'ssmall', SL, 'c', 1)
    if air > 0:
        for k in range(4):
            q = (t * 1.5 + k / 4) % 1
            c.arc(cx + 30 * math.sin(k), cy - 900 + q * 380, 16, 0, 6.283); col(c, SL, 0.8 * air * (1 - q)); c.fill()


def sc_lungs(c, t, d):
    bg(c, glow=(720, 1100), a=0.24)
    chest(c, t, flat=0.0)
    arrow(c, 1250, 1500, FW / 2 + 300, 1260, fin(t, 0.6, 0.5), SL, 5, 0.25)


def sc_contract(c, t, d):
    bg(c, glow=(720, 1100), a=0.24)
    j, q = hic_jolt(t, 2.0)
    flat = min(1.0, ease((t - 0.3) / 0.25)) if t < 2.0 else max(0.0, 1 - j)
    chest(c, t, flat=flat, air=flat)
    arrow(c, 300, 360, FW / 2 - 40, 420, fin(t, 0.3, 0.4), SA, 6, -0.2)
    label(c, 'hızla hava', 300, 300, 'ssmall', SL, 'c', fin(t, 0.4))


def cords(c, t, close):
    cx, cy = FW / 2, 1050
    c.save(); c.translate(cx, cy)
    c.save(); c.scale(380, 470); c.arc(0, 0, 1, 0, 6.283); c.restore(); col(c, mix(hx('D98A8F'), SD, 0.35)); c.fill()
    op = 1 - close
    for sx in (-1, 1):
        c.move_to(0, -330); c.line_to(sx * (150 * op + 6), 300); c.line_to(sx * 260, 300); c.line_to(sx * 40, -330); c.close_path()
        col(c, mix(SL, hx('D98A8F'), 0.3)); c.fill()
    c.move_to(0, -330); c.line_to(-150 * op - 6, 300); c.line_to(150 * op + 6, 300); c.close_path(); col(c, mix(SD, BK, 0.4)); c.fill()
    c.restore()


def sc_cords(c, t, d, hic=False):
    bg(c, glow=(720, 1050), a=0.24)
    close = ease((t - 0.5) / 0.15) if not hic else (1.0 if (t % 1.4) < 0.5 else 0.0)
    cords(c, t, close)
    label(c, 'ses telleri', FW / 2, 450, 'ssmall', SL, 'c', fin(t, 0.2))
    if hic:
        a = 1.0 if (t % 1.4) < 0.5 else 0.0
        label(c, 'hık!', FW / 2, 1050, 'snum', SA, 'c', a)


def sc_reflex(c, t, d):
    bg(c, glow=(720, 1000), a=0.24)
    cx = FW / 2
    for sx in (-1, 1):
        c.save(); c.translate(cx + sx * 110, 560); c.scale(130, 160); c.arc(0, 0, 1, 0, 6.283); c.restore(); col(c, mix(SM, SL, 0.25)); c.fill()
    pts = [(cx + 10 * math.sin(y * 0.02), y) for y in range(740, 1360, 10)]
    line_draw(c, pts, 1, 5, SL, 0.4, dash=[12, 14])
    for k in range(3):
        q = (t * 0.8 + k / 3) % 1
        c.arc(cx + 10 * math.sin((740 + q * 620) * 0.02), 740 + q * 620, 16, 0, 6.283); col(c, SA, 1 - 0.5 * q); c.fill()
    pts = [(cx - 380 + 760 * s, 1460 - 120 * math.sin(math.pi * s)) for s in np.linspace(0, 1, 40)]
    line_draw(c, pts, 1, 20, SA, 1)
    label(c, 'beyin', cx, 330, 'ssmall', SL, 'c', fin(t, 0.2))
    label(c, 'diyafram', cx, 1560, 'ssmall', SL, 'c', fin(t, 0.4))


def sc_record(c, t, d):
    bg(c, glow=(720, 1100), a=0.28)
    p = ease((t - 0.4) / 2.2)
    yr = int(round(1922 + 68 * p))
    rrect(c, FW / 2 - 330, 640, 660, 560, 40); col(c, SL); c.fill()
    rrect(c, FW / 2 - 330, 640, 660, 140, 40); col(c, RED); c.fill()
    c.rectangle(FW / 2 - 330, 740, 660, 40); col(c, RED); c.fill()
    for sx in (-1, 1):
        rrect(c, FW / 2 + sx * 180 - 18, 600, 36, 100, 18); col(c, mix(SD, SM, 0.3)); c.fill()
    label(c, str(yr), FW / 2, 990, 'snum', SD, 'c', 1)
    label(c, '68 yıl', FW / 2, 1380, 'sbig', SA, 'c', fin(t, 2.6))


def sc_trophy(c, t, d):
    bg(c, glow=(720, 1100), a=0.3, gcol=SA)
    cx, cy = FW / 2, 1050
    gold = hx('D8B45A')
    c.move_to(cx - 230, cy - 380); c.line_to(cx + 230, cy - 380); c.curve_to(cx + 230, cy - 60, cx + 120, cy + 40, cx, cy + 40)
    c.curve_to(cx - 120, cy + 40, cx - 230, cy - 60, cx - 230, cy - 380); c.close_path(); col(c, gold); c.fill()
    for sx in (-1, 1):
        c.arc(cx + sx * 250, cy - 250, 90, 0, 6.283); c.set_line_width(30); col(c, gold); c.stroke()
    c.rectangle(cx - 40, cy + 40, 80, 160); col(c, gold); c.fill()
    rrect(c, cx - 200, cy + 190, 400, 90, 20); col(c, mix(gold, SD, 0.4)); c.fill()
    label(c, 'dünya rekoru', cx, 600, 'sbig', SL, 'c', fin(t, 0.2))


if __name__ == '__main__':
    mode = sys.argv[1]
    TXT = ("Hıçkırığı neden istediğin an durduramıyorsun? Çünkü onu sen yapmıyorsun. Ciğerlerinin altında, diyafram denen kubbe gibi bir kas var. "
           "Bu kas birden kasılınca içine hızla hava çekiyorsun. Hemen ardından ses tellerin aniden kapanıyor. O hık sesi işte bu kapanmadan çıkıyor. "
           "Bunu beynin, senden izin almadan yapıyor. Charles Osborne adında bir adam, tam 68 yıl hıçkırdı. Rekor hâlâ onda. "
           "Sen hıçkırığı nasıl durduruyorsun? Yorumlara yaz.")
    if mode == 'audio':
        marks, total = assemble(W, [('ses/A.wav', TXT)])
        words, wv = word_times(W, marks)
        json.dump(words, open(f'{W}/words.json', 'w'), ensure_ascii=False)
        print(total); [print(round(a, 2), w) for w, a, b in words]
        sys.exit()
    MK = json.load(open(f'{W}/marks.json')); words = json.load(open(f'{W}/words.json')); total = MK['total']
    T = lambda w, k=0: [a for x, a, b in words if x.startswith(w)][k]
    CUTS = [(0.0, sc_hook, {}),
            (T('Çünkü') - 0.1, sc_hook, {'title': False, 'cam': 'in'}),
            (T('Ciğerlerinin') - 0.1, sc_lungs, {}),
            (T('Bu', 0) - 0.1, sc_contract, {}),
            (T('Hemen') - 0.1, sc_cords, {}),
            (T('O') - 0.1, sc_cords, {'hic': True, 'cam': 'static'}),
            (T('Bunu') - 0.1, sc_reflex, {}),
            (T('Charles') - 0.1, sc_record, {'cam': 'static'}),
            (T('Rekor') - 0.1, sc_trophy, {}),
            (T('Sen') - 0.1, sc_hook, {'title': False})]
    SUBS = make_subs(words, skip_until=T('Çünkü') - 0.15)
    if mode == 'frames':
        for x in sys.argv[2].split(','):
            make_frame(float(x), CUTS, SUBS, total).convert('RGB').save(f'{W}/f_{float(x):05.2f}.jpg', quality=88)
    elif mode == 'mix':
        mix_audio(W, sys.argv[2], total)
    elif mode == 'render':
        render(W, CUTS, SUBS, total); qc(W); print('render bitti', total)
