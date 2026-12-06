# -*- coding: utf-8 -*-
"""Pull APIG hub product #305 and build the blog's product page inputs.

    python3 build/sync_hub.py            # fetch, download, watermark, stamp
    python3 build/sync_hub.py --offline  # rebuild from cached downloads

Writes:
    build/hub_products.json                  what generate_site.py renders
    assets/img/hub/<slug>/NN.jpg             APIG-watermarked photos
    assets/docs/hub/<slug>/NN-<name>.pdf     APIG letterhead + watermark PDFs

Old catalogue data (build/products_raw.json, assets/img/<legacy>) is never
touched: this is an additive channel, keyed by the hub package itself.
"""

import datetime
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import hub_sync_lib as hub  # noqa: E402

CACHE = os.path.join(HERE, ".hub-cache")
OUT_JSON = os.path.join(HERE, "hub_products.json")

CAT = {
    "slug": "thermal-lamination",
    "en": "Thermal Laminating Film",
    "zh": "热复合膜",
}


def main():
    offline = "--offline" in sys.argv
    if offline and os.path.exists(os.path.join(CACHE, "export.json")):
        data = json.load(open(os.path.join(CACHE, "export.json"), encoding="utf-8"))
    else:
        data = hub.fetch_export()
        os.makedirs(CACHE, exist_ok=True)
        json.dump(data, open(os.path.join(CACHE, "export.json"), "w", encoding="utf-8"),
                  ensure_ascii=False)

    pkg = data["products"][0]
    slug = pkg["slug"]
    img_dir = os.path.join(ROOT, "assets", "img", "hub", slug)
    doc_dir = os.path.join(ROOT, "assets", "docs", "hub", slug)
    os.makedirs(img_dir, exist_ok=True)
    os.makedirs(doc_dir, exist_ok=True)

    # ---- photos: clean package image -> APIG-watermarked JPEG
    images = []
    for index, image in enumerate(pkg["images"]):
        name = "%02d.jpg" % index
        raw_path = os.path.join(CACHE, "img-%02d.src" % index)
        if not os.path.exists(raw_path):
            with open(raw_path, "wb") as fh:
                fh.write(hub.http_get(hub.media_url(image["url"])))
        jpeg, size = hub.bake_image(open(raw_path, "rb").read())
        with open(os.path.join(img_dir, name), "wb") as fh:
            fh.write(jpeg)
        images.append({"file": "img/hub/%s/%s" % (slug, name), "w": size[0],
                       "h": size[1], "role": image.get("role", "gallery")})
        print("  image %s %dx%d" % (name, size[0], size[1]))

    # ---- documents: package PDF -> APIG letterhead + watermark
    doc_links = re.findall(r'href="([^"]+)"', pkg["sections"].get("s09", {})
                           .get("en", {}).get("html", ""))
    docs = []
    doc_map = {}
    for index, href in enumerate(doc_links, 1):
        query = re.search(r"media=([^&#]+)", href)
        key = hub.urllib.parse.unquote(query.group(1)) if query else ""
        src_name = key.split("/")[-1] if key else "document.pdf"
        local_name = hub.doc_slug(src_name)
        third_party = bool(re.search(r"tuv|certificate", local_name, re.I))
        src_path = os.path.join(CACHE, "doc-%s" % local_name)
        if not os.path.exists(src_path):
            with open(src_path, "wb") as fh:
                fh.write(hub.http_get(hub.media_url(href)))
        out_name = "%02d-%s" % (index, local_name)
        out_path = os.path.join(doc_dir, out_name)
        title = pkg["title"]["en"]
        label = re.sub(r"^\d+-", "", os.path.splitext(local_name)[0]).replace("-", " ")
        pages = hub.stamp_pdf(src_path, out_path, title, label)
        doc_map[src_name] = "docs/hub/%s/%s" % (slug, out_name)
        docs.append({"file": doc_map[src_name], "label": label, "pages": pages,
                     "third_party": third_party,
                     "bytes": os.path.getsize(out_path)})
        print("  pdf %s (%d pages, %d KB)" % (out_name, pages,
                                              os.path.getsize(out_path) // 1024))

    # ---- copy: sections with local document links
    sections = {}
    for key, langs in pkg["sections"].items():
        sections[key] = {}
        for lang, body in langs.items():
            title = body.get("title", "")
            sections[key][lang] = {
                "title": title,
                "html": hub.sanitise_section(
                    hub.trim_section(key, title, body.get("html", "")), doc_map),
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

    # keep the build folder out of the published site
    tmp = tempfile.mkdtemp(prefix="apig-hub-")
    print("temp:", tmp)


if __name__ == "__main__":
    main()
