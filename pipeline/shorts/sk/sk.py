"""Pratik Abi Shorts kiti (düz 2D vektör, 1440x2560). Turuncu YASAK. Sol altta klasik Pratik Abi rozeti.
Kullanım: bir video betiği CUTS (başlangıç, sahne fonk, kwargs), SUBS ve ses parçalarını tanımlar, sk.render() çağırır."""
import os, sys, math, random, json, re, difflib, subprocess
os.environ.setdefault('PA_SCALE', str(4 / 3))
sys.path.insert(0, '/home/claude/mars')
sys.path.insert(1, '/home/claude/shorts-oto/pro')
import numpy as np
import cairo
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import vec
from vec import mix, col, rrect, capsule, character, head, hx, WH, BK
import shots
from shots import label, fin, ease, line_draw, arrow, SIZES, sprite
import rozet
from engine import u, soft_shadow

FW, FH, FPS = 1440, 2560, 30
SD, SL, SM, SA = hx('121417'), hx('F2EFE8'), hx('3E8C7E'), hx('6FB7E0')   # vurgu: buz mavisi
RED = hx('A8353A')
NAVY = hx('1F2A44')
vec.A = RED                                                                   # gömlek kırmızı ekose
SIZES.update({'stitle': ('barlow', 124), 'ssub': ('inter', 70), 'ssmall': ('inter', 46), 'snum': ('barlow', 230), 'sbig': ('barlow', 170)})
SKIN, SKIN_SH = vec.SKIN, vec.SKIN_SH
ST = dict(vec.ABI)
SUB_Y = int(FH * 0.65)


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


def top_title(c, lines, a=1.0, y0=430):
    for k, (txt, rgb) in enumerate(lines):
        label(c, txt, FW / 2, y0 + k * 150, 'stitle', rgb, 'c', a)


def ring_timer(c, t, d, cx=FW / 2, cy=560, r=120, nmax=3):
    left = max(0.0, d - t)
    n = min(nmax, max(1, int(math.ceil(left - 1e-6))))
    c.arc(cx, cy, r, 0, 6.283); c.set_line_width(7); col(c, SL, 0.25); c.stroke()
    c.arc(cx, cy, r, -math.pi / 2 + 2 * math.pi * min(1, t / d), 1.5 * math.pi); c.set_line_width(10)
    col(c, SA if left <= 1 else SL); c.stroke()
    label(c, str(n), cx, cy, 'snum', SL, 'c', 1)


