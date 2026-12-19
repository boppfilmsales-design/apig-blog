# SYNC · 交接账本 — `apig-blog`（亚太博客 blog.boppfilmsales.com）

> 七站新品同步（Phase 3）的亚太博客一侧。动工前先读本文件；收工后在本节追加一条，
> 并在 Slack `#website-work` 与 GitHub Issue #1 各记一笔。

## 当前生产基线

| 项目 | 当前值 |
| --- | --- |
| 站点 | `blog.boppfilmsales.com`（Cloudflare Pages 项目 `apig-blog`，接 `main` 自动构建） |
| 生产分支 | `main`，发布提交 **`1ca4fb5`**（2026-12-07，hub `#305` 接通 + 规格表去重） |
| 上一版 | `f94a946`（Phase 2：博客接收 hub 产品 `#305`）→ `7189e92`（全站改版） |
| 老产品 | 173 个产品页 + 8 篇文章 + 8 个栏目页，全部由 `build/generate_site.py` 从 `build/products_raw.json` 生成；**从 2026-12-07 起逐字节不变** |
| 新品通道 | `build/sync_hub.py` 拉东渐 `GET /api/hub/export?brand=apig` → `build/hub_products.json` → `hub_render.py` 出页；只追加新品，不碰老数据 |

## 变更日志

### 2026-12-09：多份 PDF（`pdfs.apig` 数组）+ 14% 稀疏水印（`main` `4279ccd` / tag `prod-20261209-blog-multipdf`）

- **多份 PDF**：接上东渐 12-08 的新包格式 `pkg.pdfs.apig = [{url,fileName,label,sha256,pages,source}, …]`，按她在后台排的顺序展示；标签改用**原文件名**（`03-Matte-BOPP-Thermal-Laminating-Film-TDS`），第 1 份是页面顶部的主按钮，其余在「Technical documents」清单里按序列出（第 1 份标记 Main document）。兼容旧 `pkg.pdf` 单份对象与更旧的「只有 s09 链接」两种包，测试见 `build/` 外的 `test_pdf_items.py`。
- **水印与亚太主站同一份**：新增 `build/apig-watermark.json`（主站 D1 `site_settings.hub_brand_watermark` 的镜像：图片 14% / 密度 0.5、PDF 6% / 密度 0.5），`hub_sync_lib.load_watermark()` 读取；可用 `--watermark FILE` 或 `--watermark-url https://www.boppfilmsales.com/api/sync/hub-watermark`（配 `HUB_SYNC_SECRET`）覆盖，改参数不用改代码。图片排布基准与主站 `hub-watermark.ts` 同值（字宽 /32、行高 1.6、组距 1.4÷密度、列距 3.5÷密度、30°、`#464646`），PDF 同值（15pt、行距 30pt、组距 340÷密度、列距 560÷密度、−30°）。
- **产品图直接复用主站成品**：`/api/media/uploads/products/hub-<id>/NN.*` 返回的就是主站 14% 稀疏水印版，博客直接取这一批（不再自己烘 30% 那一套），取不到才用同一份配置本地烘。
- **PDF 命名**：本地副本用她的原文件名（去掉了旧的 `01-03-…` 双编号），页面与下载名一致。
- **零改动**：173 个老产品页 + 8 篇文章 + 8 个栏目页重新生成后与上线版逐字节相同（`git status` 只有 2 个 hub 页 + 脚本/CSS/资产）。
- **验证**：`en/zh` 两版页面、桌面与 420px 手机宽度截图；10 份 PDF 全部 200、按序、原名；图片与主站同源同水印；YouTube facade 正常。

### 2026-12-10：正文内嵌图（`s01`–`s10` 的 `<img>`）本地化（已推仓、未构建）

- `build/hub_sync_lib.py`：新增 `body_image_map()` —— `s01`–`s10` 里 `<img src>` 的东渐媒体地址
  （`/api/data?media=…`、`/api/media/…`，带不带域名都算）按**原字节**存到
  `assets/img/hub/<slug>/body-NN.jpg`，同一次同步里同一个文件只下一次；不套外框、不加水印。
  失败保留原 `src` 并在 stderr 打 `WARNING`，绝不写空链接。
