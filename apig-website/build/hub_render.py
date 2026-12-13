# -*- coding: utf-8 -*-
"""Hub product pages for the APIG blog (Phase 2 of the seven-site sync).

`build/sync_hub.py` produces build/hub_products.json; this module turns one
entry into the same look as the rest of the catalogue, with three additions:

  * the photo sits in an APIG red / gold frame (`.hub-frame`) — the file itself
    already carries the APIG diagonal watermark baked in by sync_hub.py;
  * the ten document links point at the APIG-letterhead copies in
    assets/docs/hub/<slug>/, built from the same package PDFs;
  * a "New release" band shows the product above the 173 legacy references
    without touching any of them.

Everything here is additive: no legacy product, article or category record is
read or rewritten.
"""

import json
import os

import site_seo
from site_render import (clamp, cta_band, document, esc, page_head, section_head,
                         strip_html)

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "build", "hub_products.json")


def load():
    if not os.path.exists(DATA):
        return []
    with open(DATA, "r", encoding="utf-8") as fh:
        payload = json.load(fh)
    return payload.get("products") or []


LABELS = {
    "en": {
        "new": "New release",
        "new_sub": "Published from our own production data in December 2026, with the full technical file.",
        "apig": "Asia Pacific Industry Group",
        "ref": "Ref.",
        "overview": "Product description",
        "specs": "Technical specification",
        "at_a_glance": "At a glance",
        "docs": "Technical documents",
        "docs_sub": "Every sheet is the APIG-letterhead edition — download, print or forward it as it is.",
        "video": "Production video",
        "video_sub": "How the film runs on a lamination line.",
        "pages": "pages",
        "page": "page",
        "download": "Download PDF",
        "main_doc": "Technical data sheet (PDF)",
        "main_doc_hint": "First in her list — the document to send with a quotation",
        "primary_tag": "Main document",
        "docs_count": "{n} documents, in the order they were published",
        "related": "More thermal laminating grades",
        "enquiry": "Request a sample or quotation",
        "frame_note": "Photo and documents carry the APIG watermark and letterhead.",
    },
    "zh": {
        "new": "最新发布",
        "new_sub": "2026 年 12 月由自有产线数据发布，附完整技术资料。",
        "apig": "亚太工业集团",
        "ref": "编号",
        "overview": "产品说明",
        "specs": "技术参数",
        "at_a_glance": "关键参数",
        "docs": "技术资料",
        "docs_sub": "每份文件均为亚太抬头版本，可直接下载、打印或转发客户。",
        "video": "生产视频",
        "video_sub": "薄膜在覆膜设备上的实际运行。",
        "pages": "页",
        "page": "页",
        "download": "下载 PDF",
        "main_doc": "技术资料（PDF）",
        "main_doc_hint": "清单第 1 份——随报价发给客户的资料",
        "primary_tag": "主文件",
        "docs_count": "共 {n} 份，按发布顺序排列",
        "related": "更多热复合膜型号",
        "enquiry": "索取样品或报价",
        "frame_note": "图片与文件均带亚太水印与亚太抬头。",
    },
}


def _text(h, key, lang):
    value = h.get(key) or {}
    return value.get(lang) or value.get("en") or ""


def _asset(ctx, path):
    return ctx.asset(path) if path else ""


