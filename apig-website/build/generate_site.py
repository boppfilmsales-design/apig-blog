# -*- coding: utf-8 -*-
"""Build the bilingual APIG site (EN + ZH) from the scraped legacy catalogue.

Layout produced at the project root:

    index.html            language gateway (auto-detects the visitor)
    en/ , zh/             two fully independent language sites
    assets/               css, js and the processed product imagery
    _redirects            legacy URLs -> new product URLs (301)
"""
import json
import math
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from urllib.parse import quote

from articles import ARTICLES
from site_content import (ABOUT, CATALOGUE_INTRO, FAQ_ITEMS, GRADE_FAMILIES, HERO_H1,
                          HOME_CAPABILITY, HOME_HERO_NOTE, HOME_LEDE, HOME_MANUFACTURING,
                          HOME_WHY_TITLE, KEY_FACTS, MANUFACTURING, MANUFACTURING_FACTS,
                          ORDERING, PROCESS_STEPS, SELECTION)
from site_data import (CATEGORIES, CATEGORY_CONTENT, COMPANY, NAV, ZH_NAME_OVERRIDE,
                       ZH_PHRASES, ZH_TOKENS)
import hub_render
import site_render
import site_seo
from site_render import (Ctx, UI, compare_table, contact_info_card, cta_band, document, esc,
                         fact_grid, faq_list, inquiry_form, matrix_table, page_head,
                         pillar_block, post_card, process_steps, product_card, section_head,
                         stat_block, table_scroll)
import translate as tr
import infer
from glossary import PHRASE_ZH as GLOSSARY_PHRASES

# one merged phrase table for product names and for spec values
MERGED_PHRASES = list(GLOSSARY_PHRASES)
_seen = {en.lower() for en, _ in MERGED_PHRASES}
for _en, _zh in ZH_PHRASES:
    if _en.lower() not in _seen:
        MERGED_PHRASES.append((_en, _zh))
        _seen.add(_en.lower())

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# products the site already featured -> used for the homepage line-up
FEATURED = ["522", "521", "513", "517", "504", "505", "506", "511", "512",
            "515", "519", "516", "507", "508", "509"]

# How many product cards one catalogue page shows. 24 fills a 3- or 4-column
# grid with whole rows on desktop while staying short on a phone.
PER_PAGE = 24

KEEP_UPPER = {"BOPP", "BOPET", "CPP", "BOPA", "BOPS", "TTR", "PVC", "PE", "PP",
              "PET", "PVA", "EVOH", "PVDC", "MOPP", "TPU", "PS", "EPS", "ABS",
              "HDPE", "LDPE", "LLDPE", "API", "ISO", "OEM", "GSM", "PSI", "PA",
              "PU", "PI", "MD", "GM", "UM"}

SPEC_KEY_ZH = {
    "thickness": "厚度", "width": "宽度", "length": "长度", "color": "颜色",
    "colour": "颜色", "printing": "印刷", "basic material": "基材",
    "base material": "基材", "material": "基材", "application": "应用领域",
    "tensile strength": "抗拉强度", "elongation": "伸长率", "model": "型号",
    "surface treatment": "表面处理", "corona treatment": "电晕处理",
    "heat seal": "热封性能", "coating": "涂层", "core": "纸芯",
    "type": "类型", "use": "用途", "feature": "产品特点", "advantage": "优点",
    "capacity": "产能", "packing": "包装形式", "grade": "牌号",
    "appearance": "外观", "standard": "执行标准", "remark": "备注",
    "basic materl": "基材", "product name": "产品名称", "item": "项目",
    "customer": "适用领域", "packing style": "包装形式", "note": "备注",
    "caliper": "厚度", "size": "尺寸", "sizes": "尺寸", "weight": "重量",
    "net weight": "净重", "gross weight": "毛重", "adhesive": "粘合剂",
    "features": "产品特点", "packaging": "包装形式", "density": "密度",
    "opacity": "不透明度", "haze": "雾度", "brightness": "亮度",
    "gloss": "光泽度", "certification": "认证", "specification": "规格说明",
    "usage": "用途", "paper": "纸张", "roll": "卷材", "tolerance": "公差",
    "product description": "产品描述", "style": "型号", "whiteness": "白度",
    "transparency": "透明度", "light transmission": "透光率",
    "seal strength": "热封强度", "printability": "印刷适性",
    "surface tension": "表面张力", "coefficient of friction": "摩擦系数",
    "elongation at break": "断裂伸长率", "tear strength": "撕裂强度",
    "impact resistance": "抗冲击性", "heat resistance": "耐热性",
    "thermal shrinkage": "热收缩率", "shrinkage rate": "收缩率",
    "storage": "储存条件", "shelf life": "保质期", "code": "编码",
    "logo": "商标", "printing side": "印刷面", "unit": "单位",
    "value": "数值", "quantity": "数量", "certificate": "证书",
    "msl": "湿敏等级", "typical properties": "典型性能",
    "temperature": "温度", "elongation at break (md)": "断裂伸长率（MD）",
    "elongation at break (td)": "断裂伸长率（TD）",
    "tensile strength (md)": "抗拉强度（MD）",
    "tensile strength (td)": "抗拉强度（TD）",
    "brightness(iso)": "亮度（ISO）", "iso. opacity": "不透明度（ISO）",
}

SPEC_ORDER = ["base material", "basic material", "material", "thickness", "width",
              "length", "type", "grade", "color", "colour", "printing",
              "surface treatment", "corona treatment", "coating", "heat seal",
              "tensile strength", "elongation", "application", "core", "remark"]

DROP_SPEC_KEYS = {"price", "was price", "now price", "clicks", "last update",
                  "manufacturer", "product name", "product no", "model",
                  "product description", "buy", "inquiry", "quotation",
                  "moq", "delivery", "payment terms", "port", "certification"}


# --------------------------------------------------------------- helpers ---
# Grammar-level polish for the legacy catalogue copy. The wording of each
# product is kept; only obvious typos and broken sentences are repaired, so the
# published text reads as English rather than as a machine translation.
POLISH = [
    (r"\bCiagrette\b", "Cigarette"),
    (r"\bciagrette\b", "cigarette"),
    (r"Each product has its own special, natural, outstanding soul!\s*"
     r"One company \(anhui eastern communication\) offer tear tape products to the world "
     r"market sufficiently\.",
     "Every product has its own character, and our export team supplies tear tape to the "
     "world market in quantity."),
    (r"Type: It was self adhesive tear tape\.\s*tear tape have ",
     "Type: self-adhesive tear tape. Tear tape covers "),
    (r"\bThis goods is used\b", "This film is used"),
    (r"\bis widenly used\b", "is widely used"),
    (r"\bwidely used for plain, lamination\b", "widely used as plain, lamination"),
]


def polish_text(text):
    if not text:
        return text
    out = text
    for pattern, repl in POLISH:
        out = re.sub(pattern, repl, out)
    out = re.sub(r"\s{2,}", " ", out)
    return out.strip()


def smart_title(name):
    """Tidy legacy ALL-CAPS names into readable title case."""
    name = re.sub(r"\s+", " ", (name or "").strip())
    if not name:
        return name

    def fix(word):
        core = word.strip("(),.:;/-[]")
        if not core:
            return word
        if any(ch.isdigit() for ch in core):
            return word
        if core.upper() in KEEP_UPPER:
            return word.replace(core, core.upper())
        if core.isupper() and len(core) > 3:
            return word.replace(core, core.capitalize())
        return word

    out = " ".join(fix(w) for w in name.split(" "))
    out = re.sub(r"\s+([,.;:)])", r"\1", out)
    return out.strip()


ACRONYM_RE = re.compile(r"^[A-Z0-9][A-Z0-9\-/&]*$")


def _join_zh(parts):
    """Join translated name parts: space only around acronyms / latin words."""
    out = ""
    for part in parts:
        if not out:
            out = part
            continue
        prev = out.split(" ")[-1]
        acronym = (ACRONYM_RE.match(part) or ACRONYM_RE.match(prev))
        both_latin = re.search(r"[A-Za-z]", part) and re.search(r"[A-Za-z]", prev)
        if acronym or both_latin:
            out += " " + part
        else:
            out += part
    return out


def translate_name(name):
    """EN -> ZH product name. Phrases first (longest match), then tokens."""
    text = re.sub(r"\s+", " ", name or "").strip()
    # split a unit or a word glued to a number: "12MICRONS", "film3.8"
    text = re.sub(r"(\d)\s*(MICRONS|MICRON|MIC|UM|GSM|CM|MM)\b", r"\1 \2", text,
                  flags=re.I)
    text = re.sub(r"([A-Za-z])(?=\d)", r"\1 ", text)
    text = re.sub(r"(?<=\d)([A-Za-z])", r" \1", text)
    for phrase, zh in sorted(MERGED_PHRASES, key=lambda x: -len(x[0])):
        text = re.sub(r"\b" + re.escape(phrase) + r"\b", zh, text, flags=re.I)
    parts = []
    for word in text.split(" "):
        core = word.strip("(),.:;/[]")
        if not core:
            if word.strip():
                parts.append(word)
            continue
        up = core.upper()
        if up in KEEP_UPPER:
            parts.append(up)
        elif up in ZH_TOKENS:
            parts.append(ZH_TOKENS[up])
        else:
            parts.append(word)
    out = _join_zh(parts).strip()
    out = re.sub(r"\s+([,.;:)])", r"\1", out)
    out = re.sub(r"\.$", "", out)
    # keep the parentheses balanced
    if out.count("(") > out.count(")"):
        out = re.sub(r"\s*\(", " ", out)
    elif out.count(")") > out.count("("):
        out = re.sub(r"\s*\)", " ", out)
    return out.strip()


