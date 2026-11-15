# -*- coding: utf-8 -*-
"""HTML rendering helpers for the bilingual APIG site."""
import html
import os

import site_seo
from site_data import COMPANY, NAV, PILLARS, STATS

SITE_ROOT = site_seo.SITE_ROOT

UI = {
    "en": {
        "menu": "Menu",
        "close": "Close menu",
        "skip": "Skip to content",
        "products_cta": "View all products",
        "blog_cta": "Read the blog",
        "quote_cta": "Request a quote",
        "contact_cta": "Contact us",
        "learn_more": "Learn more",
        "specs": "Technical specifications",
        "specs_sub": "Key parameters taken from our production data sheet.",
        "features": "Product highlights",
        "applications": "Typical applications",
        "overview": "Overview",
        "related": "Related products",
        "related_sub": "More references in the same product family.",
        "article_cta": "Request samples or a quotation",
        "article_cta_sub": "Tell us the grade, thickness and quantity you need and our team will reply with a specification and lead time.",
        "inquiry": "Send an inquiry",
        "inquiry_sub": "We reply within one working day.",
        "name": "Your name",
        "company": "Company",
        "email": "Email",
        "country": "Country / region",
        "message": "Requirement",
        "message_ph": "Grade, thickness, width, coating, monthly quantity and destination port…",
        "submit": "Send inquiry",
        "form_note": "Or email us directly at sales@boppfilmsales.com — your message reaches the same export desk.",
        "latest_posts": "Latest from our blog",
        "latest_posts_sub": "Practical notes on film selection, converting, storage and packaging performance.",
        "featured": "Featured product lines",
        "featured_sub": "Core grades supplied to converters and brand owners worldwide.",
        "why": "Why converters work with us",
        "catalogue": "Product catalogue",
        "catalogue_sub": "Filter by family, or search by grade, model or application.",
        "results": "products",
        "no_results": "No product matches that filter yet — try another family or clear the search.",
        "search_ph": "Search grade, model or application…",
        "all": "All",
        "pager_label": "Catalogue pagination",
        "pager_prev": "Prev",
        "pager_next": "Next",
        "pager_range": "Showing {start}–{end} of {total}",
        "pager_goto": "Go to page {page}",
        "catalogue_glance": "Catalogue at a glance",
        "ph_refs": "Product references",
        "ph_families": "Grade families",
        "ph_countries": "Export countries",
        "ph_note": "Samples, specification sheets and export documents handled by one team.",
        "blog": "Blog",
        "blog_sub": "Technical articles on flexible film manufacturing, converting and end-of-line performance.",
        "read": "Read article",
        "minutes": "min read",
        "key_points": "Key points",
        "related_posts": "Keep reading",
        "back_blog": "Back to the blog",
        "home": "Home",
        "products": "Products",
        "about": "About",
        "contact": "Contact",
        "toc": "In this article",
        "our_story": "Who we are",
        "capability": "What we do",
        "quality": "Quality and compliance",
        "newsletter": "Talk to an engineer",
        "newsletter_sub": "Technical questions get a technical answer. Reach our export desk directly.",
        "copy": "Copy",
        "lang_name": "中文",
        "families": "Grade families",
        "families_sub": "Six families cover most of what converters ask us for — each one links straight into the catalogue.",
        "browse_family": "Open the family",
        "process_more": "See how production is controlled",
        "facts": "Manufacturing base",
        "faq_title": "Frequently asked questions",
        "faq_sub": "What buyers ask before a first order: samples, quantities, lead time, documents and terms.",
        "faq_more": "All questions and answers",
        "capabilities": "Capabilities",
        "faq": "FAQ",
        "selection": "Film selection",
        "contact_title": "Talk to the export desk",
        "contact_sub": "Grade questions, samples, quotations and documents — one desk handles all of it.",
        "enquire": "Send an enquiry",
        "published": "Published",
        "updated": "Content current as of",
        "not_found_title": "This page is not here",
        "not_found_body": "The link may be old, or the product may have been renamed. The catalogue and the blog are the two places worth looking first.",
        "share": "Share",
        "in_catalogue": "In the catalogue",
    },
    "zh": {
        "menu": "菜单",
        "close": "关闭菜单",
        "skip": "跳到正文",
        "products_cta": "查看全部产品",
        "blog_cta": "进入技术博客",
        "quote_cta": "获取报价",
        "contact_cta": "联系我们",
        "learn_more": "了解更多",
        "specs": "技术参数",
        "specs_sub": "以下关键参数取自我们的产品规格书。",
        "features": "产品亮点",
        "applications": "典型应用",
        "overview": "产品概述",
        "related": "相关产品",
        "related_sub": "同一产品系列中的更多型号。",
        "article_cta": "索取样品或报价",
        "article_cta_sub": "告诉我们所需的牌号、厚度与数量，我们的团队会回复规格建议与交期。",
        "inquiry": "发送询盘",
        "inquiry_sub": "我们将在一个工作日内回复。",
        "name": "您的姓名",
        "company": "公司名称",
        "email": "电子邮箱",
        "country": "国家 / 地区",
        "message": "需求说明",
        "message_ph": "牌号、厚度、宽度、涂层、月度用量与目的港……",
        "submit": "发送询盘",
        "form_note": "您也可以直接发邮件至 sales@boppfilmsales.com，同样由外贸部门受理。",
        "latest_posts": "最新博客",
        "latest_posts_sub": "关于选型、转换加工、仓储与包装性能的实用经验。",
        "featured": "核心产品线",
        "featured_sub": "面向全球转换商与品牌商的常规供应牌号。",
        "why": "为何选择我们",
        "catalogue": "产品目录",
        "catalogue_sub": "可按产品族筛选，或按牌号、型号、应用检索。",
        "results": "个产品",
        "no_results": "没有符合条件的产品，请换一个产品族或清空搜索。",
        "search_ph": "搜索牌号、型号或应用……",
        "all": "全部",
        "pager_label": "产品目录分页",
        "pager_prev": "上一页",
        "pager_next": "下一页",
        "pager_range": "第 {start}–{end} 项，共 {total} 项",
        "pager_goto": "前往第 {page} 页",
        "catalogue_glance": "目录概览",
        "ph_refs": "个产品型号",
        "ph_families": "个产品族",
        "ph_countries": "出口国家与地区",
        "ph_note": "样品、规格书与出口单证由同一个部门跟进。",
        "blog": "技术博客",
        "blog_sub": "关于柔性薄膜制造、转换加工与终端应用性能的技术文章。",
        "read": "阅读文章",
        "minutes": "分钟阅读",
        "key_points": "要点速览",
        "related_posts": "继续阅读",
        "back_blog": "返回博客",
        "home": "首页",
        "products": "产品中心",
        "about": "关于我们",
        "contact": "联系我们",
        "toc": "本文目录",
        "our_story": "我们是谁",
        "capability": "我们做什么",
        "quality": "质量与合规",
        "newsletter": "与工程师直接对话",
        "newsletter_sub": "技术问题值得技术回答。直接联系我们的外贸部门。",
        "copy": "复制",
        "lang_name": "English",
        "families": "产品族",
        "families_sub": "六个产品族覆盖了转换商的大部分需求，每个都可直接进入目录。",
        "browse_family": "进入产品族",
        "process_more": "了解生产过程如何控制",
        "facts": "制造基地",
        "faq_title": "常见问题",
        "faq_sub": "首次下单前的常见疑问：样品、数量、交期、单证与条款。",
        "faq_more": "查看全部问答",
        "capabilities": "生产实力",
        "faq": "常见问题",
        "selection": "薄膜选型",
        "contact_title": "联系外贸部门",
        "contact_sub": "牌号咨询、样品、报价与单证，同一个部门受理。",
        "enquire": "发送询盘",
        "published": "发布",
        "updated": "内容更新至",
        "not_found_title": "这个页面不在这里",
        "not_found_body": "链接可能已经过期，或者产品已经改名。产品目录与技术博客是两个最值得先看的地方。",
        "share": "分享",
        "in_catalogue": "位于产品目录",
    },
}

