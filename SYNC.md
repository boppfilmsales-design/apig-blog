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
