# -*- coding: utf-8 -*-
"""Phase 2 hub sync — shared builder for the APIG static sites.

One job: take the APIG package published by the 东渐 hub
(`https://www.boppfilmsale.com/api/hub/export?brand=apig`) and turn it into
files a static APIG site can serve:

  * product photos baked with the APIG diagonal watermark (same three lines,
    -30 deg as `admin/js/display-gen.js` on the 东渐 admin, only the company
    configuration is APIG's: www.boppfilmsales.com / apigcl.com / 18919654871 —
    never an AEC brand word);
  * each downloaded PDF re-laid on an APIG letterhead (red `#C8102E` rule,
    company name EN + 亚太工业集团, contact line, address + certificate numbers
    in the footer) with the same APIG diagonal watermark, light enough to keep
    the body readable. Every document, third-party certificate included.

2026-12-09：浓度与密度不再写在这里。两份参数与亚太主站共用同一份配置
（D1 `site_settings.hub_brand_watermark`，默认 14% / 密度 0.5；PDF 6% / 密度
0.5，见 `load_watermark()`），图与 PDF 的排布基准也与主站 `hub-watermark.ts`
逐项同值，所以三个亚太站的水印看上去是同一批，不会一站一个浓度。

Brand facts live in one place (`APIG`, `WM`). Nothing here touches a live site.
"""

import hashlib
import html
import io
import json
import math
import os
import re
import sys
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw, ImageFont
import pymupdf as fitz

SITE = "https://www.boppfilmsale.com"
EXPORT_URL = SITE + "/api/hub/export?brand=apig&images=bare"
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

# --------------------------------------------------------- watermark config ---
# 与亚太主站 `src/lib/hub-watermark.ts` 同一份口径（2026-12-08 用户拍板：
# 产品图 14% 透明 + 密度减半，PDF 密度减半）。默认值写在这份仓库自带的
# `apig-watermark.json` 里，脚本只负责读它；线上真值可以随时用
# `--watermark-url https://www.boppfilmsales.com/api/sync/hub-watermark`
# （配 `HUB_SYNC_SECRET`）取，改参数不用改代码。
WATERMARK_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "apig-watermark.json")

WATERMARK_DEFAULTS = {
    "imageOpacity": 0.14,
    "imageDensity": 0.5,
    "pdfDensity": 0.5,
    "pdfOpacity": 0.06,
}

# 排布基准（与主站 IMAGE_WATERMARK_BASE / PDF_WATERMARK_BASE 逐项同值）。
IMAGE_BASE = {"fontDivisor": 32, "lineHeight": 1.6, "groupGap": 1.4,
              "hGap": 3.5, "angle": 30, "color": (70, 70, 70)}
PDF_BASE = {"size": 15, "lineHeight": 30, "groupHeight": 340,
            "columnWidth": 560, "angle": -30, "color": (0.27, 0.27, 0.27)}

_WM_LIMITS = {"imageOpacity": (0.02, 0.6), "imageDensity": (0.1, 1.0),
              "pdfDensity": (0.1, 1.0), "pdfOpacity": (0, 0.4)}


def normalize_watermark(raw):
    """D1 / JSON 的原始值 -> 可用的四元组；缺项、非法、越界一律夹回安全区间。"""
    src = raw if isinstance(raw, dict) else {}
    out = {}
    for key, (low, high) in _WM_LIMITS.items():
        fallback = WATERMARK_DEFAULTS[key]
        try:
            value = float(src.get(key, fallback))
        except (TypeError, ValueError):
            value = fallback
        if value != value:                    # NaN
            value = fallback
        out[key] = round(min(high, max(low, value)), 3)
    return out


