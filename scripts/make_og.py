#!/usr/bin/env python3
"""Generate assets/og-image.png (1200x630) for Swyft Outbound. Needs Pillow.

    python3 scripts/make_og.py [path/to/logo-white.png]

The Swyft wordmark PNG defaults to ../swyft-hq/public/assets/logo-white.png
(the swyft-hq repo checked out next to this one).
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "swyft-hq", "public", "assets", "logo-white.png")
W, H = 1200, 630
BG, FG, MUTED, LIME, BORDER = (11, 13, 11), (241, 245, 236), (163, 173, 159), (195, 245, 60), (35, 42, 35)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def font(size, weight=700):
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            f = ImageFont.truetype(p, size)
            try:
                f.set_variation_by_axes([min(size, 32), weight])
            except Exception:
                pass
            return f
    return ImageFont.load_default()


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
for x in range(0, W, 56):
    d.line([(x, 0), (x, H)], fill=(20, 24, 20))
for y in range(0, H, 56):
    d.line([(0, y), (W, y)], fill=(20, 24, 20))
glow = Image.new("RGB", (W, H), BG)
gd = ImageDraw.Draw(glow)
for r in range(420, 0, -6):
    a = int(38 * (1 - r / 420))
    gd.ellipse([300 - r, -200 - r // 2, 300 + r, -200 + r], fill=(11 + a, 13 + int(a * 1.5), 11))
img = Image.blend(img, glow, 0.5)
d = ImageDraw.Draw(img)

x0 = 80
if os.path.exists(LOGO):
    logo = Image.open(LOGO).convert("RGBA")
    h = 52
    logo = logo.resize((int(logo.width * h / logo.height), h), Image.LANCZOS)
    img.paste(logo, (x0, 90), logo)
    lx = x0 + logo.width + 22
    d.line([(lx, 92), (lx, 140)], fill=BORDER, width=2)
    d.text((lx + 22, 98), "OUTBOUND", font=font(34, 700), fill=LIME)

d.text((x0, 220), "Cold calling and cold email", font=font(68, 760), fill=FG)
d.text((x0, 302), "outreach, done for you.", font=font(68, 760), fill=FG)
d.text((x0, 410), "We build the list, make the calls, send the emails,", font=font(32, 450), fill=MUTED)
d.text((x0, 452), "and hand you the conversations.", font=font(32, 450), fill=MUTED)
d.rounded_rectangle([x0, 520, x0 + 330, 578], radius=29, fill=LIME)
d.text((x0 + 34, 533), "Call 267-606-8667", font=font(28, 700), fill=BG)
d.text((x0 + 360, 534), "swyftoutbound.com", font=font(28, 500), fill=MUTED)

out = os.path.join(ROOT, "assets", "og-image.png")
img.save(out, optimize=True)
print("wrote", out)
