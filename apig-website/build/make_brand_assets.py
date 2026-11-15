# -*- coding: utf-8 -*-
"""Generate the brand image assets used by the site: favicon, touch icon and
the 1200x630 social sharing cover.

Run once; the PNGs are committed under assets/img/ so the build stays
deterministic and needs no image library at deploy time.
"""
import os

from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "img")
FONT_DIR = "/usr/share/fonts/truetype/freefont"
GREEN = (6, 59, 47)
GREEN_2 = (10, 92, 72)
TEAL = (15, 118, 110)
GOLD = (242, 182, 50)
WHITE = (255, 255, 255)
PAPER = (247, 246, 243)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def rounded(size, radius_ratio=0.22):
    """Return a rounded-square RGBA image with a green gradient and API mark."""
    scale = 4
    big = Image.new("RGB", (size * scale, size * scale), GREEN)
    px = big.load()
    w = h = size * scale
    for y in range(h):
        t = y / max(1, h - 1)
        for x in range(0, w, 1):
            u = (x / w) * 0.65 + t * 0.35
            r = int(GREEN[0] + (TEAL[0] - GREEN[0]) * u)
            g = int(GREEN[1] + (TEAL[1] - GREEN[1]) * u)
            b = int(GREEN[2] + (TEAL[2] - GREEN[2]) * u)
            px[x, y] = (r, g, b)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, w - 1, h - 1], radius=int(w * radius_ratio), fill=255
    )
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(big, (0, 0), mask)
    d = ImageDraw.Draw(out)
    # gold baseline rule
    bar_w = int(w * 0.46)
    d.rounded_rectangle(
        [int(w * 0.27), int(h * 0.70), int(w * 0.27) + bar_w, int(h * 0.70) + max(3, int(h * 0.045))],
        radius=max(2, int(h * 0.02)),
        fill=GOLD,
    )
    f = font("FreeSansBold.ttf", int(h * 0.34))
    label = "API"
    bbox = d.textbbox((0, 0), label, font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((w - tw) / 2 - bbox[0], h * 0.30 - bbox[1] - th * 0.06), label, font=f, fill=WHITE)
    return out.resize((size, size), Image.LANCZOS)


def cover():
    w, h = 1200, 630
    img = Image.new("RGB", (w, h), GREEN)
    d = ImageDraw.Draw(img)
    # diagonal gradient
    for y in range(h):
        t = y / (h - 1)
        for yy in (y,):
            col = (
                int(GREEN[0] + (GREEN_2[0] - GREEN[0]) * t + 6 * (1 - t)),
                int(GREEN[1] + (GREEN_2[1] - GREEN[1]) * t + 6 * (1 - t)),
                int(GREEN[2] + (GREEN_2[2] - GREEN[2]) * t + 6 * (1 - t)),
            )
            d.line([(0, yy), (w, yy)], fill=col)
    # faint engineered grid, drawn on a transparent layer so the alpha holds
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for x in range(0, w, 64):
        od.line([(x, 0), (x, h)], fill=(255, 255, 255, 7))
    for y in range(0, h, 64):
        od.line([(0, y), (w, y)], fill=(255, 255, 255, 7))
    od.ellipse([w - 520, -260, w + 120, 360], fill=(15, 118, 110, 60))
    img = Image.alpha_composite(img.convert("RGBA"), overlay)

    mark = rounded(150, 0.24)
    img.paste(mark, (96, 96), mark)

    d = ImageDraw.Draw(img)
    d.text((268, 112), "ASIA PACIFIC INDUSTRY GROUP", font=font("FreeSansBold.ttf", 27), fill=(255, 255, 255))
    d.text((268, 152), "BOPP · BOPET · CPP FILM MANUFACTURER  |  HEFEI, CHINA",
           font=font("FreeSans.ttf", 20), fill=(214, 231, 224))

    d.rounded_rectangle([96, 300, 172, 306], radius=3, fill=GOLD)
    d.text((96, 336), "BOPP, BOPET & CPP", font=font("FreeSansBold.ttf", 64), fill=GOLD)
    d.text((96, 416), "packaging and labelling films", font=font("FreeSansBold.ttf", 64), fill=WHITE)
    d.text((96, 520), "Heat-seal, lamination, metallised, tear-tape and thermal-transfer grades",
           font=font("FreeSans.ttf", 24), fill=(206, 226, 218))
    d.text((96, 556), "grade catalogue  ·  technical blog  ·  export desk in Hefei",
           font=font("FreeSans.ttf", 24), fill=(206, 226, 218))
    return img.convert("RGB")


def main():
    os.makedirs(OUT, exist_ok=True)
    rounded(512, 0.22).save(os.path.join(OUT, "icon-512.png"))
    rounded(180, 0.22).save(os.path.join(OUT, "apple-touch-icon.png"))
    rounded(32, 0.20).save(os.path.join(OUT, "favicon-32.png"))
    cover().save(os.path.join(OUT, "og-cover.png"), optimize=True)
    # small SVG favicon (scales cleanly, keeps the tab crisp)
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="Asia Pacific Industry Group">
  <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#063b2f"/><stop offset="1" stop-color="#0f766e"/>
  </linearGradient></defs>
  <rect width="64" height="64" rx="14" fill="url(#g)"/>
  <text x="32" y="40" font-family="Inter, Helvetica, Arial, sans-serif" font-size="22" font-weight="700"
        text-anchor="middle" fill="#ffffff">API</text>
  <rect x="20" y="46" width="24" height="3.4" rx="1.7" fill="#f2b632"/>
</svg>
"""
    with open(os.path.join(OUT, "favicon.svg"), "w", encoding="utf-8") as fh:
        fh.write(svg)
    for name in ("icon-512.png", "apple-touch-icon.png", "favicon-32.png", "og-cover.png", "favicon.svg"):
        print(name, os.path.getsize(os.path.join(OUT, name)))


if __name__ == "__main__":
    main()