# label shown on the language toggle = the name of the *target* language
LANG_LABEL = {"en": "English", "zh": "中文"}


def esc(value):
    return html.escape(str(value or ""), quote=True)


def strip_html(text):
    """Plain text for meta descriptions and JSON-LD."""
    import re
    text = re.sub(r"<[^>]+>", " ", str(text or ""))
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def clamp(text, limit, suffix="…"):
    """Trim to a word boundary so meta descriptions never end mid-word.

    The limit applies to the *escaped* length, because ``&`` becomes ``&amp;``
    in the attribute and would otherwise push the description past the cut-off
    search engines use.
    """
    text = strip_html(text)

    def out_len(value):
        return len(html.escape(value, quote=True))

    if out_len(text) <= limit:
        return text
    cut = text[:limit]
    if " " in cut[limit - 24:]:
        cut = cut[: cut.rfind(" ")]
    cut = cut.rstrip(" ,;:.—-")
    while out_len(cut + suffix) > limit and len(cut) > 24:
        cut = cut[:-1].rstrip(" ,;:.—-")
    return cut + suffix


class Ctx:
    """Path helper.

    Every page lives inside its language folder (en/ or zh/), so links to
    sibling pages are relative to that folder while assets are relative to
    the site root.  ``depth`` is how many directories deep the page sits.

    URLs are emitted without the ``.html`` suffix because Cloudflare Pages
    redirects ``/x.html`` to ``/x`` and ``/x/index.html`` to ``/x/``; linking
    to the canonical form avoids a redirect on every internal click.
    """

    esc = staticmethod(esc)

    def __init__(self, lang, depth=0, absolute=False):
        self.lang = lang
        self.depth = depth
        self.up = "../" * depth
        self.t = UI[lang]
        self.current = ""
        self.nav_key = ""
        self.absolute = absolute

    # -- internal helpers ---------------------------------------------------
    @staticmethod
    def _clean(name):
        name = name.replace("\\", "/").lstrip("/")
        if name.endswith("/index.html"):
            name = name[: -len("index.html")]
        elif name == "index.html":
            name = ""
        elif name.endswith(".html"):
            name = name[:-5]
        return name

    def _root(self):
        return "/" if self.absolute else self.up

    def u(self, root_path):
        """Link to a path relative to the site root (no leading slash)."""
        return self._root() + root_path

    def home(self):
        """Home page of the current language."""
        return "/" + self.lang + "/" if self.absolute else (self.up or "./")

    def page(self, name):
        """Another page of the current language, e.g. 'products.html'."""
        clean = self._clean(name)
        if self.absolute:
            return f"/{self.lang}/{clean}" if clean else self.home()
        if not clean:
            return self.home()
        return self._root() + clean

    def asset(self, path):
        """Assets live at the site root, one level above the language folder."""
        if self.absolute:
            return "/assets/" + path.lstrip("/")
        return f"../{self.up}assets/{path.lstrip('/')}"

    def sibling(self, other_lang):
        """The same page in the other language."""
        tail = ""
        if self.current:
            parts = self.current.split("/", 1)
            tail = self._clean(parts[1]) if len(parts) > 1 else ""
        if self.absolute:
            return f"/{other_lang}/{tail + '/' if tail else ''}"
        return f"../{self.up}{other_lang}/{tail}"

    def self_rel(self):
        """Relative URL of the current page itself."""
        if self.current:
            parts = self.current.split("/", 1)
            tail = self._clean(parts[1]) if len(parts) > 1 else ""
            return (self.up + tail) if tail else self.home()
        return self.home()

    def canonical(self):
        return site_seo.public_path(self.current)


