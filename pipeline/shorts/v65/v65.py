"""65: Bu bayrakların yarısı kapalı — 3 saniyede bil"""
import sys, math
sys.path.insert(0, '/home/claude/sk')
from sk import *

W = '/home/claude/v65'
NAMES = ['Japonya', 'Fransa', 'Almanya', 'Brezilya', 'İsviçre']
COVER = ['right', 'right', 'bottom', 'right', 'right']


def flag(c, k, x, y, w):
    """bayrak sol üst (x,y), genişlik w; dönüş (w,h)"""
    if k == 4:
        h = w = w * 0.62
    else:
        h = w * 2 / 3
    c.save(); rrect(c, x, y, w, h, 18); c.clip()
    if k == 0:
        c.rectangle(x, y, w, h); col(c, WH); c.fill()
        c.arc(x + w / 2, y + h / 2, h * 0.3, 0, 6.283); col(c, hx('BC002D')); c.fill()
    elif k == 1:
        for i, cc in enumerate(['0055A4', 'FFFFFF', 'EF4135']):
            c.rectangle(x + i * w / 3, y, w / 3 + 1, h); col(c, hx(cc)); c.fill()
    elif k == 2:
        for i, cc in enumerate(['111111', 'DD0000', 'FFCE00']):
            c.rectangle(x, y + i * h / 3, w, h / 3 + 1); col(c, hx(cc)); c.fill()
    elif k == 3:
        c.rectangle(x, y, w, h); col(c, hx('009C3B')); c.fill()
        mx, my = x + w / 2, y + h / 2
        c.move_to(mx, y + h * 0.1); c.line_to(x + w * 0.92, my); c.line_to(mx, y + h * 0.9); c.line_to(x + w * 0.08, my); c.close_path()
        col(c, hx('FFDF00')); c.fill()
        c.arc(mx, my, h * 0.26, 0, 6.283); col(c, hx('002776')); c.fill()
        c.save(); c.arc(mx, my, h * 0.26, 0, 6.283); c.clip()
        c.arc(mx - h * 0.1, my + h * 0.75, h * 0.8, math.radians(235), math.radians(310)); c.set_line_width(h * 0.05); col(c, WH); c.stroke()
        rnd = random.Random(3)
        for _ in range(14):
            c.arc(mx + rnd.uniform(-0.2, 0.2) * h, my + rnd.uniform(0.0, 0.2) * h, 3.5, 0, 6.283); col(c, WH); c.fill()
        c.restore()
    else:
        c.rectangle(x, y, w, h); col(c, hx('DA291C')); c.fill()
        a, b = w * 0.2, w * 0.6
        c.rectangle(x + w / 2 - a / 2, y + (h - b) / 2, a, b); col(c, WH); c.fill()
        c.rectangle(x + (w - b) / 2, y + h / 2 - a / 2, b, a); col(c, WH); c.fill()
    c.restore()
    return w, h


def flag_card(c, k, t, reveal_t=None, cx=FW / 2, cy=1080, w=1100):
    fw = w * 0.62 if k == 4 else w
    fh = fw if k == 4 else w * 2 / 3
    x, y = cx - fw / 2, cy - fh / 2
    rrect(c, x + 10, y + 16, fw, fh, 18); col(c, BK, 0.35); c.fill()
    flag(c, k, x, y, w)
    p = 0.0 if reveal_t is None else ease((t - reveal_t) / 0.45)
    c.save(); rrect(c, x, y, fw, fh, 18); c.clip()
    cover = mix(SD, SM, 0.22)
    if COVER[k] == 'right':
        cx0 = x + fw / 2 + p * fw * 0.55
        c.rectangle(cx0, y - 5, fw, fh + 10); col(c, cover); c.fill()
        if p < 0.9:
            label(c, '?', cx0 + fw / 4, y + fh / 2, 'snum', SL, 'c', 1 - p)
    else:
        cy0 = y + fh / 2 + p * fh * 0.55
        c.rectangle(x - 5, cy0, fw + 10, fh); col(c, cover); c.fill()
        if p < 0.9:
            label(c, '?', x + fw / 2, cy0 + fh / 4, 'snum', SL, 'c', 1 - p)
    c.restore()
    rrect(c, x, y, fw, fh, 18); c.set_line_width(4); col(c, SL, 0.25); c.stroke()
    if reveal_t is not None:
        label(c, NAMES[k], cx, y + fh + 140, 'sbig', SA, 'c', fin(t, reveal_t + 0.1, 0.35), dy=16)


