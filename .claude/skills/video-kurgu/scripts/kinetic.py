"""Kelime kelime gelen, büyüklü küçüklü, kümelenen altyazı (Alice/AB referansı).
Kullanım: python3 kinetic.py out.ass
Küme = ekranda birlikte duran kelimeler. Her kelime konuşulduğu anda belirir; küme bitince hep birlikte kaybolur.
"""
import sys
from PIL import ImageFont

FD = "/usr/share/fonts/opentype/inter/"
FONTS = {  # stil adı: (ASS font adı, bold, italic, dosya, harf aralığı/size oranı)
    "b":  ("Inter Display", -1, 0, FD + "InterDisplay-Bold.otf", -0.035),
    "x":  ("Inter Display ExtraBold", 0, 0, FD + "InterDisplay-ExtraBold.otf", -0.045),
    "i":  ("Inter Display", -1, 1, FD + "InterDisplay-BoldItalic.otf", -0.03),
}
EM = 2048 / (1984 + 494)   # libass font boyutu = satır yüksekliği; gerçek em bunun ~0.83'ü
WHITE, ORANGE, CREAM = "&H00FFFFFF", "&H002A5DE8", "&H00E6EFF5"

def ts(t):
    t = max(t, 0); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"

def width(word, style, size):
    f = ImageFont.truetype(FONTS[style][3], round(size * EM))
    return f.getlength(word) + FONTS[style][4] * size * len(word)

ev = []
def word_ev(a, b, word, style, size, color, x, y):
    name, bold, ital, _, sp = FONTS[style]
    sp = sp * size
    base = f"\\an1\\fn{name}\\b{1 if bold else 0}\\i{ital}\\fs{size}\\fsp{sp:.1f}"
    fin, fout, rise = 110, 90, 10
    sh = f"{base}\\move({x+5},{y+rise+6},{x+5},{y+6},0,{fin+40})\\fad({fin},{fout})\\1c&H000000&\\1a&H50&\\blur9"
    fg = f"{base}\\move({x},{y+rise},{x},{y},0,{fin+40})\\fad({fin},{fout})\\1c{color}"
    ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Base,,0,0,0,,{{{sh}}}{word}")
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Base,,0,0,0,,{{{fg}}}{word}")

def cluster(top, end, lines, cx=540):
    """lines: [(x_offset, [(t, word, style, size, color), ...]), ...]; top = ilk satırın üst kenarı"""
    y = top
    for off, words in lines:
        size = max(w[3] for w in words)
        y += size * 0.80                      # sıkı satır aralığı (referanstaki gibi üst üste)
        gaps = [width(" ", w[2], w[3]) * 1.5 for w in words]
        total = sum(width(w[1], w[2], w[3]) for w in words) + sum(gaps[:-1])
        x = cx - total / 2 + off
        for (t, word, st, sz, col), g in zip(words, gaps):
            word_ev(t, end, word, st, sz, col, round(x), round(y + size * 0.2))
            x += width(word, st, sz) + g

def solo(a, b, word, style, size, color, y):
    """tek kelime, ekranda tek başına (referanstaki 'time / realised / something')"""
    x = 540 - width(word, style, size) / 2
    word_ev(a, b, word, style, size, color, round(x), y)

S, M, L, XL = 62, 88, 128, 190

# 1) baş üstünde küme: küçük → kocaman turuncu → orta
cluster(250, 2.95, [
    (-30, [(0.00, "instagram", "b", S, WHITE), (0.52, "hikâyenizde", "b", S, WHITE)]),
    (10,  [(1.20, "spotify", "x", XL, ORANGE)]),
    (70,  [(1.54, "reklamını", "b", S, WHITE), (2.08, "paylaşır", "b", M, WHITE), (2.52, "mıydınız?", "b", M, WHITE)]),
])
# 2) büyük beyaz + küçük italik fısıltı
cluster(300, 5.05, [
    (0,   [(3.14, "niye", "b", L, WHITE), (3.50, "paylaşayım", "b", L, WHITE)]),
    (90,  [(3.96, "dediğinizi", "i", S, CREAM), (4.34, "duyar", "i", S, CREAM), (4.66, "gibiyim", "i", S, CREAM)]),
])
# 3) aynı cümle göğüs hizasında, vurgu bu kez 'reklamını'da
cluster(1250, 8.75, [
    (40,  [(5.66, "instagram", "b", S, WHITE), (6.36, "hikâyenizde", "b", S, WHITE)]),
    (-20, [(6.96, "spotify", "b", M, WHITE), (7.28, "reklamını", "x", L, ORANGE)]),
    (50,  [(7.82, "paylaşır", "b", S, WHITE), (8.28, "mıydınız?", "b", S, WHITE)]),
])
# 4) tek tek, birbirinin yerine geçen kelimeler
for a, b, w, st, sz, col in [
    (9.10, 9.78, "instagram", "b", M, WHITE), (9.78, 10.44, "hikâyenizde", "b", M, WHITE),
    (10.44, 10.74, "spotify", "x", XL, ORANGE), (10.74, 11.28, "reklamını", "b", M, WHITE),
    (11.28, 11.72, "paylaşır", "b", L, WHITE), (11.72, 12.45, "mıydınız?", "b", L, WHITE)]:
    solo(a, b, w, st, sz, col, 520)

hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Base,Inter Display,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,1,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(sys.argv[1], "w").write(hdr + "\n".join(ev) + "\n")