def clean_text(text):
    text = (text or "").replace("\ufffd", " ").replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def spec_sort_key(item):
    key = item[0].strip().lower()
    return (SPEC_ORDER.index(key) if key in SPEC_ORDER else len(SPEC_ORDER), key)


def clean_specs(pairs):
    out = []
    seen = set()
    for k, v in pairs:
        k = clean_text(k).strip(" .:;")
        v = clean_text(v).strip(" .;")
        if not k or not v:
            continue
        if k.lower() in DROP_SPEC_KEYS:
            continue
        if len(k) > 46 or len(v) > 600:
            continue
        if not re.search(r"[A-Za-z\u4e00-\u9fff]", k):
            continue
        lk = k.lower()
        if lk in seen:
            continue
        seen.add(lk)
        out.append((k, v))
    out.sort(key=spec_sort_key)
    return out


def summary_from(product, lang):
    """Short product description for cards and meta tags."""
    intro = clean_text(product.get("intro"))
    if intro:
        text = intro
    else:
        text = ""
        for item in product.get("items", []):
            if item.get("text"):
                text = clean_text(item["text"])
                break
            if item.get("specs"):
                text = "; ".join(f"{k}: {v}" for k, v in item["specs"][:3])
                break
    if not text:
        text = product["name"]
    if len(text) > 190:
        text = text[:190].rsplit(" ", 1)[0] + "…"
    return text


SUMMARY_KEYS = ("厚度", "宽度", "长度", "纸芯", "颜色", "基材", "表面处理",
                "热封性能", "材质", "克重")


def summary_zh(product):
    """Chinese summary: category headline plus the leading technical parameters."""
    cat = CATEGORY_CONTENT.get(product["cat_slug"], {}).get("zh", {})
    base = cat.get("highlights", [""])
    parts = []
    for item in product.get("items_zh", product.get("items", [])):
        for k, v in item.get("specs", []):
            if k not in SUMMARY_KEYS or len(v) > 44:
                continue
            parts.append(f"{k} {v}")
        if parts:
            break
    text = base[0] if base else product.get("name_zh", "")
    if parts:
        text = text + "（" + "；".join(parts[:3]) + "）"
    text = clean_text(text)
    if len(text) > 200:
        text = text[:200].rsplit(" ", 1)[0] + "…"
    return text


def feature_block(ctx, product):
    cat = CATEGORY_CONTENT.get(product["cat_slug"], {})
    content = cat.get(ctx.lang, {})
    return content.get("highlights", []), content.get("applications", [])


# ------------------------------------------------------------- pipeline ---
def load_products():
    raw_path = os.path.join(HERE, "build", "products_raw.json")
    with open(raw_path, "r", encoding="utf-8") as fh:
        raw = json.load(fh)
    with open(os.path.join(HERE, "build", "images.json"), "r", encoding="utf-8") as fh:
        images = json.load(fh)

    products = []
    for item in raw:
        pid = item["id"]
        cat = CATEGORIES.get(item.get("sort"), None)
        if cat is None:
            continue
        stem = None
        for key in images:
            if key.split("_")[0] == pid:
                stem = key
                break
        name_en = smart_title(item.get("name")) or f"Product {pid}"
        name_en = name_en if len(name_en) <= 118 else name_en[:118].rsplit(" ", 1)[0] + "…"
        name_zh = ZH_NAME_OVERRIDE.get(pid) or translate_name(name_en)
        products.append({
            "id": pid,
            "sort": item.get("sort"),
            "cat_slug": cat["slug"],
            "cat_name": cat["en"],
            "cat_name_zh": cat["zh"],
            "name": name_en,
            "name_zh": name_zh,
            "model": clean_text(item.get("model")),
            "product_no": clean_text(item.get("product_no")),
            "updated": clean_text(item.get("updated")),
            "intro": clean_text(item.get("intro")),
            "items": [{"heading": clean_text(i.get("heading")),
                       "specs": clean_specs(i.get("specs", [])),
                       "text": clean_text(i.get("text"))[:600]}
                      for i in item.get("items", [])],
            "image_main": ((images.get(stem, {}) or {}).get("main", "") or "").replace("assets/", "") if stem else "",
            "image_thumb": ((images.get(stem, {}) or {}).get("thumb", "") or "").replace("assets/", "") if stem else "",
            "image_stems": sorted([k for k in images if k.split("_")[0] == pid]),
        })
    return products, images


CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def has_cjk(text):
    return bool(CJK_RE.search(text or ""))


def strip_cjk(text):
    """Drop Chinese fragments the legacy English pages carried over."""
    if not has_cjk(text):
        return clean_text(text)
    out = re.sub(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]+", " ", text)
    out = re.sub(r"\(\s*\)|\uff08\s*\uff09|\[\s*\]", " ", out)
    return clean_text(out)


def build_summary_en(p):
    """English summary: never contains Chinese."""
    txt = p.get("intro_en", "")
    if not txt:
        for it in p.get("items_en", []):
            if it.get("specs"):
                txt = "; ".join(f"{k}: {v}" for k, v in it["specs"][:3])
                break
            if it.get("text"):
                txt = it["text"]
                break
    if not txt:
        txt = p["name_en"]
    txt = clean_text(txt)
    if len(txt) > 190:
        txt = txt[:190].rsplit(" ", 1)[0] + "\u2026"
    return txt


def model_display(model):
    """Legacy 'model' field -> (english label, chinese label).

    The field mixes API product codes ("API-PP-03"), bare numbers and
    product-name-like strings.  Pure numbers carry no information and are
    dropped; API codes stay as they are in both languages.
    """
    text = clean_text(model)
    if not text:
        return "", ""
    if re.fullmatch(r"[\d\.\s]+", text):
        return "", ""
    en = strip_cjk(text)
    if not en:
        return "", ""
    if re.fullmatch(r"API[-–_ ]?[A-Za-z0-9\-]*", en):
        return en, en
    zh = translate_name(en)
    if re.search(r"[A-Za-z]{4,}", zh) and not re.search(r"[\u4e00-\u9fff]", zh):
        zh = tr.zh_value(en)
    return en, zh


def prepare_products(products, images):
    """Attach language-specific display fields."""
    for p in products:
        items_en = []
        items_zh = []
        for it in p["items"]:
            # ---- English block
            specs = []
            for k, v in it["specs"]:
                key = tr.en_key(k)
                if not key:
                    continue
                val = tr.en_value(v)
                if not val:
                    continue
                specs.append((key, val))
            text_en = strip_cjk(it["text"])
            if text_en:
                text_en = tr.structure_value(text_en)
            if specs or text_en:
                items_en.append({"heading": strip_cjk(it["heading"]),
                                 "specs": specs,
                                 "text": "" if specs else text_en})

            # ---- Chinese block
            specs_zh = []
            for k, v in it["specs"]:
                key = tr.zh_key(k)
                if not key:
                    continue
                val = tr.zh_value(v)
                if not val:
                    continue
                specs_zh.append((key, val))
            heading_zh = tr.zh_heading(it["heading"])
            if specs_zh or heading_zh:
                items_zh.append({"heading": heading_zh,
                                 "specs": specs_zh,
                                 "text": "" if specs_zh else ""})

        p["items_en"] = items_en
        p["items_zh"] = items_zh

        # --- facts that the legacy pages only mention in prose
        inf_en, inf_zh = infer.infer_specs(p)
        have_en = {k.lower() for it in items_en for k, _ in it["specs"]}
        have_zh = {k.lower() for it in items_zh for k, _ in it["specs"]}
        extra_en = [(k, v) for k, v in inf_en if k.lower() not in have_en]
        extra_zh = [(k, v) for k, v in inf_zh if k.lower() not in have_zh]

        # every product states its typical end use, taken from its category
        cat_en = CATEGORY_CONTENT.get(p["cat_slug"], {}).get("en", {})
        cat_zh = CATEGORY_CONTENT.get(p["cat_slug"], {}).get("zh", {})
        apps_en = cat_en.get("applications", [])
        apps_zh = cat_zh.get("applications", [])
        if apps_en and "application" not in have_en:
            extra_en.append(("Application", "; ".join(apps_en[:3])))
        if apps_zh and "应用领域" not in have_zh:
            extra_zh.append(("应用领域", "；".join(apps_zh[:3])))

        if extra_en:
            items_en.append({"heading": "Product characteristics",
                             "specs": extra_en, "text": ""})
        if extra_zh:
            items_zh.append({"heading": "产品特点",
                             "specs": extra_zh, "text": ""})

        p["name_en"] = polish_text(strip_cjk(p["name"]) or p["name"])
        p["slug"] = product_slug(p["id"])
        p["model_en"], p["model_zh"] = model_display(p["model"])
        p["intro_en"] = polish_text(strip_cjk(p["intro"]))
        p["summary_en"] = build_summary_en(p)
        p["summary_zh"] = summary_zh(p)
        p["search_text"] = " ".join([
            p["name_en"], p["name_zh"], p["id"], p["model_en"], p["model_zh"],
            p["cat_name"], p["cat_name_zh"], p["summary_en"][:200],
            " ".join(k for it in p["items_en"] for k, _ in it["specs"]),
        ]).lower()
    return products