def load_watermark(path=None, url=None, secret=None):
    """读水印配置：在线接口 > 指定文件 > 仓库自带文件 > 默认值。

    任何一步失败都只降级（打印一行提示），绝不让构建因为配置读不到而中断。
    """
    if url:
        try:
            import urllib.request as _url
            headers = {"User-Agent": UA}
            if secret:
                headers["x-hub-secret"] = secret
            req = _url.Request(url, headers=headers)
            with _url.urlopen(req, timeout=30) as res:
                body = json.loads(res.read().decode("utf-8"))
            cfg = body.get("config") if isinstance(body.get("config"), dict) else body
            print("  watermark: %s" % url)
            return normalize_watermark(cfg)
        except Exception as exc:              # noqa: BLE001 - degrade, never fail
            print("  watermark: %s unavailable (%s), using local config" % (url, exc))
    target = path or WATERMARK_FILE
    if os.path.exists(target):
        try:
            with open(target, "r", encoding="utf-8") as fh:
                print("  watermark: %s" % os.path.basename(target))
                return normalize_watermark(json.load(fh))
        except (OSError, ValueError) as exc:
            print("  watermark: %s unreadable (%s), using defaults" % (target, exc))
    print("  watermark: built-in defaults")
    return dict(WATERMARK_DEFAULTS)


def image_watermark_params(cfg):
    """密度只放大间距（组距 / 列距 ÷ 密度），字号、行距、角度、颜色不动。"""
    density = cfg.get("imageDensity", 0.5)
    return {
        "opacity": cfg.get("imageOpacity", 0.14),
        "fontDivisor": IMAGE_BASE["fontDivisor"],
        "lineHeight": IMAGE_BASE["lineHeight"],
        "groupGap": IMAGE_BASE["groupGap"] / density,
        "hGap": IMAGE_BASE["hGap"] / density,
        "angle": IMAGE_BASE["angle"],
        "color": IMAGE_BASE["color"],
    }


def pdf_watermark_params(cfg):
    density = cfg.get("pdfDensity", 0.5)
    return {
        "opacity": cfg.get("pdfOpacity", 0.06),
        "size": PDF_BASE["size"],
        "lineHeight": PDF_BASE["lineHeight"],
        "groupHeight": PDF_BASE["groupHeight"] / density,
        "columnWidth": PDF_BASE["columnWidth"] / density,
        "angle": PDF_BASE["angle"],
        "color": PDF_BASE["color"],
    }


# --------------------------------------------------------------- transport ---
HUB_EXPORT_KEY_ENV = "HUB_EXPORT_KEY"


def export_headers():
    """Headers for `/api/hub/export` — the optional `X-Hub-Export-Key`.

    东渐 hub 只有在自己的 Worker 上配置了 `HUB_EXPORT_KEY` 才校验密钥；本机
    配置同名环境变量时自动带上这把钥匙，没配置时请求与原来完全一致（只发
    User-Agent）。
    """
    headers = {"User-Agent": UA}
    key = (os.environ.get(HUB_EXPORT_KEY_ENV) or "").strip()
    if key:
        headers["X-Hub-Export-Key"] = key
    return headers


