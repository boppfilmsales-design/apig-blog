# -*- coding: utf-8 -*-
"""Phase 2 hub sync — shared builder for the APIG static sites.

One job: take the APIG package published by the 东渐 hub
(`https://www.boppfilmsale.com/api/hub/export?brand=apig`) and turn it into
files a static APIG site can serve:

  * product photos baked with the APIG diagonal watermark (same three lines,
    -30 deg, 30 % grey as `admin/js/display-gen.js` on the 东渐 admin, only the
    company configuration is APIG's: www.boppfilmsales.com / apigcl.com /
    18919654871 — never an AEC brand word);
  * the 10 downloaded PDFs re-laid on an APIG letterhead (red `#C8102E` rule,
    company name EN + 亚太工业集团, contact line, address + certificate numbers
    in the footer) with the same APIG diagonal watermark, lighter (10 %) so the
    body stays readable. All ten, third-party certificate included.

Brand facts live in one place (`APIG`, `WM`). Nothing here touches a live site.
"""

import hashlib
import io
import json
import math
import os
import re
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw, ImageFont
import pymupdf as fitz

SITE = "https://www.boppfilmsale.com"
EXPORT_URL = SITE + "/api/hub/export?brand=apig"
UA = "APIG-hub-sync/1.0 (+https://www.boppfilmsales.com)"

# APIG letterhead — lib/hub-pdf.js `apig-2026` (2026-11-20 定稿抬头纸)
APIG = {
    "brand": "apig",
    "h1": (0xC8 / 255, 0x10 / 255, 0x2E / 255),
    "accent": (0xB5 / 255, 0x8E / 255, 0x1B / 255),
    "rule": (0xEA / 255, 0xDF / 255, 0xD8 / 255),
    "text": (0x37 / 255, 0x3E / 255, 0x48 / 255),
    "muted": (0x5F / 255, 0x66 / 255, 0x70 / 255),
    "header": "ASIA PACIFIC INDUSTRY GROUP CO., LIMITED",
    "headerZh": "亚太工业集团",
    "contact": ("Tel +86-551-64687285 / 18919654871  ·  sales@boppfilmsales.com"
                "  ·  www.boppfilmsales.com"),
    "footer": "ADD.: No.3399, Luzhou Ave., Baohe Dist., Hefei, Anhui 230051, China",
    "credentials": ("Certificate of Incorporation No.: 2694795  ·  "
                    "Business Registration Certificate No.: 69360750-000-05-26-7"),
}

# admin/js/display-gen.js -> COMPANIES.apigcl.watermark
WM = [
    "Asia Pacific Industry Group Co., Limited",
    "www.boppfilmsales.com & www.apigcl.com",
    "Wechat/WhatsApp: 18919654871",
]

FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FONT_CJK = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"


# --------------------------------------------------------------- transport ---
def http_get(url, timeout=90):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return res.read()


def fetch_export():
    raw = http_get(EXPORT_URL, timeout=45)
    data = json.loads(raw.decode("utf-8"))
    if data.get("schema") != "hub.export/1" or data.get("brand") != "apig":
        raise SystemExit("unexpected export envelope: %r" % (data.get("schema"),))
    if not data.get("products"):
        raise SystemExit("export lists no APIG product")
    return data


def media_url(rel):
    return rel if rel.startswith("http") else SITE + rel