def sc_intro(c, t, d):
    bg(c, glow=(720, 1080), a=0.26)
    flag_card(c, 0, t)
    top_title(c, [('Bu bayrakların', SL), ('yarısı kapalı', SA)], y0=330)


def sc_guess(c, t, d, k=0):
    bg(c, glow=(720, 1080), a=0.24)
    flag_card(c, k, t)
    ring_timer(c, t, d, cy=390)
    label(c, f'{k + 1}/5', FW / 2, 1620, 'ssmall', SL, 'c', 0.7)


def sc_reveal(c, t, d, k=0):
    bg(c, glow=(720, 1080), a=0.3, gcol=SA)
    flag_card(c, k, t, reveal_t=0.0)
    label(c, f'{k + 1}/5', FW / 2, 1620, 'ssmall', SL, 'c', 0.0)


def sc_all(c, t, d):
    bg(c, glow=(720, 1080), a=0.26)
    pos = [(400, 600), (1040, 600), (400, 1000), (1040, 1000), (720, 1400)]
    for k, (x, y) in enumerate(pos):
        a = fin(t, 0.1 * k, 0.3)
        fw = 520 * (0.62 if k == 4 else 1)
        fh = fw if k == 4 else 520 * 2 / 3
        c.save(); c.translate(0, 20 * (1 - a))
        flag(c, k, x - fw / 2, y - fh / 2, 520)
        c.restore()
    top_title(c, [('Kaç tanesini bildin?', SL)], y0=300)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'audio':
        pcs = [('ses/A.wav', 'Bu bayrakların yarısı kapalı. Her biri için üç saniyen var.'), ('gap', 0.5)]
        for k, n in enumerate(NAMES):
            pcs += [('gap', 3.0), (f'ses/n{k}.wav', n + '.'), ('gap', 0.9)]
        pcs += [('ses/Z.wav', 'Kaç tanesini bildin? Yorumlara yaz.')]
        marks, total = assemble(W, pcs)
        print(total)
        sys.exit()
    MK = json.load(open(f'{W}/marks.json')); total = MK['total']; P = MK['pieces']
    names = [p for p in P if p.get('file', '').startswith('ses/n')]
    gaps = [p for p in P if p.get('gap') == 3.0]
    z = [p for p in P if p.get('file') == 'ses/Z.wav'][0]
    CUTS = [(0.0, sc_intro, {'cam': 'static'})]
    for k in range(5):
        CUTS.append((gaps[k]['s'], sc_guess, {'k': k, 'cam': 'in'}))
        CUTS.append((names[k]['s'] - 0.08, sc_reveal, {'k': k, 'cam': 'static'}))
    CUTS.append((z['s'] - 0.1, sc_all, {'cam': 'out'}))
    SUBS = [[P[0]['s'] + 1.95, P[0]['e'] + 0.3, 'Her biri için 3 saniyen var.'], [z['s'] + 1.2, total - 0.2, 'Yorumlara yaz.']]
    ticks = [(g['s'] + 0.05 + i * 1.0, 0.1 if i < 2 else 0.14) for g in gaps for i in range(3)]
    if mode == 'frames':
        for x in sys.argv[2].split(','):
            make_frame(float(x), CUTS, SUBS, total).convert('RGB').save(f'{W}/f_{float(x):05.2f}.jpg', quality=88)
    elif mode == 'mix':
        mix_audio(W, sys.argv[2], total, ticks=ticks)
    elif mode == 'render':
        render(W, CUTS, SUBS, total); qc(W); print('render bitti', total)