def product_slug(pid):
    """URL segment for a product page.

    Product 404 would otherwise be written as ``products/404.html``, and
    Cloudflare Pages serves any ``404.html`` as the error page for that
    folder — which would turn one product into the catalogue's 404 handler.
    The single affected reference is published as ``404-grade`` and the old
    URL 301s to it (see ``_redirects``).
    """
    pid = str(pid)
    return "404-grade" if pid == "404" else pid


def related_for(product, products, limit=4):
    same = [p for p in products if p["cat_slug"] == product["cat_slug"] and p["id"] != product["id"]]
    if len(same) < limit:
        extra = [p for p in products if p["cat_slug"] != product["cat_slug"] and p["id"] != product["id"]]
        same += extra
    return same[:limit]


# --------------------------------------------------------------- pages ----
def page_jsonld(ctx, trail, extra=None):
    """Breadcrumb + page specific JSON-LD for one page."""
    blocks = [site_seo.organization(ctx.lang), site_seo.breadcrumbs(ctx.lang, trail)]
    if extra:
        blocks.extend([b for b in extra if b])
    return site_seo.jsonld_script(*blocks)


def _title(lang, text, limit=62):
    """Page title, trimmed on a word boundary and never left dangling."""
    text = site_render.clamp(site_render.strip_html(text), limit, "…")
    return text


def render_home(ctx, products):
    t = ctx.t
    ctx.current = f"{ctx.lang}/index.html"
    ctx.nav_key = "home"
    featured = [p for p in products if p["id"] in FEATURED]
    featured.sort(key=lambda p: FEATURED.index(p["id"]))
    cards = "".join(product_card(ctx, p) for p in featured)
    posts = "".join(post_card(ctx, a) for a in ARTICLES[:3])
    facts = KEY_FACTS[ctx.lang]
    families = "".join(
        f"""<a class="family-card" href="{ctx.page('products.html')}?cat={ctx.esc(f['slug'])}">
  <div class="family-media"><img src="{ctx.asset('img/' + f['img'])}" alt="{ctx.esc(f[ctx.lang][0])}" width="1200" height="900" loading="lazy" decoding="async"></div>
  <div class="family-body">
    <h3>{ctx.esc(f[ctx.lang][0])}</h3>
    <p>{ctx.esc(f[ctx.lang][1])}</p>
    <span class="family-link">{ctx.esc(t['browse_family'])} <span aria-hidden="true">&rarr;</span></span>
  </div>
</a>""" for f in GRADE_FAMILIES
    )
    mfg = HOME_MANUFACTURING[ctx.lang]
    mfg_points = "".join(f"<li>{ctx.esc(x)}</li>" for x in mfg["points"])
    mfg_body = "".join(f"<p>{ctx.esc(x)}</p>" for x in mfg["body"])
    cap = HOME_CAPABILITY[ctx.lang]

    title = ("BOPP, BOPET & CPP film manufacturer | Asia Pacific Industry Group"
             if ctx.lang == "en" else
             "BOPP、BOPET、CPP 薄膜生产厂家｜亚太工业集团")
    description = (
        "BOPP, BOPET and CPP packaging films made on our own lines in Hefei: heat-seal, "
        "lamination, metallised, tear-tape and TTR grades for converters in 80+ countries."
        if ctx.lang == "en" else
        "亚太工业集团在合肥自有产线生产 BOPP、BOPET 与 CPP 包装薄膜，涵盖热封、复合、镀铝、"
        "易撕与热转印牌号，服务 80 多个国家的转换商。")
    jsonld = page_jsonld(
        ctx,
        [(t["home"], ctx.canonical())],
        [site_seo.website(ctx.lang),
         {
             "@context": "https://schema.org",
             "@type": "CollectionPage",
             "name": t["featured"],
             "url": site_seo.public_url(ctx.current),
             "isPartOf": {"@id": site_seo.SITE_ROOT + "/#website"},
             "about": ["BOPP film", "BOPET film", "CPP film", "adhesive tape",
                       "thermal transfer ribbon film"],
         }],
    )

    body = f"""
<section class="hero">
  <div class="shell hero-grid">
    <div class="hero-copy">
      <span class="eyebrow">{ctx.esc(COMPANY[ctx.lang]['legal_name'])}</span>
      <h1>{HERO_H1[ctx.lang]}</h1>
      <p class="hero-sub">{ctx.esc(HOME_LEDE[ctx.lang])}</p>
      <div class="hero-actions">
        <a class="btn btn-gold" href="{ctx.page('products.html')}">{ctx.esc(t['products_cta'])}</a>
        <a class="btn btn-line" href="{ctx.page('manufacturing.html')}">{ctx.esc(t['capabilities'])}</a>
      </div>
      <p class="hero-note">{ctx.esc(HOME_HERO_NOTE[ctx.lang])}</p>
    </div>
    <aside class="hero-facts" aria-label="{ctx.esc(t['facts'])}">
      <div class="hero-facts-head"><span>API</span><span>{ctx.esc('Hefei · Anhui · China' if ctx.lang == 'en' else '中国 · 安徽 · 合肥')}</span></div>
      <ul>
        {''.join(f'<li><span class="k">{ctx.esc(k)}</span><span class="v">{ctx.esc(v)}</span></li>' for k, v in facts)}
      </ul>
      <a class="hero-facts-cta" href="{ctx.page('contact.html')}">{ctx.esc(t['quote_cta'])} <span aria-hidden="true">&rarr;</span></a>
    </aside>
  </div>
</section>

<section class="section section-stats dark">
  <div class="shell">{stat_block(ctx)}</div>
</section>

<section class="section">
  <div class="shell">
    {section_head(ctx, t['families'], t['families'], t['families_sub'])}
    <div class="family-grid">{families}</div>
  </div>
</section>

<section class="section tint">
  <div class="shell">
    {section_head(ctx, t['products'], t['featured'], t['featured_sub'])}
    <div class="grid grid-3">{cards}</div>
    <div class="section-foot">
      <a class="btn btn-outline" href="{ctx.page('products.html')}">{ctx.esc(t['products_cta'])} <span aria-hidden="true">&rarr;</span></a>
    </div>
  </div>
</section>

<section class="section">
  <div class="shell">
    {section_head(ctx, cap['kicker'], cap['title'], cap['sub'])}
    {process_steps(ctx, PROCESS_STEPS[ctx.lang])}
    <div class="section-foot">
      <a class="text-link" href="{ctx.page('manufacturing.html')}">{ctx.esc(t['process_more'])} <span aria-hidden="true">&rarr;</span></a>
    </div>
  </div>
</section>

<section class="section band">
  <div class="shell band-grid">
    <div class="band-copy">
      <span class="kicker">{ctx.esc(mfg['kicker'])}</span>
      <h2 class="section-title">{ctx.esc(mfg['title'])}</h2>
      <p class="band-lede">{ctx.esc(mfg['sub'])}</p>
      {mfg_body}
      <ul class="band-points">{mfg_points}</ul>
      <div class="band-actions">
        <a class="btn btn-gold" href="{ctx.page('manufacturing.html')}">{ctx.esc(t['capabilities'])}</a>
        <a class="btn btn-line" href="{ctx.page('contact.html')}">{ctx.esc(t['quote_cta'])}</a>
      </div>
    </div>
    <div class="band-facts">{fact_grid(MANUFACTURING_FACTS[ctx.lang], 'on-dark')}</div>
  </div>
</section>

<section class="section">
  <div class="shell split">
    <div class="split-main">
      <div class="section-head">
        <span class="kicker">{ctx.esc(t['why'])}</span>
        <h2 class="section-title">{ctx.esc(HOME_WHY_TITLE[ctx.lang])}</h2>
        <p class="section-sub">{ctx.esc(COMPANY[ctx.lang]['tagline'])}</p>
      </div>
      {pillar_block(ctx)}
    </div>
    <div class="split-aside">
      {cta_band(ctx)}
      <div class="aside-links">
        <a class="aside-link" href="{ctx.page('film-selection.html')}"><strong>{ctx.esc(t['selection'])}</strong><span>{ctx.esc('Compare BOPP, BOPET, CPP, BOPA and BOPS on the properties that decide line performance.' if ctx.lang == 'en' else '按决定产线表现的性能，对比 BOPP、BOPET、CPP、BOPA 与 BOPS。')}</span></a>
        <a class="aside-link" href="{ctx.page('faq.html')}"><strong>{ctx.esc(t['faq'])}</strong><span>{ctx.esc('Samples, quantities, lead time, documents and terms — answered.' if ctx.lang == 'en' else '样品、数量、交期、单证与条款，集中解答。')}</span></a>
      </div>
    </div>
  </div>
</section>

<section class="section tint">
  <div class="shell">
    {section_head(ctx, t['blog'], t['latest_posts'], t['latest_posts_sub'])}
    <div class="grid grid-3">{posts}</div>
    <div class="section-foot">
      <a class="btn btn-outline" href="{ctx.page('blog.html')}">{ctx.esc(t['blog_cta'])} <span aria-hidden="true">&rarr;</span></a>
    </div>
  </div>
</section>

<section class="section">
  <div class="shell faq-teaser">
    <div class="faq-teaser-copy">
      {section_head(ctx, t['faq'], t['faq_title'], t['faq_sub'], center=False)}
      <a class="btn btn-outline" href="{ctx.page('faq.html')}">{ctx.esc(t['faq_more'])} <span aria-hidden="true">&rarr;</span></a>
    </div>
    <div>{faq_list(FAQ_ITEMS[ctx.lang], limit=4)}</div>
  </div>
</section>

<section class="section tint">
  <div class="shell">
    {section_head(ctx, t['contact'], t['contact_title'], t['contact_sub'])}
    <div class="contact-layout">
      {contact_info_card(ctx)}
      {inquiry_form(ctx)}
    </div>
  </div>
</section>
"""
    return document(ctx, title, description, body, og_type="website", jsonld=jsonld)


