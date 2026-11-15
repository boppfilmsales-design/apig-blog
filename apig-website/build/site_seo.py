# -*- coding: utf-8 -*-
"""SEO plumbing for the bilingual APIG site.

Everything that search engines and social networks read lives here: the
canonical URL mapping (Cloudflare Pages strips ``.html`` and redirects an
``index.html`` to its folder, so the canonical form is the extensionless
one), the ``<head>`` block, the JSON-LD graph and the sitemap/robots files.

Keeping the URL rules in one place means a page, its canonical, its
hreflang alternates, its JSON-LD ``@id`` and its sitemap entry can never
drift apart.
"""
import json
import os

SITE_ROOT = "https://blog.boppfilmsales.com"
SITE_NAME = "Asia Pacific Industry Group Co., Limited"
SITE_UPDATED = "2026-11-15"
OG_IMAGE = SITE_ROOT + "/assets/img/og-cover.png"
OG_IMAGE_W = 1200
OG_IMAGE_H = 630
LOGO_URL = SITE_ROOT + "/assets/img/icon-512.png"
LOCALE = {"en": "en_US", "zh": "zh_CN"}
LANG_CODE = {"en": "en", "zh": "zh-Hans"}
LANG_DIR = {"en": "en", "zh": "zh"}


# --------------------------------------------------------------------- urls ---
def public_path(current):
    """File path relative to the site root -> public URL path.

    ``en/index.html``   -> ``/en/``
    ``en/products.html``-> ``/en/products``
    ``en/products/1.html`` -> ``/en/products/1``
    """
    if not current or current == "index.html":
        return "/"
    path = current.replace("\\", "/")
    if path.endswith("/index.html"):
        return "/" + path[: -len("index.html")]
    if path.endswith(".html"):
        path = path[:-5]
    return "/" + path


def public_url(current):
    return SITE_ROOT + public_path(current)


def other_lang(current, lang):
    """Same page in the other language, as a public path."""
    path = current.replace("\\", "/")
    if path in ("", "index.html", "404.html"):
        return f"/{lang}/"
    head, _, tail = path.partition("/")
    if head in ("en", "zh"):
        return public_path(f"{lang}/{tail}")
    return f"/{lang}/"


def absolute_asset(rel):
    return SITE_ROOT + "/assets/" + rel.lstrip("/")


# --------------------------------------------------------------------- json ---
def jsonld_script(*blocks):
    """Serialise JSON-LD blocks, escaping the sequence that would close the tag."""
    parts = []
    for block in blocks:
        if not block:
            continue
        raw = json.dumps(block, ensure_ascii=False, separators=(",", ":"))
        parts.append(raw.replace("</", "<\\/"))
    if not parts:
        return ""
    return "\n".join(
        f'<script type="application/ld+json">{p}</script>' for p in parts
    )


def organization(lang):
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": SITE_ROOT + "/#organization",
        "name": SITE_NAME,
        "alternateName": "APIG" if lang == "en" else "亚太工业集团",
        "url": "https://www.apigcl.com",
        "logo": {"@type": "ImageObject", "url": LOGO_URL, "width": 512, "height": 512},
        "image": OG_IMAGE,
        "description": (
            "Manufacturer of BOPP, BOPET and CPP packaging and labelling films based in Hefei, "
            "Anhui, China, supplying converters and brand owners in more than 80 countries."
            if lang == "en"
            else "位于中国安徽合肥的 BOPP、BOPET 与 CPP 包装及标签薄膜制造企业，产品供应 80 多个国家的转换商与品牌商。"
        ),
        "email": "sales@boppfilmsales.com",
        "telephone": "+86-551-64687285",
        "faxNumber": "+86-551-64683490",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "No.3399 Luzhou Ave., Baohe Industrial District",
            "addressLocality": "Hefei",
            "addressRegion": "Anhui",
            "postalCode": "230051",
            "addressCountry": "CN",
        },
        "contactPoint": [
            {
                "@type": "ContactPoint",
                "contactType": "sales",
                "telephone": "+86-18919654871",
                "email": "sales@boppfilmsales.com",
                "availableLanguage": ["en", "zh"],
                "areaServed": "Worldwide",
            }
        ],
        "sameAs": ["https://www.apigcl.com", "https://www.boppfilmsales.com"],
    }


def website(lang):
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": SITE_ROOT + "/#website",
        "url": SITE_ROOT + "/",
        "name": SITE_NAME,
        "inLanguage": ["en", LANG_CODE["zh"]],
        "publisher": {"@id": SITE_ROOT + "/#organization"},
    }


