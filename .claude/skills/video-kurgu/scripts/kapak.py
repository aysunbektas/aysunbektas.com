"""Kapak v2: Montserrat ağırlıklı, büyüklük/yerleşimle hiyerarşi, az italik, Spotify logosu görünür."""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

D = os.path.dirname(os.path.abspath(__file__))
MS = os.path.expanduser("~/.fonts/Montserrat[wght].ttf")
MSI = os.path.expanduser("~/.fonts/Montserrat-Italic[wght].ttf")
LOGO = f"{D}/../spot/st/spotify_logo.png"
W, H = 1080, 1920
WHITE = (255, 255, 255, 255)
ORANGE = (232, 93, 42, 255)


def mf(size, w=800, italic=False):
    f = ImageFont.truetype(MSI if italic else MS, size)
    f.set_variation_by_axes([w])
    return f


def fitw(txt, maxw, w=900, start=300, italic=False, track=0):
    s = start
    while True:
        f = mf(s, w, italic)
        if tw(txt, f, track * s) <= maxw or s < 20: return f, s
        s -= 2


def tw(txt, f, track):
    return sum(f.getlength(c) for c in txt) + track * (len(txt) - 1)


def put(d, y, txt, f, fill, track_px=0, x=None, align="c"):
    w = tw(txt, f, track_px)
    cx = {"c": (W - w) / 2, "l": 70, "r": W - 70 - w}[align] if x is None else x
    for c in txt:
        d.text((cx, y), c, font=f, fill=fill, anchor="ls")
        cx += f.getlength(c) + track_px
    return w


def base(frame, expo=0.62, top=0.55, top_to=700, bot=0.75, bot_from=1050):
    im = Image.open(frame).convert("RGB").resize((W, H))
    im = ImageEnhance.Brightness(im).enhance(expo)
    g = Image.new("L", (1, H))
    for y in range(H):
        a = 0
        if y < top_to: a = max(a, top * (1 - y / top_to) ** 1.3)
        if y > bot_from: a = max(a, bot * min(1, ((y - bot_from) / 520)) ** 1.2)
        g.putpixel((0, y), int(255 * a))
    im = Image.composite(Image.new("RGB", (W, H)), im, g.resize((W, H)))
    return im.convert("RGBA")


def with_shadow(im, fn, blur=16, alpha=130):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(sh), (0, 0, 0, alpha))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    fn(ImageDraw.Draw(im), None)


def logo(im, cx, cy, width):
    lg = Image.open(LOGO).convert("RGBA")
    lg = lg.resize((width, round(lg.height * width / lg.width)), Image.LANCZOS)
    x, y = round(cx - lg.width / 2), round(cy - lg.height / 2)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    a = lg.split()[3].point(lambda v: v * 0.55)
    sh.paste(Image.new("RGBA", lg.size, (0, 0, 0, 255)), (x + 4, y + 8), a)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    im.alpha_composite(lg, (x, y))


# A — logo üstte; altta dev "630 MİLYON / KİŞİ PAYLAŞTI" + soru
def A(frame, out):
    im = base(frame, top=0.5, bot=0.82, bot_from=1000)
    logo(im, W / 2, 380, 470)
    f1, _ = fitw("630 MİLYON", 960, 900, 240)
    f2, _ = fitw("KİŞİ PAYLAŞTI", 960, 800, 200, track=0.02)
    f3 = mf(62, 500, italic=True)

    def t(d, o):
        c = o or WHITE
        put(d, 1330, "630 MİLYON", f1, c)
        put(d, 1450, "KİŞİ PAYLAŞTI", f2, c, track_px=f2.size * 0.02)
        put(d, 1570, "peki bu bir reklam mıydı?", f3, c)
    with_shadow(im, t)
    d = ImageDraw.Draw(im)
    d.rectangle((W / 2 - 60, 1478, W / 2 + 60, 1486), fill=ORANGE)
    im.convert("RGB").save(out, quality=95)


# B — üstte dev rakam, başın üstünde; logo + açıklama göğüste
def B(frame, out):
    im = base(frame, top=0.72, top_to=780, bot=0.8, bot_from=1050)
    fs = mf(54, 700)
    fbig, _ = fitw("630", 600, 900, 330)
    fm, _ = fitw("MİLYON KİŞİ,", 790, 800, 120)

    def t(d, o):
        c = o or WHITE
        put(d, 330, "BİR REKLAMI", fs, c, track_px=10)
        put(d, 360 + fbig.size * 0.76, "630", fbig, c)
        put(d, 360 + fbig.size * 0.76 + fm.size * 0.95, "MİLYON KİŞİ,", fm, c)
    with_shadow(im, t)
    logo(im, W / 2, 1400, 420)
    fp, _ = fitw("GÖNÜLLÜ PAYLAŞTI.", 900, 900, 110)
    with_shadow(im, lambda d, o: put(d, 1560, "GÖNÜLLÜ PAYLAŞTI.", fp, o or WHITE))
    d = ImageDraw.Draw(im)
    d.rectangle((W / 2 - 60, 1592, W / 2 + 60, 1600), fill=ORANGE)
    im.convert("RGB").save(out, quality=95)


# C — sola yaslı, dergi gibi; büyüklük farkıyla okuma sırası
def C(frame, out):
    im = base(frame, top=0.62, top_to=760, bot=0.85, bot_from=980)
    logo(im, 70 + 190, 360, 380)
    f1 = mf(64, 600)
    f2, _ = fitw("630 MİLYON", 940, 900, 230)
    f3, _ = fitw("KİŞİ NEDEN", 940, 900, 230)
    f4, _ = fitw("PAYLAŞTI?", 940, 900, 230)

    f2, _ = fitw("630 MİLYON", 900, 900, 190)
    f3 = f4 = f2
    y0, L = 1150, f2.size * 1.02
    def t(d, o):
        c = o or WHITE
        put(d, y0, "Bir reklamı", f1, c, align="l")
        put(d, y0 + 30 + L * 0.85, "630 MİLYON", f2, c, align="l")
        put(d, y0 + 30 + L * 1.85, "KİŞİ NEDEN", f3, c, align="l")
        put(d, y0 + 30 + L * 2.85, "PAYLAŞTI?", f4, c, align="l")
    with_shadow(im, t)
    d = ImageDraw.Draw(im)
    d.rectangle((70, y0 + 18, 190, y0 + 25), fill=ORANGE)
    im.convert("RGB").save(out, quality=95)


if __name__ == "__main__":
    t = sys.argv[1] if len(sys.argv) > 1 else "23.0"
    fr = f"{D}/fr/l_{t}.jpg"
    os.makedirs(f"{D}/out2", exist_ok=True)
    A(fr, f"{D}/out2/kapak2_A_{t}.jpg")
    B(fr, f"{D}/out2/kapak2_B_{t}.jpg")
    C(fr, f"{D}/out2/kapak2_C_{t}.jpg")