def page_window(current, pages, span=2):
    """Numbers a pager shows, with ``None`` marking an ellipsis gap.

    Mirrored in assets/js/site.js (pageWindow) so the server-rendered first
    page and every client-side redraw look the same.
    """
    if pages <= 9:
        return list(range(1, pages + 1))
    out = [1]
    start = max(2, current - span)
    end = min(pages - 1, current + span)
    if start > 2:
        out.append(None)
    out.extend(range(start, end + 1))
    if end < pages - 1:
        out.append(None)
    out.append(pages)
    return out


def pager_numbers(ctx, current, pages):
    t = ctx.t
    parts = []
    for n in page_window(current, pages):
        if n is None:
            parts.append('<span class="pager-gap" aria-hidden="true">…</span>')
        elif n == current:
            parts.append(f'<button class="pager-num on" type="button" data-page="{n}" '
                         f'aria-current="page">{n}</button>')
        else:
            parts.append(f'<button class="pager-num" type="button" data-page="{n}" '
                         f'aria-label="{ctx.esc(t["pager_goto"].format(page=n))}">{n}</button>')
    return "".join(parts)


def render_pager(ctx, total, per_page=PER_PAGE):
    """Pagination bar. Rendered for page 1; site.js redraws it on filter/paging."""
    t = ctx.t
    pages = max(1, math.ceil(total / per_page))
    first = min(per_page, total)
    rng = t["pager_range"].format(start=1, end=first, total=total)
    off = " disabled" if pages <= 1 else ""
    return f"""<nav class="pager" data-pager data-per-page="{per_page}" aria-label="{ctx.esc(t['pager_label'])}"
     data-tpl-range="{ctx.esc(t['pager_range'])}" data-tpl-goto="{ctx.esc(t['pager_goto'])}">
      <p class="pager-range" data-pager-range aria-live="polite">{ctx.esc(rng)}</p>
      <div class="pager-controls" data-pager-controls{' hidden' if pages <= 1 else ''}>
        <button class="pager-btn" type="button" data-pager-prev disabled><span aria-hidden="true">&larr;</span> {ctx.esc(t['pager_prev'])}</button>
        <div class="pager-nums" data-pager-nums>{pager_numbers(ctx, 1, pages)}</div>
        <button class="pager-btn" type="button" data-pager-next{off}>{ctx.esc(t['pager_next'])} <span aria-hidden="true">&rarr;</span></button>
      </div>
    </nav>"""


def render_catalogue(ctx, products, hub=None):
    t = ctx.t
    hub = hub or []
    ctx.current = f"{ctx.lang}/products.html"
    ctx.nav_key = "products"
    ordered = hub + products
    counts = {}
    used = {}
    for p in ordered:
        counts[p["cat_slug"]] = counts.get(p["cat_slug"], 0) + 1
        used.setdefault(p["cat_slug"], p["cat_name_zh"] if ctx.lang == "zh" else p["cat_name"])
    cats = []
    for slug, name in used.items():
        cats.append(f'<button type="button" data-cat="{ctx.esc(slug)}">{ctx.esc(name)} <span class="chip-count">{counts[slug]}</span></button>')
    buttons = f'<button type="button" class="on" data-cat="all">{ctx.esc(t["all"])} <span class="chip-count">{len(ordered)}</span></button>' + "".join(cats)
    cards = "".join(hub_render.hub_card(ctx, h, hidden=i >= PER_PAGE) for i, h in enumerate(hub))
    cards += "".join(product_card(ctx, p, hidden=i + len(hub) >= PER_PAGE) for i, p in enumerate(products))
    pager = render_pager(ctx, len(ordered))
    title = ("Product catalogue — BOPP, BOPET, CPP and adhesive tape films"
             if ctx.lang == "en" else
             "产品目录｜BOPP、BOPET、CPP 薄膜与胶粘带")
    description = (
        f"{len(ordered)} BOPP, BOPET, CPP, adhesive tape, coating and thermal transfer references with "
        "specifications, applications and ordering details."
        if ctx.lang == "en" else
        f"{len(ordered)} 个 BOPP、BOPET、CPP、胶粘带、涂布膜与热转印型号，含规格参数、应用与订货方式。")
    jsonld = page_jsonld(
        ctx,
        [(t["home"], "/" + ctx.lang + "/"), (t["products"], ctx.canonical())],
        [{
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "name": t["catalogue"],
            "url": site_seo.public_url(ctx.current),
            "description": site_render.clamp(description, 300),
            "isPartOf": {"@id": site_seo.SITE_ROOT + "/#website"},
            "mainEntity": {
                "@type": "ItemList",
                "numberOfItems": len(ordered),
                "itemListElement": [
                    {"@type": "ListItem", "position": i,
                     "url": site_seo.public_url(f"{ctx.lang}/products/{p['slug']}.html"),
                     "name": site_render.strip_html(p["name_en"] if ctx.lang == "en" else p["name_zh"])}
                    for i, p in enumerate(ordered, 1)
                ],
            },
        }],
    )
    aside = f"""<aside class="page-head-aside">
      <p class="ph-aside-k">{ctx.esc(t['catalogue_glance'])}</p>
      <dl class="ph-facts">
        <div><dt>{len(ordered)}</dt><dd>{ctx.esc(t['ph_refs'])}</dd></div>
        <div><dt>{len(GRADE_FAMILIES)}</dt><dd>{ctx.esc(t['ph_families'])}</dd></div>
        <div><dt>80+</dt><dd>{ctx.esc(t['ph_countries'])}</dd></div>
      </dl>
      <p class="ph-aside-note">{ctx.esc(t['ph_note'])}</p>
    </aside>"""
    body = f"""
{page_head(ctx, [(t['home'], ctx.home()), (t['products'], '')], t['catalogue'], t['catalogue_sub'], aside=aside)}
{hub_render.new_release_band(ctx, hub)}
<section class="section">
  <div class="shell" data-catalogue>
    <p class="catalogue-intro">{ctx.esc(description)}</p>
    <div class="filter-bar" data-filter-root>
      <div class="filter-chips">{buttons}</div>
      <input class="search-box" type="search" data-search placeholder="{ctx.esc(t['search_ph'])}" aria-label="{ctx.esc(t['search_ph'])}">
    </div>
    <p class="result-count"><strong data-count>{len(ordered)}</strong> {ctx.esc(t['results'])}</p>
    <div class="grid grid-3" data-grid>{cards}</div>
    {pager}
    <p class="empty" data-empty hidden>{ctx.esc(t['no_results'])}</p>
  </div>
</section>
<section class="section tint">
  <div class="shell">
    {section_head(ctx, t['selection'], t['selection'], 'Compare the five common film families on the properties that decide line performance and pack life.' if ctx.lang == 'en' else '按决定产线表现与货架寿命的性能，对比五种常用薄膜。')}
    <div class="link-cards">
      <a class="link-card" href="{ctx.page('film-selection.html')}"><span class="link-card-k">{ctx.esc(t['selection'])}</span><strong>{ctx.esc('BOPP vs BOPET vs CPP vs BOPA vs BOPS' if ctx.lang == 'en' else 'BOPP / BOPET / CPP / BOPA / BOPS 对比')}</strong><span>{ctx.esc('Property table and an application matrix.' if ctx.lang == 'en' else '性能对照表与应用矩阵。')}</span></a>
      <a class="link-card" href="{ctx.page('faq.html')}"><span class="link-card-k">{ctx.esc(t['faq'])}</span><strong>{ctx.esc('Samples, MOQ, lead time, documents' if ctx.lang == 'en' else '样品、起订量、交期、单证')}</strong><span>{ctx.esc('What buyers ask before a first order.' if ctx.lang == 'en' else '首次下单前的常见疑问。')}</span></a>
      <a class="link-card" href="{ctx.page('blog.html')}"><span class="link-card-k">{ctx.esc(t['blog'])}</span><strong>{ctx.esc('Film selection and converting notes' if ctx.lang == 'en' else '选型与转换加工笔记')}</strong><span>{ctx.esc('Eight technical articles on film performance.' if ctx.lang == 'en' else '八篇关于薄膜性能的技术文章。')}</span></a>
    </div>
    <div class="section-foot">{cta_band(ctx)}</div>
  </div>
</section>
"""
    return document(ctx, title, description, body, jsonld=jsonld)


