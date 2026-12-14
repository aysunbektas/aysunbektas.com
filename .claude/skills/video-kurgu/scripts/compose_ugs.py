# Tam video kompozisyonu: renk (E) + rötuş 0.40/ton + duvar izi + dudak/parlama (eski hafif ayar) + kadraj kaydırma
# + yakınlaşmalar + giriş cümlesi (Montserrat, beyaz/turuncu) + kelime altyazı + bizim kartlar (başın arkasında)
import sys, json, re, subprocess, unicodedata, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
UGS = '/tmp/claude-0/s/563186608631/scratchpad/ugs'
sys.path.insert(0, UGS); import grade, fix, wallfix
D = sys.argv[1]; CFG = json.load(open(D + '/compose4.json'))
W, H, FPS = 1080, 1920, 30; DOWN = CFG.get('down', 170)
FONTS = {'b': '/root/.fonts/Montserrat-800.ttf', 's': '/root/.fonts/Montserrat-700.ttf', 'l': '/root/.fonts/Montserrat-500.ttf'}
TRACK = {'b': -0.02, 's': -0.01, 'l': 0.0}
WHITE = (255, 255, 255); OR = (232, 93, 42); CREAM = (245, 239, 230); INK = (43, 30, 26); GREY = (128, 112, 104)
MUTE = [(222, 208, 194), (208, 192, 177), (194, 177, 163), (181, 165, 152)]
_fc = {}
def font(st, s):
    k = (st, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(FONTS[st], int(s))
    return _fc[k]
def tw(dr, txt, st, sz):
    txt = unicodedata.normalize('NFC', txt)
    return dr.textlength(txt, font=font(st, sz)) + TRACK[st] * sz * max(0, len(txt) - 1)
def text(dr, x, y, txt, st, sz, fill, stroke=0, sfill=None):
    txt = unicodedata.normalize('NFC', txt); f = font(st, sz); img = dr._image
    blend = img.mode == 'RGB' and len(fill) == 4 and fill[3] < 255   # kartlar (RGB): yarı saydam yazıyı gerçekten harmanla
    for ch in txt:
        if blend:
            if fill[3] > 0 and ch != ' ':
                l, tp, r, b = f.getbbox(ch); mw, mh = r - l + 2, b - tp + 2
                if mw > 0 and mh > 0:
                    m = Image.new('L', (mw, mh), 0); ImageDraw.Draw(m).text((-l + 1, -tp + 1), ch, font=f, fill=255)
                    m = m.point(lambda v: v * fill[3] // 255); img.paste(fill[:3], (int(x + l - 1), int(y + tp - 1)), m)
        else:
            dr.text((x, y), ch, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
        x += dr.textlength(ch, font=f) + TRACK[st] * sz
    return x
def ctext(dr, cx, y, txt, st, sz, fill): text(dr, cx - tw(dr, txt, st, sz) / 2, y, txt, st, sz, fill)
ease = lambda u: 1 - (1 - max(0, min(1, u))) ** 3
TL = json.load(open(D + '/timeline.json')); P = json.load(open(D + '/pieces.json'))
def src_at(t):
    s = 0
    for i, st in enumerate(TL['starts']):
        if t >= st: s = i
    return P[s]['src']
# ---------- renk: her kaynak için referans kare ----------
GP = {}
for p in P:
    s = p['src']
    if s in GP: continue
    ref = CFG.get('grade_ref', {}).get(s)
    if ref: im = cv2.imread(UGS + '/demo/' + ref)
    else:
        cap = cv2.VideoCapture(f'{D}/{s}.mp4'); cap.set(cv2.CAP_PROP_POS_FRAMES, int(cap.get(cv2.CAP_PROP_FRAME_COUNT) // 2)); _, im = cap.read()
    GP[s] = grade.params(im, tRB=1.60, tRG=1.33, tL=110, mix=0.15)
def retouch(f, amt=0.40):
    ycc = cv2.cvtColor(f, cv2.COLOR_BGR2YCrCb)
    m = cv2.inRange(ycc, (60, 135, 85), (255, 175, 130))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8), iterations=2)
    m = cv2.GaussianBlur(m, (0, 0), 6).astype(np.float32)[..., None] / 255 * amt
    sm = cv2.bilateralFilter(f, 9, 40, 7)
    lo = cv2.GaussianBlur(sm, (0, 0), 6).astype(np.float32); hi = f.astype(np.float32) - cv2.GaussianBlur(f, (0, 0), 6)
    sm = np.clip(lo + 0.55 * hi, 0, 255)
    return (f * (1 - m) + sm * m).astype(np.uint8)
def shift(a):
    o = np.empty_like(a); o[DOWN:] = a[:-DOWN]; o[:DOWN] = a[:DOWN][::-1]; return o
# ---------- yakınlaşma ----------
def zoom_at(t):
    for a, b, z0, z1 in CFG['zoom']:
        if a <= t < b:
            if z0 == z1:  # ani yakınlaşma (punch): 3 karede oturur
                return 1 + (z1 - 1) * ease((t - a) / 0.1)
            return z0 + (z1 - z0) * ((t - a) / (b - a))
    return 1.0
def zoom(a, z, cy=0.42):
    if z <= 1.001: return a
    h, w = a.shape[:2]; nh, nw = int(round(h * z)), int(round(w * z))
    r = cv2.resize(a, (nw, nh), interpolation=cv2.INTER_CUBIC if a.ndim == 3 else cv2.INTER_LINEAR)
    y0 = int((nh - h) * cy); x0 = (nw - w) // 2; return r[y0:y0 + h, x0:x0 + w]
# ---------- giriş cümlesi ----------
HL = CFG['headline']; ORW = set(HL['orange'])
def draw_head(dr, t):
    a, b = HL['a'], HL['b']
    if t < a or t > b + 0.12: return
    out = min(1, (b + 0.12 - t) / 0.12); sz = HL['size']; y = HL['y']
    for line in HL['lines']:
        full = tw(dr, ' '.join(w for w, _ in line), 'b', sz); x = W / 2 - full / 2
        for w, ws in line:
            if t >= ws:
                u = ease((t - ws) / 0.11); o = w.strip('.,') in ORW
                text(dr, x, y + 10 * (1 - u), w, 'b', sz, (OR if o else WHITE) + (int(255 * u * out),), 3 if o else 0, WHITE + (int(255 * u * out),))
            x += tw(dr, w + ' ', 'b', sz)
        y += int(sz * 1.08)
# ---------- kelime altyazı ----------
WD = CFG['words']; WY = {}
def draw_word(dr, t, head, bh, m):
    for w in WD['list']:
        if w['a'] <= t < w['b']:
            card = bh > 0; sz = WD['size_card'] if card else WD['size']; ww = tw(dr, w['w'], 'b', sz)
            cx = min(max(head[0], 60 + ww / 2), W - 160 - ww / 2)
            if card: cx = WD['card_rx'] - ww / 2
            x0, x1 = int(cx - ww / 2) - 6, int(cx + ww / 2) + 6
            cols = (m[:, max(0, x0):x1] > 0.3); hit = cols.any(0); tops = np.where(hit, cols.argmax(0), H)
            ytop = int(np.percentile(tops, 3)) if hit.any() else int(head[1])
            y = ytop - sz * 1.18 + WD.get('tuck', 6)
            if card: y = bh + 22
            y = max(y, 232)
            key = w['w'] + str(w['a']); y = y if key not in WY else 0.7 * WY[key] + 0.3 * y; WY[key] = y
            u = ease((t - w['a']) / 0.08); col = OR if w.get('o') else WHITE
            text(dr, cx - ww / 2, y + 8 * (1 - u), w['w'], 'b', sz, col + (int(255 * u),), 3 if w.get('o') else 0, WHITE + (int(255 * u),)); return
# ---------- kartlar ----------
COVER = Image.open(UGS + '/src/hi_p01.png').convert('RGB')
def rr(d, box, r, fill): d.rounded_rectangle([int(v) for v in box], r, fill=fill)
def card_split(c, t, u):
    cw, ch = c['w'], c['h']; im = Image.new('RGB', (cw, ch), CREAM); d = ImageDraw.Draw(im, 'RGBA'); P_ = 36
    text(d, P_, 26, '116 milyar $ nereye gidiyor?', 'b', 42, INK + (255,))
    text(d, P_, 80, '2026 · dünya geneli influencer pazarlaması harcaması', 'l', 25, GREY + (255,))
    segs = c['segs']; tot = sum(v for _, v, _ in segs); bx, by, bw, bh_ = P_, 122, cw - 2 * P_, 66
    act = -1
    for ts, k in c.get('hl', []):
        if t >= ts: act = k
    rr(d, [bx, by, bx + bw, by + bh_], 16, (233, 224, 213, 255))
    x = bx
    for k, (lab, v, _) in enumerate(segs):
        sw = bw * v / tot; g = ease((u - 0.3 - 0.14 * k) / 0.4)
        if g > 0:
            col = OR if (k == act or (act < 0 and k == 0)) else MUTE[min(k, 3)] if act >= 0 else MUTE[min(k, 3)]
            if act < 0 and k == 0: col = OR
            d.rectangle([x + 2, by, x + max(4, sw * g) - 2, by + bh_], fill=col + (255,))
            if g > 0.8 and sw > 50:
                fs = 34 if sw > 90 else 26; tc = WHITE if col == OR else INK
                text(d, x + sw / 2 - tw(d, str(v), 'b', fs) / 2, by + (bh_ - fs * 1.2) / 2, str(v), 'b', fs, tc + (int(255 * min(1, (g - 0.8) * 5)),))
        x += sw
    # yuvarlak uçlar
    msk = Image.new('L', (cw, ch), 255); md = ImageDraw.Draw(msk)
    if act >= 0:
        lab, v, desc = segs[act]; ts = [s for s, k in c['hl'] if k == act][0]; e = ease((t - ts) / 0.25)
        text(d, P_, by + bh_ + 18 + 8 * (1 - e), f'{v} milyar $', 'b', 46, OR + (int(255 * e),))
        text(d, P_ + tw(d, f'{v} milyar $', 'b', 46) + 18, by + bh_ + 34 + 8 * (1 - e), desc, 's', 26, INK + (int(255 * e),))
    else:
        e = ease((u - 1.0) / 0.4); x = P_; y = by + bh_ + 24
        for k, (lab, v, _) in enumerate(segs[:3]):
            col = OR if k == 0 else MUTE[k]
            d.ellipse([x, y + 6, x + 18, y + 24], fill=col + (int(255 * e),)); x += 26
            x = text(d, x, y, lab, 's', 24, INK + (int(255 * e),)) + 24
    sl = 'Kaynak: Madison & Wall (Kasım 2026)'
    text(d, cw - P_ - tw(d, sl, 'l', 19), ch - 34, sl, 'l', 19, GREY + (int(255 * ease((u - 0.8) / 0.4)),))
    return im
def card_source(c, t, u):
    cw, ch = c['w'], c['h']; im = Image.new('RGB', (cw, ch), CREAM); d = ImageDraw.Draw(im, 'RGBA')
    th = ch - 44; tw_ = int(COVER.width * th / COVER.height); cov = COVER.resize((tw_, th), Image.LANCZOS)
    im.paste(cov, (26, 22)); x = 26 + tw_ + 34
    text(d, x, 34, 'Madison & Wall', 'b', 40, INK + (255,))
    text(d, x, 90, 'Following the Money', 's', 30, OR + (255,))
    text(d, x, 136, 'Kasım 2026 raporu', 'l', 26, GREY + (255,))
    return im
def card_growth(c, t, u):
    cw, ch = c['w'], c['h']; im = Image.new('RGB', (cw, ch), CREAM); d = ImageDraw.Draw(im, 'RGBA'); P_ = 36
    text(d, P_, 26, 'Markalar için içerik üretimi', 'b', 42, INK + (255,))
    text(d, P_, 80, 'influencer\'ın doğrudan markaya içerik üretmesi', 'l', 25, GREY + (255,))
    lx = P_ + 110; full = cw - lx - P_ - 210
    for k, (yr, v, ts) in enumerate([('2026', 14, c['t1']), ('2030', 25, c['t2'])]):
        y = 128 + k * 74; g = ease((t - ts) / 0.5)
        text(d, P_, y + 6, yr, 'b', 34, (INK if k == 0 else OR) + (255,))
        rr(d, [lx, y, lx + full, y + 52], 12, (233, 224, 213, 255))
        if g > 0:
            rr(d, [lx, y, lx + max(26, full * v / 25 * g), y + 52], 12, (MUTE[2] if k == 0 else OR) + (255,))
            text(d, lx + full * v / 25 * g + 16, y + 6, f'{v} milyar $', 'b', 32, (INK if k == 0 else OR) + (int(255 * g),))
    e = ease((t - c['t2'] - 0.4) / 0.3)
    if e > 0:
        bx = cw - P_ - 150; rr(d, [bx, 26, bx + 150, 76], 25, OR + (int(255 * e),)); text(d, bx + 26, 34, '+%79', 'b', 30, WHITE + (int(255 * e),))
    sl = 'Kaynak: Madison & Wall (Kasım 2026)'
    text(d, cw - P_ - tw(d, sl, 'l', 19), ch - 34, sl, 'l', 19, GREY + (255,))
    return im
def pill(d, x, y, s, e, fs=30):
    w = tw(d, s, 's', fs) + 44; rr(d, [x, y + 8 * (1 - e), x + w, y + 60 + 8 * (1 - e)], 30, OR + (int(255 * e),))
    text(d, x + 22, y + 12 + 8 * (1 - e), s, 's', fs, WHITE + (int(255 * e),)); return x + w + 16
def card_pills(c, t, u):
    cw, ch = c['w'], c['h']; im = Image.new('RGB', (cw, ch), CREAM); d = ImageDraw.Draw(im, 'RGBA'); P_ = 36
    text(d, P_, 26, 'Aynı video, farklı vitrinler', 'b', 42, INK + (255,))
    x = P_
    for s, ts in c['pills'][:1]:
        x = pill(d, x, 92, s, ease((t - ts) / 0.2))
    x = P_
    for s, ts in c['pills'][1:]:
        x = pill(d, x, 170, s, ease((t - ts) / 0.2))
    return im
def card_check(c, t, u):
    cw, ch = c['w'], c['h']; im = Image.new('RGB', (cw, ch), CREAM); d = ImageDraw.Draw(im, 'RGBA'); P_ = 36
    text(d, P_, 26, 'İş birliği planlanırken', 'b', 42, INK + (255,))
    cols = [(P_, 'Sadece', GREY, c['left']), (cw // 2 + 10, 'Bunlar da', OR, c['right'])]
    for x, hd, hc, items in cols:
        e0 = ease((t - items[0][1] + 0.3) / 0.3); text(d, x, 90, hd, 's', 26, hc + (int(255 * e0),))
        for k, (s, ts) in enumerate(items):
            e = ease((t - ts) / 0.2); y = 134 + k * 50
            if hc == OR:
                d.line([(x + 2, y + 18), (x + 12, y + 30), (x + 30, y + 6)], fill=OR + (int(255 * e),), width=6)
            else:
                d.ellipse([x + 6, y + 12, x + 20, y + 26], fill=GREY + (int(255 * e),))
            text(d, x + 44, y, s, 's', 30, INK + (int(255 * e),))
    return im
def card_neq(c, t, u):
    cw, ch = c['w'], c['h']; im = Image.new('RGB', (cw, ch), CREAM); d = ImageDraw.Draw(im, 'RGBA'); P_ = 36
    bw = (cw - 2 * P_ - 110) // 2
    for k, (lines, ts) in enumerate([(['İçerik', 'üretmek'], c['t1']), (['Reklam filmi', 'olarak kullanmak'], c['t2'])]):
        e = ease((t - ts) / 0.25); x = P_ + k * (bw + 110)
        rr(d, [x, 30 + 10 * (1 - e), x + bw, 170 + 10 * (1 - e)], 22, ((255, 255, 255) if k == 0 else (255, 247, 240)) + (int(255 * e),))
        for j, s in enumerate(lines):
            ctext(d, x + bw / 2, 58 + j * 46 + 10 * (1 - e), s, 'b' if j == 0 else 's', 34 if j == 0 else 28, INK + (int(255 * e),))
    e = ease((t - c['t3']) / 0.2)
    if e > 0:
        cx, cy = cw / 2, 100; a = int(255 * e)
        d.line([(cx - 30, cy - 14), (cx + 30, cy - 14)], fill=OR + (a,), width=10); d.line([(cx - 30, cy + 14), (cx + 30, cy + 14)], fill=OR + (a,), width=10)
        d.line([(cx + 18, cy - 38), (cx - 18, cy + 38)], fill=OR + (a,), width=10)
        ctext(d, cw / 2, 200 + 8 * (1 - e), 'aynı hizmet değil', 'b', 46, OR + (a,))
    return im
CARDS = {'split': card_split, 'source': card_source, 'growth': card_growth, 'pills': card_pills, 'check': card_check, 'neq': card_neq}
def round_mask(im, r=28):
    im = im.convert('RGBA')
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], r, fill=255)
    im.putalpha(Image.fromarray(np.minimum(np.asarray(im.split()[3]), np.asarray(m)))); return im
def band_frame(t):  # kart üstten perde gibi açılır, başın arkasında durur
    for c in CFG['cards']:
        if c['a'] <= t <= c['b']:
            u = t - c['a']; e = min(ease(u / 0.4), ease((c['b'] - t) / 0.3))
            if e <= 0.01: return None, 0
            im = round_mask(CARDS[c['type']](c, t, u)); vis = int(c['h'] * e)
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([c['x'], c['y'] + 8, c['x'] + c['w'], c['y'] + vis + 8], 28, fill=(0, 0, 0, 70))
            lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(14)))
            lay.alpha_composite(im.crop((0, c['h'] - vis, c['w'], c['h'])), (c['x'], c['y']))
            return lay, c['y'] + vis
    return None, 0
# ---------- tam ekran grafik (52 milyar): dudak senkronu görünmez ----------
FS = CFG['full']
def full_frame(t):
    a, b = FS['a'], FS['b']
    if t < a or t > b + 0.25: return None
    im = Image.new('RGB', (W, H), CREAM); d = ImageDraw.Draw(im, 'RGBA'); u = t - a
    def tx(s, y, st, sz, col, ts):
        e = ease((t - ts) / 0.25); ctext(d, W / 2, y + 14 * (1 - e), s, st, sz, col + (int(255 * e),))
    tx('Madison & Wall verisine göre', 560, 'l', 34, GREY, a + 0.1)
    e = ease((t - FS['t52']) / 0.3); s52 = '52'
    ctext(d, W / 2, 640 + 20 * (1 - e), s52, 'b', 300, OR + (int(255 * e),))
    tx('milyar $', 980, 'b', 96, INK, FS['t52'] + 0.25)
    tx('influencer içeriğini', 1130, 's', 44, INK, FS['t52'] + 0.5)
    tx('reklamla büyütmeye', 1186, 's', 44, INK, FS['t52'] + 0.5)
    g = ease((t - FS['t52'] - 0.6) / 0.6); bx, by, bw = 170, 1300, W - 340
    rr(d, [bx, by, bx + bw, by + 30], 15, (226, 214, 201, 255))
    if g > 0: rr(d, [bx, by, bx + max(30, bw * 52 / 116 * g), by + 30], 15, OR + (255,))
    tx("116 milyar $'ın %45'i", 1350, 'l', 30, GREY, FS['t52'] + 0.9)
    # giriş: üstten perde (0.2 sn), çıkış: yukarı toplanma (0.25 sn)
    vis = H * min(ease((t - (a - 0.2)) / 0.2), 1.0)
    if t > b: vis = H * (1 - ease((t - b) / 0.25))
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); vis = int(vis)
    if vis > 0: out.alpha_composite(im.convert('RGBA').crop((0, H - vis, W, H)), (0, 0))
    return out