def http_get(url, timeout=90, headers=None):
    req = urllib.request.Request(url, headers=headers or {"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return res.read()


def fetch_export():
    raw = http_get(EXPORT_URL, timeout=45, headers=export_headers())
    data = json.loads(raw.decode("utf-8"))
    if data.get("schema") != "hub.export/1" or data.get("brand") != "apig":
        raise SystemExit("unexpected export envelope: %r" % (data.get("schema"),))
    if not data.get("products"):
        raise SystemExit("export lists no APIG product")
    return data


def media_url(rel):
    return rel if rel.startswith("http") else SITE + rel


# ------------------------------------------------------------ image mark ---
def _wm_overlay(width, height, params):
    """RGBA overlay with the tiled three-line watermark, rotated +30 deg.

    Geometry comes from `image_watermark_params()`: font = width / 32,
    line height 1.6, group / horizontal gaps already scaled by the density.
    """
    alpha = params["opacity"]
    divisor = params["fontDivisor"]
    line_h = params["lineHeight"]
    group_gap = params["groupGap"]
    h_gap = params["hGap"]
    fill = tuple(params["color"]) + (255,)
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
    for gy in range(rows):
        for gx in range(cols):
            x = ox + gx * step_x
            y = oy + gy * group_height
            for i, line in enumerate(WM):
                draw.text((x, y + i * line_height), line, font=font, fill=fill)
    r, g, b, a = layer.split()
    a = a.point(lambda v: int(v * alpha))
    layer = Image.merge("RGBA", (r, g, b, a))
    layer = layer.rotate(params["angle"], resample=Image.BICUBIC, center=(cx, cy))
    return layer.crop((cx - width // 2, cy - height // 2,
                       cx - width // 2 + width, cy - height // 2 + height))


def bake_image(raw, wm=None, max_edge=1600, min_width=500, quality=86):
    """Photo -> APIG-watermarked JPEG (main-site watermark geometry, no frame).

    The frame is drawn by each site's CSS (red / gold), so only the watermark is
    baked in: same three lines, same angle, and the same opacity / density as
    the APIG main site (`hub-watermark.ts`).
    """
    params = wm or image_watermark_params(WATERMARK_DEFAULTS)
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
    overlay = _wm_overlay(w, h, params)
    out = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    buf = io.BytesIO()
    out.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return buf.getvalue(), out.size


def reencode_jpeg(raw, max_edge=1600, quality=86):
    """Clean re-encode without adding anything (used for already-branded photos)."""
    src = Image.open(io.BytesIO(raw))
    if src.mode in ("RGBA", "LA", "P"):
        rgba = src.convert("RGBA")
        flat = Image.new("RGB", rgba.size, (255, 255, 255))
        flat.paste(rgba, mask=rgba.split()[-1])
        src = flat
    else:
        src = src.convert("RGB")
    scale = min(1.0, max_edge / max(src.size))
    if scale < 1.0:
        src = src.resize((round(src.width * scale), round(src.height * scale)),
                         Image.LANCZOS)
    buf = io.BytesIO()
    src.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return buf.getvalue(), src.size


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


def _draw_watermark(page, params):
    """Vector watermark with the APIG main site's PDF geometry (2026-12-09).

    Same three lines, same -30 deg, same light grey; the group and column
    spacing come from `pdf_watermark_params()` (defaults: font 15 pt, rows 30 pt
    apart, groups 340 pt / density, columns 560 pt / density, 6 % opacity), so a
    blog page and the main-site page show the same concentration.
    """
    fontsize = params["size"]
    alpha = params["opacity"]
    line_height = params["lineHeight"]
    step_y = params["groupHeight"]
    step_x = params["columnWidth"]
    color = tuple(params["color"])
    angle = params["angle"]
    width, height = page.rect.width, page.rect.height
    widest = max(fitz.get_text_length(line, fontname="hebo", fontsize=fontsize)
                 for line in WM)
    diagonal = _math.hypot(width, height)
    cos, sin = _math.cos(_math.radians(-angle)), _math.sin(_math.radians(-angle))

    def at(u, v):          # rotated frame -> page coordinates
        return (width / 2 + u * cos - v * sin, height / 2 + u * sin + v * cos)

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
                                 color=color, fill_opacity=alpha,
                                 morph=(fitz.Point(x, y), fitz.Matrix(angle)))


def stamp_pdf(src_path, dest_path, doc_title, label, wm=None):
    """Re-flow one PDF onto the APIG letterhead and watermark every page.

    Every document gets the same treatment, third-party certificates included
    (user decision 2026-12-06: an APIG-headed TÜV sheet is acceptable).
    """
    params = wm or pdf_watermark_params(WATERMARK_DEFAULTS)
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

        # ---- watermark (2026-12-10 user decision: hub PDFs already carry their
        # watermark when they arrive here, so do NOT stamp a second layer.
        # pdfOpacity 0 in apig-watermark.json means "off"; letterhead above
        # is unaffected.)
        if params["opacity"] > 0:
            _draw_watermark(target, params)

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


# ------------------------------------------------------------ body images ---
# 2026-12-10：正文内嵌图（`s01`–`s10` 里的 `<img>`）也随包本地化。东渐媒体地址
# （`/api/data?media=uploads%2F…` 与 `/api/media/…`，带不带域名都算）按**原字节**
# 存进本站 hub 图目录，HTML 里换成本站路径（`img/hub/<slug>/body-NN.ext`，渲染时
# 由 `hub_render._sections_html` 补上 `assets/` 前缀）；不套外框、不加水印。下载
# 失败（非 200 / 空 / 不是图片）保留原 src，并在 stderr 打印一条明确告警。
BODY_SECTIONS = tuple("s%02d" % i for i in range(1, 11))
IMG_TAG_RE = re.compile(r"<img\b[^>]*>", re.I)
IMG_SRC_RE = re.compile(r"""\bsrc\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.I)
IMG_ALT_RE = re.compile(r"""\balt\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.I)
IMG_TOKEN_RE = re.compile("\x00body-img-(\\d+)\x00")
IMG_EXT = {"JPEG": ".jpg", "MPO": ".jpg", "PNG": ".png", "WEBP": ".webp",
           "GIF": ".gif", "AVIF": ".avif"}
HUB_MEDIA_HOSTS = {"www.boppfilmsale.com", "boppfilmsale.com"}


def hub_media_key(url):
    """A 东渐 media address -> its storage key (`uploads/2026-12-08/x.jpg`).

    `/api/data?media=…` and `/api/media/…`, with or without the domain; any
    other host returns "" because it is not ours to copy.
    """
    value = html.unescape(str(url or "")).strip()
    if not value:
        return ""
    if value.startswith("//"):
        value = "https:" + value
    parsed = urllib.parse.urlparse(value)
    host = (parsed.netloc or "").split("@")[-1].split(":")[0].lower()
    if host and host not in HUB_MEDIA_HOSTS:
        return ""
    path = parsed.path or ""
    if path.rstrip("/").endswith("/api/data"):
        query = urllib.parse.parse_qs(parsed.query)
        return urllib.parse.unquote((query.get("media") or [""])[0]).lstrip("/")
    if path.startswith("/api/media/"):
        return urllib.parse.unquote(path[len("/api/media/"):]).lstrip("/")
    return ""


def _img_src(tag):
    match = IMG_SRC_RE.search(tag or "")
    if not match:
        return ""
    raw = match.group(1) if match.group(1) is not None else (match.group(2) or "")
    return html.unescape(raw).strip()


def image_format(raw):
    """`JPEG` / `PNG` / … when the bytes really are an image, else ""."""
    if not raw:
        return ""
    try:
        with Image.open(io.BytesIO(raw)) as probe:
            fmt = (probe.format or "").upper()
            probe.verify()
        return fmt
    except Exception:
        return ""


def _media_abs(src):
    """`/api/data?media=…` -> the absolute 东渐 address to fetch."""
    if src.startswith("//"):
        return "https:" + src
    if src.startswith("http"):
        return src
    return SITE + ("/" if not src.startswith("/") else "") + src


def body_image_map(pkg, dest_dir, url_prefix):
    """Download every 正文内嵌图 once -> `{media key: local URL}`.

    Only `s01`–`s10` are read. The same file used in several sections, or in
    both languages, is fetched once and shares one local copy. A failed
    download is reported and left out of the map, so `sanitise_section` keeps
    that `<img>`'s original address instead of writing a dead link.
    """
    sections = pkg.get("sections") or {}
    queue, seen = [], set()
    for key in BODY_SECTIONS:
        block = sections.get(key)
        if not isinstance(block, dict):
            continue
        for lang in ("en", "zh"):
            for tag in IMG_TAG_RE.findall((block.get(lang) or {}).get("html") or ""):
                src = _img_src(tag)
                media = hub_media_key(src)
                if media and media not in seen:
                    seen.add(media)
                    queue.append((media, src))
    mapping = {}
    if not queue:
        return mapping
    os.makedirs(dest_dir, exist_ok=True)
    for index, (media, src) in enumerate(queue, 1):
        url = _media_abs(src)
        try:
            raw = http_get(url, timeout=60)
        except Exception as exc:                # noqa: BLE001 — keep the original <img>
            print("WARNING: body image %s not downloaded (%s) — original src kept"
                  % (url, exc), file=sys.stderr)
            continue
        if not raw:
            print("WARNING: body image %s is empty — original src kept" % url,
                  file=sys.stderr)
            continue
        fmt = image_format(raw)
        if not fmt:
            print("WARNING: body image %s is not image bytes — original src kept" % url,
                  file=sys.stderr)
            continue
        name = "body-%02d%s" % (index, IMG_EXT.get(fmt, ".jpg"))
        with open(os.path.join(dest_dir, name), "wb") as fh:
            fh.write(raw)
        mapping[media] = url_prefix.rstrip("/") + "/" + name
        print("  body image %s -> %s" % (name, mapping[media]))
    return mapping


def _rewrite_img_tag(tag, img_map):
    """`<img …>` -> `<img src="…">` on the local copy when we have it.

    The editor's residue (width/height/style) goes, like the rest of the
    sanitiser; the picture itself is untouched. No local copy -> the original
    address stays, never an empty `src`.
    """
    src = _img_src(tag)
    if not src:
        return ""
    local = (img_map or {}).get(hub_media_key(src)) or ""
    src_out = local or src
    alt = IMG_ALT_RE.search(tag or "")
    alt_text = ""
    if alt:
        alt_text = html.unescape(alt.group(1) if alt.group(1) is not None
                                 else (alt.group(2) or ""))
    attr = ' alt="%s"' % alt_text.replace('"', "&quot;") if alt_text else ""
    return '<img src="%s"%s>' % (src_out.replace('"', "&quot;"), attr)


def sanitise_section(html_text, doc_map, img_map=None):
    """Keep the publishing editor's markup, drop inline styles and comments,
    point every document link at the local, APIG-letterhead copy, and every
    正文内嵌图 at the local picture recorded in `img_map`."""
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
            target = doc_map.get(doc_key(name)) or doc_map.get(name)
            if target:
                return 'href="%s"' % target
        return 'href="%s"' % href

    text = re.sub(r'href="([^"]+)"', fix_href, text)

    # <img> first: the tag whitelist below would otherwise reduce a picture to a
    # bare <img> and lose it. Each tag is rebuilt, held aside and put back.
    tags = []

    def hold_img(match):
        tag = _rewrite_img_tag(match.group(0), img_map)
        if not tag:
            return ""
        tags.append(tag)
        return "\x00body-img-%d\x00" % (len(tags) - 1)

    text = IMG_TAG_RE.sub(hold_img, text)
    text = re.sub(r'<(\w+)[^>]*>', lambda m: "<%s>" % m.group(1).lower()
                  if m.group(1).lower() in ALLOWED else "", text)
    text = re.sub(r"</(\w+)>", lambda m: "</%s>" % m.group(1).lower()
                  if m.group(1).lower() in ALLOWED else "", text)
    text = IMG_TOKEN_RE.sub(lambda m: tags[int(m.group(1))], text)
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
    # Block tags separate words; inline tags (the editor's per-letter
    # `<span>` runs) do not — otherwise "Pearlescent" arrives as "P earl escent".
    text = re.sub(r"</?(?:p|div|br|li|ul|ol|h[1-6]|tr|td|th|table|tbody)\b[^>]*>",
                  " ", html_text or "", flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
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


# --------------------------------------------------------------- pdf list ---
def _basename(value):
    text = str(value or "").strip().split("?")[0].split("#")[0]
    return text.rstrip("/").split("/")[-1]


def doc_key(name):
    """Two spellings of the same document collide here.

    The hub's own asset key carries a millisecond prefix
    (`1796568377909-03-Matte-....pdf`) while her original file name does not
    (`03-Matte-....pdf`); both must point at the same local copy.
    """
    base = re.sub(r"\.pdf$", "", _basename(name), flags=re.I)
    base = re.sub(r"^\d{6,}-", "", base)
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", base.lower())


def _pdf_name(value, fallback="document.pdf"):
    name = _basename(value)
    if not name:
        return fallback
    return name if re.search(r"\.pdf$", name, re.I) else name + ".pdf"


def safe_file_name(value, fallback="document.pdf"):
    """Her original file name, cleaned only of characters a URL/key cannot hold.

    Spaces, Chinese and the leading number all stay: the name a customer sees
    when the file lands in their Downloads folder is the name she gave it.
    """
    name = _pdf_name(value, fallback)
    name = re.sub(r'[\\/:*?"<>|\x00-\x1f]+', "-", name).strip()
    return name[-120:] or fallback


def pdf_items(pkg, brand="apig"):
    """The package's ordered PDF list, exactly in her order.

    2026-12-08 the 东渐 hub switched each side to an ordered multi-file array:

        pkg.pdfs[brand] = [{url, label, fileName, sha256, pages, source}, …]
        pkg.pdf         = pdfs[brand][0]          (compatibility field)

    A single object (`pdfs.apig = {…}`) from the transition days and the old
    `pdf`-only package are accepted too, so an older package never loses its
    document. `fileName` is the original upload name and becomes the label;
    the first item is the one the page's main button points at.
    """
    container = pkg.get("pdfs") if isinstance(pkg.get("pdfs"), dict) else {}
    raw = container.get(brand)
    if isinstance(raw, dict):
        raw = [raw]
    if not isinstance(raw, list):
        raw = []
    single = pkg.get("pdf")
    if not raw and isinstance(single, dict) and single.get("url"):
        raw = [single]
    items, seen = [], set()
    for entry in raw:
        if not isinstance(entry, dict) or not entry.get("url"):
            continue
        url = str(entry["url"]).strip()
        if not url or url in seen:
            continue
        seen.add(url)
        name = _pdf_name(entry.get("fileName") or entry.get("label") or url)
        items.append({
            "order": len(items) + 1,
            "fileName": name,
            "label": re.sub(r"\.pdf$", "", name, flags=re.I),
            "url": url,
            "srcName": _basename(url),
            "pages": int(entry.get("pages") or 0),
            "sha256": str(entry.get("sha256") or ""),
            "source": str(entry.get("source") or ""),
            "primary": len(items) == 0,
        })
    return items


def section_pdf_items(pkg):
    """Fallback for packages published before the array: documents as s09 links."""
    html = (((pkg.get("sections") or {}).get("s09") or {}).get("en") or {}).get("html", "")
    items, seen = [], set()
    for href in re.findall(r'href="([^"]+)"', html):
        query = re.search(r"media=([^&#]+)", href)
        src_name = _basename(urllib.parse.unquote(query.group(1))) if query else ""
        if not src_name or src_name in seen:
            continue
        seen.add(src_name)
        name = re.sub(r"^\d{6,}-", "", src_name)
        items.append({
            "order": len(items) + 1,
            "fileName": name,
            "label": re.sub(r"\.pdf$", "", name, flags=re.I),
            "url": href,
            "srcName": src_name,
            "pages": 0,
            "sha256": "",
            "source": "section-link",
            "primary": len(items) == 0,
        })
    return items


def product_pdf_items(pkg, brand="apig"):
    """`pdfs` array first, then the old `pdf`, then the s09 links."""
    return pdf_items(pkg, brand) or section_pdf_items(pkg)


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()