def hub_card(ctx, h, hidden=False):
    lang = ctx.lang
    lab = LABELS[lang]
    name = _text(h, "name_" + lang if False else "name", lang) or h["name_en"]
    name = h["name_zh"] if lang == "zh" else h["name_en"]
    summary = h["summary_zh"] if lang == "zh" else h["summary_en"]
    cat = h["cat_name_zh"] if lang == "zh" else h["cat_name"]
    model = h["model_zh"] if lang == "zh" else h["model_en"]
    loading = ' loading="lazy" decoding="async"'
    hidden_attr = " hidden" if hidden else ""
    return f"""<a class="card hub-card" href="{ctx.page('products/' + h['slug'] + '.html')}" data-item data-cat="{esc(h['cat_slug'])}" data-search-text="{esc(h['search_text'])}"{hidden_attr}>
  <div class="card-media hub-media">
    <img src="{_asset(ctx, h['image_main'])}" alt="{esc(name)}" width="1200" height="900"{loading}>
    <span class="card-badge">{esc(cat)}</span>
    <span class="hub-flag">{esc(lab['new'])}</span>
  </div>
  <div class="card-body">
    <h3 class="card-title">{esc(name)}</h3>
    <p class="card-desc">{esc(summary)}</p>
    <div class="card-foot"><span class="code">{esc(lab['ref'])} {esc(h['id'])}</span><span class="model">{esc(model or '')}</span></div>
  </div>
</a>"""


def new_release_band(ctx, hub_items):
    """A wide lead strip above the catalogue: photo in the APIG frame on the
    left, the headline facts on the right. The card grid still lists the product
    so family filters and search keep working."""
    if not hub_items:
        return ""
    lab = LABELS[ctx.lang]
    h = hub_items[0]
    name = h["name_zh"] if ctx.lang == "zh" else h["name_en"]
    summary = h["summary_zh"] if ctx.lang == "zh" else h["summary_en"]
    facts = (h.get("specs") or {}).get(ctx.lang) or (h.get("specs") or {}).get("en") or []
    fact_html = "".join(
        f'<div class="hub-fact"><span>{esc(k)}</span><strong>{esc(v)}</strong></div>'
        for k, v in facts[:3])
    return f"""<section class="section hub-band">
  <div class="shell">
    <div class="hub-band-in">
      <a class="hub-band-media" href="{ctx.page('products/' + h['slug'] + '.html')}">
        <span class="hub-band-flag">{esc(lab['new'])}</span>
        <img src="{_asset(ctx, h['image_main'])}" alt="{esc(name)}" width="1200" height="900" loading="lazy" decoding="async">
      </a>
      <div class="hub-band-copy">
        <span class="hub-band-k">{esc(lab['new'])} · 2026</span>
        <h2><a href="{ctx.page('products/' + h['slug'] + '.html')}">{esc(name)}</a></h2>
        <p>{esc(summary)}</p>
        <div class="hub-facts">{fact_html}</div>
        <div class="hub-band-cta">
          <a class="btn btn-solid" href="{ctx.page('products/' + h['slug'] + '.html')}">{esc(ctx.t['learn_more'])}</a>
          <span class="hub-band-note">{esc(lab['frame_note'])}</span>
        </div>
      </div>
    </div>
  </div>
</section>"""


def _sections_html(ctx, h, keys):
    lang = ctx.lang
    out = []
    for key in keys:
        body = (h.get("sections") or {}).get(key, {}).get(lang) or {}
        html = body.get("html") or ""
        if not html:
            continue
        html = html.replace('href="docs/', 'href="' + ctx.asset(""))  # asset-relative
        # 正文内嵌图 are stored as `img/hub/<slug>/body-NN.ext` inside `assets/`
        html = html.replace('src="img/', 'src="' + ctx.asset("img/"))
        # s03's title is already the section head above it; printing it again
        # as an <h3> reads as a duplicate.
        title = "" if key == "s03" else (body.get("title") or "")
        out.append(f'<div class="hub-prose" data-hub-section="{key}">'
                   + (f'<h3>{esc(title)}</h3>' if title else "") + html + "</div>")
    return "\n".join(out)


def _specs_table(ctx, h):
    rows = (h.get("specs") or {}).get(ctx.lang) or (h.get("specs") or {}).get("en") or []
    if not rows:
        return ""
    body = "".join(f'<tr><th scope="row">{esc(k)}</th><td>{esc(v)}</td></tr>'
                   for k, v in rows)
    return ('<div class="spec-wrap"><table class="spec-table hub-spec-table">'
            f"<tbody>{body}</tbody></table></div>")


