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

CACHE = os.path.join(HERE, ".hub-cache")
OUT_JSON = os.path.join(HERE, "hub_products.json")

# The APIG main site holds the branded copy of every published hub product:
# `uploads/products/hub-<id>/NN.*` is served through hubStampedKey(), i.e. the
# 14 % sparse watermark the user approved on 2026-12-08. Reusing it keeps this
# site's photos identical to the main site's, batch for batch.
MAIN = "https://www.boppfilmsales.com"
BRANDED_IMAGE_URL = MAIN + "/api/media/uploads/products/hub-%d/%02d.%s"

CAT = {
    "slug": "thermal-lamination",
    "en": "Thermal Laminating Film",
    "zh": "热复合膜",
}


def arg_value(flag):
    if flag in sys.argv:
        index = sys.argv.index(flag)
        if index + 1 < len(sys.argv):
            return sys.argv[index + 1]
    return None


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

    pkg = data["products"][0]
    slug = pkg["slug"]
    hub_id = int(pkg.get("hubId") or 0)
    img_dir = os.path.join(ROOT, "assets", "img", "hub", slug)
    doc_dir = os.path.join(ROOT, "assets", "docs", "hub", slug)
    os.makedirs(img_dir, exist_ok=True)
    os.makedirs(doc_dir, exist_ok=True)
    for stale in os.listdir(doc_dir):      # rebuild the folder from her current list
        if stale.lower().endswith(".pdf"):
            os.remove(os.path.join(doc_dir, stale))

    # ---- photos: the main site's branded file, else bake with the same config
    images = []
    for index, image in enumerate(pkg["images"]):
        name = "%02d.jpg" % index
        branded = branded_image(hub_id, index)
        if branded:
            jpeg, size = branded
            source = "main-site"
        else:
            raw_path = os.path.join(CACHE, "img-%02d.src" % index)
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
    if not items:
        raise SystemExit("package carries no PDF for APIG")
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
    for key, langs in pkg["sections"].items():
        sections[key] = {}
        for lang, body in langs.items():
            title = body.get("title", "")
            sections[key][lang] = {
                "title": title,
                "html": hub.sanitise_section(
                    hub.trim_section(key, title, body.get("html", "")), doc_map, body_map),
            }

    specs = {lang: [[row[0], row[1]] for row in rows]
             for lang, rows in (pkg.get("specs") or {}).items()}

    summary_en = hub.plain_summary(
        pkg["sections"].get("s01", {}).get("en", {}).get("html") or
        pkg["seo"].get("descEn"), 200)
    summary_zh = hub.plain_summary(
        pkg["sections"].get("s01", {}).get("zh", {}).get("html") or
        pkg["seo"].get("descZh"), 150)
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
        "cat_slug": CAT["slug"],
        "cat_name": CAT["en"],
        "cat_name_zh": CAT["zh"],
        "summary_en": summary_en,
        "summary_zh": summary_zh,
        "model_en": "Matt & Glossy · 18–35 µm",
        "model_zh": "哑光 / 亮光 · 18–35 µm",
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
        "published": datetime.date.today().isoformat(),
        "search_text": " ".join([
            pkg["title"]["en"], pkg["title"]["zh"], "thermal lamination", "预涂膜",
            "matt", "glossy", "20mic", "18-35 micron",
            " ".join("%s %s" % (a, b) for a, b in specs.get("en", [])),
        ]).lower(),
    }

    payload = {
        "schema": "apig.hub.blog/1",
        "source": hub.EXPORT_URL,
        "generatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "count": 1,
        "products": [product],
    }
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
    print("wrote %s (%d docs, %d images)" % (OUT_JSON, len(docs), len(images)))


if __name__ == "__main__":
    main()