def render_product(ctx, p, products):
    t = ctx.t
    ctx.current = f"{ctx.lang}/products/{p['slug']}.html"
    ctx.nav_key = "products"
    name = p["name_en"] if ctx.lang == "en" else p["name_zh"]
    summary = p["summary_en"] if ctx.lang == "en" else p["summary_zh"]
    summary = clean_text(summary)
    full_desc = clean_text(p["intro_en"]) if ctx.lang == "en" else summary
    if not full_desc:
        full_desc = summary
    source_items = p["items_en"] if ctx.lang == "en" else p["items_zh"]
    highlights, applications = feature_block(ctx, p)
    cat_name = p["cat_name"] if ctx.lang == "en" else p["cat_name_zh"]

    # --- specification blocks
    blocks = []
    flat_specs = []
    for item in source_items:
        specs = item["specs"]
        if not specs:
            if item["text"]:
                blocks.append(
                    f'<div class="spec-block"><h3>{ctx.esc(item["heading"]) or ctx.esc(t["overview"])}</h3>'
                    f'<p class="spec-text">{ctx.esc(item["text"])}</p></div>')
            continue
        heading = item["heading"]
        rows = []
        for k, v in specs:
            rows.append(f"<tr><th scope=\"row\">{ctx.esc(k)}</th><td>{ctx.esc(v)}</td></tr>")
            flat_specs.append((k, v))
        blocks.append(
            f'<div class="spec-block"><h3>{ctx.esc(heading) or ctx.esc(t["overview"])}</h3>'
            f'<div class="spec-wrap"><table class="spec-table"><tbody>{"".join(rows)}</tbody></table></div></div>')

    if not blocks:
        blocks.append(f'<div class="spec-block"><p class="muted">{ctx.esc(t["specs_sub"])}</p></div>')

    # --- gallery
    thumbs = ""
    main_src = p["image_main"]
    if p["image_stems"]:
        for i, stem in enumerate(p["image_stems"]):
            src = f"img/{stem}.jpg"
            thumbs += (f'<img src="{ctx.asset(src)}" alt="{ctx.esc(name)} — {ctx.esc("view")} {i + 1}" '
                       f'width="1200" height="900" loading="lazy" decoding="async" '
                       f'data-gallery-thumb data-src="{ctx.asset(src)}" data-alt="{ctx.esc(name)}" '
                       f'class="{"on" if i == 0 else ""}">')
    gallery = f"""<div class="gallery" data-gallery>
  <div class="gallery-main"><img data-gallery-main src="{ctx.asset(main_src)}" alt="{ctx.esc(name)}" width="1200" height="900" decoding="async"></div>
  <div class="gallery-thumbs">{thumbs}</div>
</div>""" if main_src else ""

    no_label = "Product No." if ctx.lang == "en" else "产品编号"
    model = p["model_en"] if ctx.lang == "en" else p["model_zh"]
    chips = f'<span class="chip">{ctx.esc(cat_name)}</span>'
    chips += f'<span class="chip chip-gold">{ctx.esc(no_label)} {ctx.esc(p["id"])}</span>'
    if model:
        chips += f'<span class="chip">{ctx.esc(model)}</span>'

    feat_html = "".join(f"<li>{ctx.esc(x)}</li>" for x in highlights)
    app_html = "".join(f"<li>{ctx.esc(x)}</li>" for x in applications)

    related = related_for(p, products)
    rel_html = "".join(product_card(ctx, r) for r in related)

    order = ORDERING[ctx.lang]
    order_rows = "".join(
        f'<div class="order-row"><span class="order-k">{ctx.esc(k)}</span><span class="order-v">{ctx.esc(v)}</span></div>'
        for k, v in order["items"])

    page_title = (p["name_en"] if ctx.lang == "en" else p["name_zh"])
    page_title = _title(ctx.lang, page_title, 52 if ctx.lang == "en" else 30)
    suffix = f" | No. {p['id']} | APIG" if ctx.lang == "en" else f"｜编号 {p['id']}｜亚太工业集团"
    meta_desc = site_render.clamp(
        (summary + (" " if summary else "") +
         ("Technical data, applications and ordering route for this grade." if ctx.lang == "en"
          else "本牌号的技术参数、应用与订货方式。")), 158)

    img_url = site_seo.SITE_ROOT + "/assets/" + p["image_main"] if p.get("image_main") else None
    jsonld = page_jsonld(
        ctx,
        [(t["home"], "/" + ctx.lang + "/"),
         (t["products"], "/" + ctx.lang + "/products"),
         (name, ctx.canonical())],
        [site_seo.product(ctx.lang, ctx.current, site_render.strip_html(name),
                          site_render.clamp(full_desc, 480), cat_name, p["id"], model,
                          img_url, flat_specs)],
    )

    # a product whose only "intro" repeats its own name gets no duplicate lede
    lede = summary.split("（")[0] if ctx.lang == "zh" else summary
    if site_render.strip_html(lede).lower().strip(" .") == site_render.strip_html(name).lower().strip(" ."):
        lede = ""
    body = f"""
{page_head(ctx, [(t['home'], ctx.home()), (t['products'], ctx.page('products.html')), (site_render.clamp(name, 58), '')], name, lede, kicker=cat_name)}
<section class="section">
  <div class="shell">
    <div class="product-layout">
      <div class="product-visual">
        {gallery}
        <div class="product-order">
          <h2>{ctx.esc(order['title'])}</h2>
          <p class="muted">{ctx.esc(order['lede'])}</p>
          {order_rows}
          <a class="btn btn-solid btn-block" href="mailto:sales@boppfilmsales.com?subject={quote('Inquiry about ' + strip_cjk(name) + ' (Product No. ' + p['id'] + ')')}">{ctx.esc(order['cta'])}</a>
        </div>
      </div>
      <div class="product-body">
        <div class="product-tags">{chips}</div>
        {f'<p class="product-lede">{ctx.esc(full_desc)}</p>' if full_desc != summary else ''}
        {f'<div class="product-feature"><h2>{ctx.esc(t["features"])}</h2><ul class="feature-list">{feat_html}</ul></div>' if highlights else ''}
        {f'<div class="product-feature"><h2>{ctx.esc(t["applications"])}</h2><ul class="app-list">{app_html}</ul></div>' if applications else ''}
        <div class="product-cta">
          <a class="btn btn-solid" href="{ctx.page('contact.html')}">{ctx.esc(t['quote_cta'])}</a>
          <a class="btn btn-outline" href="{ctx.page('products.html')}?cat={ctx.esc(p['cat_slug'])}">{ctx.esc(t['products_cta'])}</a>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="section tint">
  <div class="shell">
    {section_head(ctx, t['specs'], t['specs'], t['specs_sub'], center=False)}
    <div class="spec-grid">{''.join(blocks)}</div>
  </div>
</section>

<section class="section">
  <div class="shell">
    {section_head(ctx, t['products'], t['related'], t['related_sub'])}
    <div class="related">{rel_html}</div>
  </div>
</section>

<section class="section tint">
  <div class="shell">{cta_band(ctx)}</div>
</section>
"""
    return document(ctx, page_title + suffix, meta_desc, body, og_type="product",
                    og_image=img_url, og_w=1200, og_h=900, jsonld=jsonld)


def render_blog_index(ctx):
    t = ctx.t
    ctx.current = f"{ctx.lang}/blog.html"
    ctx.nav_key = "blog"
    lead = ARTICLES[0]
    rest = ARTICLES[1:]
    lead_html = post_card(ctx, lead, featured=True)
    cards = "".join(post_card(ctx, a) for a in rest)
    title = ("Technical blog | film selection, converting and packaging"
             if ctx.lang == "en" else "技术博客｜薄膜选型、转换加工与包装性能")
    description = (t["blog_sub"] + (" " + str(len(ARTICLES)) + " articles on BOPP, BOPET, CPP film in practice."
                                    if ctx.lang == "en" else "共 " + str(len(ARTICLES)) + " 篇关于 BOPP、BOPET、CPP 薄膜的实战文章。"))
    jsonld = page_jsonld(
        ctx,
        [(t["home"], "/" + ctx.lang + "/"), (t["blog"], ctx.canonical())],
        [{
            "@context": "https://schema.org",
            "@type": "Blog",
            "@id": site_seo.public_url(ctx.current) + "#blog",
            "name": t["blog"],
            "description": t["blog_sub"],
            "inLanguage": site_seo.LANG_CODE[ctx.lang],
            "publisher": {"@id": site_seo.SITE_ROOT + "/#organization"},
            "blogPost": [site_seo.article(ctx.lang, f"{ctx.lang}/blog/{a['slug']}.html",
                                          a["title"][ctx.lang], a["excerpt"][ctx.lang], a["date"],
                                          a["category"][ctx.lang], a["minutes"], a["minutes"] * 210)
                         for a in ARTICLES],
        }],
    )
    body = f"""
{page_head(ctx, [(t['home'], ctx.home()), (t['blog'], '')], 'Technical blog' if ctx.lang == 'en' else t['blog'], t['blog_sub'])}
<section class="section">
  <div class="shell">
    <div class="blog-lead">{lead_html}</div>
    <div class="grid grid-3 blog-grid">{cards}</div>
  </div>
</section>
<section class="section tint">
  <div class="shell">{cta_band(ctx)}</div>
</section>
"""
    return document(ctx, title, description, body, jsonld=jsonld)


