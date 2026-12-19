# -*- coding: utf-8 -*-
"""Pull APIG hub products and build the blog's product-page inputs.

    python3 build/sync_hub.py                    # fetch, download, watermark, stamp
    python3 build/sync_hub.py --offline          # rebuild from cached downloads
    python3 build/sync_hub.py --watermark FILE   # use another watermark config
    python3 build/sync_hub.py --watermark-url https://www.boppfilmsales.com/api/sync/hub-watermark

Writes:
    build/hub_products.json                  what generate_site.py renders
    assets/img/hub/<slug>/NN.jpg             APIG-watermarked photos
    assets/docs/hub/<slug>/NN-<name>.pdf     APIG letterhead + watermark PDFs

2026-12-13 (all published products, not just the first):
  * every package in `/api/hub/export?brand=apig` is turned into a page — the
    export already lists only products published to an APIG site;
  * the blog category comes from the package itself
    (`pkg.category["apig-blog"].cat`), mapped onto this site's catalogue
    categories; an unknown key falls back to the package's `familyCode`, then
    to `bopp-film`;
  * model / gauge comes from `pkg.subtitle`, and the search text is assembled
    from that product's own titles, category, sections, keywords and specs —
    nothing is written for one particular product any more;
  * a package that carries no APIG PDF is reported and skipped instead of
    aborting the whole build.

2026-12-09 (multi-PDF / 14 % sparse watermark):
  * documents come from the package's ordered `pdfs.apig` array — her order,
    her original file names — with `pdf` / s09 links only as a fallback;
  * the first document is marked `primary` (the page's main PDF button);
  * photos are the APIG main site's already-branded files for this hub product,
    so all three APIG sites show one and the same 14 % sparse watermark; if the
    main site has not produced them, the photo is baked here with the same
    configuration instead of a second, denser one;
  * watermark opacity/density come from `apig-watermark.json` (mirror of the
    main site's D1 `hub_brand_watermark`), never from constants in this file.

Old catalogue data (build/products_raw.json, assets/img/<legacy>) is never
touched: this is an additive channel, keyed by the hub package itself.
"""

import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import hub_sync_lib as hub  # noqa: E402
from site_data import CATEGORIES  # noqa: E402

CACHE = os.path.join(HERE, ".hub-cache")
OUT_JSON = os.path.join(HERE, "hub_products.json")

# The APIG main site holds the branded copy of every published hub product:
# `uploads/products/hub-<id>/NN.*` is served through hubStampedKey(), i.e. the
# 14 % sparse watermark the user approved on 2026-12-08. Reusing it keeps this
# site's photos identical to the main site's, batch for batch.
MAIN = "https://www.boppfilmsales.com"
BRANDED_IMAGE_URL = MAIN + "/api/media/uploads/products/hub-%d/%02d.%s"

# 站内分类：slug -> (slug, en, zh)，与 products.html 的筛选条同源。
SITE_CATS = {}
for _legacy_sort, _entry in CATEGORIES.items():
    SITE_CATS.setdefault(_entry["slug"], (_entry["slug"], _entry["en"], _entry["zh"]))

# `familyCode` -> 兜底分类（包内 `category["apig-blog"]` 缺失或没见过的键时用）。
FAMILY_CAT = {
    "BOPP": "bopp-film",
    "BOPET": "bopet-film",
    "CPP": "bopa-bops-cpp",
    "BOPA": "bopa-bops-cpp",
    "BOPS": "bopa-bops-cpp",
    "POF": "pof-pvc-pe",
    "PE": "pof-pvc-pe",
    "PVC": "pof-pvc-pe",
    "TAPE": "tape-jumbo",
    "PAPER": "paper-inkjet",
    "LABEL": "ttr-labels",
    "COATING": "coating-film",
    "MACHINE": "equipment",
}
DEFAULT_CAT = "bopp-film"


def arg_value(flag):
    if flag in sys.argv:
        index = sys.argv.index(flag)
        if index + 1 < len(sys.argv):
            return sys.argv[index + 1]
    return None


def category_for(pkg):
    """The package's blog category, mapped onto this site's catalogue.

    `pkg.category["apig-blog"]["cat"]` is what she picked in the hub for this
    blog; an unknown value is not guessed at — it falls back to the product's
    own family (BOPP / BOPET / …) so the card never lands in a wrong family.
    """
    picked = ((pkg.get("category") or {}).get("apig-blog") or {}).get("cat") or ""
    slug = str(picked).strip()
    if slug in SITE_CATS:
        return SITE_CATS[slug]
    fallback = FAMILY_CAT.get((pkg.get("familyCode") or "").upper(), DEFAULT_CAT)
    if slug:
        print("  category %r not on this site — using %s" % (slug, fallback))
    return SITE_CATS[fallback]