# ------------------------------------------------------------------ document ---
def document(ctx, title, description, body, canonical=None, og_type="website",
             og_image=None, robots=None, extra_head="", jsonld="", published=None,
             alternates=True, body_class="", og_w=None, og_h=None):
    canon = canonical or ctx.canonical()
    description = clamp(description, 152)
    head = site_seo.head(
        ctx, title, description, canon, og_type=og_type, og_image=og_image,
        robots=robots, extra_head=extra_head, jsonld=jsonld,
        published=published, alternates=alternates, og_w=og_w, og_h=og_h,
    )
    body_class_attr = f' class="{body_class}"' if body_class else ""
    return f"""<!DOCTYPE html>
<html lang="{site_seo.LANG_CODE[ctx.lang]}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
{head}
</head>
<body{body_class_attr}>
<a class="skip" href="#main">{ctx.t['skip']}</a>
{header(ctx)}
<main id="main">
{body}
</main>
{footer(ctx)}
<script src="{ctx.asset('js/site.js')}" defer></script>
</body>
</html>
"""


def header(ctx):
    items = []
    for key, label, href in NAV[ctx.lang]:
        active = ' class="active" aria-current="page"' if key == ctx.nav_key else ""
        items.append(f'<li><a href="{ctx.page(href)}"{active}>{esc(label)}</a></li>')
    other = "zh" if ctx.lang == "en" else "en"
    brand_name = ("ASIA PACIFIC INDUSTRY GROUP" if ctx.lang == "en"
                  else "亚太工业集团有限公司")
    # The blog site carries the same company mark as the corporate site, so the
    # lockup names the site itself next to it (on phones the qualifier moves to
    # the start of the strapline instead of squeezing the company name).
    brand_tag = "Blog Website" if ctx.lang == "en" else "博客网站"
    brand_sub = ("BOPP · BOPET · BOPS FILMS · THERMAL FILM · ADHESIVE TAPE"
                 if ctx.lang == "en" else "BOPP · BOPET · BOPS 薄膜 · 热封膜 · 胶粘带")
    return f"""<header class="site-header">
  <div class="shell bar">
    <a class="brand" href="{ctx.home()}" aria-label="{esc(COMPANY[ctx.lang]['legal_name'])}">
      <span class="brand-mark" aria-hidden="true">API</span>
      <span class="brand-text">
        <span class="brand-name">
          <span class="brand-name-main">{esc(brand_name)}</span>
          <span class="brand-tag">{esc(brand_tag)}</span>
        </span>
        <span class="brand-sub"><span class="brand-tag-sub">{esc(brand_tag)} · </span>{esc(brand_sub)}</span>
      </span>
    </a>
    <button class="nav-toggle" aria-label="{esc(ctx.t['menu'])}" aria-expanded="false" aria-controls="site-nav">
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg>
    </button>
    <nav class="nav" id="site-nav">
      <ul class="nav-list">{''.join(items)}</ul>
      <span class="lang-switch" role="group" aria-label="Language">
        <a href="{ctx.sibling(other)}" data-apig-lang="{other}" hreflang="{site_seo.LANG_CODE[other]}" lang="{site_seo.LANG_CODE[other]}">{LANG_LABEL[other]}</a>
        <a href="{ctx.self_rel()}" class="on" aria-current="true">{LANG_LABEL[ctx.lang]}</a>
      </span>
    </nav>
  </div>
</header>"""


