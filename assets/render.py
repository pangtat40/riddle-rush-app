"""Render Riddle Rush demo video: PIL frames -> ffmpeg + voiceover. 1080x1920."""

import json
import subprocess
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from scenes import SCENES

HERE = Path(__file__).parent
W, H, FPS = 1080, 1920, 30
GAP, LEAD, TAIL = 0.35, 0.25, 0.9

BG_TOP = (30, 10, 66)
BG_BOT = (46, 16, 101)
CARD = (58, 28, 120)
CARD_EDGE = (124, 58, 237)
GOLD = (245, 183, 49)
CREAM = (255, 248, 230)
GREEN = (52, 211, 153)
RED = (248, 113, 113)
VIOLET = (167, 139, 250)
TEXT = (244, 246, 255)
MUTED = (196, 181, 253)
DARK = (24, 8, 52)

FB = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FS = "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf"
_fonts = {}


def font(path, size):
    if (path, size) not in _fonts:
        _fonts[(path, size)] = ImageFont.truetype(path, size)
    return _fonts[(path, size)]


def ease(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def prog(lt, t0, dur=0.55):
    return ease((lt - t0) / dur)


def make_bg():
    img = Image.new("RGB", (W, H), BG_TOP)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)],
               fill=tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t)
                          for i in range(3)))
    for cx, cy, r, col in [(920, 240, 430, CARD_EDGE), (120, 1620, 390, GOLD)]:
        for i in range(24, 0, -1):
            rr = r * i / 24
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                                        fill=col + (4,))
            img = Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    for gx in range(60, W, 90):
        for gy in range(60, H, 90):
            d.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=(255, 255, 255, 14))
    # faint giant question marks (composited so alpha actually blends)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.text((880, 1180), "?", font=font(FB, 520), fill=(255, 255, 255, 18),
            anchor="mm")
    ld.text((170, 420), "?", font=font(FB, 300), fill=(255, 255, 255, 14),
            anchor="mm")
    img = Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")
    return img


BG = make_bg()
LOGO = Image.open(HERE / "logo.png").convert("RGBA")


def layer(img, draw_fn, alpha, dy=0):
    if alpha <= 0.003:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(lay, "RGBA"), lay)
    if alpha < 1:
        lay.putalpha(lay.getchannel("A").point(lambda a: int(a * alpha)))
    img.alpha_composite(lay, (0, int(dy)))


def wrap(draw, text, fnt, max_w):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(), ""
        for word in words:
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def card(d, box, fill=CARD, edge=CARD_EDGE, radius=36, width=3):
    d.rounded_rectangle(box, radius=radius, fill=fill + (255,),
                        outline=edge + (255,), width=width)


def pill(d, x, y, text, fill, fg=DARK, size=40):
    f = font(FB, size)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + tw + 48, y + size + 30], radius=(size + 30) // 2,
                        fill=fill + (255,))
    d.text((x + 24, y + 12), text, font=f, fill=fg + (255,))
    return tw + 48


def header(d, lay, lt, title):
    logo = LOGO.resize((150, 150), Image.LANCZOS)
    lay.alpha_composite(logo, (70, 80))
    d.text((250, 96), "Riddle Rush", font=font(FB, 64), fill=TEXT + (255,))
    d.text((252, 172), "judged by meaning · GenLayer",
           font=font(FR, 38), fill=MUTED + (255,))
    a = prog(lt, 0.15)
    d.text((70, 320), title, font=font(FB, 88),
           fill=tuple(int(c * a + BG_TOP[i] * (1 - a))
                      for i, c in enumerate(CREAM)) + (255,))


def subtitles(d, lay, text):
    f = font(FS, 46)
    lines = wrap(d, text, f, W - 180)
    lh = 62
    box_h = len(lines) * lh + 56
    y0 = H - 130 - box_h
    d.rounded_rectangle([50, y0, W - 50, y0 + box_h], radius=30,
                        fill=(10, 4, 28, 215))
    for i, line in enumerate(lines):
        tw = d.textlength(line, font=f)
        d.text(((W - tw) / 2, y0 + 28 + i * lh), line, font=f,
               fill=CREAM + (255,))