def branded_image(hub_id, index):
    """The main site's APIG-watermarked photo for this hub product, if present."""
    for ext in ("png", "jpg", "webp"):
        url = BRANDED_IMAGE_URL % (hub_id, index, ext)
        try:
            raw = hub.http_get(url, timeout=45)
        except Exception:                        # noqa: BLE001 - 404 -> next ext
            continue
        if raw[:2] == b"\xff\xd8":               # already a JPEG: keep the bytes
            from PIL import Image
            import io
            size = Image.open(io.BytesIO(raw)).size
            return raw, size
        try:
            jpeg, size = hub.reencode_jpeg(raw)
            return jpeg, size
        except Exception:                        # noqa: BLE001
            continue
    return None


def model_text(pkg, lang):
    """The gauge/model line printed under the name: the package's own subtitle.

    Only the unit is tidied ("18-35microns" -> "18-35 µm"); the number she
    typed in the hub is never changed.
    """
    subtitle = (pkg.get("subtitle") or {}).get(lang) or (pkg.get("subtitle") or {}).get("en") or ""
    text = str(subtitle).strip()
    if text:
        text = re.sub(r"\s*microns?\b", " µm", text, flags=re.I).strip()
        return text
    return str(pkg.get("familyCode") or "").strip()


def search_text(pkg, cat, specs):
    """Everything a visitor may type to find this product, from its own data."""
    parts = [
        (pkg.get("title") or {}).get("en", ""),
        (pkg.get("title") or {}).get("zh", ""),
        (pkg.get("subtitle") or {}).get("en", ""),
        (pkg.get("subtitle") or {}).get("zh", ""),
        cat[1], cat[2],
        str(pkg.get("familyCode") or ""),
        str(pkg.get("hubId") or ""),
        " ".join(str(k) for k in (pkg.get("keywords") or [])),
    ]
    for lang in ("en", "zh"):
        for key in ("titleEn", "titleZh", "descEn", "descZh"):
            parts.append(str((pkg.get("seo") or {}).get(key) or ""))
        for _block in (pkg.get("sections") or {}).values():
            body = (_block or {}).get(lang) or {}
            parts.append(hub.plain_summary(body.get("html") or "", 400))
    for lang_rows in specs.values():
        for row in lang_rows:
            parts.extend([str(row[0]), str(row[1])])
    text = " ".join(part for part in parts if part)
    return re.sub(r"\s+", " ", text).strip().lower()


