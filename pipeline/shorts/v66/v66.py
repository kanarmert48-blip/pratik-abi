"""66: Bu emojiler hangi filmi anlatıyor"""
import sys, math
sys.path.insert(0, '/home/claude/sk')
from sk import *

W = '/home/claude/v66'
NAMES = ['Titanik', 'Arabalar', 'Buz Devri', 'Kayıp Balık Nemo', 'Karlar Ülkesi']
EMO = [['🚢', '🧊', '💔'], ['🏎', '🏁', '⚡'], ['🧊', '🦣', '🌰'], ['🐟', '🔍'], ['❄', '👸', '⛄']]


def card(c, k, t, reveal_t=None, cy=1080):
    w, h = 1180, 560
    x, y = FW / 2 - w / 2, cy - h / 2
    rrect(c, x + 10, y + 16, w, h, 40); col(c, BK, 0.35); c.fill()
    rrect(c, x, y, w, h, 40); col(c, mix(SD, SM, 0.2)); c.fill()
    rrect(c, x, y, w, h, 40); c.set_line_width(4); col(c, SL, 0.2); c.stroke()
    es = EMO[k]; n = len(es); gap = w / (n + 1)
    for i, e in enumerate(es):
        a = fin(t, 0.08 * i, 0.3)
        emoji(c, e, x + gap * (i + 1), cy + 10 * (1 - a), size=260, alpha=a)
    if reveal_t is not None:
        label(c, NAMES[k], FW / 2, y + h + 140, 'sbig', SA, 'c', fin(t, reveal_t + 0.05, 0.35), dy=16)


def sc_intro(c, t, d):
    bg(c, glow=(720, 1080), a=0.26)
    card(c, 0, t + 1)
    top_title(c, [('Bu emojiler', SL), ('hangi filmi anlatıyor?', SA)], y0=330)


def sc_guess(c, t, d, k=0):
    bg(c, glow=(720, 1080), a=0.24)
    card(c, k, t)
    ring_timer(c, t, d, cy=390)
    label(c, f'{k + 1}/5', FW / 2, 1620, 'ssmall', SL, 'c', 0.7)


def sc_reveal(c, t, d, k=0):
    bg(c, glow=(720, 1080), a=0.3, gcol=SA)
    card(c, k, t + 1, reveal_t=1.0)


def sc_all(c, t, d):
    bg(c, glow=(720, 1080), a=0.26)
    for k in range(5):
        y = 560 + k * 210
        a = fin(t, 0.1 * k, 0.3)
        for i, e in enumerate(EMO[k]):
            emoji(c, e, 330 + i * 150, y, size=120, alpha=a)
        label(c, NAMES[k], 820, y, 'ssmall', SL, 'l', a)
    top_title(c, [('Kaç tanesini bildin?', SL)], y0=330)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'audio':
        pcs = [('ses/A.wav', 'Bu emojiler hangi filmi anlatıyor? Her biri için üç saniyen var.'), ('gap', 0.5)]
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
    SUBS = [[P[0]['s'] + 2.0, P[0]['e'] + 0.3, 'Her biri için 3 saniyen var.'], [z['s'] + 1.2, total - 0.2, 'Yorumlara yaz.']]
    ticks = [(g['s'] + 0.05 + i * 1.0, 0.1 if i < 2 else 0.14) for g in gaps for i in range(3)]
    if mode == 'frames':
        for x in sys.argv[2].split(','):
            make_frame(float(x), CUTS, SUBS, total).convert('RGB').save(f'{W}/f_{float(x):05.2f}.jpg', quality=88)
    elif mode == 'mix':
        mix_audio(W, sys.argv[2], total, ticks=ticks)
    elif mode == 'render':
        render(W, CUTS, SUBS, total); qc(W); print('render bitti', total)