def _article_html(blocks):
    """Render article blocks: '## ' headings, '- ' bullets (grouped) and paragraphs."""
    out = []
    bullets = []

    def flush():
        if bullets:
            out.append("<ul>" + "".join(f"<li>{esc(b)}</li>" for b in bullets) + "</ul>")
            bullets.clear()

    for block in blocks:
        if block.startswith("## "):
            flush()
            out.append(f"<h2>{esc(block[3:])}</h2>")
        elif block.startswith("- "):
            bullets.append(block[2:])
        else:
            flush()
            out.append(f"<p>{esc(block)}</p>")
    flush()
    return "".join(out)


def render_article(ctx, article):
    t = ctx.t
    ctx.current = f"{ctx.lang}/blog/{article['slug']}.html"
    ctx.nav_key = "blog"
    title = article["title"][ctx.lang]
    blocks = article["body"][ctx.lang]
    body_html = _article_html(blocks)
    words = sum(len(site_render.strip_html(b).split()) for b in blocks)
    points = "".join(f"<li>{esc(x)}</li>" for x in article["key_points"][ctx.lang])
    others = [a for a in ARTICLES if a["slug"] != article["slug"]][:3]
    rel = "".join(post_card(ctx, a) for a in others)
    meta_title = _title(ctx.lang, title, 58 if ctx.lang == "en" else 26)
    suffix = " | APIG blog" if ctx.lang == "en" else "｜亚太工业集团博客"
    description = site_render.clamp(article["excerpt"][ctx.lang], 158)
    jsonld = page_jsonld(
        ctx,
        [(t["home"], "/" + ctx.lang + "/"), (t["blog"], "/" + ctx.lang + "/blog"),
         (title, ctx.canonical())],
        [site_seo.article(ctx.lang, ctx.current, site_render.strip_html(title), description,
                          article["date"], article["category"][ctx.lang], article["minutes"], words)],
    )
    body = f"""
{page_head(ctx, [(t['home'], ctx.home()), (t['blog'], ctx.page('blog.html')), (site_render.clamp(title, 58), '')], title, article['excerpt'][ctx.lang], kicker=article['category'][ctx.lang])}
<section class="section">
  <div class="shell article-layout">
    <article class="article-body">
      <div class="article-meta">
        <span class="cat">{esc(article['category'][ctx.lang])}</span>
        <span>{esc(t['published'])} {esc(article['date'])}</span>
        <span>{article['minutes']} {esc(t['minutes'])}</span>
      </div>
      <div class="key-points"><h2>{esc(t['key_points'])}</h2><ul>{points}</ul></div>
      <div class="prose">{body_html}</div>
      <div class="article-cta">{cta_band(ctx)}</div>
    </article>
    <aside class="article-aside">
      <div class="toc" data-toc aria-label="{esc(t['toc'])}"><h2>{esc(t['toc'])}</h2></div>
      <a class="aside-link" href="{ctx.page('contact.html')}"><strong>{esc(t['quote_cta'])}</strong><span>{esc(t['article_cta_sub'])}</span></a>
    </aside>
  </div>
</section>
<section class="section tint">
  <div class="shell">
    {section_head(ctx, t['blog'], t['related_posts'], '')}
    <div class="grid grid-3">{rel}</div>
  </div>
</section>
"""
    return document(ctx, meta_title + suffix, description, body, og_type="article",
                    published=article["date"], jsonld=jsonld)


def render_about(ctx, products):
    t = ctx.t
    ctx.current = f"{ctx.lang}/about.html"
    ctx.nav_key = "about"
    c = COMPANY[ctx.lang]
    a = ABOUT[ctx.lang]
    cats = {}
    for p in products:
        cats.setdefault(p["cat_slug"], p["cat_name"] if ctx.lang == "en" else p["cat_name_zh"])
    cat_html = "".join(
        f'<a class="chip chip-link" href="{ctx.page("products.html")}?cat={ctx.esc(slug)}">{ctx.esc(name)}</a>'
        for slug, name in cats.items())
    pillars = "".join(
        f'<div class="pillar"><div class="ico" aria-hidden="true">{i:02d}</div>'
        f'<div><h3>{esc(title)}</h3><p>{esc(text)}</p></div></div>'
        for i, (title, text) in enumerate([
            (t["our_story"], a["story"]),
            (t["capability"], a["capability"]),
            (t["quality"], a["quality"]),
            (t["contact"], a["export"]),
        ], 1)
    )
    title = ("About Asia Pacific Industry Group | film manufacturing in Hefei"
             if ctx.lang == "en" else "关于亚太工业集团｜合肥薄膜制造企业")
    description = site_render.clamp(a["intro"], 158)
    jsonld = page_jsonld(
        ctx,
        [(t["home"], "/" + ctx.lang + "/"), (t["about"], ctx.canonical())],
        [{"@context": "https://schema.org", "@type": "AboutPage",
          "url": site_seo.public_url(ctx.current), "name": t["about"],
          "description": description,
          "about": {"@id": site_seo.SITE_ROOT + "/#organization"},
          "isPartOf": {"@id": site_seo.SITE_ROOT + "/#website"}}],
    )
    body = f"""
{page_head(ctx, [(t['home'], ctx.home()), (t['about'], '')], 'About Asia Pacific Industry Group' if ctx.lang == 'en' else '关于亚太工业集团', a['intro'])}
<section class="section">
  <div class="shell about-grid">
    <div class="about-main">{pillars}</div>
    <aside class="about-aside">
      {fact_grid(MANUFACTURING_FACTS[ctx.lang], 'stacked')}
      <div class="about-markets">
        <h3>{esc('Where we ship' if ctx.lang == 'en' else '出口市场')}</h3>
        <p>{esc(a['markets'])}</p>
      </div>
      <div class="about-families">
        <h3>{esc(t['families'])}</h3>
        <div class="chip-row">{cat_html}</div>
      </div>
      <a class="btn btn-solid btn-block" href="{ctx.page('manufacturing.html')}">{esc(t['capabilities'])}</a>
    </aside>
  </div>
</section>
<section class="section tint">
  <div class="shell">
    {section_head(ctx, t['capability'], 'What leaves the plant' if ctx.lang == 'en' else '出厂的产品', 'Families, formats and the converting we do in-house.' if ctx.lang == 'en' else '产品族、形态以及厂内完成的加工环节。')}
    <div class="family-grid compact">{''.join(f'<a class="family-card" href="{ctx.page("products.html")}?cat={ctx.esc(f["slug"])}"><div class="family-media"><img src="{ctx.asset("img/" + f["img"])}" alt="{ctx.esc(f[ctx.lang][0])}" width="1200" height="900" loading="lazy" decoding="async"></div><div class="family-body"><h3>{ctx.esc(f[ctx.lang][0])}</h3><p>{ctx.esc(f[ctx.lang][1])}</p><span class="family-link">{ctx.esc(t["browse_family"])} <span aria-hidden="true">&rarr;</span></span></div></a>' for f in GRADE_FAMILIES)}</div>
  </div>
</section>
<section class="section">
  <div class="shell">
    {section_head(ctx, t['blog'], t['latest_posts'], t['latest_posts_sub'])}
    <div class="grid grid-3">{''.join(post_card(ctx, x) for x in ARTICLES[:3])}</div>
  </div>
</section>
<section class="section tint">
  <div class="shell contact-layout">
    {contact_info_card(ctx)}
    {inquiry_form(ctx)}
  </div>
</section>
"""
    return document(ctx, title, description, body, jsonld=jsonld)