def build_product(pkg, wm, img_params, pdf_params):
    """One package -> one entry of build/hub_products.json (and its files)."""
    slug = pkg["slug"]
    hub_id = int(pkg.get("hubId") or 0)
    cat = category_for(pkg)
    img_dir = os.path.join(ROOT, "assets", "img", "hub", slug)
    doc_dir = os.path.join(ROOT, "assets", "docs", "hub", slug)
    os.makedirs(img_dir, exist_ok=True)
    os.makedirs(doc_dir, exist_ok=True)
    for stale in os.listdir(doc_dir):      # rebuild the folder from her current list
        if stale.lower().endswith(".pdf"):
            os.remove(os.path.join(doc_dir, stale))

    # ---- photos: the main site's branded file, else bake with the same config
    images = []
    for index, image in enumerate(pkg.get("images") or []):
        name = "%02d.jpg" % index
        branded = branded_image(hub_id, index)
        if branded:
            jpeg, size = branded
            source = "main-site"
        else:
            raw_path = os.path.join(CACHE, "img-%s-%02d.src" % (slug, index))
            if not os.path.exists(raw_path):
                with open(raw_path, "wb") as fh:
                    fh.write(hub.http_get(hub.media_url(image["url"])))
            jpeg, size = hub.bake_image(open(raw_path, "rb").read(), wm=img_params)
            source = "baked-here"
        with open(os.path.join(img_dir, name), "wb") as fh:
            fh.write(jpeg)
        images.append({"file": "img/hub/%s/%s" % (slug, name), "w": size[0],
                       "h": size[1], "role": image.get("role", "gallery"),
                       "watermark_source": source})
        print("  image %s %dx%d (%s)" % (name, size[0], size[1], source))

    # ---- documents: her ordered list, original file names kept
    items = hub.product_pdf_items(pkg, "apig")
    docs = []
    doc_map = {}
    used_names = set()
    for item in items:
        src_name = item["srcName"] or item["fileName"]
        local_name = hub.doc_slug(item["fileName"])
        third_party = bool(re.search(r"tuv|certificate|saber", local_name, re.I))
        src_path = os.path.join(CACHE, "doc-%s" % hub.doc_slug(src_name))
        if not os.path.exists(src_path):
            with open(src_path, "wb") as fh:
                fh.write(hub.http_get(hub.media_url(item["url"])))
        out_name = hub.safe_file_name(item["fileName"])
        stem, ext = os.path.splitext(out_name)
        bump = 1
        while out_name.lower() in used_names:
            bump += 1
            out_name = "%s-%d%s" % (stem, bump, ext)
        used_names.add(out_name.lower())
        out_path = os.path.join(doc_dir, out_name)
        pages = hub.stamp_pdf(src_path, out_path, pkg["title"]["en"], item["label"],
                              wm=pdf_params)
        local = "docs/hub/%s/%s" % (slug, out_name)
        for key in (src_name, item["fileName"], item["label"]):
            if key:
                doc_map[hub.doc_key(key)] = local
        docs.append({"file": local, "label": item["label"],
                     "fileName": item["fileName"], "order": item["order"],
                     "primary": item["primary"], "pages": pages,
                     "third_party": third_party,
                     "bytes": os.path.getsize(out_path)})
        print("  pdf %s (%d pages, %d KB)" % (out_name, pages,
                                              os.path.getsize(out_path) // 1024))

    # ---- copy: sections with local document links and local body pictures
    body_map = hub.body_image_map(pkg, img_dir, "img/hub/%s" % slug)
    sections = {}
    for key, langs in (pkg.get("sections") or {}).items():
        sections[key] = {}
        for lang, body in langs.items():
            title = body.get("title", "")
            sections[key][lang] = {
                "title": title,
                "html": hub.sanitise_section(
                    hub.trim_section(key, title, body.get("html", "")), doc_map, body_map),
            }

    specs = {lang: [[row[0], row[1]] for row in rows]
             for lang, rows in (pkg.get("specs") or {}).items() if rows}

    summary_en = hub.plain_summary(
        (pkg["sections"].get("s01", {}).get("en") or {}).get("html") or
        pkg.get("seo", {}).get("descEn") or "", 200)
    summary_zh = hub.plain_summary(
        (pkg["sections"].get("s01", {}).get("zh") or {}).get("html") or
        pkg.get("seo", {}).get("descZh") or "", 150)
    published = str((pkg.get("provenance") or {}).get("publishedAt") or "")[:10] \
        or datetime.date.today().isoformat()
    product = {
        "id": "HUB-%s" % pkg["hubId"],
        "hubId": pkg["hubId"],
        "slug": "hub-" + slug,
        "revision": pkg["revision"],
        "hash": pkg["hash"],
        "familyCode": pkg.get("familyCode", "BOPP"),
        "name_en": pkg["title"]["en"],
        "name_zh": pkg["title"]["zh"],
        "subtitle": pkg.get("subtitle", {}),
        "cat_slug": cat[0],
        "cat_name": cat[1],
        "cat_name_zh": cat[2],
        "summary_en": summary_en,
        "summary_zh": summary_zh,
        "model_en": model_text(pkg, "en"),
        "model_zh": model_text(pkg, "zh"),
        "image_main": images[0]["file"] if images else "",
        "image_stems": [img["file"] for img in images],
        "images": images,
        "specs": specs,
        "sections": sections,
        "docs": docs,
        "primary_doc": docs[0]["file"] if docs else "",
        "primary_doc_name": docs[0]["label"] if docs else "",
        "watermark": wm,
        "video": pkg.get("video") or {},
        "seo": pkg.get("seo", {}),
        "published": published,
        "search_text": search_text(pkg, cat, specs),
    }
    print("  -> %s [%s] %s (%d docs, %d images)"
          % (product["slug"], cat[0], published, len(docs), len(images)))
    return product


def main():
    offline = "--offline" in sys.argv
    if offline and os.path.exists(os.path.join(CACHE, "export.json")):
        data = json.load(open(os.path.join(CACHE, "export.json"), encoding="utf-8"))
    else:
        data = hub.fetch_export()
        os.makedirs(CACHE, exist_ok=True)
        json.dump(data, open(os.path.join(CACHE, "export.json"), "w", encoding="utf-8"),
                  ensure_ascii=False)

    wm = hub.load_watermark(path=arg_value("--watermark"),
                            url=arg_value("--watermark-url"),
                            secret=os.environ.get("HUB_SYNC_SECRET"))
    img_params = hub.image_watermark_params(wm)
    pdf_params = hub.pdf_watermark_params(wm)
    print("  image watermark %.0f%% density %.2f · pdf density %.2f"
          % (img_params["opacity"] * 100, wm["imageDensity"], wm["pdfDensity"]))

    os.makedirs(CACHE, exist_ok=True)
    products, skipped = [], []
    for pkg in data["products"]:
        print("product %s (%s)" % (pkg["slug"], pkg.get("hubId")))
        # 2026-12-19：没有 APIG PDF 的包（如 #315 PE 泡棉胶带）不再跳过——页面
        # 模板对 0 份文档有兜底（hub_render._documents 返回空串），产品照常上架。
        if not hub.product_pdf_items(pkg, "apig"):
            print("  note: package carries no PDF for APIG — building the page without the documents section")
        try:
            products.append(build_product(pkg, wm, img_params, pdf_params))
        except Exception as exc:                 # noqa: BLE001 - one bad package only
            print("  WARNING: %s failed (%s) — skipped" % (pkg["slug"], exc),
                  file=sys.stderr)
            skipped.append(pkg["slug"])

    if not products:
        raise SystemExit("no product could be built from the export")

    payload = {
        "schema": "apig.hub.blog/1",
        "source": hub.EXPORT_URL,
        "generatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "count": len(products),
        "skipped": skipped,
        "products": products,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
    print("wrote %s (%d products, %d skipped)"
          % (OUT_JSON, len(products), len(skipped)))


if __name__ == "__main__":
    main()