def breadcrumbs(lang, trail):
    """trail: [(label, public path or None for the current page)]"""
    items = []
    for i, (label, path) in enumerate(trail, 1):
        item = {"@type": "ListItem", "position": i, "name": label}
        if path:
            item["item"] = SITE_ROOT + path if path.startswith("/") else path
        items.append(item)
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": items,
    }


def product(lang, current, name, description, cat_name, pid, model, image, specs):
    node = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": name,
        "sku": str(pid),
        "productID": str(pid),
        "url": public_url(current),
        "description": description,
        "category": cat_name,
        "brand": {"@type": "Brand", "name": "Asia Pacific Industry Group" if lang == "en" else "亚太工业集团"},
        "manufacturer": {"@id": SITE_ROOT + "/#organization"},
        "image": image or OG_IMAGE,
    }
    if model:
        node["model"] = model
    props = []
    for k, v in specs[:6]:
        if not k or not v:
            continue
        props.append({"@type": "PropertyValue", "name": str(k), "value": str(v)[:180]})
    if props:
        node["additionalProperty"] = props
    return node


def article(lang, current, title, description, date, section, minutes, body_words, image=None):
    return {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "@id": public_url(current) + "#article",
        "headline": title[:110],
        "description": description,
        "datePublished": date,
        "dateModified": date,
        "inLanguage": LANG_CODE[lang],
        "articleSection": section,
        "wordCount": body_words,
        "timeRequired": f"PT{max(1, minutes)}M",
        "image": image or OG_IMAGE,
        "author": {"@type": "Organization", "name": SITE_NAME, "url": SITE_ROOT + "/"},
        "publisher": {"@id": SITE_ROOT + "/#organization"},
        "mainEntityOfPage": {"@type": "WebPage", "@id": public_url(current)},
        "isPartOf": {"@id": SITE_ROOT + "/#website"},
    }


def faq(lang, questions):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "inLanguage": LANG_CODE[lang],
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in questions
        ],
    }


def item_list(lang, entries, name):
    """entries: [(title, public path, image)]"""
    return {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": name,
        "numberOfItems": len(entries),
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i,
                "url": SITE_ROOT + path,
                "name": title,
            }
            for i, (title, path, _img) in enumerate(entries, 1)
        ],
    }


# --------------------------------------------------------------------- head ---
def head(ctx, title, description, canonical, og_type="website", og_image=None,
         robots=None, extra_head="", jsonld="", published=None, alternates=True,
         og_w=None, og_h=None):
    lang = ctx.lang
    desc = description.strip()
    canon = canonical if canonical.startswith("http") else SITE_ROOT + canonical
    img = og_image or OG_IMAGE
    head_lines = [
        f'<title>{title}</title>',
        f'<meta name="description" content="{ctx.esc(desc)}">',
        f'<meta name="robots" content="{robots or "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1"}">',
        f'<link rel="canonical" href="{canon}">',
    ]
    if alternates:
        head_lines += [
            f'<link rel="alternate" hreflang="{LANG_CODE["en"]}" href="{SITE_ROOT}{other_lang(ctx.current, "en")}">',
            f'<link rel="alternate" hreflang="{LANG_CODE["zh"]}" href="{SITE_ROOT}{other_lang(ctx.current, "zh")}">',
            f'<link rel="alternate" hreflang="x-default" href="{SITE_ROOT}{other_lang(ctx.current, "en")}">',
        ]
    head_lines += [
        f'<meta property="og:type" content="{og_type}">',
        f'<meta property="og:site_name" content="{ctx.esc(SITE_NAME)}">',
        f'<meta property="og:title" content="{ctx.esc(title)}">',
        f'<meta property="og:description" content="{ctx.esc(desc)}">',
        f'<meta property="og:url" content="{canon}">',
        f'<meta property="og:image" content="{img}">',
        f'<meta property="og:image:width" content="{og_w or OG_IMAGE_W}">',
        f'<meta property="og:image:height" content="{og_h or OG_IMAGE_H}">',
        f'<meta property="og:image:alt" content="{ctx.esc(title)}">',
        f'<meta property="og:locale" content="{LOCALE[lang]}">',
        f'<meta property="og:locale:alternate" content="{LOCALE["zh" if lang == "en" else "en"]}">',
    ]
    if og_type == "article" and published:
        head_lines.append(f'<meta property="article:published_time" content="{published}">')
        head_lines.append(f'<meta property="article:section" content="{ctx.esc(title)}">')
    head_lines += [
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{ctx.esc(title)}">',
        f'<meta name="twitter:description" content="{ctx.esc(desc)}">',
        f'<meta name="twitter:image" content="{img}">',
        '<meta name="theme-color" content="#063b2f">',
        f'<link rel="icon" href="{ctx.asset("img/favicon.svg")}" type="image/svg+xml">',
        f'<link rel="icon" href="{ctx.asset("img/favicon-32.png")}" sizes="32x32" type="image/png">',
        f'<link rel="apple-touch-icon" href="{ctx.asset("img/apple-touch-icon.png")}">',
        f'<link rel="preload" href="{ctx.asset("fonts/inter-400.woff2")}" as="font" type="font/woff2" crossorigin>',
        f'<link rel="preload" href="{ctx.asset("fonts/inter-700.woff2")}" as="font" type="font/woff2" crossorigin>',
        f'<link rel="stylesheet" href="{ctx.asset("css/site.css")}">',
    ]
    if extra_head:
        head_lines.append(extra_head.strip())
    if jsonld:
        head_lines.append(jsonld)
    return "\n".join(head_lines)