def footer(ctx):
    c = COMPANY[ctx.lang]
    t = ctx.t
    posts = _articles()
    blog_links = "".join(
        f'<li><a href="{ctx.page("blog/" + a["slug"] + ".html")}">{esc(a["title"][ctx.lang])}</a></li>'
        for a in posts
    )
    family_links = "".join(
        f'<li><a href="{ctx.page("products.html")}?cat={slug}">{esc(name)}</a></li>'
        for slug, name in [
            ("bopp-film", "BOPP film" if ctx.lang == "en" else "BOPP 薄膜"),
            ("bopet-film", "BOPET film" if ctx.lang == "en" else "BOPET 薄膜"),
            ("bopa-bops-cpp", "CPP, BOPA & BOPS" if ctx.lang == "en" else "CPP、BOPA 与 BOPS"),
            ("tape-jumbo", "Adhesive tape" if ctx.lang == "en" else "胶粘带"),
            ("coating-film", "Coating & speciality" if ctx.lang == "en" else "涂布与特种膜"),
            ("ttr-labels", "TTR & labels" if ctx.lang == "en" else "热转印与标签"),
        ]
    )
    company_links = [
        (t["about"], "about.html"),
        (t["capabilities"], "manufacturing.html"),
        (t["selection"], "film-selection.html"),
        (t["faq"], "faq.html"),
        (t["blog"], "blog.html"),
        (t["contact"], "contact.html"),
    ]
    company_html = "".join(f'<li><a href="{ctx.page(href)}">{esc(label)}</a></li>'
                           for label, href in company_links)
    mail_links = "".join(f'<li><a href="mailto:{esc(e)}">{esc(e)}</a></li>' for e in c["emails"])
    web_links = "".join(
        f'<li><a href="{esc(w if w.startswith("http") else "https://" + w)}" rel="noopener">{esc(w.replace("https://", ""))}</a></li>'
        for w in c["websites"]
    )
    im_links = "".join(f'<li>{esc(k)}: {esc(v)}</li>' for k, v in c["im"])
    return f"""<footer class="site-footer">
  <div class="shell">
    <div class="footer-grid">
      <div class="footer-col footer-about">
        <a class="brand" href="{ctx.home()}" aria-label="{esc(c['legal_name'])}">
          <span class="brand-mark" aria-hidden="true">API</span>
        </a>
        <p class="footer-tagline">{esc(c['tagline'])}</p>
        <p class="footer-address">{esc(c['address'])}</p>
      </div>
      <div class="footer-col">
        <h4>{esc(ctx.t['products'])}</h4>
        <ul>{family_links}</ul>
      </div>
      <div class="footer-col">
        <h4>{esc(ctx.t['blog'])}</h4>
        <ul>{blog_links}</ul>
      </div>
      <div class="footer-col">
        <h4>{esc(ctx.t['capability'])}</h4>
        <ul>{company_html}</ul>
        <h4 class="footer-sub">{esc(ctx.t['contact'])}</h4>
        <ul>
          <li>{esc(c['tel_label'])}: {esc(c['tel'])}</li>
          <li>{esc(c['mobile_label'])}: {esc(c['mobile'][0])} / {esc(c['mobile'][1])}</li>
          {mail_links}
          {im_links}
          {web_links}
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <span>{c['copyright']}</span>
      <span class="footer-legal">{esc(c['fax_label'])}: {esc(c['fax'])}</span>
    </div>
  </div>
</footer>"""


