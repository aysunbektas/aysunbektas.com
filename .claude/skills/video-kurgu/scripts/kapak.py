"""Kapak v3: Grace Andrews tarzı — sıkı Inter Display Bold, ortalı, sıkı satır aralığı; 'Bir reklamı' turuncu."""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

D = os.path.dirname(os.path.abspath(__file__))
I = "/usr/share/fonts/opentype/inter/"
BOLD = I + "InterDisplay-Bold.otf"
SEMI = I + "InterDisplay-SemiBold.otf"
LOGO = f"{D}/../spot/st/spotify_logo.png"
W, H = 1080, 1920
WHITE = (255, 255, 255, 255)
ORANGE = (232, 93, 42, 255)
TRACK = -0.045  # sıkı harf aralığı (font boyutuna oran)


def F(s, p=BOLD): return ImageFont.truetype(p, s)


def tw(t, f): return sum(f.getlength(c) for c in t) + TRACK * f.size * (len(t) - 1)


def put(d, y, t, f, fill):
    x = (W - tw(t, f)) / 2
    for c in t:
        d.text((x, y), c, font=f, fill=fill, anchor="ls")
        x += f.getlength(c) + TRACK * f.size


def fit(t, maxw, start, p=BOLD):
    s = start
    while tw(t, F(s, p)) > maxw: s -= 2
    return F(s, p)


def base(frame, expo=0.9, band=(1150, 1760), strength=0.55):
    im = Image.open(frame).convert("RGB").resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(expo)
    g = Image.new("L", (1, H))
    a0, a1 = band
    for y in range(H):
        if y < a0 - 250: a = 0
        elif y < a0: a = (y - (a0 - 250)) / 250
        elif y <= a1: a = 1
        else: a = max(0, 1 - (y - a1) / 250)
        g.putpixel((0, y), int(255 * strength * a ** 1.2))
    im = Image.composite(Image.new("RGB", (W, H)), im, g.resize((W, H)))
    return im.convert("RGBA")


def shadow_text(im, lines, blur=12, alpha=120):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    for y, t, f, c in lines: put(ds, y + 3, t, f, (0, 0, 0, alpha))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    d = ImageDraw.Draw(im)
    for y, t, f, c in lines: put(d, y, t, f, c)


def logo(im, cx, cy, width):
    lg = Image.open(LOGO).convert("RGBA")
    lg = lg.resize((width, round(lg.height * width / lg.width)), Image.LANCZOS)
    x, y = round(cx - lg.width / 2), round(cy - lg.height / 2)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", lg.size, (0, 0, 0, 255)), (x + 3, y + 6), lg.split()[3].point(lambda v: v * 0.5))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    im.alpha_composite(lg, (x, y))


def cover(frame, out, upper=False, logo_pos="top"):
    im = base(frame)
    L = ["Bir reklamı", "630 milyon kişi,", "gönüllü paylaştı."]
    if upper: L = [s.replace("i", "İ").upper() for s in L]
    fb = fit(L[2], 980 if upper else 960, 170)          # en uzun satır genişliği belirler
    fo = F(int(fb.size * 0.82))       # 'Bir reklamı' biraz küçük, turuncu
    lead = fb.size * (1.1 if upper else 0.92)
    y0 = 1360
    lines = [(y0, L[0], fo, ORANGE), (y0 + lead, L[1], fb, WHITE), (y0 + 2 * lead, L[2], fb, WHITE)]
    
    shadow_text(im, lines)
    logo(im, W / 2, y0 - fo.size - 40, 280)
    im.convert("RGB").save(out, quality=95)


if __name__ == "__main__":
    os.makedirs(f"{D}/out3", exist_ok=True)
    for k in ["a", "b"]:
        fr = f"{D}/fr3/{k}_rt.png"
        cover(fr, f"{D}/out3/kapak3_{k}_kucukharf.jpg")
        cover(fr, f"{D}/out3/kapak3_{k}_BUYUKHARF.jpg", upper=True)