# ------------------------------------------------------------------ sitemap ---
def _xml_escape(text):
    return (text.replace("&", "&amp;").replace("<", "&lt;")
                .replace(">", "&gt;").replace('"', "&quot;"))


def sitemap_xml(pages, root=""):
    """pages: list of file paths relative to the site root (en/..., zh/...)."""
    seen = set()
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    ordered = []
    for page in pages:
        path = public_path(page)
        if path in seen:
            continue
        seen.add(path)
        ordered.append((page, path))
    # priority and changefreq per page kind
    for page, path in ordered:
        loc = SITE_ROOT + path
        if path == "/":
            pri, freq = "1.0", "weekly"
        elif path.count("/") == 2 and path.endswith("/"):
            pri, freq = "0.9", "weekly"
        elif path.endswith(("/products", "/blog", "/contact", "/about", "/faq",
                            "/manufacturing", "/film-selection")):
            pri, freq = "0.8", "monthly"
        elif "/products/" in path:
            pri, freq = "0.7", "monthly"
        elif "/blog/" in path:
            pri, freq = "0.6", "monthly"
        else:
            pri, freq = "0.5", "monthly"
        out.append("  <url>")
        out.append(f"    <loc>{_xml_escape(loc)}</loc>")
        if path != "/":
            en_path = other_lang(page, "en")
            zh_path = other_lang(page, "zh")
            out.append(f'    <xhtml:link rel="alternate" hreflang="en" href="{_xml_escape(SITE_ROOT + en_path)}"/>')
            out.append(f'    <xhtml:link rel="alternate" hreflang="zh-Hans" href="{_xml_escape(SITE_ROOT + zh_path)}"/>')
            out.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{_xml_escape(SITE_ROOT + en_path)}"/>')
        out.append(f"    <lastmod>{SITE_UPDATED}</lastmod>")
        out.append(f"    <changefreq>{freq}</changefreq>")
        out.append(f"    <priority>{pri}</priority>")
        out.append("  </url>")
    out.append("</urlset>")
    return "\n".join(out) + "\n"


ROBOTS = f"""# robots.txt for {SITE_ROOT.replace('https://', '')}
# Bilingual BOPP / BOPET / CPP film catalogue and technical blog.

User-agent: *
Allow: /
Disallow: /build/

# Google, Bing and the other major engines are welcome to crawl everything.
User-agent: Googlebot
Allow: /

User-agent: Googlebot-Image
Allow: /

User-agent: Bingbot
Allow: /

User-agent: Baiduspider
Allow: /

User-agent: YandexBot
Allow: /

User-agent: DuckDuckBot
Allow: /

Sitemap: {SITE_ROOT}/sitemap.xml
"""


def write_seo_files(out_dir, pages):
    """Write sitemap.xml and robots.txt next to the generated pages."""
    with open(os.path.join(out_dir, "sitemap.xml"), "w", encoding="utf-8", newline="\n"
              if os.name != "nt" else None) as fh:
        fh.write(sitemap_xml(pages))
    with open(os.path.join(out_dir, "robots.txt"), "w", encoding="utf-8", newline="\n"
              if os.name != "nt" else None) as fh:
        fh.write(ROBOTS)