@__import__('functools').lru_cache(64)
def emoji_img(ch, size=300):
    f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((8, 8), ch, font=f, embedded_color=True)
    bb = im.getbbox()
    im = im.crop(bb).resize((size, round(size * (bb[3] - bb[1]) / (bb[2] - bb[0]))), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    al = a[..., 3:4] / 255
    pre = np.concatenate([a[..., 2:3] * al, a[..., 1:2] * al, a[..., 0:1] * al, a[..., 3:4]], axis=2).astype(np.uint8)
    w, h = im.size
    return cairo.ImageSurface.create_for_data(bytearray(pre.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4)


def emoji(c, ch, x, y, size=300, alpha=1.0, scale=1.0):
    s = emoji_img(ch, size)
    c.save(); c.translate(x, y); c.scale(scale, scale)
    c.set_source_surface(s, -s.get_width() / 2, -s.get_height() / 2); c.paint_with_alpha(alpha); c.restore()


# ------------------------------------------------------------------ klasik rozet
class ProRozet(rozet.Rozet):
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


_ROZ = None


def finish(s, t):
    global _ROZ
    if _ROZ is None:
        _ROZ = ProRozet(size=170, cx=150, cy=1745)
    a = np.ndarray((FH, FW, 4), np.uint8, s.get_data())
    im = Image.fromarray(a[..., [2, 1, 0, 3]].copy(), 'RGBA')
    _ROZ.draw(im, t)
    return im


# ------------------------------------------------------------------ ses
def trim(x, sr, th=0.008, pre=0.03, post=0.12):
    i = np.where(np.abs(x) > th)[0]
    return x[max(0, i[0] - int(pre * sr)):i[-1] + int(post * sr)]


def assemble(work, pieces, lead=0.15, tail=0.9):
    """pieces: [('ses/x.wav', metin) | ('gap', saniye)] -> voice.wav, marks (her parçanın başı)"""
    out, marks, sr0 = [], [], None
    t = lead
    for p in pieces:
        if p[0] == 'gap':
            out.append(('z', p[1])); marks.append({'gap': p[1], 's': t}); t += p[1]; continue
        x, sr = sf.read(os.path.join(work, p[0])); sr0 = sr
        if x.ndim > 1:
            x = x.mean(1)
        x = trim(x, sr)
        out.append(('a', x)); marks.append({'file': p[0], 'text': p[1], 's': t, 'e': t + len(x) / sr}); t += len(x) / sr
    sr = sr0
    v = [np.zeros(int(lead * sr))]
    for k, x in out:
        v.append(np.zeros(int(x * sr)) if k == 'z' else x)
    v.append(np.zeros(int(tail * sr)))
    v = np.concatenate(v)
    sf.write(os.path.join(work, 'voice.wav'), v, sr)
    total = len(v) / sr
    json.dump({'pieces': marks, 'total': total}, open(os.path.join(work, 'marks.json'), 'w'), ensure_ascii=False)
    return marks, total


def norm(s):
    s = s.replace('I', 'ı').replace('İ', 'i').lower()
    return re.sub(r"[^a-zçğıöşüâîû0-9]", "", s)


def word_times(work, marks):
    """her metin parçasını whisper ile hizala -> [(kelime, s, e)] (script yazımıyla)"""
    from ai_tools import transcribe
    wv = transcribe(os.path.join(work, 'voice.wav'))
    out = []
    for m in marks:
        if 'text' not in m:
            continue
        ws = [w for w in wv if m['s'] - 0.6 <= w['s'] < m['e'] + 0.1]
        sw = m['text'].split()
        A_, ai, B_, bi = '', [], '', []
        for i, w in enumerate(sw):
            n = norm(w); A_ += n; ai += [i] * len(n)
        for i, w in enumerate(ws):
            n = norm(w['w']); B_ += n; bi += [i] * len(n)
        sm = difflib.SequenceMatcher(None, A_, B_, autojunk=False)
        a2b = {}
        for blk in sm.get_matching_blocks():
            for k in range(blk.size):
                a2b[blk.a + k] = blk.b + k
        st, en, pos = [None] * len(sw), [None] * len(sw), 0
        for i, w in enumerate(sw):
            n = len(norm(w)); cs = [a2b[c] for c in range(pos, pos + n) if c in a2b]
            if cs:
                st[i] = max(m['s'], ws[bi[cs[0]]]['s']); en[i] = min(m['e'], ws[bi[cs[-1]]]['e'])
            pos += n
        # boşluk doldur (doğrusal)
        dur = m['e'] - m['s']
        for i in range(len(sw)):
            if st[i] is None:
                st[i] = m['s'] + dur * i / len(sw); en[i] = m['s'] + dur * (i + 0.9) / len(sw)
        st[0] = max(st[0], m['s'])
        for i, w in enumerate(sw):
            out.append((w, st[i], en[i]))
    return out, wv


BAD_END = {'ve', 'ile', 'bir', 'de', 'da', 'ki', 'bu', 'o', 'çok', 'en', 'her', 'tek', 'iki', 'üç', 'daha', 'sadece', 'yani', 'tam', 'hatta', 'senin', 'onun'}


def make_subs(words, skip=(), skip_until=-1.0):
    """cümleleri ≤32 karakterlik dengeli satırlara böl"""
    sents, cur = [], []
    for w in words:
        cur.append(w)
        if w[0][-1] in '.?!…:':
            sents.append(cur); cur = []
    if cur:
        sents.append(cur)
    subs = []
    for ws in sents:
        n = len(ws)
        txt = lambda i, j: ' '.join(x[0] for x in ws[i:j])
        L = len(txt(0, n)); best = None
        for kk in (max(1, math.ceil(L / 32)), max(1, math.ceil(L / 32)) + 1):
            tgt = L / kk; INF = 1e9
            dp = [[(INF, -1)] * (kk + 1) for _ in range(n + 1)]; dp[0][0] = (0, -1)
            for j in range(1, n + 1):
                for m in range(1, kk + 1):
                    for i in range(m - 1, j):
                        if dp[i][m - 1][0] >= INF:
                            continue
                        ln = len(txt(i, j))
                        if ln > 32 and j - i > 1:
                            continue
                        cost = (ln - tgt) ** 2 + 60
                        if j < n and norm(ws[j - 1][0]) in BAD_END:
                            cost += 400
                        if j < n and ws[j - 1][0][-1] in ',;':
                            cost -= 120
                        if j - i == 1 and n > 1:
                            cost += 150
                        cs = dp[i][m - 1][0] + cost
                        if cs < dp[j][m][0]:
                            dp[j][m] = (cs, i)
            if dp[n][kk][0] < INF and (best is None or dp[n][kk][0] < best[0]):
                cuts, j, m = [], n, kk
                while m > 0:
                    i = dp[j][m][1]; cuts.append((i, j)); j, m = i, m - 1
                best = (dp[n][kk][0], cuts[::-1])
        for i, j in best[1]:
            ch = ws[i:j]
            t = ' '.join(x[0] for x in ch)
            if t in skip or ch[0][1] < skip_until:
                continue
            subs.append([ch[0][1] - 0.05, ch[-1][2], t])
    for k in range(len(subs)):
        nxt = subs[k + 1][0] if k + 1 < len(subs) else 1e9
        subs[k][1] = min(nxt - 0.02, subs[k][1] + 0.45)
    return subs


def music_job(name, prompt, sure=45):
    rp = '/home/claude/pratik-abi'
    os.makedirs(f'{rp}/jobs/muzik-{name}', exist_ok=True)
    json.dump({'prompt': prompt, 'sure': sure}, open(f'{rp}/jobs/muzik-{name}/ayar.json', 'w'))


def get_music(name, dest):
    aid = subprocess.run(['gh', 'api', 'repos/kanarmert48-blip/pratik-abi/releases/tags/uretim', '-q',
                          f'.assets[] | select(.name=="muzik-{name}_muzik.wav") | .id'], capture_output=True, text=True).stdout.strip()
    if not aid:
        return False
    tok = subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True).stdout.strip()
    subprocess.run(['curl', '-sSL', '-H', f'Authorization: Bearer {tok}', '-H', 'Accept: application/octet-stream',
                    f'https://api.github.com/repos/kanarmert48-blip/pratik-abi/releases/assets/{aid}', '-o', dest], check=True)
    return True


def mix_audio(work, music, total, ticks=(), mvol=0.28):
    v, sr = sf.read(os.path.join(work, 'voice.wav'))
    tk = np.zeros(len(v)); rng = np.random.default_rng(1)
    for tt, amp in ticks:
        i = int(tt * sr); L = int(0.035 * sr)
        b = rng.normal(0, 1, L) * np.exp(-np.linspace(0, 9, L)); b = np.convolve(b, np.ones(6) / 6, 'same')
        tk[i:i + L] += b * amp
    sf.write(os.path.join(work, 'tick.wav'), tk, sr)
    T = total
    fc = (f"[1:a]aresample=48000,atrim=0:{T:.2f},asetpts=N/SR/TB,volume={mvol},afade=t=in:d=0.4,afade=t=out:st={T - 1.2:.2f}:d=1.2[mus];"
          f"[0:a]aresample=48000,volume=4dB,asplit=2[vo][sc];"
          f"[mus][sc]sidechaincompress=threshold=0.02:ratio=6:attack=25:release=500[duck];"
          f"[2:a]aresample=48000[tk];"
          f"[vo][duck][tk]amix=inputs=3:normalize=0:duration=first,apad=pad_dur=2,atrim=0:{T:.3f}[out]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(work, 'voice.wav'), '-stream_loop', '-1', '-i', music,
                    '-i', os.path.join(work, 'tick.wav'), '-filter_complex', fc, '-map', '[out]', '-ar', '48000', '-ac', '2',
                    os.path.join(work, 'mix_raw.wav')], check=True)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(work, 'mix_raw.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json',
                        '-f', 'null', '-'], capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(work, 'mix_raw.wav'), '-af',
                    f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,apad=pad_dur=2,atrim=0:{T:.3f}",
                    '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', os.path.join(work, 'mix.m4a')], check=True)