- `sanitise_section()` 增加 `img_map` 参数；`trim_section()` 之后的正文不再把 `<img>` 整支删掉
  （此前标签白名单会删）。`hub_render._sections_html()` 把正文里的 `src="img/…"` 补成
  `ctx.asset("img/")`，与文档链接同一套 assets 前缀（页在 `en/products/` 下 → `../../assets/img/…`）。
- 本地实测：用线上 hub 3（`bopp-white-opaque`）包跑 `sync_hub.py --offline`，s01 两张对比图落
  `assets/img/hub/bopp-white-opaque/body-01.jpg`（80 029 B）/ `body-02.jpg`（66 010 B），sha256 与源
  文件一致；`hub_products.json` 里 `/api/data?media=` 命中 0；`generate_site.py` 出页后
  `build/check_site.py`：**broken_images=0**，173 个老产品页与 hub 1 页逐字节未变（只有新的 hub 3 页是新增）。
  用线上 hub 1 包复跑与改前代码输出对比：`products` 完全一致（本仓默认只收 `products[0]`，hub 3 不在此列）。
- 未部署：等下次攒批一起构建上线；构建器是 Cloudflare Pages 的 `build_pages.sh`。

### 2026-12-13：同步全部已发布新品（8 款）— `main` `d5466b2`，Pages `3a02e2eb`

- `build/sync_hub.py` 不再只取 `products[0]`：循环 `/api/hub/export?brand=apig` 里的每个包，
  逐款出 `assets/img|docs/hub/<slug>/` 与 `hub_products.json` 条目。
- 分类取 `pkg.category["apig-blog"].cat` → `site_data.CATEGORIES` 的 slug（8 款均为 `bopp-film`；
  没见过的键回落 `familyCode` 映射，再回落 `bopp-film`）。型号取 `pkg.subtitle`（只把
  `microns` 规范成 `µm`），搜索词由本品标题/副标题/分类/段落/关键词/参数拼成。
- 模板去「串味」：热复合膜专属的订货框（EVA 涂层 / Matt or glossy）、页头 LEDE、
  「更多热复合膜型号」只给热复合膜用；其余产品用各自 summary 与「更多 <品类> 型号」。
  正文按 s01、s02、s04–s08 顺序展示她写过的栏目（s03 走技术参数区、s09 由文档清单承担）。
- `hub_sync_lib.plain_summary()`：块级标签保留分词、行内 `<span>` 直接去掉，修掉
  「P earl escent」这类逐字分段。
- 构建：`sync_hub.py` → `generate_site.py` → `build_pages.sh dist`（885 文件）→
  `check_site.py dist` 全绿（broken_links/broken_images/lang_leak/bad_h1 = 0），394 条 sitemap。
- 部署：Git 自动构建（root `apig-website`、`bash build/build_pages.sh dist`、输出 `dist`）跑通
  `3eceaaf0`，再用 `wrangler pages deploy dist --project-name apig-blog` 推 `3a02e2eb`（884 文件全部已存在）。
- **导出接口已锁**：东渐生产 Worker 已配置 `HUB_EXPORT_KEY`，此后本机构建必须先有该环境变量
  （保险箱 `HUB_EXPORT_KEY`），否则 `/api/hub/export` 返回 401。`build_pages.sh` 不拉导出，Git 自动构建不受影响。

## 2026-12-17：#76 发布拦截清理后上线（hub 31，23 款 hub 新品）

- 起因：东渐后台 `#76 BOPP shrinkage film inserts the tear tape` 发布报「发布前校验未通过，已整单停止」，拦的是亚太侧 `rawLint`（`descEn` 里 `AEC GROUP` / `Anhui Eastern Communication Imp. & Exp. Co., Ltd.`）。东渐 D1 按 #312/#22/#24 口径洗净，S1–S5 尺寸、包装、纸箱、净毛重与 20′/40′ 装载量全部保留，七站发布 revision 5、hash `eb6b8ea0`。
- `python3 build/sync_hub.py`（23 款，0 skipped，5 docs / 6 images）→ `python3 build/generate_site.py`（426 页、424 条 sitemap）→ `bash build/build_pages.sh dist`（1091 文件）→ `wrangler pages deploy dist --project-name apig-blog --branch main`，部署 `b9825036`。
- `check_site.py dist` 报 11 条 lang_leak：全部是 hub 页里她自己的中文 PDF 原名（`BOPP片膜带拉线.pdf`）与 `hub-bopp-heatseal` 的参数行，与 12-16 已上线的那 22 款同型，非本轮新增；broken_links / broken_images / bad_h1 均为 0。
- 验证：`/en|zh/products/hub-bopp-tobacco-matte` 200，5 份 ④B PDF 全部 200 且保留原名，`/assets/img/hub/bopp-tobacco-matte/00.jpg` 与亚太主站同源。