# --- per-scene card content ---------------------------------------------------
def scene_hook(d, lay, lt):
    a = prog(lt, 0.4)
    def draw(dd, ll):
        card(dd, [70, 560, W - 70, 1180])
        dd.text((120, 620), "I have keys but open no locks.",
                font=font(FS, 52), fill=TEXT + (255,))
        dd.text((120, 700), "I have space but no room.", font=font(FS, 52),
                fill=TEXT + (255,))
        dd.text((120, 780), "What am I?", font=font(FB, 58), fill=GOLD + (255,))
        pill(dd, 120, 910, "POT 2.0 GEN", GOLD)
        pill(dd, 520, 910, "FEE 0.1 GEN", VIOLET)
        dd.text((120, 1050), "First correct answer takes the pot.",
                font=font(FR, 44), fill=MUTED + (255,))
    layer(lay, draw, a, dy=(1 - a) * 60)


def scene_host(d, lay, lt):
    rows = [
        ("Riddle", "“I speak without a mouth…”"),
        ("Criteria", "an echo, any language, synonyms OK"),
        ("Prize seed", "3 GEN locked in the contract"),
        ("Entry fee", "0.1 GEN per guess"),
    ]
    for i, (k, v) in enumerate(rows):
        a = prog(lt, 0.4 + i * 0.7)
        def draw(dd, ll, k=k, v=v, i=i):
            y = 560 + i * 185
            card(dd, [70, y, W - 70, y + 155])
            dd.text((120, y + 26), k.upper(), font=font(FB, 36),
                    fill=VIOLET + (255,))
            dd.text((120, y + 78), v, font=font(FS, 46), fill=TEXT + (255,))
        layer(lay, draw, a, dy=(1 - a) * 50)


def scene_guess(d, lay, lt):
    answers = ["“a piano”", "“un teclado”", "“it's a computer keyboard!”"]
    for i, ans in enumerate(answers):
        a = prog(lt, 0.4 + i * 0.9)
        def draw(dd, ll, ans=ans, i=i):
            y = 580 + i * 210
            card(dd, [70, y, W - 70, y + 170])
            dd.text((120, y + 30), f"GUESS #{i}", font=font(FB, 36),
                    fill=VIOLET + (255,))
            dd.text((120, y + 84), ans, font=font(FS, 54), fill=TEXT + (255,))
            pill(dd, W - 400, y + 84, "PENDING", GOLD, size=34)
        layer(lay, draw, a, dy=(1 - a) * 50)


def scene_judge(d, lay, lt):
    items = [("“a piano”", "INCORRECT", RED),
             ("“un teclado”", "CORRECT", GREEN)]
    for i, (ans, verdict, col) in enumerate(items):
        a = prog(lt, 0.4 + i * 1.4)
        def draw(dd, ll, ans=ans, verdict=verdict, col=col, i=i):
            y = 580 + i * 320
            card(dd, [70, y, W - 70, y + 270])
            dd.text((120, y + 32), ans, font=font(FS, 58), fill=TEXT + (255,))
            pill(dd, 120, y + 128, verdict, col, size=42)
            dd.text((120, y + 212), "validators + LLM, consensus",
                    font=font(FR, 38), fill=MUTED + (255,))
        layer(lay, draw, a, dy=(1 - a) * 50)


def scene_pot(d, lay, lt):
    steps = [("Seed", "2.0 GEN"), ("+ wrong fee", "2.1 GEN"),
             ("+ wrong fee", "2.2 GEN"), ("Winner takes", "2.2 GEN")]
    for i, (k, v) in enumerate(steps):
        a = prog(lt, 0.4 + i * 0.8)
        def draw(dd, ll, k=k, v=v, i=i):
            y = 560 + i * 185
            last = i == len(steps) - 1
            card(dd, [70, y, W - 70, y + 155],
                 edge=GOLD if last else CARD_EDGE)
            dd.text((120, y + 48), k, font=font(FS, 50),
                    fill=(GOLD if last else TEXT) + (255,))
            f = font(FB, 56)
            tw = dd.textlength(v, font=f)
            dd.text((W - 120 - tw, y + 44), v, font=f,
                    fill=(GOLD if last else MUTED) + (255,))
        layer(lay, draw, a, dy=(1 - a) * 50)