_ARTICLES = None


def _articles():
    global _ARTICLES
    if _ARTICLES is None:
        from articles import ARTICLES
        _ARTICLES = ARTICLES
    return _ARTICLES


# ------------------------------------------------------------------ components ---
def page_head(ctx, crumbs, title, lede="", kicker="", aside=""):
    trail = []
    for i, (label, url) in enumerate(crumbs):
        if url and i < len(crumbs) - 1:
            trail.append(f'<a href="{url}">{esc(label)}</a>')
        else:
            trail.append(f'<span aria-current="page">{esc(label)}</span>')
    return f"""<section class="page-head{' has-aside' if aside else ''}">
  <div class="shell">
    <div class="page-head-main">
      <nav class="crumbs" aria-label="Breadcrumb">{'<span class="sep" aria-hidden="true">/</span>'.join(trail)}</nav>
      {f'<span class="eyebrow eyebrow-line">{esc(kicker)}</span>' if kicker else ''}
      <h1>{esc(title)}</h1>
      {f'<p class="lede">{esc(lede)}</p>' if lede else ''}
    </div>
    {aside}
  </div>
</section>"""


def section_head(ctx, kicker, title, sub="", center=True, tag="h2"):
    return f"""<div class="section-head{' center' if center else ''}">
  <span class="kicker">{esc(kicker)}</span>
  <{tag} class="section-title">{title}</{tag}>
  {f'<p class="section-sub">{esc(sub)}</p>' if sub else ''}
</div>"""


def stat_block(ctx):
    cells = "".join(
        f'<div class="stat"><div class="n">{esc(n)}</div><div class="l">{esc(l)}</div></div>'
        for n, l in STATS[ctx.lang]
    )
    return f'<div class="stat-grid">{cells}</div>'


def fact_grid(facts, variant=""):
    cells = "".join(
        f'<div class="fact"><div class="fact-n">{esc(n)}</div><div class="fact-l">{esc(l)}</div></div>'
        for n, l in facts
    )
    return f'<div class="fact-grid {variant}">{cells}</div>'


def pillar_block(ctx, items=None, start=1):
    items = items if items is not None else PILLARS[ctx.lang]
    out = []
    for i, (title, body) in enumerate(items, start):
        out.append(f"""<div class="pillar">
  <div class="ico" aria-hidden="true">{i:02d}</div>
  <div><h4>{esc(title)}</h4><p>{esc(body)}</p></div>
</div>""")
    return "".join(out)


def process_steps(ctx, steps, ordered=True):
    rows = []
    for i, (title, body) in enumerate(steps, 1):
        rows.append(f"""<li class="step">
  <span class="step-n" aria-hidden="true">{i:02d}</span>
  <span class="step-body"><strong>{esc(title)}</strong><span>{esc(body)}</span></span>
</li>""")
    tag = "ol" if ordered else "ul"
    return f'<{tag} class="steps">{"".join(rows)}</{tag}>'


def faq_list(items, limit=None, open_first=False):
    subset = items[:limit] if limit else items
    out = []
    for i, (q, a) in enumerate(subset):
        op = " open" if (open_first and i == 0) else ""
        out.append(f"""<details class="faq-item"{op}>
  <summary><span>{esc(q)}</span></summary>
  <div class="faq-answer"><p>{esc(a)}</p></div>
</details>""")
    return f'<div class="faq-list">{"".join(out)}</div>'


