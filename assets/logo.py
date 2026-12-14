"""Riddle Rush logo: gold question mark in a speed ring. 512x512 PNG."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 4  # supersample
W = 512 * S
PURPLE = (46, 16, 101, 255)
PURPLE2 = (76, 29, 149, 255)
GOLD = (245, 183, 49, 255)
GOLD_D = (217, 149, 20, 255)
CREAM = (255, 248, 230, 255)
VIOLET = (167, 139, 250, 255)


def sc(v):
    return v * S


img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

# rounded-square background with subtle vertical gradient
bg = Image.new("RGBA", (W, W), PURPLE)
bd = ImageDraw.Draw(bg)
for y in range(W):
    t = y / W
    bd.line([(0, y), (W, y)], fill=tuple(
        int(PURPLE[i] + (PURPLE2[i] - PURPLE[i]) * t) for i in range(3)) + (255,))
mask = Image.new("L", (W, W), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, W, W], radius=sc(96), fill=255)
img.paste(bg, (0, 0), mask)
d = ImageDraw.Draw(img)

# speed lines (rush) behind the ring, left side
for i, (y, length) in enumerate([(196, 120), (256, 150), (316, 120)]):
    d.rounded_rectangle(
        [sc(56), sc(y - 11), sc(56 + length), sc(y + 11)],
        radius=sc(11), fill=VIOLET)

# gold ring
cx, cy, r = 292, 256, 148
d.ellipse([sc(cx - r), sc(cy - r), sc(cx + r), sc(cy + r)],
          outline=GOLD, width=sc(26))
d.ellipse([sc(cx - r + 26), sc(cy - r + 26), sc(cx + r - 26), sc(cy + r - 26)],
          outline=GOLD_D, width=sc(4))

# question mark
font = ImageFont.truetype(
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", sc(230))
d.text((sc(cx), sc(cy - 8)), "?", font=font, fill=CREAM, anchor="mm")

# coin dot accents
for (x, y, rr) in [(428, 108, 20), (96, 420, 15)]:
    d.ellipse([sc(x - rr), sc(y - rr), sc(x + rr), sc(y + rr)], fill=GOLD)
    d.ellipse([sc(x - rr), sc(y - rr), sc(x + rr), sc(y + rr)],
              outline=GOLD_D, width=sc(4))

out = img.resize((512, 512), Image.LANCZOS)
path = Path(__file__).parent / "logo.png"
out.save(path)
print(path, path.stat().st_size, "bytes")