# ------------------------------------------------------------------ render
MOVES = ['in', 'static', 'out', 'in', 'static', 'out', 'in', 'static']


def make_frame(t, cuts, subs, total, center_y=None):
    k = max(i for i, x in enumerate(cuts) if x[0] <= t)
    st, fn, kw = cuts[k]
    en = cuts[k + 1][0] if k + 1 < len(cuts) else total
    lt, d = t - st, en - st
    s, c = surf()
    p = ease(lt / max(d, 0.1))
    mv = kw.get('cam', MOVES[k % len(MOVES)])
    z = {'in': 1 + 0.05 * p, 'out': 1.05 - 0.05 * p, 'static': 1.0}[mv]
    cy = center_y or FH * 0.48
    c.save(); c.translate(FW / 2, cy); c.scale(z, z); c.translate(-FW / 2, -cy)
    fn(c, lt, d, **{a: b for a, b in kw.items() if a != 'cam'})
    c.restore()
    for a, b, txt in subs:
        if a <= t < b:
            al = min(fin(t, a, 0.12), 1 - fin(t, b - 0.1, 0.1))
            label(c, txt, FW / 2, SUB_Y, 'ssub', SL, 'c', al)
    s.flush()
    return finish(s, t)


def render(work, cuts, subs, total, out='video.mp4'):
    vf = 'eq=saturation=0.93,vignette=angle=0.42,noise=alls=3:allf=t,format=yuv420p'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{FW}x{FH}', '-r', str(FPS), '-i', '-',
                           '-i', os.path.join(work, 'mix.m4a'), '-vf', vf, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                           '-c:a', 'copy', '-shortest', '-movflags', '+faststart', os.path.join(work, out)], stdin=subprocess.PIPE)
    for f in range(int(total * FPS)):
        ff.stdin.write(make_frame(f / FPS, cuts, subs, total).tobytes())
    ff.stdin.close(); ff.wait()
    im = make_frame(0.0, cuts, subs, total).convert('RGB'); im.save(os.path.join(work, 'kapak.jpg'), quality=93)


def qc(work, step=1.0):
    d = os.path.join(work, 'qc'); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        os.remove(os.path.join(d, f))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', os.path.join(work, 'video.mp4'), '-vf', f'fps={1 / step},scale=200:356', os.path.join(d, 'q_%03d.jpg')], check=True)
    fs = sorted(x for x in os.listdir(d) if x.startswith('q_'))
    cols = 10; rows = (len(fs) + cols - 1) // cols
    sh = Image.new('RGB', (cols * 200, rows * 356))
    for i, f in enumerate(fs):
        sh.paste(Image.open(os.path.join(d, f)), ((i % cols) * 200, (i // cols) * 356))
        ImageDraw.Draw(sh).text(((i % cols) * 200 + 4, (i // cols) * 356 + 2), str(i), fill=(255, 255, 0))
    sh.save(os.path.join(d, 'sheet.jpg'), quality=85)