def table_scroll(head, rows, cls="data-table", legend=""):
    head_html = ""
    if head:
        head_html = "<thead><tr>" + "".join(f"<th scope=\"col\">{esc(h)}</th>" for h in head) + "</tr></thead>"
    body = []
    for row in rows:
        cells = "".join(f"<td>{esc(c)}</td>" for c in row)
        body.append(f"<tr>{cells}</tr>")
    legend_html = f'<p class="table-legend">{esc(legend)}</p>' if legend else ""
    return f"""<div class="table-shell">
  <div class="table-scroll" tabindex="0" role="region" aria-label="{esc('Data table, scroll sideways for more columns')}">
    <table class="{cls}">{head_html}<tbody>{''.join(body)}</tbody></table>
  </div>
  <span class="table-hint" aria-hidden="true">&harr;</span>
</div>{legend_html}"""


def compare_table(head, rows):
    """First column is a row header, which also stays visible when scrolling.

    A row label may carry a subtitle after ``||`` (the material behind the code),
    which keeps the table narrow enough to read without scrolling on a laptop.
    """
    head_html = "<thead><tr>" + "".join(f"<th scope=\"col\">{esc(h)}</th>" for h in head) + "</tr></thead>"
    body = []
    for row in rows:
        label = str(row[0])
        name, _, sub = label.partition("||")
        row_head = f"<strong>{esc(name)}</strong>"
        if sub:
            row_head += f'<span class="row-sub">{esc(sub)}</span>'
        cells = [f'<th scope="row">{row_head}</th>'] + [f"<td>{esc(c)}</td>" for c in row[1:]]
        body.append("<tr>" + "".join(cells) + "</tr>")
    return f"""<div class="table-shell">
  <div class="table-scroll" tabindex="0" role="region" aria-label="{esc('Film comparison table, scroll sideways for more columns')}">
    <table class="compare-table">{head_html}<tbody>{''.join(body)}</tbody></table>
  </div>
  <span class="table-hint" aria-hidden="true">&harr;</span>
</div>"""


def matrix_table(head, rows, legend=""):
    head_html = "<thead><tr>" + "".join(f'<th scope="col">{esc(h)}</th>' for h in head) + "</tr></thead>"
    body = []
    for row in rows:
        cells = [f'<th scope="row">{esc(row[0])}</th>']
        for mark in row[1:]:
            cls = {"●": "yes", "○": "maybe", "—": "no"}.get(mark, "")
            label = {"●": "usual choice", "○": "possible", "—": "not typical"}.get(mark, mark)
            cells.append(f'<td class="mark {cls}"><span aria-label="{label}">{esc(mark)}</span></td>')
        body.append("<tr>" + "".join(cells) + "</tr>")
    legend_html = f'<p class="table-legend">{esc(legend)}</p>' if legend else ""
    return f"""<div class="table-shell">
  <div class="table-scroll" tabindex="0" role="region" aria-label="{esc('Application matrix, scroll sideways for more columns')}">
    <table class="matrix-table">{head_html}<tbody>{''.join(body)}</tbody></table>
  </div>
  <span class="table-hint" aria-hidden="true">&harr;</span>
</div>{legend_html}"""


def contact_info_card(ctx):
    c = COMPANY[ctx.lang]
    rows = [
        (c["address_label"], esc(c["address"])),
        (c["tel_label"], f'<a href="tel:+8655164687285">{esc(c["tel"])}</a>'),
        (c["fax_label"], esc(c["fax"])),
        (c["web_label"], " ".join(
            f'<a href="{esc(w if w.startswith("http") else "https://" + w)}" rel="noopener">{esc(w.replace("https://", ""))}</a>'
            for w in c["websites"])),
        (c["email_label"], " ".join(f'<a href="mailto:{esc(e)}">{esc(e)}</a>' for e in c["emails"])),
        (c["im_label"], " &nbsp; ".join(f"{esc(k)}: {esc(v)}" for k, v in c["im"])),
        (c["mobile_label"], f'<a href="https://wa.me/8618919659471" rel="noopener">{esc(c["mobile"][0])} / {esc(c["mobile"][1])}</a>'),
    ]
    lis = "".join(f'<li><span class="k">{esc(k)}</span><span class="v">{v}</span></li>' for k, v in rows)
    return f"""<div class="info-card">
  <h3>{esc(c['legal_name'])}</h3>
  <ul class="info-list">{lis}</ul>
</div>"""


