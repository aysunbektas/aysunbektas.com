"""Kapak v4: küçük harf, Inter Display Bold sıkı; ortalı / sola yaslı; 'Bir reklamı' turuncu; beyaz Spotify logosu.
Yazı bloğu yüzün (çenenin) altına otomatik yerleşir."""
import os, sys, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

D = os.path.dirname(os.path.abspath(__file__))
BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
LOGO = f"{D}/../spot/st/spotify_logo.png"
W, H = 1080, 1920
WHITE, ORANGE = (255, 255, 255, 255), (232, 93, 42, 255)
TRACK = -0.045
MARGIN = 72
det = cv2.FaceDetectorYN.create(f"{D}/models/yunet.onnx", "", (540, 960), 0.7)


def F(s): return ImageFont.truetype(BOLD, s)
def tw(t, f): return sum(f.getlength(c) for c in t) + TRACK * f.size * (len(t) - 1)


def put(d, x, y, t, f, fill):
    for c in t:
        d.text((x, y), c, font=f, fill=fill, anchor="ls")
        x += f.getlength(c) + TRACK * f.size


def chin_y(path):
    im = cv2.resize(cv2.imread(path), (540, 960))
    _, faces = det.detect(im)
    if faces is None: return 1000
    f = max(faces, key=lambda r: r[2] * r[3])
    return int((f[1] + f[3]) * 2)


def white_logo(width):
    lg = Image.open(LOGO).convert("RGBA")
    lg = lg.resize((width, round(lg.height * width / lg.width)), Image.LANCZOS)
    a = lg.split()[3]
    out = Image.new("RGBA", lg.size, (255, 255, 255, 0)); out.putalpha(a)
    return out


def cover(frame, out, align="c"):
    chin = chin_y(frame)
    im = Image.open(frame).convert("RGB").resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(0.9).convert("RGBA")

    L = ["Bir reklamı", "630 milyon kişi,", "gönüllü paylaştı."]
    fb = F(150)
    while tw(L[2], fb) > W - 2 * MARGIN - 10: fb = F(fb.size - 2)
    fo = F(int(fb.size * 0.8))
    lead = fb.size * 0.92
    lg = white_logo(250)
    block = lg.height + 34 + fo.size * 0.8 + 2 * lead   # logo üst kenarından son satır taban çizgisine
    top = max(chin + 50, 1080)
    at_top = top > 1660 - block                           # yakın çekim: yazı başın üstüne
    if at_top: top = 300
    logo_y = int(top)
    y0 = logo_y + lg.height + 34 + fo.size * 0.8

    # yazının arkasına yumuşak karartma
    g = Image.new("L", (1, H))
    a0 = logo_y - 120
    a1 = int(top + block + 140)
    for y in range(H):
        if at_top: a = 1 if y < a1 - 220 else max(0, 1 - (y - (a1 - 220)) / 220)
        else: a = 0 if y < a0 - 220 else min(1, (y - (a0 - 220)) / 220)
        g.putpixel((0, y), int(255 * 0.55 * a ** 1.2))
    im = Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, g.resize((W, H)))

    lines = [(y0, L[0], fo, ORANGE), (y0 + lead, L[1], fb, WHITE), (y0 + 2 * lead, L[2], fb, WHITE)]
    xs = lambda t, f: MARGIN if align == "l" else (W - tw(t, f)) / 2
    lx = MARGIN if align == "l" else (W - lg.width) // 2

    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for y, t, f, c in lines: put(ds, xs(t, f), y + 3, t, f, (0, 0, 0, 120))
    sh.paste(Image.new("RGBA", lg.size, (0, 0, 0, 255)), (lx + 2, logo_y + 4), lg.split()[3].point(lambda v: v * 0.45))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    im.alpha_composite(lg, (lx, logo_y))
    d = ImageDraw.Draw(im)
    for y, t, f, c in lines: put(d, xs(t, f), y, t, f, c)
    im.convert("RGB").save(out, quality=95)


if __name__ == "__main__":
    os.makedirs(f"{D}/out4", exist_ok=True)
    for i in range(1, 8):
        for al, nm in (("c", "ortali"), ("l", "solayasli")):
            cover(f"{D}/fr5/{i}.png", f"{D}/out4/kapak_{i}_{nm}.jpg", al)