# ------------------------------------------------------------ image mark ---
def _wm_overlay(width, height, alpha, divisor, line_h, group_gap, h_gap):
    """RGBA overlay with the tiled three-line watermark, rotated -30 deg."""
    layer = Image.new("RGBA", (width * 2, height * 2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    font = ImageFont.truetype(FONT_BOLD, max(12, round(width / divisor)))
    line_height = font.size * line_h
    group_height = 3 * line_height + font.size * group_gap
    longest = max(draw.textlength(line, font=font) for line in WM)
    step_x = longest + font.size * h_gap
    diagonal = int(math.hypot(width, height))
    cx, cy = width, height
    ox, oy = cx - diagonal, cy - diagonal
    cols = int(diagonal * 2 / step_x) + 2
    rows = int(diagonal * 2 / group_height) + 2
    fill = (70, 70, 70, 255)
    for gy in range(rows):
        for gx in range(cols):
            x = ox + gx * step_x
            y = oy + gy * group_height
            for i, line in enumerate(WM):
                draw.text((x, y + i * line_height), line, font=font, fill=fill)
    r, g, b, a = layer.split()
    a = a.point(lambda v: int(v * alpha))
    layer = Image.merge("RGBA", (r, g, b, a))
    layer = layer.rotate(30, resample=Image.BICUBIC, center=(cx, cy))
    return layer.crop((cx - width // 2, cy - height // 2,
                       cx - width // 2 + width, cy - height // 2 + height))


def bake_image(raw, max_edge=1600, min_width=500, quality=86):
    """Photo -> APIG-watermarked JPEG (display-gen.apigcl geometry, no frame).

    The frame is drawn by each site's CSS (red / gold), so only the watermark is
    baked in: same three lines, opacity and angle the 东渐 admin bakes into its
    own photos.
    """
    src = Image.open(io.BytesIO(raw))
    if src.mode in ("RGBA", "LA", "P"):
        rgba = src.convert("RGBA")
        flat = Image.new("RGB", rgba.size, (255, 255, 255))
        flat.paste(rgba, mask=rgba.split()[-1])
        src = flat
    else:
        src = src.convert("RGB")
    sw, sh = src.size
    scale = min(1.0, max_edge / max(sw, sh))
    w, h = round(sw * scale), round(sh * scale)
    if w < min_width:
        w, h = min_width, round(h * (min_width / w))
    img = src.resize((w, h), Image.LANCZOS)
    overlay = _wm_overlay(w, h, 0.30, 28, 1.4, 0.6, 2)     # display-gen apigcl
    out = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    buf = io.BytesIO()
    out.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return buf.getvalue(), out.size


def jpeg_to_webp(jpeg, quality=84, max_width=None):
    img = Image.open(io.BytesIO(jpeg)).convert("RGB")
    if max_width and img.width > max_width:
        img = img.resize((max_width, round(img.height * max_width / img.width)),
                         Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "WEBP", quality=quality, method=6)
    return buf.getvalue(), img.size


# -------------------------------------------------------------- pdf stamp ---
import math as _math

ANGLE = -30.0          # display-gen: rotate(-30 deg)
COS, SIN = _math.cos(_math.radians(30)), _math.sin(_math.radians(30))


def _draw_watermark(page, fontsize, alpha=0.10, line_h=1.6, group_gap=1.0, h_gap=3.0):
    """Vector version of the display-gen watermark for PDF pages.

    Same three lines, same -30 deg, same tiling; drawn as text (not a picture)
    so a 65-page package adds kilobytes instead of tens of megabytes. Opacity
    is 10 % here against 30 % on photos, because a document's body is text.
    """
    width, height = page.rect.width, page.rect.height
    widest = max(fitz.get_text_length(line, fontname="hebo", fontsize=fontsize)
                 for line in WM)
    step_x = widest + fontsize * h_gap
    line_height = fontsize * line_h
    step_y = 3 * line_height + fontsize * group_gap
    diagonal = _math.hypot(width, height)

    def at(u, v):          # rotated frame -> page coordinates
        return (width / 2 + u * COS - v * SIN, height / 2 + u * SIN + v * COS)

    cols = int(diagonal / step_x) + 2
    rows = int(diagonal / step_y) + 2
    for gy in range(-rows, rows + 1):
        for gx in range(-cols, cols + 1):
            u, v = gx * step_x, gy * step_y
            for i, line in enumerate(WM):
                x, y = at(u, v + i * line_height)
                if x < -widest * 1.2 or x > width + widest * 1.2:
                    continue
                if y < -fontsize * 3 or y > height + fontsize * 3:
                    continue
                page.insert_text((x, y), line, fontsize=fontsize, fontname="hebo",
                                 color=(0.27, 0.27, 0.27), fill_opacity=alpha,
                                 morph=(fitz.Point(x, y), fitz.Matrix(ANGLE)))


def stamp_pdf(src_path, dest_path, doc_title, label):
    """Re-flow one PDF onto the APIG letterhead and watermark every page.

    Every document gets the same treatment, third-party certificates included
    (user decision 2026-12-06: an APIG-headed TÜV sheet is acceptable).
    """
    src = fitz.open(src_path)
    out = fitz.open()
    for index, page in enumerate(src):
        w, h = page.rect.width, page.rect.height
        target = out.new_page(width=w, height=h)
        pad = 40
        header_h = 84
        footer_h = 34
        body = fitz.Rect(pad, header_h, w - pad, h - footer_h)
        target.show_pdf_page(body, src, index, keep_proportion=True)

        # ---- letterhead
        target.draw_line(fitz.Point(pad, 74), fitz.Point(w - pad, 74),
                         color=APIG["h1"], width=1.3)
        target.insert_text((pad, 40), APIG["header"], fontsize=11.2,
                           fontname="hebo", color=APIG["h1"])
        target.insert_text((pad, 56), APIG["headerZh"] + "   ·   " + APIG["contact"],
                           fontsize=7.2, fontname="apigcjk", fontfile=FONT_CJK,
                           color=APIG["muted"])
        short_label = label[:60]
        label_w = fitz.get_text_length(short_label, fontname="helv", fontsize=6.6)
        target.insert_text((w - pad - label_w, 40), short_label, fontsize=6.6,
                           fontname="helv", color=APIG["accent"])
        # ---- footer
        target.draw_line(fitz.Point(pad, h - 26), fitz.Point(w - pad, h - 26),
                         color=APIG["rule"], width=0.8)
        target.insert_text((pad, h - 17), APIG["footer"], fontsize=6.2,
                           fontname="helv", color=APIG["muted"])
        target.insert_text((pad, h - 9), APIG["credentials"], fontsize=6.2,
                           fontname="helv", color=APIG["muted"])
        target.insert_text((w - pad - 52, h - 9),
                           "Page %d of %d" % (index + 1, src.page_count),
                           fontsize=6.2, fontname="helv", color=APIG["muted"])

        # ---- watermark
        _draw_watermark(target, fontsize=20 if w > 700 else 17)

    out.set_metadata({
        "title": label,
        "author": "Asia Pacific Industry Group Co., Limited",
        "subject": "APIG product document — %s" % doc_title,
        "creator": "APIG hub sync",
        "producer": "APIG hub sync",
    })
    try:
        out.subset_fonts()      # 16 MB CJK font -> the four glyphs actually used
    except Exception as exc:    # subsetting is an optimisation, not a requirement
        print("  (font subset skipped: %s)" % exc)
    out.save(dest_path, garbage=4, deflate=True)
    pages = out.page_count
    out.close()
    src.close()
    return pages


# ---------------------------------------------------------------- sections ---
ALLOWED = {"p", "br", "ol", "ul", "li", "strong", "b", "em", "i", "h3", "h4",
           "table", "thead", "tbody", "tr", "th", "td", "a", "span", "sup", "sub"}


def sanitise_section(html_text, doc_map):
    """Keep the publishing editor's markup, drop inline styles and comments,
    and point every document link at the local, APIG-letterhead copy."""
    text = re.sub(r"<!--.*?-->", "", html_text or "", flags=re.S)
    # drop style attributes (Google-docs letter-spacing residue) and classes
    text = re.sub(r'\sstyle="[^"]*"', "", text)
    text = re.sub(r'\sclass="[^"]*"', "", text)

    def fix_href(match):
        href = match.group(1)
        parsed = urllib.parse.urlparse(href)
        if "media=" in href:
            query = urllib.parse.parse_qs(parsed.query)
            key = query.get("media", [""])[0]
            name = urllib.parse.unquote(key).split("/")[-1]
            if name in doc_map:
                return 'href="%s"' % doc_map[name]
        return 'href="%s"' % href

    text = re.sub(r'href="([^"]+)"', fix_href, text)
    text = re.sub(r'<(\w+)[^>]*>', lambda m: "<%s>" % m.group(1).lower()
                  if m.group(1).lower() in ALLOWED else "", text)
    text = re.sub(r"</(\w+)>", lambda m: "</%s>" % m.group(1).lower()
                  if m.group(1).lower() in ALLOWED else "", text)
    return text.strip()


def trim_section(key, title, html_text):
    """Drop the editor's structural leftovers that the page already provides.

    * s01 starts with a one-item list naming the block ("Product description");
      the page prints the block title itself.
    * s03 repeats its title as an <h3> and, in the English edition, trails the
      ten document links under a Chinese "技术资料" heading — the page has a
      purpose-built document list, so that tail is removed here rather than
      shown twice.
    """
    text = re.sub(r"^(?:\s|<!--.*?-->)+", "", html_text or "", flags=re.S)
    if key == "s01":
        text = re.sub(r"^\s*<ol>\s*<li>\s*(Product description|产品说明)\s*</li>\s*</ol>",
                      "", text, flags=re.I)
    if key == "s03":
        if title:
            text = re.sub(r"^\s*<h3>\s*%s\s*</h3>" % re.escape(title), "", text, flags=re.I)
        text = re.split(r"<h3>\s*(技术资料|Technical documents)\s*</h3>", text,
                        flags=re.I)[0]
    return text


def plain_summary(html_text, limit=200):
    """First paragraph of a section as one line, without the editor's heading.

    The hub SEO description repeats the block title ("Product description …");
    a catalogue card should start with the sentence itself.
    """
    import html as _html
    text = re.sub(r"<[^>]+>", " ", html_text or "")
    text = re.sub(r"\s+", " ", _html.unescape(text)).strip()
    for prefix in ("Product description", "一、产品说明", "产品说明", "Product Description"):
        if text[:len(prefix)].lower() == prefix.lower():
            text = text[len(prefix):].lstrip(" .。:：")
            break
    if len(text) > limit:
        cut = text[:limit]
        text = cut[:cut.rfind(" ")] + "…"
    return text


def doc_slug(name):
    """`1796568377909-03-Matte-...pdf` -> `03-matte-...pdf`"""
    base = re.sub(r"^\d+-", "", os.path.basename(name))
    return base


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()