def _video(ctx, h):
    video = h.get("video") or {}
    if video.get("provider") != "youtube" or not video.get("id"):
        return ""
    lab = LABELS[ctx.lang]
    poster = video.get("poster") or ("https://i.ytimg.com/vi/%s/hqdefault.jpg" % video["id"])
    return f"""<div class="hub-video" data-yt="{esc(video['id'])}" role="button" tabindex="0"
     aria-label="{esc(lab['video'])}">
  <img src="{esc(poster)}" alt="{esc(lab['video'])}" loading="lazy" width="480" height="360">
  <span class="hub-video-play" aria-hidden="true"></span>
  <span class="hub-video-k">{esc(lab['video'])}</span>
</div>
<p class="hub-video-note">{esc(lab['video_sub'])}</p>"""


def _documents(ctx, h):
    lab = LABELS[ctx.lang]
    docs = h.get("docs") or []
    if not docs:
        return ""
    items = []
    for index, doc in enumerate(docs):
        pages = doc.get("pages") or 0
        primary = index == 0
        cls = "hub-doc hub-doc-primary" if primary else "hub-doc"
        tag = ('<span class="hub-doc-tag">%s</span>' % esc(lab["primary_tag"]) if primary else '')
        unit = lab["page"] if pages == 1 and ctx.lang == "en" else lab["pages"]
        items.append(
            '<a class="%s" href="%s" download>'
            '<span class="hub-doc-ico" aria-hidden="true">PDF</span>'
            '<span class="hub-doc-name">%s%s</span>'
            '<span class="hub-doc-meta">%d %s</span></a>'
            % (cls, _asset(ctx, doc["file"]), esc(doc["label"]), tag, pages, esc(unit)))
    return f"""<div class="hub-docs">
  <div class="hub-docs-head">
    <h2>{esc(lab['docs'])}</h2>
    <p>{esc(lab['docs_sub'])}</p>
    <p class="hub-docs-count">{esc(lab['docs_count'].format(n=len(docs)))}</p>
  </div>
  <div class="hub-doc-list">{''.join(items)}</div>
</div>"""


def is_thermal_laminating(h):
    """True for the thermal-laminating grades this page template was drawn for.

    Only those carry the EVA coating and the matt/glossy finish the order box
    and the page lede below describe; every other hub product (pearlized white,
    synthetic paper …) must not inherit those lines, so it gets its own copy.
    """
    name_en = (h.get("name_en") or "").lower()
    name_zh = h.get("name_zh") or ""
    return "laminat" in name_en or "复合" in name_zh


def _order_box(ctx, h):
    t = ctx.t
    if not is_thermal_laminating(h):
        return ""
    order = {
        "en": [("Material", "BOPP base film + EVA hot-melt coating"),
               ("Thickness", "18–35 µm (18 / 20 / 22 / 23 / 25 / 27 / 30 / 32)"),
               ("Width", "90–1,360 mm, slit to order"),
               ("Core", "76 mm, 51 mm or 25 mm"),
               ("Finish", "Matt or glossy")],
        "zh": [("材料", "BOPP 基膜＋EVA 热熔胶层"),
               ("厚度", "18–35 µm（18 / 20 / 22 / 23 / 25 / 27 / 30 / 32）"),
               ("幅宽", "90–1,360 mm，按订单分切"),
               ("纸芯", "76 mm、51 mm 或 25 mm"),
               ("表面", "哑光或亮光")],
    }[ctx.lang]
    rows = "".join(f'<div class="order-row"><span class="order-k">{esc(k)}</span>'
                   f'<span class="order-v">{esc(v)}</span></div>' for k, v in order)
    subject = f"Sample request — {h['name_en']} (Ref. {h['id']})"
    from urllib.parse import quote
    return f"""<div class="product-order">
  <h2>{esc(LABELS[ctx.lang]['enquiry'])}</h2>
  <div class="order-rows">{rows}</div>
  <a class="btn btn-solid btn-block" href="mailto:sales@boppfilmsales.com?subject={quote(subject)}">{esc(ctx.t['quote_cta'])}</a>
</div>"""