## 2026-12-19：#76 差异化改版 + 产品名路径上线（hub 31，23 款 hub 新品）
- 东渐 D1 将 `#76` 路径由 `bopp-tobacco-matte` 改为 `bopp-shrinkage-film-inserts-the-tear-tape`，正文按香烟小盒/条盒预裁平张收缩膜重写 Key Features/Applications，补全 techSpecs（S1–S5、170×120、289×345、纸箱与 20′/40′ 装柜）、applications、packaging，七站发布 revision 7、hash `0083a02a5617`（原 rev 5 `eb6b8ea0`）。
- 本仓：`sync_hub.py` 后用 #76 新条目替换旧条目（另 1 款 #313 hub 32 刚发布未纳入本轮重建），删除旧 `assets/{img,docs}/hub/bopp-tobacco-matte` 与旧页，`generate_site.py` 生成新页并在 `_redirects` 加 4 条 301（en/zh 无 `.html` 与 `.html`），`build_pages.sh dist`（1091 文件）→ `wrangler pages deploy dist --project-name apig-blog --branch main`，部署 `541f8ee0`。
- `check_site.py dist`：broken_links=0 / broken_images=0 / bad_h1=0，11 条 lang_leak 与 12-17 同型（中文 PDF 原名与旧参数行，含本轮 #76 的 `BOPP片膜带拉线.pdf` 原名）。
- 验证：`/en|zh/products/hub-bopp-shrinkage-film-inserts-the-tear-tape` 200，旧 `hub-bopp-tobacco-matte` 301 → 新地址；5 份 ④B PDF 全 200 保留原名。

## 2026-12-19：#313 #314 #315 整理差异化并上线七站（hub 32/33/36，26 款 hub 新品）
- 东渐 D1 整理三款：`#313`（hub 32，双面丙烯酸BOPP涂布膜）改名 `Both Side Acrylic Coated BOPP Film 30microns`、路径 `both-side-acrlyic-coated-film-30microns` → `both-side-acrylic-coated-bopp-film-30microns`、family_code OTHER→BOPP，清理 #156 残留 174KB 旧参数表并重建中英参数表与要点；`#314`（hub 33，丙烯酸单面涂布BOPP膜）清理 Gemini DOM 并重建参数表，PDF 沿用 #313 的 5+5 份；`#315`（hub 36，PE 泡棉胶带母卷和小卷）接入自有 6 图、技术表合并「标准系列范围 + 1.00 mm 代表规格」、thickness 100 Mic→0.5–5.0 mm。东渐后台七站发布：hub 32 rev 11、hub 33 rev 4、hub 36 rev 4。
- 本仓：`python3 build/sync_hub.py`（26 款，0 skipped）→ `python3 build/generate_site.py`（432 页，430 sitemap）→ `bash build/build_pages.sh dist`（1125 文件）→ `wrangler pages deploy dist --project-name apig-blog --branch main`，部署 `ee5d0437`（commit `3f282eb`）。
- `sync_hub.py`：无 APIG PDF 的产品（#315）不再跳过，页面照常生成（`hub_render._documents` 对 0 文档有兜底）；`generate_site.py`：旧拼写 `hub-both-side-acrlyic-coated-film-30microns` → 新路径 301（en/zh，含 `.html` 共 4 条）。
- `check_site.py dist`：broken_links=0 / broken_images=0 / bad_h1=0；13 条 lang_leak（原 11 条 + 2 条新增 PDF 英文原名 `APIG Two sides acrylic coated sealable BOPP film COA(CN-EN).pdf`，均为她自己的 PDF 原名，同型）。
- 验证：`/en|zh/products/hub-both-side-acrylic-coated-bopp-film-30microns`、`hub-one-side-acrylic-coated-heatseal-bopp-film`、`hub-pe-foam-tape-jumbo-rolls-and-finished-smaller-rolls` 全 200；#313/#314 各 5 份 ④B PDF（200）、6 图；#315 0 PDF、6 图；旧拼写 301 → 新地址。