def render_contact(ctx):
    t = ctx.t
    ctx.current = f"{ctx.lang}/contact.html"
    ctx.nav_key = "contact"
    c = COMPANY[ctx.lang]
    title = ("Contact the export desk | BOPP, BOPET and CPP film enquiries"
             if ctx.lang == "en" else "联系我们｜BOPP、BOPET、CPP 薄膜询盘与外贸部门")
    description = ("Contact Asia Pacific Industry Group in Hefei: sales@boppfilmsales.com, "
                   "+86-551-64687285 and WhatsApp. Samples, specifications and quotations answered "
                   "within one working day.")
    if ctx.lang == "zh":
        description = "联系亚太工业集团合肥总部：sales@boppfilmsales.com、+86-551-64687285、WhatsApp。样品、规格与报价将在一个工作日内回复。"
    jsonld = page_jsonld(
        ctx,
        [(t["home"], "/" + ctx.lang + "/"), (t["contact"], ctx.canonical())],
        [{"@context": "https://schema.org", "@type": "ContactPage",
          "url": site_seo.public_url(ctx.current), "name": t["contact"],
          "description": description,
          "about": {"@id": site_seo.SITE_ROOT + "/#organization"}}],
    )
    body = f"""
{page_head(ctx, [(t['home'], ctx.home()), (t['contact'], '')], 'Contact the export desk' if ctx.lang == 'en' else t['contact'], c['tagline'])}
<section class="section">
  <div class="shell contact-layout">
    {contact_info_card(ctx)}
    {inquiry_form(ctx)}
  </div>
</section>
<section class="section tint">
  <div class="shell">
    {section_head(ctx, t['contact'], 'What happens next' if ctx.lang == 'en' else '接下来的流程', 'Three steps from your message to a quotation.' if ctx.lang == 'en' else '从您的信息到报价，只需三步。')}
    {process_steps(ctx, PROCESS_STEPS[ctx.lang][:3])}
  </div>
</section>
"""
    return document(ctx, title, description, body, jsonld=jsonld)


def render_faq(ctx):
    t = ctx.t
    ctx.current = f"{ctx.lang}/faq.html"
    ctx.nav_key = "faq"
    items = FAQ_ITEMS[ctx.lang]
    title = ("FAQ | film grades, samples, lead time and delivery"
             if ctx.lang == "en" else "常见问题｜牌号、样品、交期与交付")
    description = ("Answers on manufacturing, minimum order, samples, lead time, documents, "
                   "custom widths and delivery terms for BOPP, BOPET and CPP film orders.")
    if ctx.lang == "zh":
        description = "关于 BOPP、BOPET、CPP 薄膜订单的制造、起订量、样品、交期、单证、定制宽度与交货条款的解答。"
    jsonld = page_jsonld(
        ctx,
        [(t["home"], "/" + ctx.lang + "/"), (t["faq"], ctx.canonical())],
        [site_seo.faq(ctx.lang, items),
         {"@context": "https://schema.org", "@type": "WebPage",
          "url": site_seo.public_url(ctx.current), "name": t["faq_title"],
          "description": description,
          "isPartOf": {"@id": site_seo.SITE_ROOT + "/#website"}}],
    )
    body = f"""
{page_head(ctx, [(t['home'], ctx.home()), (t['faq'], '')], t['faq_title'], t['faq_sub'])}
<section class="section">
  <div class="shell faq-layout">
    <div class="faq-main">{faq_list(items, open_first=True)}</div>
    <aside class="faq-aside">
      <div class="aside-card">
        <h3>{esc(t['contact_title'])}</h3>
        <p>{esc(t['contact_sub'])}</p>
        <a class="btn btn-solid btn-block" href="{ctx.page('contact.html')}">{esc(t['enquire'])}</a>
        <a class="text-link" href="mailto:sales@boppfilmsales.com">sales@boppfilmsales.com</a>
      </div>
      <a class="aside-link" href="{ctx.page('manufacturing.html')}"><strong>{esc(t['capabilities'])}</strong><span>{esc('Lines, process control and export documents.' if ctx.lang == 'en' else '产线、过程控制与出口单证。')}</span></a>
      <a class="aside-link" href="{ctx.page('film-selection.html')}"><strong>{esc(t['selection'])}</strong><span>{esc('Which film suits which pack.' if ctx.lang == 'en' else '哪种包装该用哪种薄膜。')}</span></a>
    </aside>
  </div>
</section>
<section class="section tint">
  <div class="shell">{cta_band(ctx)}</div>
</section>
"""
    return document(ctx, title, description, body, jsonld=jsonld)


def render_manufacturing(ctx):
    t = ctx.t
    ctx.current = f"{ctx.lang}/manufacturing.html"
    ctx.nav_key = "capabilities"
    m = MANUFACTURING[ctx.lang]
    title = ("Manufacturing, quality control and export delivery | APIG"
             if ctx.lang == "en" else "生产、质检与出口交付｜亚太工业集团")
    description = ("Four plants on roughly 300 acres in Hefei, in-line gauging, reel testing and "
                   "export documentation for BOPP, BOPET and CPP film.")
    if ctx.lang == "zh":
        description = "位于合肥、约 300 英亩厂区的 4 座工厂：在线测厚、成品卷检测与出口单证，覆盖 BOPP、BOPET 与 CPP 薄膜。"
    sections = []
    for i, sec in enumerate(m["sections"]):
        parts = [f'<span class="kicker">{esc(sec["kicker"])}</span>',
                 f'<h2 class="section-title">{esc(sec["title"])}</h2>']
        parts += [f'<p>{esc(x)}</p>' for x in sec.get("body", [])]
        if sec.get("steps"):
            parts.append(process_steps(ctx, sec["steps"]))
        if sec.get("bullets"):
            parts.append('<ul class="check-list">' + "".join(f"<li>{esc(x)}</li>" for x in sec["bullets"]) + "</ul>")
        if sec.get("table"):
            parts.append(table_scroll(sec["table"]["head"], sec["table"]["rows"]))
        cls = "mfg-row" + (" reverse" if i % 2 else "")
        sections.append(f'<div class="{cls}" id="{esc(sec["id"])}"><div class="mfg-copy">{"".join(parts)}</div></div>')
    jsonld = page_jsonld(
        ctx,
        [(t["home"], "/" + ctx.lang + "/"), (t["capabilities"], ctx.canonical())],
        [{"@context": "https://schema.org", "@type": "WebPage",
          "url": site_seo.public_url(ctx.current), "name": t["capabilities"],
          "description": description,
          "about": {"@id": site_seo.SITE_ROOT + "/#organization"},
          "isPartOf": {"@id": site_seo.SITE_ROOT + "/#website"}}],
    )
    body = f"""
{page_head(ctx, [(t['home'], ctx.home()), (t['capabilities'], '')], t['capabilities'], m['lede'])}
<section class="section section-tight">
  <div class="shell">
    {fact_grid(MANUFACTURING_FACTS[ctx.lang], 'wide')}
  </div>
</section>
<section class="section tint">
  <div class="shell mfg-flow">{''.join(sections)}</div>
</section>
<section class="section band band-photo">
  <div class="shell">
    <h2 class="section-title">{esc('See the numbers behind the claims' if ctx.lang == 'en' else '用数据支撑每一项承诺')}</h2>
    <p class="band-lede">{esc('Ask for a data sheet, a certificate of analysis or a sample reel — all three come from the same line the order will run on.' if ctx.lang == 'en' else '可以索取参数表、检测报告或试机卷——三者都来自您订单将要运行的那条产线。')}</p>
    {cta_band(ctx)}
  </div>
</section>
"""
    return document(ctx, title, description, body, jsonld=jsonld)


def render_selection(ctx):
    t = ctx.t
    ctx.current = f"{ctx.lang}/film-selection.html"
    ctx.nav_key = "products"
    s = SELECTION[ctx.lang]
    title = ("Film selection guide | BOPP vs BOPET vs CPP vs BOPA vs BOPS"
             if ctx.lang == "en" else "薄膜选型指南｜BOPP / BOPET / CPP / BOPA / BOPS 对比")
    description = site_render.clamp(s["lede"], 158)
    questions = "".join(
        f'<div class="q-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>' for q, a in s["questions"])
    jsonld = page_jsonld(
        ctx,
        [(t["home"], "/" + ctx.lang + "/"), (t["selection"], ctx.canonical())],
        [{"@context": "https://schema.org", "@type": "TechArticle",
          "headline": title, "url": site_seo.public_url(ctx.current),
          "description": description,
          "inLanguage": site_seo.LANG_CODE[ctx.lang],
          "author": {"@id": site_seo.SITE_ROOT + "/#organization"},
          "publisher": {"@id": site_seo.SITE_ROOT + "/#organization"},
          "about": ["BOPP film", "BOPET film", "CPP film", "BOPA film", "BOPS film"],
          "isPartOf": {"@id": site_seo.SITE_ROOT + "/#website"}}],
    )
    body = f"""
{page_head(ctx, [(t['home'], ctx.home()), (t['products'], ctx.page('products.html')), (t['selection'], '')], t['selection'], s['lede'], kicker=t['products'])}
<section class="section">
  <div class="shell">
    {compare_table(s['compare_head'], s['compare_rows'])}
  </div>
</section>
<section class="section tint">
  <div class="shell">
    {section_head(ctx, t['selection'], s['matrix_title'], '')}
    {matrix_table(s['matrix_head'], s['matrix_rows'], s['matrix_legend'])}
  </div>
</section>
<section class="section">
  <div class="shell">
    {section_head(ctx, t['selection'], s['questions_title'])}
    <div class="q-grid">{questions}</div>
    <p class="note">{esc(s['note'])}</p>
    <div class="section-foot">{cta_band(ctx)}</div>
  </div>
</section>
<section class="section tint">
  <div class="shell">
    {section_head(ctx, t['blog'], t['latest_posts'], t['latest_posts_sub'])}
    <div class="grid grid-3">{''.join(post_card(ctx, x) for x in ARTICLES[:3])}</div>
  </div>
</section>
"""
    return document(ctx, title, description, body, jsonld=jsonld)