def shadow(layer, r=8, op=0.45):
    a = layer.split()[3].filter(ImageFilter.GaussianBlur(r)); sh = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: int(v * op))); return sh
def behind(base, lay, m):
    la = np.asarray(lay).astype(np.float32); a = la[..., 3:4] / 255 * (1 - np.clip((m[..., None] - 0.35) / 0.4, 0, 1))
    out = np.asarray(base).astype(np.float32); out[..., :3] = out[..., :3] * (1 - a) + la[..., :3] * a
    return Image.fromarray(out.astype(np.uint8), 'RGBA')
# ---------- işleme ----------
from rembg import new_session, remove
sess = new_session('u2net_human_seg')
ONLY = [float(v) for v in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
cap = cv2.VideoCapture(D + '/kaba.mov'); N = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
OUT = CFG.get('out', 'comp4.mp4')
if not ONLY:
    enc = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', D + '/' + OUT], stdin=subprocess.PIPE)
want = set(int(round(v * FPS)) for v in ONLY) if ONLY else None
i = 0; prevm = None; FB = None; HEAD = None; LAST = None
while True:
    if want is not None:
        if not want: break
        nxt = min(want)
        if i < nxt - 2: cap.set(cv2.CAP_PROP_POS_FRAMES, nxt - 2); i = nxt - 2; prevm = None; HEAD = None
    ok, fr = cap.read()
    if not ok: break
    t = i / FPS; s = src_at(t); p = GP[s]
    if s != LAST: FB = None; prevm = None; HEAD = None; LAST = s
    ful = full_frame(t)
    if ful is not None and np.asarray(ful)[..., 3].min() == 255:  # tamamen kapalı: kişi işlemeye gerek yok
        img = ful.convert('RGB')
    else:
        f = fr.astype(np.float32) * np.array(p['gains'], np.float32)
        f = np.clip((f / 255 - 0.02) / 0.98, 0, 1) * 255
        f = f + 0.18 * (f - cv2.GaussianBlur(f, (0, 0), 12)); g = np.clip(f, 0, 255).astype(np.uint8)
        small = Image.fromarray(cv2.cvtColor(g, cv2.COLOR_BGR2RGB)).resize((540, 960))
        m = np.asarray(remove(small, session=sess, only_mask=True).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
        if prevm is not None: m = 0.6 * m + 0.4 * prevm
        prevm = m
        g = wallfix.wall_fix(g, m); g = retouch(g)
        fb = fix.face(g)
        if fb is not None:
            fb = np.array(fb, np.float32); FB = fb if FB is None else 0.7 * FB + 0.3 * fb
        if FB is not None: g = fix.lips_shine(g, tuple(int(v) for v in FB))
        g = shift(g); m = shift(m); m[:DOWN] = 0
        z = zoom_at(t); g = zoom(g, z); m = zoom(m, z)
        me = cv2.erode((m > 0.6).astype(np.float32), np.ones((13, 13), np.uint8)); me = cv2.GaussianBlur(me, (0, 0), 2)
        ys = np.where(m.max(1) > 0.5)[0]
        if len(ys):
            top = ys[0]; xs = np.where(m[min(H - 1, top + 40)] > 0.5)[0]
            hd = np.array([(xs.min() + xs.max()) / 2 if len(xs) else W / 2, top], np.float32)
            HEAD = hd if HEAD is None else 0.75 * HEAD + 0.25 * hd
        base = Image.fromarray(cv2.cvtColor(g, cv2.COLOR_BGR2RGB)).convert('RGBA')
        bim, bh = band_frame(t)
        if bim is not None: base = behind(base, bim, m)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
        draw_head(dr, t)
        if lay.getbbox(): base = Image.alpha_composite(base, Image.alpha_composite(shadow(lay, 9, 0.6), lay))
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
        if HEAD is not None and ful is None: draw_word(dr, t, HEAD, bh, me)
        if lay.getbbox():
            if bh > 0: base = Image.alpha_composite(base, Image.alpha_composite(shadow(lay, 8, 0.55), lay))
            else: base = behind(base, Image.alpha_composite(shadow(lay), lay), me)
        if ful is not None: base = Image.alpha_composite(base, ful)
        img = base.convert('RGB')
    if want is not None:
        if i in want: img.save(f'{D}/fr_{i/FPS:06.2f}.png'); want.discard(i)
    else:
        enc.stdin.write(np.asarray(img).tobytes())
        if i % 150 == 0: print('kare', i, '/', N, flush=True)
    i += 1
if not ONLY: enc.stdin.close(); enc.wait()
print('bitti', i)