def inquiry_form(ctx, compact=False, subject=None):
    t = ctx.t
    action = "mailto:sales@boppfilmsales.com"
    if subject:
        from urllib.parse import quote
        action += "?subject=" + quote(subject)
    return f"""<div class="form-card">
  <h3>{esc(t['inquiry'])}</h3>
  <p class="form-lede">{esc(t['inquiry_sub'])}</p>
  <form action="{esc(action)}" method="post" enctype="text/plain">
    <div class="field"><label for="f-name">{esc(t['name'])}</label><input id="f-name" type="text" name="name" autocomplete="name" required></div>
    <div class="field"><label for="f-company">{esc(t['company'])}</label><input id="f-company" type="text" name="company" autocomplete="organization"></div>
    <div class="field"><label for="f-email">{esc(t['email'])}</label><input id="f-email" type="email" name="email" autocomplete="email" required></div>
    <div class="field"><label for="f-country">{esc(t['country'])}</label><input id="f-country" type="text" name="country" autocomplete="country-name"></div>
    <div class="field"><label for="f-message">{esc(t['message'])}</label><textarea id="f-message" name="message" placeholder="{esc(t['message_ph'])}"></textarea></div>
    <button class="btn btn-solid btn-block" type="submit">{esc(t['submit'])}</button>
    <p class="form-note">{esc(t['form_note'])}</p>
  </form>
</div>"""


def cta_band(ctx, title=None, sub=None, label=None):
    t = ctx.t
    return f"""<div class="cta-band">
  <div>
    <h3>{esc(title or t['article_cta'])}</h3>
    <p>{esc(sub or t['article_cta_sub'])}</p>
  </div>
  <a class="btn btn-gold" href="{ctx.page('contact.html')}">{esc(label or t['quote_cta'])}</a>
</div>"""


def product_card(ctx, p, lazy=True, hidden=False):
    en = ctx.lang == "en"
    name = p["name_en"] if en else p["name_zh"]
    summary = p["summary_en"] if en else p["summary_zh"]
    model = p["model_en"] if en else p["model_zh"]
    cat = p["cat_name"] if en else p["cat_name_zh"]
    img = p["image_main"] or ""
    no_label = "Product No." if en else "产品编号"
    loading = ' loading="lazy" decoding="async"' if lazy else ' decoding="async"'
    hidden_attr = " hidden" if hidden else ""
    return f"""<a class="card" href="{ctx.page('products/' + p.get('slug', p['id']) + '.html')}" data-item data-cat="{esc(p['cat_slug'])}" data-search-text="{esc(p['search_text'])}"{hidden_attr}>
  <div class="card-media">
    {f'<img src="{ctx.asset(img)}" alt="{esc(name)}" width="1200" height="900"{loading}>' if img else ''}
    <span class="card-badge">{esc(cat)}</span>
  </div>
  <div class="card-body">
    <h3 class="card-title">{esc(name)}</h3>
    <p class="card-desc">{esc(summary)}</p>
    <div class="card-foot"><span class="code">{esc(no_label)} {esc(p['id'])}</span><span class="model">{esc(model or '')}</span></div>
  </div>
</a>"""


def post_card(ctx, article, featured=False):
    t = ctx.t
    title = article["title"][ctx.lang]
    cat = article["category"][ctx.lang]
    cls = "post-card featured" if featured else "post-card"
    return f"""<a class="{cls}" href="{ctx.page('blog/' + article['slug'] + '.html')}">
  <div class="post-thumb"><span class="post-thumb-cat">{esc(cat)}</span><span class="post-thumb-mark" aria-hidden="true">API</span></div>
  <div class="post-body">
    <div class="post-meta">
      <span class="cat">{esc(cat)}</span>
      <span>{esc(article['date'])}</span>
      <span>{article['minutes']} {esc(t['minutes'])}</span>
    </div>
    <h3 class="post-title">{esc(title)}</h3>
    <p class="post-excerpt">{esc(article['excerpt'][ctx.lang])}</p>
    <span class="post-more">{esc(t['read'])} <span aria-hidden="true">&rarr;</span></span>
  </div>
</a>"""