def render_404(ctx):
    """Standalone 404 page with root-absolute links (it can be served at any depth)."""
    t = ctx.t
    ctx.current = f"{ctx.lang}/404.html"
    ctx.nav_key = ""
    body = f"""
<section class="page-head error-head">
  <div class="shell">
    <span class="eyebrow eyebrow-line">404</span>
    <h1>{esc(t['not_found_title'])}</h1>
    <p class="lede">{esc(t['not_found_body'])}</p>
  </div>
</section>
<section class="section">
  <div class="shell">
    <div class="link-cards">
      <a class="link-card" href="{ctx.page('products.html')}"><span class="link-card-k">01</span><strong>{esc(t['catalogue'])}</strong><span>{esc('173 references across six families.' if ctx.lang == 'en' else '六个产品族、173 个型号。')}</span></a>
      <a class="link-card" href="{ctx.page('blog.html')}"><span class="link-card-k">02</span><strong>{esc(t['blog'])}</strong><span>{esc('Technical articles on film performance.' if ctx.lang == 'en' else '关于薄膜性能的技术文章。')}</span></a>
      <a class="link-card" href="{ctx.page('contact.html')}"><span class="link-card-k">03</span><strong>{esc(t['contact'])}</strong><span>{esc('Ask the export desk directly.' if ctx.lang == 'en' else '直接联系外贸部门。')}</span></a>
    </div>
  </div>
</section>
"""
    return document(ctx, "Page not found (404) | Asia Pacific Industry Group" if ctx.lang == "en"
                    else "页面未找到 (404)｜亚太工业集团",
                    "The requested page could not be found. Browse the film catalogue or the technical blog."
                    if ctx.lang == "en" else "请求的页面不存在，可浏览产品目录或技术博客。",
                    body, robots="noindex, follow", alternates=False)


def render_gateway():
    """Root index: a real page for crawlers, a language choice for visitors."""
    facts = "".join(
        f'<li><span>{esc(n)}</span>{esc(l)}</li>' for n, l in KEY_FACTS["en"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Asia Pacific Industry Group — Blog Website | BOPP, BOPET &amp; CPP film manufacturer</title>
<meta name="description" content="The blog website of Asia Pacific Industry Group: BOPP, BOPET and CPP packaging and labelling films made in Hefei, China. Choose the English or Chinese site for the product catalogue, technical blog and export desk.">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{site_seo.SITE_ROOT}/en/">
<link rel="alternate" hreflang="en" href="{site_seo.SITE_ROOT}/en/">
<link rel="alternate" hreflang="zh-Hans" href="{site_seo.SITE_ROOT}/zh/">
<link rel="alternate" hreflang="x-default" href="{site_seo.SITE_ROOT}/en/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(site_seo.SITE_NAME)}">
<meta property="og:title" content="Asia Pacific Industry Group — Blog Website | BOPP, BOPET &amp; CPP film manufacturer">
<meta property="og:description" content="BOPP, BOPET and CPP films from Hefei, China. Product catalogue, technical blog and export desk in English and Chinese.">
<meta property="og:url" content="{site_seo.SITE_ROOT}/">
<meta property="og:image" content="{site_seo.OG_IMAGE}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#063b2f">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/inter-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css">
{site_seo.jsonld_script(site_seo.organization("en"), site_seo.website("en"))}
<script>
(function () {{
  // The English site is the default entry point for the bare domain. The
  // Chinese site stays reachable at /zh/ and through the language switcher;
  // a visitor only lands there again after picking it explicitly.
  var stored = null;
  try {{ stored = localStorage.getItem('apig_lang'); }} catch (e) {{}}
  location.replace(stored === 'zh' ? '/zh/' : '/en/');
}})();
</script>
</head>
<body class="gateway">
<main id="main" class="gateway-main">
  <div class="gateway-inner">
    <span class="brand-mark" aria-hidden="true">API</span>
    <p class="gateway-name">Asia Pacific Industry Group Co., Limited</p>
    <p class="gateway-site">Blog Website · 博客网站</p>
    <h1>BOPP, BOPET &amp; CPP films, made on our own lines in Hefei</h1>
    <p class="gateway-lede">Packaging and labelling films for converters in more than 80 countries. Choose a language to enter the catalogue, the technical blog and the export desk.</p>
    <div class="gateway-actions">
      <a class="btn btn-gold" href="/en/" onclick="try{{localStorage.setItem('apig_lang','en')}}catch(e){{}}">English site</a>
      <a class="btn btn-line" href="/zh/" onclick="try{{localStorage.setItem('apig_lang','zh')}}catch(e){{}}">中文网站</a>
    </div>
    <ul class="gateway-facts">{facts}</ul>
    <p class="gateway-contact">sales@boppfilmsales.com &middot; +86-551-64687285 &middot; No.3399 Luzhou Ave., Hefei, Anhui, China</p>
  </div>
</main>
</body>
</html>
"""


def write(path, content):
    full = os.path.join(HERE, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    # Repo stores generated pages with CRLF line endings (Windows origin);
    # keep that format so regenerations do not rewrite every file.
    with open(full, "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write(content)


def write_text(path, content):
    """Plain UTF-8 files (sitemap, robots) keep LF — they are not HTML pages."""
    full = os.path.join(HERE, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


def main():
    products, images = load_products()
    products = prepare_products(products, images)
    hub = hub_render.load()
    print("products ready:", len(products), "+ hub:", len(hub))
    total = 0
    # The language gateway at "/" canonicalises to /en/, so it is deliberately
    # not listed in the sitemap: only canonical URLs belong there.
    pages = []
    for lang in ("en", "zh"):
        ctx0 = Ctx(lang, 0)
        ctx1 = Ctx(lang, 1)
        write(f"{lang}/index.html", render_home(ctx0, products))
        write(f"{lang}/products.html", render_catalogue(ctx0, products, hub))
        write(f"{lang}/blog.html", render_blog_index(ctx0))
        write(f"{lang}/about.html", render_about(ctx0, products))
        write(f"{lang}/contact.html", render_contact(ctx0))
        write(f"{lang}/faq.html", render_faq(ctx0))
        write(f"{lang}/manufacturing.html", render_manufacturing(ctx0))
        write(f"{lang}/film-selection.html", render_selection(ctx0))
        for p in products:
            write(f"{lang}/products/{p['slug']}.html", render_product(ctx1, p, products))
        for h in hub:
            write(f"{lang}/products/{h['slug']}.html", hub_render.render_hub_product(ctx1, h, products))
        for a in ARTICLES:
            write(f"{lang}/blog/{a['slug']}.html", render_article(ctx1, a))
        # 404 pages use root-absolute paths
        write(f"{lang}/404.html", render_404(Ctx(lang, 0, absolute=True)))
        pages += [f"{lang}/index.html", f"{lang}/products.html", f"{lang}/blog.html",
                  f"{lang}/about.html", f"{lang}/contact.html", f"{lang}/faq.html",
                  f"{lang}/manufacturing.html", f"{lang}/film-selection.html"]
        pages += [f"{lang}/products/{p['slug']}.html" for p in hub]
        pages += [f"{lang}/products/{p['slug']}.html" for p in products]
        pages += [f"{lang}/blog/{a['slug']}.html" for a in ARTICLES]
        total += len(hub) + len(products) + len(ARTICLES) + 8
        print(f"  {lang}: {len(products)} products + {len(hub)} hub, {len(ARTICLES)} articles, 8 section pages")
    write("index.html", render_gateway())
    write("404.html", render_404(Ctx("en", 0, absolute=True)))

    # legacy URLs -> new locations
    lines = []
    for p in products:
        lines.append(f"/product-{p['id']}.html  /en/products/{p['slug']}  301")
        if p["slug"] != p["id"]:
            for lg in ("en", "zh"):
                lines.append(f"/{lg}/products/{p['id']}  /{lg}/products/{p['slug']}  301")
    for legacy in ("bopet", "bops", "heatseal", "lamination"):
        lines.append(f"/{legacy}.html  /en/products.html  301")
    lines.append("/product-*.html  /en/products.html  301")
    # 2026-12-19：#76 路径由 bopp-tobacco-matte 改为实际产品名，旧 hub 页 301 到新页
    for old_slug, new_slug in (
        ("bopp-tobacco-matte", "bopp-shrinkage-film-inserts-the-tear-tape"),
        # 2026-12-19：#313 旧拼写路径 -> 实际产品名路径
        ("both-side-acrlyic-coated-film-30microns", "both-side-acrylic-coated-bopp-film-30microns"),
    ):
        for lg in ("en", "zh"):
            lines.append(f"/{lg}/products/hub-{old_slug}  /{lg}/products/hub-{new_slug}  301")
            lines.append(f"/{lg}/products/hub-{old_slug}.html  /{lg}/products/hub-{new_slug}  301")
    write("_redirects", "\n".join(lines) + "\n")

    write_text("sitemap.xml", site_seo.sitemap_xml(pages))
    write_text("robots.txt", site_seo.ROBOTS)
    print("pages written:", total + 2)
    print("sitemap entries:", len(pages))


if __name__ == "__main__":
    main()
