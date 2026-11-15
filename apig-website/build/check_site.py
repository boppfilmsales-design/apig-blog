# -*- coding: utf-8 -*-
"""Pre-deploy sanity + SEO checks for the generated bilingual site.

Verifies:
  * every internal link and image reference resolves to a real file
  * the English tree contains no Chinese body copy (and vice versa)
  * the current company details appear on every page
  * no legacy placeholder text survived
  * exactly one <h1> per page, with a unique <title> and a meta description
  * every page carries canonical, Open Graph, Twitter and JSON-LD tags
  * JSON-LD blocks parse as JSON
  * sitemap.xml lists every public page and nothing that does not exist
  * robots.txt allows crawling and points at the sitemap

Run from the project root: python3 build/check_site.py [dist]
"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else HERE
LANGS = ("en", "zh")

SITE_ROOT = "https://blog.boppfilmsales.com"

COMPANY_MARKERS = {
    "en": ["No.3399 Luzhou Ave.", "+0086-551-64687285", "+0086-551-64683490",
           "sales@boppfilmsales.com", "admin@apigcl.com", "asiapacificsale",
           "840715367", "0086-18919654871", "18919659471", "www.apigcl.com",
           "Asia Pacific Industry Group Co., Limited"],
    "zh": ["3399", "64687285", "64683490", "sales@boppfilmsales.com",
           "admin@apigcl.com", "asiapacificsale", "840715367",
           "18919654871", "18919659471", "www.apigcl.com"],
}

CJK = re.compile(r"[\u4e00-\u9fa5]")
LATIN_WORD = re.compile(r"[A-Za-z]{4,}")
TITLE_RE = re.compile(r"<title>(.*?)</title>", re.S)
DESC_RE = re.compile(r'<meta name="description" content="(.*?)"', re.S)
CANON_RE = re.compile(r'<link rel="canonical" href="([^"]+)"')
LDJSON_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)

SKIP_SEO_FILES = {"404.html"}  # noindex pages: canonical/OG checks do not apply


def html_files(lang):
    base = os.path.join(ROOT, lang)
    out = []
    for root, _dirs, files in os.walk(base):
        for f in files:
            if f.endswith(".html"):
                out.append(os.path.join(root, f))
    return out


def public_path(path):
    rel = os.path.relpath(path, ROOT).replace("\\", "/")
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    if rel == "index.html":
        return "/"
    return "/" + rel[:-5] if rel.endswith(".html") else "/" + rel


def main():
    problems = []
    stats = {}
    titles = {}
    canonicals = {}
    seo_pages = 0
    ld_blocks = 0

    for lang in LANGS:
        files = html_files(lang)
        stats[lang] = {"pages": len(files), "broken_links": 0, "broken_images": 0,
                       "cjk_leak": 0, "missing_company": 0, "h1": 0, "seo": 0}
        for path in files:
            rel = os.path.relpath(path, ROOT).replace("\\", "/")
            src = open(path, encoding="utf-8").read()
            page_dir = os.path.dirname(path)
            name = os.path.basename(path)
            skip_seo = name in SKIP_SEO_FILES

            # --- links & images
            refs = []
            refs += [("a", l) for l in re.findall(r'<a[^>]+href="([^"]+)"', src)]
            refs += [("link", l) for l in re.findall(r'<link[^>]+href="([^"]+)"', src)]
            refs += [("img", l) for l in re.findall(r'<img[^>]+src="([^"]+)"', src)]
            refs += [("script", l) for l in re.findall(r'<script[^>]+src="([^"]+)"', src)]
            for kind, link in refs:
                if link.startswith(("http://", "https://", "mailto:", "tel:", "data:", "#", "//")):
                    continue
                target = link.split("#")[0].split("?")[0]
                if not target:
                    continue
                if "/" not in target and "." in target and not target.endswith(
                        (".html", ".css", ".js", ".jpg", ".jpeg", ".png", ".webp", ".svg", ".woff2")):
                    continue
                resolved = (os.path.normpath(os.path.join(ROOT, target.lstrip("/")))
                            if target.startswith("/") else
                            os.path.normpath(os.path.join(page_dir, target)))
                # Cloudflare Pages serves /x from x.html and /x/ from x/index.html
                candidates = [resolved, resolved + ".html",
                              os.path.join(resolved, "index.html")]
                if not any(os.path.exists(c) for c in candidates):
                    if kind == "img":
                        stats[lang]["broken_images"] += 1
                        problems.append(f"[{lang}] missing image  {rel} -> {link}")
                    else:
                        stats[lang]["broken_links"] += 1
                        problems.append(f"[{lang}] broken {kind:<6} {rel} -> {link}")

            # --- language purity (body copy only, not attributes/urls)
            body = re.sub(r"<head[\s\S]*?</head>", "", src, flags=re.I)
            body = re.sub(r"<script[\s\S]*?</script>", "", body, flags=re.I)
            body = re.sub(r"<style[\s\S]*?</style>", "", body, flags=re.I)
            body = re.sub(r'<span class="lang-switch"[^>]*>[\s\S]*?</span>', "", body, flags=re.I)
            text = re.sub(r"<[^>]+>", " ", body)
            text = re.sub(r"\s+", " ", text)
            if lang == "en":
                if CJK.findall(text):
                    stats[lang]["cjk_leak"] += 1
                    problems.append(f"[{lang}] Chinese text in English page {rel}")
            else:
                runs = re.findall(r"(?:[A-Za-z][A-Za-z'\-]*\s+){5,}[A-Za-z][A-Za-z'\-]*", text)
                if runs:
                    stats[lang]["cjk_leak"] += 1
                    problems.append(f"[{lang}] English sentence in Chinese page {rel}: "
                                    f"{' '.join(runs[0].split())[:80]}")

            # --- company details
            for marker in COMPANY_MARKERS[lang]:
                if marker not in src:
                    stats[lang]["missing_company"] += 1
                    problems.append(f"[{lang}] missing company marker '{marker}' in {rel}")
                    break

            # --- legacy leftovers
            for bad_text in ("Asia Pacific International Co", "International Co., Limited",
                             "Anhui Eastern Communication", "trading company"):
                if bad_text in src:
                    problems.append(f"[{lang}] legacy/forbidden text in {rel}: {bad_text}")
                    break

            # --- exactly one h1
            h1_count = len(re.findall(r"<h1[\s>]", src))
            if h1_count != 1:
                stats[lang]["h1"] += 1
                problems.append(f"[{lang}] {h1_count} <h1> tags in {rel}")

            if skip_seo:
                continue

            # --- title / description uniqueness
            m_title = TITLE_RE.search(src)
            title = m_title.group(1).strip() if m_title else ""
            if not title:
                problems.append(f"[{lang}] empty <title> in {rel}")
            elif title in titles:
                problems.append(f"[{lang}] duplicate title in {rel} (also {titles[title]})")
            else:
                titles[title] = rel
            m_desc = DESC_RE.search(src)
            desc = m_desc.group(1).strip() if m_desc else ""
            if not desc:
                problems.append(f"[{lang}] missing meta description in {rel}")
            elif len(desc) > 175:
                problems.append(f"[{lang}] meta description {len(desc)} chars in {rel}")

            # --- canonical / OG / Twitter / JSON-LD
            m_canon = CANON_RE.search(src)
            canon = m_canon.group(1) if m_canon else ""
            expected = SITE_ROOT + public_path(path)
            if not canon:
                problems.append(f"[{lang}] missing canonical in {rel}")
            elif canon != expected:
                problems.append(f"[{lang}] canonical mismatch in {rel}: {canon} != {expected}")
            elif canon in canonicals:
                problems.append(f"[{lang}] duplicate canonical in {rel} (also {canonicals[canon]})")
            else:
                canonicals[canon] = rel
            for tag in ('property="og:title"', 'property="og:description"', 'property="og:url"',
                        'property="og:image"', 'property="og:type"',
                        'name="twitter:card"', 'name="twitter:title"', 'name="twitter:image"'):
                if tag not in src:
                    problems.append(f"[{lang}] missing {tag} in {rel}")
            blocks = LDJSON_RE.findall(src)
            if not blocks:
                problems.append(f"[{lang}] no JSON-LD in {rel}")
            for block in blocks:
                ld_blocks += 1
                try:
                    data = json.loads(block)
                except Exception as exc:  # noqa: BLE001
                    problems.append(f"[{lang}] invalid JSON-LD in {rel}: {exc}")
                    continue
                if not data.get("@context"):
                    problems.append(f"[{lang}] JSON-LD without @context in {rel}")
            stats[lang]["seo"] += 1
            seo_pages += 1

    # ------------------------------------------------------------ sitemap
    sm_path = os.path.join(ROOT, "sitemap.xml")
    robots_path = os.path.join(ROOT, "robots.txt")
    sitemap_urls = set()
    if not os.path.exists(sm_path):
        problems.append("missing sitemap.xml")
    else:
        xml = open(sm_path, encoding="utf-8").read()
        locs = re.findall(r"<loc>(.*?)</loc>", xml)
        sitemap_urls = set(locs)
        if not xml.startswith('<?xml version="1.0" encoding="UTF-8"?>'):
            problems.append("sitemap.xml has no XML declaration")
        if 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"' not in xml:
            problems.append("sitemap.xml has no sitemap namespace")
        if "xhtml:link" not in xml:
            problems.append("sitemap.xml has no hreflang alternates")
        # every URL must map to a real file
        for loc in locs:
            if not loc.startswith(SITE_ROOT):
                problems.append(f"sitemap URL outside the site root: {loc}")
                continue
            rel = loc[len(SITE_ROOT):]
            target = rel.strip("/")
            candidates = [os.path.join(ROOT, target),
                          os.path.join(ROOT, target + ".html"),
                          os.path.join(ROOT, target, "index.html")]
            if target in ("", "/"):
                candidates.append(os.path.join(ROOT, "index.html"))
            if not any(c and os.path.exists(c) and os.path.isfile(c) for c in candidates):
                problems.append(f"sitemap URL has no file: {loc}")
        if len(locs) != len(set(locs)):
            problems.append("sitemap.xml contains duplicate URLs")
        # every public page must be listed
        for lang in LANGS:
            for path in html_files(lang):
                rel = os.path.relpath(path, ROOT).replace("\\", "/")
                if os.path.basename(path) in SKIP_SEO_FILES:
                    continue
                url = SITE_ROOT + public_path(path)
                if url not in sitemap_urls:
                    problems.append(f"page missing from sitemap: {url}")

    if not os.path.exists(robots_path):
        problems.append("missing robots.txt")
    else:
        robots = open(robots_path, encoding="utf-8").read()
        if "Disallow: /\n" in robots.replace("\r\n", "\n") and "Allow: /\n" not in robots.replace("\r\n", "\n"):
            problems.append("robots.txt disallows everything")
        if f"Sitemap: {SITE_ROOT}/sitemap.xml" not in robots:
            problems.append("robots.txt does not point at the sitemap")

    # ---------------------------------------------------------------- report
    print("=" * 76)
    print(f"site root: {ROOT}")
    for lang in LANGS:
        s = stats[lang]
        print(f"{lang.upper():>3}  pages={s['pages']:<4} broken_links={s['broken_links']:<3} "
              f"broken_images={s['broken_images']:<3} lang_leak={s['cjk_leak']:<3} "
              f"company_miss={s['missing_company']:<3} bad_h1={s['h1']:<3} seo_checked={s['seo']}")
    print(f"sitemap urls={len(sitemap_urls)}  json-ld blocks={ld_blocks}  "
          f"unique titles={len(titles)}  unique canonicals={len(canonicals)}")
    print("=" * 76)
    if problems:
        print(f"{len(problems)} issue(s):")
        for p in problems[:80]:
            print("  -", p)
        if len(problems) > 80:
            print(f"  ... and {len(problems) - 80} more")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