def scene_refund(d, lay, lt):
    rows = [("Entry fees", "refunded to every player"),
            ("Prize seed", "back to the host"),
            ("Host profit", "zero — unsolvable earns nothing")]
    for i, (k, v) in enumerate(rows):
        a = prog(lt, 0.4 + i * 0.9)
        def draw(dd, ll, k=k, v=v, i=i):
            y = 580 + i * 230
            card(dd, [70, y, W - 70, y + 190])
            dd.text((120, y + 30), k.upper(), font=font(FB, 38),
                    fill=VIOLET + (255,))
            for j, line in enumerate(wrap(dd, v, font(FS, 48), W - 240)):
                dd.text((120, y + 92 + j * 60), line, font=font(FS, 48),
                        fill=TEXT + (255,))
        layer(lay, draw, a, dy=(1 - a) * 50)


def scene_outro(d, lay, lt):
    a = prog(lt, 0.3)
    def draw(dd, ll):
        logo = LOGO.resize((420, 420), Image.LANCZOS)
        ll.alpha_composite(logo, ((W - 420) // 2, 540))
        f = font(FB, 54)
        url = "pangtat40.github.io/riddle-rush-app"
        tw = dd.textlength(url, font=f)
        dd.text(((W - tw) / 2, 1040), url, font=f, fill=GOLD + (255,))
        f2 = font(FR, 44)
        line = "Demo wallet inside · Studionet test GEN"
        tw2 = dd.textlength(line, font=f2)
        dd.text(((W - tw2) / 2, 1140), line, font=f2, fill=MUTED + (255,))
    layer(lay, draw, a, dy=(1 - a) * 60)


DRAW = {
    "hook": scene_hook, "host": scene_host, "guess": scene_guess,
    "judge": scene_judge, "pot": scene_pot, "refund": scene_refund,
    "outro": scene_outro,
}


def main():
    durations = json.loads((HERE / "durations.json").read_text())
    spans, t = [], LEAD
    for scene in SCENES:
        dur = durations[scene["id"]] + GAP
        spans.append((scene, t, t + dur))
        t += dur
    total = t + TAIL
    print(f"total {total:.1f}s, {int(total * FPS)} frames")

    frames_dir = HERE / "frames"
    frames_dir.mkdir(exist_ok=True)
    expected = int(total * FPS)
    if len(list(frames_dir.glob("*.png"))) == expected:
        print("frames already rendered, skipping")
        return assemble(spans, total, frames_dir)
    for old in frames_dir.glob("*.png"):
        old.unlink()

    for fi in range(int(total * FPS)):
        now = fi / FPS
        img = BG.convert("RGBA")
        scene, start, end = spans[-1]
        for s, a, b in spans:
            if a <= now < b:
                scene, start, end = s, a, b
                break
        lt = now - start
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay, "RGBA")
        header(d, lay, lt, scene["title"])
        DRAW[scene["id"]](d, lay, lt)
        subtitles(d, lay, scene["subs"])
        img.alpha_composite(lay)
        img.convert("RGB").save(frames_dir / f"{fi:05d}.png")
        if fi % 300 == 0:
            print(f"frame {fi}", flush=True)

    assemble(spans, total, frames_dir)


def assemble(spans, total, frames_dir):
    # audio track: place each scene VO at its span start
    inputs, filters = [], []
    for i, (scene, start, _) in enumerate(spans):
        inputs += ["-i", str(HERE / "audio" / f"{scene['id']}.mp3")]
        ms = int(start * 1000)
        filters.append(f"[{i + 1}:a]adelay={ms}|{ms}[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(len(spans)))
    filters.append(f"{mix}amix=inputs={len(spans)}:normalize=0[aout]")
    out = HERE / "riddle-rush-demo.mp4"
    cmd = ["ffmpeg", "-y", "-framerate", str(FPS),
           "-i", str(frames_dir / "%05d.png"), *inputs,
           "-filter_complex", ";".join(filters),
           "-map", "0:v", "-map", "[aout]",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}",
           "-movflags", "+faststart", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-3000:], file=sys.stderr)
        sys.exit("ffmpeg failed")
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