LEDE = {
    "en": "Matt or glossy BOPP thermal laminating film, EVA coated, 18–35 µm, "
          "for printed paper and board.",
    "zh": "哑光／亮光 BOPP 预涂膜，EVA 涂层，18–35 µm，适用于印刷纸与纸板覆膜。",
}

# 正文里按顺序展示的段落：产品说明在前，其余她写过的栏目依次跟上；s03 走
# 「技术参数」专区、s09 由页底文档清单承担，避免重复。
BODY_SECTIONS = ["s01", "s02", "s04", "s05", "s06", "s07", "s08"]


def render_hub_product(ctx, h, legacy_products):
    lab = LABELS[ctx.lang]
    name = h["name_zh"] if ctx.lang == "zh" else h["name_en"]
    summary = h["summary_zh"] if ctx.lang == "zh" else h["summary_en"]
    cat = h["cat_name_zh"] if ctx.lang == "zh" else h["cat_name"]
    model = h["model_zh"] if ctx.lang == "zh" else h["model_en"]
    ctx.current = f"{ctx.lang}/products/{h['slug']}.html"
    ctx.nav_key = "products"

    images = h.get("images") or []
    main_image = _asset(ctx, h["image_main"])
    thumbs = ""
    if len(images) > 1:
        thumbs = "".join(
            f'<img src="{_asset(ctx, img["file"])}" alt="{esc(name)} — view {i + 1}" '
            f'width="1200" height="900" loading="lazy" decoding="async" '
            f'data-gallery-thumb data-src="{_asset(ctx, img["file"])}" data-alt="{esc(name)}" '
            f'class="{"on" if i == 0 else ""}">'
            for i, img in enumerate(images))

    gallery = f"""<div class="hub-frame">
  <div class="hub-frame-bar">
    <span class="hub-frame-brand">APIG · {esc(lab['apig'])}</span>
    <span class="hub-frame-new">{esc(lab['new'])}</span>
  </div>
  <div class="hub-frame-photo" data-gallery>
    <img data-gallery-main src="{main_image}" alt="{esc(name)}" width="1200" height="900" decoding="async">
    <div class="hub-frame-thumbs">{thumbs}</div>
  </div>
  <div class="hub-frame-foot">{esc(lab['frame_note'])}</div>
</div>"""

    chips = f'<span class="chip chip-red">{esc(cat)}</span>'
    chips += f'<span class="chip chip-gold">{esc(lab["ref"])} {esc(h["id"])}</span>'
    if model:
        chips += f'<span class="chip">{esc(model)}</span>'

    description = _sections_html(ctx, h, BODY_SECTIONS)
    spec_html = _sections_html(ctx, h, ["s03"])
    # The hub editor builds s03 from the same eight-row table the package
    # carries in `specs`. When the page already shows that table ("At a
    # glance"), printing s03 again would repeat every row.
    rows = (h.get("specs") or {}).get(ctx.lang) or (h.get("specs") or {}).get("en") or []
    if rows and spec_html:
        plain = strip_html(spec_html).lower()
        if all(str(k).lower() in plain and str(v)[:18].lower() in plain for k, v in rows):
            spec_html = ""
    closing = _sections_html(ctx, h, ["s10"])
    specs_section = ""
    if spec_html:
        specs_section = f"""<section class="section tint">
  <div class="shell">
    {section_head(ctx, lab['specs'], lab['specs'], ctx.t['specs_sub'], center=False)}
    {spec_html}
  </div>
</section>"""
    docs = _documents(ctx, h)
    video = _video(ctx, h)
    specs_at_glance = _specs_table(ctx, h)

    if is_thermal_laminating(h):
        # 热复合膜页仍指向其它热复合膜型号（她已看过的版式）
        related = [p for p in legacy_products
                   if "laminat" in (p.get("name_en") or "").lower()][:3]
        if not related:
            related = [p for p in legacy_products if p.get("cat_slug") == h["cat_slug"]][:3]
    else:
        related = [p for p in legacy_products if p.get("cat_slug") == h["cat_slug"]][:3]
        if not related:
            related = [p for p in legacy_products
                       if "laminat" in (p.get("name_en") or "").lower()][:3]
    # 「更多…型号」按本品类写，不能把珠光膜页也叫成热复合膜
    if is_thermal_laminating(h):
        related_title = lab["related"]
    elif ctx.lang == "zh":
        related_title = "更多%s型号" % cat
    else:
        related_title = "More %s grades" % cat
    from site_render import product_card
    related_html = "".join(product_card(ctx, p) for p in related)

    title = clamp(f"{name} — APIG" if ctx.lang == "en" else f"{name}｜亚太工业集团", 60)
    meta = clamp(summary + (" APIG letterhead technical documents and APIG-watermarked photos."
                            if ctx.lang == "en" else " 附亚太抬头技术资料与带亚太水印实拍图。"), 158)

    jsonld = site_seo.product(
        ctx.lang, ctx.current, strip_html(name), clamp(summary, 480), cat, h["id"],
        model, site_seo.SITE_ROOT + "/assets/" + h["image_main"] if h["image_main"] else None,
        (h.get("specs") or {}).get(ctx.lang, []))

    primary_doc = h.get("primary_doc") or ""
    primary_btn = ""
    primary_hint = ""
    if primary_doc:
        primary_btn = ('<a class="btn btn-pdf" href="%s" download>%s</a>'
                       % (_asset(ctx, primary_doc), esc(lab["main_doc"])))
        primary_hint = ('<p class="hub-pdf-hint">PDF · %s</p>'
                        % esc(h.get("primary_doc_name") or ""))

    body = f"""
{page_head(ctx, [(ctx.t['home'], ctx.home()), (ctx.t['products'], ctx.page('products.html')), (clamp(name, 58), '')], name, summary if not is_thermal_laminating(h) else LEDE[ctx.lang], kicker=cat)}
<section class="section">
  <div class="shell">
    <div class="product-layout">
      <div class="product-visual">
        {gallery}
        {_order_box(ctx, h)}
      </div>
      <div class="product-body">
        <div class="product-tags">{chips}</div>
        {description}
        {f'<div class="hub-glance"><h2>{esc(lab["at_a_glance"])}</h2>{specs_at_glance}</div>' if specs_at_glance else ''}
        {video}
        {closing}
        <div class="product-cta">
          {primary_btn}
          <a class="btn btn-solid" href="{ctx.page('contact.html')}">{esc(ctx.t['quote_cta'])}</a>
          <a class="btn btn-outline" href="{ctx.page('products.html')}">{esc(ctx.t['products_cta'])}</a>
        </div>
        {primary_hint}
      </div>
    </div>
  </div>
</section>

{specs_section}

<section class="section">
  <div class="shell">
    {docs}
  </div>
</section>

<section class="section tint">
  <div class="shell">
    {section_head(ctx, ctx.t['products'], related_title, ctx.t['related_sub'])}
    <div class="related">{related_html}</div>
  </div>
</section>

<section class="section">
  <div class="shell">{cta_band(ctx)}</div>
</section>
"""
    return document(ctx, title + f" | Ref. {h['id']}", meta, body, og_type="product",
                    og_image=(site_seo.SITE_ROOT + "/assets/" + h["image_main"]) if h["image_main"] else None,
                    jsonld=site_seo.jsonld_script(jsonld), body_class="hub-product")
