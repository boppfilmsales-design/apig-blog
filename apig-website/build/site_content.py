# -*- coding: utf-8 -*-
"""Long-form editorial content for the pages added in the 2026 redesign.

Everything here is written for both languages and kept out of the renderers so
the copy can be revised without touching layout code.

Verified company facts used below (confirmed with the owner, 2026-11-15):
  * the group manufacturing base has 4 plants, ~300 acres, ~1,200 employees
    (68 senior technical staff) and ~RMB 208 million of cumulative investment;
  * the company makes BOPP, BOPET and CPP on its own lines and runs coating,
    slitting, rewinding and tape converting in-house;
  * contact details as they appear on the existing pages.

Anything that varies per order (MOQ, lead time, payment terms, port) is
described as "agreed per order" rather than invented.
"""

# --------------------------------------------------------------- home page ---
KEY_FACTS = {
    "en": [
        ("Lines", "BOPP · BOPET · CPP"),
        ("Gauge", "4.5 – 52 µm by grade"),
        ("Export", "80+ countries"),
        ("Quality", "ISO-certified QMS"),
    ],
    "zh": [
        ("产线", "BOPP · BOPET · CPP"),
        ("厚度", "按牌号 4.5 – 52 微米"),
        ("出口", "80 多个国家"),
        ("质量", "ISO 认证体系"),
    ],
}

GRADE_FAMILIES = [
    {
        "slug": "bopp-film",
        "en": ("BOPP film", "Plain, heat-sealable, matte, metallised and tape-grade biaxially "
                            "oriented polypropylene from 12 to 52 microns for printing, lamination "
                            "and overwrap."),
        "zh": ("BOPP 薄膜", "平膜、可热封、哑光、镀铝与胶带级双向拉伸聚丙烯，厚度 12–52 微米，"
                            "适用于印刷、复合与缠绕包装。"),
        "img": "501_0.jpg",
    },
    {
        "slug": "bopet-film",
        "en": ("BOPET film", "Thin-gauge polyester base film from 4.5 microns for thermal transfer "
                             "ribbons, label stock and metallised structures."),
        "zh": ("BOPET 薄膜", "薄型聚酯基膜，最薄 4.5 微米，用于热转印色带、标签材料与镀铝结构。"),
        "img": "503_0.jpg",
    },
    {
        "slug": "bopa-bops-cpp",
        "en": ("CPP, BOPA & BOPS", "Cast polypropylene and companion films for stand-up pouches, "
                                   "retort packs and paper or film laminations."),
        "zh": ("CPP、BOPA 与 BOPS", "流延聚丙烯及配套薄膜，用于自立袋、蒸煮包装与纸张/薄膜复合。"),
        "img": "505_0.jpg",
    },
    {
        "slug": "tape-jumbo",
        "en": ("Adhesive tape", "BOPP jumbo rolls and finished adhesive tapes in water-based acrylic, "
                                "solvent and hot-melt systems."),
        "zh": ("胶粘带", "BOPP 大卷与成品胶带，涵盖水性丙烯酸、溶剂型与热熔胶体系。"),
        "img": "504_0.jpg",
    },
    {
        "slug": "coating-film",
        "en": ("Coating & speciality", "Soft-touch, anti-fog, printable and functional coating films "
                                       "tuned to the end use rather than to a catalogue number."),
        "zh": ("涂布与特种膜", "绒感软触、防雾、可打印与功能性涂布膜，按终端用途定制而非常规目录品。"),
        "img": "516_0.jpg",
    },
    {
        "slug": "ttr-labels",
        "en": ("TTR & labels", "4.5 micron thermal transfer ribbon base film, finished ribbons, labels "
                               "and barcode printer consumables."),
        "zh": ("热转印与标签", "4.5 微米热转印色带基膜、成品色带、标签与条码打印耗材。"),
        "img": "502_0.jpg",
    },
]

PROCESS_STEPS = {
    "en": [
        ("Enquiry and grade match",
         "Tell us the end use, thickness, width and monthly volume. You get a grade recommendation "
         "and a price from the export desk within one working day."),
        ("Specification agreed",
         "Treatment level, seal window, core, roll geometry and packing are confirmed in writing "
         "before anything is produced."),
        ("Sample or trial reel",
         "Sample lengths or trial reels travel by courier so the film is proven on your own line, "
         "not on a data sheet."),
        ("Production with in-line control",
         "The order runs with in-line gauging, defect inspection and corona monitoring; every reel "
         "keeps the identity of its line and resin lot."),
        ("Inspection and documents",
         "Finished reels are tested for thickness, tensile strength, haze, coefficient of friction "
         "and surface tension. COA and certificates are prepared with the shipment."),
        ("Loading and follow-up",
         "Rolls ship palletised and moisture-wrapped by sea, rail or air, with loading photos and "
         "shipping documents sent the same day."),
    ],
    "zh": [
        ("询盘与牌号匹配",
         "告诉我们终端用途、厚度、宽度与月用量，外贸部门将在一个工作日内给出牌号建议与报价。"),
        ("确认规格",
         "处理度、热封窗口、纸芯、卷材几何尺寸与包装方式在生产前以书面形式确认。"),
        ("样品或试机卷",
         "样品段或试机卷通过快递寄出，让薄膜在您自己的产线上得到验证，而不是停留在参数表上。"),
        ("在线控制的批量生产",
         "生产中配在线测厚、缺陷检测与电晕监控，每一卷都保留其产线与原料批次的标识。"),
        ("检验与单证",
         "成品卷检测厚度、抗拉强度、雾度、摩擦系数与表面张力，检测报告与各类证书随货准备。"),
        ("装柜与跟踪",
         "托盘化、防潮包装后经海运、铁路或空运出运，装柜照片与装运单据当日发送。"),
    ],
}

MANUFACTURING_FACTS = {
    "en": [
        ("4", "manufacturing plants in the group base"),
        ("≈300", "acres of production site in Hefei"),
        ("≈1,200", "employees, including 68 senior technicians"),
        ("RMB 208m", "cumulative investment in plant and lines"),
    ],
    "zh": [
        ("4", "座自有工厂形成制造基地"),
        ("约 300", "英亩生产基地（合肥）"),
        ("约 1,200", "名员工，含 68 名高级技术骨干"),
        ("2.08 亿元", "累计设备与产线投资"),
    ],
}

HOME_CAPABILITY = {
    "en": {
        "kicker": "How we work",
        "title": "From enquiry to container, without a handover",
        "sub": "One team owns the grade all the way through: the same people who quote it also "
               "produce, test and load it.",
    },
    "zh": {
        "kicker": "我们的流程",
        "title": "从询盘到装柜，全程一个团队负责",
        "sub": "同一组人负责报价、生产、检测与装柜，牌号从确认到出运不会中途换手。",
    },
}

HOME_MANUFACTURING = {
    "en": {
        "kicker": "Manufacturing base",
        "title": "Our own lines in Hefei, not a broker's catalogue",
        "sub": "BOPP, BOPET and CPP are produced, coated, slit and packed on site, which is why a "
               "specification agreed once keeps holding on repeat orders.",
        "body": [
            "The group manufacturing base in Hefei, Anhui Province, runs film lines, coating, "
            "metallising, slitting and tape converting together on one site. That matters to buyers "
            "for a simple reason: when a grade needs a different corona level or a tighter thickness "
            "tolerance, the change is made on the line rather than negotiated with a third party.",
            "In-line gauging across the web, defect inspection and controlled winding keep a reel "
            "consistent from core to surface. Every reel carries a production identity that traces it "
            "back to its line and its resin lot, so a question six months after delivery can be "
            "answered with evidence rather than with a guess.",
        ],
        "points": [
            "BOPP biaxial lines from 12 µm for printing, lamination and tape grades",
            "BOPET lines down to 4.5 µm for thermal transfer ribbons and label stock",
            "CPP casting, coating, metallising partners and slitting on the same site",
            "Cutting, rewinding and tape converting for finished-roll customers",
        ],
    },
    "zh": {
        "kicker": "制造基地",
        "title": "合肥自有产线，而不是中间商目录",
        "sub": "BOPP、BOPET 与 CPP 在厂内完成生产、涂布、分切与包装，因此一次确认的规格能在重复订单中持续保持。",
        "body": [
            "集团制造基地坐落于安徽合肥，制膜、涂布、镀铝、分切与胶带加工集中在同一园区。这对采购方的意义很直接："
            "当某个牌号需要不同的电晕处理度或更紧的厚度公差时，改动发生在产线上，而不是与第三方反复协商。",
            "全幅在线测厚、缺陷检测与张力控制，让每一卷从纸芯到表面保持一致。每一卷都带有可追溯至产线与原料批次的生产标识，"
            "因此交付半年后出现的问题，可以用数据回答，而不是靠猜测。",
        ],
        "points": [
            "BOPP 双向拉伸产线自 12 微米起，覆盖印刷、复合与胶带级",
            "BOPET 产线最薄 4.5 微米，服务热转印色带与标签材料",
            "CPP 流延、涂布、镀铝协作与分切同址完成",
            "分切、复卷与胶带加工，支持成品卷客户",
        ],
    },
}

# ------------------------------------------------------------------ about ---
ABOUT = {
    "en": {
        "intro": ("Asia Pacific Industry Group Co., Limited is a Chinese manufacturer of flexible "
                  "packaging films, based in Hefei, Anhui Province. The company runs BOPP, BOPET and "
                  "CPP film lines together with coating, slitting, rewinding and tape converting, and "
                  "supplies converters, printers and brand owners in more than 80 countries. The film "
                  "business works alongside the group company at www.apigcl.com, which serves the "
                  "wider industrial community."),
        "story": ("The company began by supplying packaging materials to converters and progressively "
                  "moved upstream into film production. That history still shapes how it works: much "
                  "of the business is technical problem-solving for a converter who needs a specific "
                  "grade running reliably on their own equipment, rather than a catalogue purchase. "
                  "Production is organised around audited lines with in-line gauge and defect control, "
                  "so a specification agreed once keeps holding over repeat orders."),
        "capability": ("We produce biaxially oriented polypropylene, biaxially oriented polyester "
                       "and cast polypropylene, plus coating, metallising, printing and converting "
                       "support. In-house capability covers corona treatment selection, coating, "
                       "slitting, rewinding and finished-roll conversion. Typical output serves "
                       "flexible packaging, labelling and thermal transfer ribbon converters, "
                       "print-and-lamination houses and the distributors who supply them."),
        "quality": ("Quality management runs under an ISO-certified system covering incoming raw "
                    "material, in-process gauging, defect inspection, finished-reel testing and "
                    "traceability. Every reel carries a production identity that traces it back to "
                    "its line and raw-material lot. Food-contact declarations, REACH and RoHS "
                    "statements and certificates of analysis are available per grade, and the "
                    "documentation is agreed before production rather than assembled afterwards."),
        "export": ("Orders are shipped by our own export desk from Chinese ports, by sea, rail or "
                   "air, on terms agreed per order. Loading photos, packing lists and shipping "
                   "documents follow the same day the container leaves, and the technical contact who "
                   "quoted the grade stays with the order until it is delivered."),
        "markets": ("Europe · North America · South America · Middle East · South-East Asia · Africa"),
    },
    "zh": {
        "intro": ("亚太工业集团有限公司是位于安徽合肥的柔性包装薄膜制造企业。公司拥有 BOPP、BOPET 与 CPP 产线，"
                  "并具备涂布、分切、复卷与胶带加工能力，产品供应全球 80 多个国家的转换商、印刷企业与品牌商。"
                  "薄膜业务与集团公司 www.apigcl.com 并行，后者服务于更广泛的工业客户群体。"),
        "story": ("公司从为转换商供应包装材料起步，逐步向上游延伸至薄膜生产。这段经历至今仍影响着公司的做事方式："
                  "大量业务是为转换商解决技术问题——让特定牌号在他们自己的设备上稳定运行——而不是简单的目录采购。"
                  "生产围绕经过审核的产线组织，配备在线测厚与缺陷检测，因此一次确认的规格可以在重复订单中长期保持。"),
        "capability": ("双向拉伸聚丙烯、双向拉伸聚酯与流延聚丙烯均由自有产线生产，电晕处理、涂布、镀铝、分切、"
                       "复卷与成品卷转换在同一园区完成。典型产出服务于软包装、标签与热转印色带转换企业、"
                       "印刷复合企业，以及为其供货的分销商。"),
        "quality": ("质量管理体系通过 ISO 认证，覆盖原料进厂、在制测厚、缺陷检验、成品卷测试与可追溯性。"
                    "每一卷都可回溯至对应产线与原料批次。各牌号均可提供食品接触声明、REACH 与 RoHS 声明及检测报告，"
                    "相关文件在生产前即确认，而非事后补齐。"),
        "export": ("订单由自有外贸部门从中国港口以海运、铁路或空运方式出运，具体条款按单确认。"
                   "装柜照片、装箱单与装运单据在货柜离厂当日发送；负责报价的技术联系人会一直跟进到交付完成。"),
        "markets": ("欧洲 · 北美 · 南美 · 中东 · 东南亚 · 非洲"),
    },
}

# ---------------------------------------------------------------- ordering ---
ORDERING = {
    "en": {
        "title": "Ordering this grade",
        "lede": "How a first order usually runs. Exact figures for your grade, width and volume are "
                "confirmed in the quotation.",
        "items": [
            ("Samples", "Sample lengths or a trial reel, sent with the technical data sheet."),
            ("Minimum order", "Set per grade and width; trial quantities are possible on most grades."),
            ("Lead time", "Written on the order confirmation — stock grades leave first."),
            ("Packing", "Palletised, corner-protected and moisture-wrapped; customer labels on request."),
            ("Documents", "Invoice, packing list, B/L, certificate of origin, COA and declarations."),
            ("Delivery", "FOB, CIF or DDP as agreed; sea, rail or air."),
        ],
        "cta": "Ask about this grade",
    },
    "zh": {
        "title": "本牌号的订货方式",
        "lede": "首次订货的常规流程如下，具体数量、宽度与交期以报价单确认的数值为准。",
        "items": [
            ("样品", "可提供样品段或试机卷，随附技术参数表。"),
            ("起订量", "按牌号与宽度确定，多数牌号可接受试单数量。"),
            ("交期", "写入订单确认书；常备库存牌号优先发运。"),
            ("包装", "托盘化、护角加防潮包装，可按客户要求贴标。"),
            ("单证", "发票、装箱单、提单、原产地证、检测报告与各类声明。"),
            ("交货", "按单确认 FOB、CIF 或 DDP，海运、铁路或空运。"),
        ],
        "cta": "咨询本牌号",
    },
}

# --------------------------------------------------------------------- faq ---
FAQ_ITEMS = {
    "en": [
        ("Do you manufacture the film yourselves, or buy it in?",
         "We manufacture it. BOPP, BOPET and CPP are produced on our own lines, and coating, "
         "slitting, rewinding and tape converting run in-house as well. Orders are quoted and shipped "
         "by our own export desk, so there is no intermediary between the production line and your "
         "delivery."),
        ("What is the minimum order quantity?",
         "It depends on the grade, the width and whether the material is in stock. Trial quantities "
         "are possible on most grades, and repeat orders can start from a single pallet. The exact "
         "figure is confirmed with the quotation for your specification."),
        ("Can I get a sample before I place an order?",
         "Yes. Sample lengths and trial reels are available for almost every grade and are sent by "
         "courier together with the technical data sheet, so you can run the material on your own "
         "equipment before committing to a volume order."),
        ("How long is the lead time?",
         "Stock grades usually leave within days. Made-to-order grades are quoted per order once "
         "width, core, thickness and quantity are fixed, and the confirmed date is written on the "
         "order confirmation rather than estimated on the phone."),
        ("Which documents come with a shipment?",
         "Invoice, packing list, bill of lading and certificate of origin as standard. Where the "
         "grade requires it, a certificate of analysis, food-contact declaration, REACH and RoHS "
         "statements are added. Preferential certificates of origin for reduced tariff treatment are "
         "issued on request."),
        ("Can you produce custom widths, cores and roll lengths?",
         "Yes. Slitting to your width, core diameter, roll length and maximum roll diameter is part "
         "of normal production rather than a special project. Send the geometry your unwind and "
         "sealing equipment actually accepts."),
        ("Which thicknesses and widths can you supply?",
         "It is grade-specific: BOPET for thermal transfer ribbons starts at 4.5 µm, BOPP for "
         "printing and lamination runs from about 12 to 52 µm, and CPP covers the pouch and "
         "lamination range. Each catalogue page lists the range for that grade, and the tolerance is "
         "confirmed in the quotation."),
        ("How do you control quality?",
         "Incoming resin is inspected, thickness is gauged in-line across the web, corona treatment "
         "is monitored, and finished reels are tested for tensile strength, elongation, haze, gloss, "
         "coefficient of friction, seal strength and surface tension. Every reel is traceable to its "
         "production line and resin lot."),
        ("What are your payment and delivery terms?",
         "Both are agreed per order and written into the contract before production starts. Delivery "
         "can be arranged FOB, CIF or DDP depending on what suits your import setup."),
        ("Where do you ship from?",
         "Shipments leave from Chinese ports by sea; urgent or small lots can go by air, and rail is "
         "an option for inland destinations. Port, route and consolidation are chosen with you when "
         "the order is confirmed."),
        ("Do you supply small converters or first-time film buyers?",
         "Yes. A first order can be a trial quantity, and our technical team will help write the "
         "specification if you are buying film for the first time — thickness, treatment side, seal "
         "window, core and roll geometry are the five things worth getting right first."),
        ("Do you work with distributors?",
         "Yes. Distributors are supplied on the same terms as converters, with documentation prepared "
         "for their market and the technical contact staying with the account."),
        ("Where is the film made?",
         "In Hefei, Anhui Province, at the group manufacturing base: four plants on roughly 300 "
         "acres, around 1,200 employees including 68 senior technical staff, and about RMB 208 "
         "million invested in plant and lines."),
    ],
    "zh": [
        ("薄膜是你们自己生产的，还是外购的？",
         "我们自己生产。BOPP、BOPET 与 CPP 在自有产线上制造，涂布、分切、复卷与胶带加工同样在厂内完成；"
         "订单由自有外贸部门报价与出运，产线与您的交付之间没有中间环节。"),
        ("起订量是多少？",
         "取决于牌号、宽度以及是否为常备库存。多数牌号可以接受试单数量，返单可以从一个托盘起。"
         "具体数字会在针对您规格的报价单中确认。"),
        ("下订单前可以先要样品吗？",
         "可以。几乎所有牌号都能提供样品段或试机卷，随附技术参数表通过快递寄出，"
         "让您在大批量下单前先在自有设备上试跑。"),
        ("交期一般多久？",
         "常备库存牌号通常数日内发运。定做牌号在宽度、纸芯、厚度与数量确定后按单报价，"
         "确认交期写入订单确认书，而不是电话里的估算。"),
        ("出货时提供哪些单证？",
         "常规提供发票、装箱单、提单与原产地证；按牌号需要，另附检测报告、食品接触声明、REACH 与 RoHS 声明。"
         "如需享受优惠关税，可申请签发相应的优惠原产地证。"),
        ("可以定制宽度、纸芯与卷长吗？",
         "可以。按需求分切宽度、纸芯直径、单卷长度与最大卷径属于常规生产范围，而非特殊项目。"
         "请提供您的开卷与封口设备实际可接受的卷材尺寸。"),
        ("能供应哪些厚度与宽度？",
         "按牌号而定：热转印色带用 BOPET 最薄自 4.5 微米起，印刷与复合用 BOPP 约 12–52 微米，"
         "CPP 覆盖软袋与复合常用区间。每个产品页面都列出该牌号的范围，公差在报价单中确认。"),
        ("质量如何控制？",
         "原料进厂检验，生产中对全幅厚度在线测厚，电晕处理实时监控；成品卷检测抗拉强度、伸长率、雾度、光泽度、"
         "摩擦系数、热封强度与表面张力。每一卷都可追溯至具体产线与原料批次。"),
        ("付款与交货条款是怎样的？",
         "均按单确认，并在生产开始前写入合同。交货可按 FOB、CIF 或 DDP 安排，取决于您的进口方式。"),
        ("从哪些港口出运？",
         "货物从中国港口以海运方式出运；急单或小批量可走空运，内陆目的地也可选择铁路。"
         "港口、路线与拼柜方式在确认订单时与您共同确定。"),
        ("是否供应小型转换企业或首次采购薄膜的客户？",
         "是。首次订单可以是试单数量；如果是第一次采购薄膜，技术团队会协助您编写规格——"
         "厚度、处理面、热封窗口、纸芯与卷材几何尺寸，是最值得先确认的五件事。"),
        ("是否与分销商合作？",
         "是。分销商与转换商适用同样的供货条件，并按目标市场准备单证，技术联系人持续跟进该客户。"),
        ("薄膜在哪里生产？",
         "在安徽合肥的集团制造基地生产：4 座工厂、约 300 英亩厂区、约 1,200 名员工（含 68 名高级技术骨干），"
         "设备与产线累计投资约 2.08 亿元。"),
    ],
}

# ---------------------------------------------------------- manufacturing ---
MANUFACTURING = {
    "en": {
        "lede": ("Film is made, coated, slit and packed on one site in Hefei. This page sets out what "
                 "runs on the lines, how the process is controlled and what travels with a shipment."),
        "sections": [
            {
                "id": "base",
                "kicker": "The base",
                "title": "A manufacturing base, not a sourcing office",
                "body": [
                    "The group manufacturing base in Hefei, Anhui Province, brings film production, "
                    "coating, metallising, slitting, rewinding and tape converting together on one "
                    "site. Four plants, roughly 300 acres and around 1,200 people — including 68 "
                    "senior technical staff — support a portfolio that runs from 4.5 micron BOPET for "
                    "thermal transfer ribbons to 52 micron BOPP for printing and lamination.",
                    "Working this way changes what a buyer can ask for. A different corona level, a "
                    "tighter thickness tolerance, a narrower slit width or a larger core is a "
                    "production instruction, not a negotiation with a third party. It also means the "
                    "person answering a technical question has walked the line the film came off.",
                ],
                "bullets": [
                    "BOPP biaxial lines — printing, lamination, matte, metallised and tape grades",
                    "BOPET lines — thin-gauge base film for thermal transfer ribbons and labels",
                    "CPP casting — general, retort and lamination grades",
                    "Coating and metallising — soft-touch, anti-fog and high-barrier structures",
                    "Slitting, rewinding and tape converting for finished-roll customers",
                ],
            },
            {
                "id": "control",
                "kicker": "Process control",
                "title": "What is controlled, and where",
                "body": [
                    "Film faults are rarely random: they come from resin, from temperature, from "
                    "tension or from treatment decay. Each of those is measured as the web runs, so a "
                    "deviation is corrected on the line instead of being discovered on a customer's "
                    "sealing jaw three weeks later.",
                ],
                "steps": [
                    ("Resin intake", "Incoming resin is inspected and identified by lot before it "
                                     "enters the extruder."),
                    ("Extrusion and filtration", "Melt temperature, pressure and filtration are held "
                                                 "within set windows to keep gels and specks out."),
                    ("Orientation or casting", "Machine and transverse orientation (BOPP, BOPET) or "
                                               "chill-roll casting (CPP) sets the mechanical profile."),
                    ("In-line gauging", "Thickness is measured continuously across the full web width, "
                                        "not at a single point."),
                    ("Corona and winding", "Treatment level and winding tension are monitored so the "
                                           "reel stays printable and stable to the core."),
                    ("Finishing and packing", "Reels are trimmed, slit, labelled, wrapped and palletised "
                                              "with a production identity kept on every roll."),
                ],
            },
            {
                "id": "quality",
                "kicker": "Quality and documents",
                "title": "Tested against the numbers you were quoted",
                "body": [
                    "Quality management runs under an ISO-certified system. Finished reels are tested "
                    "against the properties a buyer actually specified, using the methods referenced on "
                    "our data sheets, and the results travel with the shipment as a certificate of "
                    "analysis.",
                ],
                "table": {
                    "head": ["Property", "Typical method", "Why it matters"],
                    "rows": [
                        ["Thickness and tolerance", "GB/T 1003 / micrometer", "Line speed, seal window, yield per kilogram"],
                        ["Tensile strength and elongation", "GB 13022", "Web breaks on high-speed form-fill-seal lines"],
                        ["Haze and gloss", "GB 2410 / GB 8807", "Shelf appearance and print contrast"],
                        ["Coefficient of friction", "GB 10006", "Slip, stacking and automatic bag making"],
                        ["Surface tension (treatment)", "GB/T 14216", "Ink and adhesive adhesion, print rub-off"],
                        ["Seal strength", "In-house seal tester", "Leak-free packs at your dwell time and temperature"],
                    ],
                },
                "bullets": [
                    "Certificate of analysis per batch, traced to line and resin lot",
                    "Food-contact declarations, REACH and RoHS statements available per grade",
                    "Certificates of origin, including preferential certificates on request",
                    "Documentation agreed before production rather than assembled afterwards",
                ],
            },
            {
                "id": "delivery",
                "kicker": "Packing and delivery",
                "title": "How the rolls reach you",
                "body": [
                    "Film is packed for the journey it is actually making, not for a warehouse shelf. "
                    "Rolls are palletised with corner protection and moisture-barrier wrapping, "
                    "container loading is planned by roll diameter, and the export desk sends loading "
                    "photos with the shipping documents the day the container leaves.",
                ],
                "bullets": [
                    "Palletised rolls, corner protectors, stretch and moisture-barrier wrap",
                    "Customer labels and neutral packing where the market requires it",
                    "Container loading plan by roll diameter and weight, with photos",
                    "Invoice, packing list, B/L, certificate of origin and COA in one document set",
                    "FOB, CIF or DDP delivery terms agreed per order",
                    "Sea freight as standard; air or rail for urgent and inland shipments",
                ],
            },
        ],
    },
    "zh": {
        "lede": ("薄膜在合肥同一园区内完成生产、涂布、分切与包装。本页说明产线上跑什么、过程如何控制，"
                 "以及出货时随货提供哪些文件。"),
        "sections": [
            {
                "id": "base",
                "kicker": "制造基地",
                "title": "是制造基地，不是采购办事处",
                "body": [
                    "集团制造基地位于安徽合肥，把制膜、涂布、镀铝、分切、复卷与胶带加工集中在同一园区。"
                    "4 座工厂、约 300 英亩厂区、约 1,200 名员工（含 68 名高级技术骨干），"
                    "支撑从 4.5 微米热转印色带用 BOPET 到 52 微米印刷复合用 BOPP 的完整产品线。",
                    "这种组织方式改变了采购方可以提出的要求：不同电晕处理度、更紧的厚度公差、更窄的分切宽度或更大的纸芯，"
                    "都是生产指令，而不是与第三方的谈判。这也意味着回答技术问题的人，亲自走过生产那卷薄膜的产线。",
                ],
                "bullets": [
                    "BOPP 双向拉伸产线——印刷、复合、哑光、镀铝与胶带级",
                    "BOPET 产线——热转印色带与标签用薄型基膜",
                    "CPP 流延——通用、蒸煮与复合级",
                    "涂布与镀铝——绒感触感、防雾与高阻隔结构",
                    "分切、复卷与胶带加工，服务成品卷客户",
                ],
            },
            {
                "id": "control",
                "kicker": "过程控制",
                "title": "控制什么，在哪里控制",
                "body": [
                    "薄膜缺陷很少是随机的：它们来自原料、温度、张力或处理效果的衰减。这些参数在走膜过程中被持续测量，"
                    "偏差在产线上就被纠正，而不是三周后在客户端的热封钳上才被发现。",
                ],
                "steps": [
                    ("原料进厂", "进厂树脂在进入挤出机前完成检验并按批次标识。"),
                    ("挤出与过滤", "熔体温度、压力与过滤精度控制在设定窗口内，避免凝胶与杂质。"),
                    ("拉伸或流延", "纵横向拉伸（BOPP、BOPET）或冷辊流延（CPP）决定薄膜的力学性能。"),
                    ("在线测厚", "全幅宽度连续测厚，而不是只测一个点。"),
                    ("电晕与收卷", "处理度与收卷张力实时监控，确保整卷从纸芯到表面都可印刷、状态稳定。"),
                    ("分切与包装", "切边、分切、贴标、包装与托盘化，每一卷都保留生产标识。"),
                ],
            },
            {
                "id": "quality",
                "kicker": "质量与文件",
                "title": "按报价单上的数字检测",
                "body": [
                    "质量管理体系通过 ISO 认证。成品卷按客户实际指定的性能项目检测，采用参数表上引用的方法，"
                    "检测结果以检测报告形式随货提供。",
                ],
                "table": {
                    "head": ["检测项目", "常用方法", "为什么重要"],
                    "rows": [
                        ["厚度与公差", "GB/T 1003 / 千分尺", "影响线速、热封窗口与每公斤出成"],
                        ["抗拉强度与伸长率", "GB 13022", "高速成型封口线上的断膜风险"],
                        ["雾度与光泽度", "GB 2410 / GB 8807", "货架外观与印刷对比度"],
                        ["摩擦系数", "GB 10006", "滑爽性、堆叠与自动制袋"],
                        ["表面张力（处理度）", "GB/T 14216", "油墨与胶粘剂附着、印刷耐磨"],
                        ["热封强度", "厂内热封测试仪", "在您的温度与停留时间下不漏包"],
                    ],
                },
                "bullets": [
                    "每批次检测报告，可追溯至产线与原料批次",
                    "按牌号提供食品接触声明、REACH 与 RoHS 声明",
                    "原产地证，含按需申请的优惠原产地证",
                    "相关文件在生产前确认，而非事后补齐",
                ],
            },
            {
                "id": "delivery",
                "kicker": "包装与交付",
                "title": "卷材如何送达您手中",
                "body": [
                    "包装按实际运输方式设计，而不是按仓库货架。卷材托盘化并加护角与防潮膜，"
                    "装柜按卷径规划，外贸部门在货柜离厂当日随装运单据发送装柜照片。",
                ],
                "bullets": [
                    "托盘化卷材，配护角、缠绕膜与防潮包装",
                    "按市场要求提供客户标签与中性包装",
                    "按卷径与重量制定装柜方案，并提供照片",
                    "发票、装箱单、提单、原产地证与检测报告成套提供",
                    "FOB、CIF 或 DDP 交货条款按单确认",
                    "常规海运，急单与内陆订单可空运或铁路",
                ],
            },
        ],
    },
}

# ----------------------------------------------------------- film selection ---
SELECTION = {
    "en": {
        "lede": ("Every film family answers a different question. This page lays the five common "
                 "families side by side on the properties that decide line performance and pack "
                 "life, then maps them to typical packs."),
        "compare_head": ["Film", "Moisture barrier", "Sealable", "Stiffness",
                         "Print & metal adhesion", "Heat resistance", "Typical uses"],
        "compare_rows": [
            ["BOPP||Biaxially oriented polypropylene", "Good", "Grades available", "High",
             "Excellent after corona", "Moderate", "Print and lamination film, labels, overwrap, tape"],
            ["BOPET||Biaxially oriented polyester", "Good", "Grades available", "Very high",
             "Excellent", "High", "TTR base film, label face stock, metallised structures"],
            ["CPP||Cast polypropylene", "Very good", "Yes, inherent", "Low to moderate",
             "Good", "High (retort grades)", "Pouches, retort packs, lamination sealant layer"],
            ["BOPA||Biaxially oriented polyamide", "Moderate", "Grades available", "Moderate",
             "Good", "High", "Puncture-resistant packs, vacuum and retort structures"],
            ["BOPS||Biaxially oriented polystyrene", "Moderate", "No", "High",
             "Good", "Low", "Thermoformed trays, display packs, print applications"],
            ["Metallised / coated||Vacuum metallised or functional coated film", "Very high",
             "Grades available", "Depends on base", "Depends on coating", "Depends on base",
             "High-barrier packs, soft-touch and anti-fog surfaces"],
        ],
        "matrix_title": "Which film for which pack",
        "matrix_legend": "● usual choice   ○ possible   — not typical",
        "matrix_head": ["Pack or application", "BOPP", "BOPET", "CPP", "BOPA", "Tape / TTR"],
        "matrix_rows": [
            ["Snack and confectionery bags", "●", "○", "●", "○", "—"],
            ["Bakery, flower and gift wrap", "●", "○", "—", "—", "—"],
            ["Stand-up and retort pouches", "○", "●", "●", "●", "—"],
            ["Labels and wrap-around labels", "●", "●", "○", "—", "—"],
            ["Thermal transfer ribbons", "—", "●", "—", "—", "●"],
            ["Carton sealing tape", "●", "○", "—", "—", "●"],
            ["Metallised high-barrier structures", "●", "●", "○", "○", "—"],
            ["Lamination and print protection", "●", "●", "○", "○", "—"],
        ],
        "questions_title": "Five questions that decide the film",
        "questions": [
            ("What has to be kept out, or kept in?",
             "Moisture, oxygen, aroma and light each point at a different structure. A dry snack "
             "cares about moisture; coffee and nuts care about oxygen as well."),
            ("Does the pack have to seal itself?",
             "If the film is the sealant layer, you need a sealable grade — CPP or a heat-sealable "
             "BOPP — rather than a base film that needs a lamination."),
            ("What will the pack go through?",
             "Retort, freezing, vacuum, abrasion in transit: each changes the mechanical requirement "
             "far more than a price difference does."),
            ("How will it be printed?",
             "Corona-treated BOPP and BOPET print sharply; treatment level, side and age decide "
             "whether the ink stays on."),
            ("What does your line actually accept?",
             "Core size, roll diameter, web width and the seal window of the machine are hard "
             "constraints. A perfect film in the wrong geometry stops the line."),
        ],
        "note": ("This page is a starting point, not a specification. Send the pack description and "
                 "our technical team will propose a structure and a grade, with samples to prove it "
                 "on your line."),
    },
    "zh": {
        "lede": ("每一种薄膜回答的是不同的问题。本页把五种常用薄膜按决定产线表现与货架寿命的性能并列比较，"
                 "再对应到典型包装场景。"),
        "compare_head": ["薄膜", "阻湿性", "可热封", "挺度", "印刷与镀铝附着", "耐热性", "典型用途"],
        "compare_rows": [
            ["BOPP||双向拉伸聚丙烯", "良好", "有可热封牌号", "高", "电晕处理后极佳", "中等",
             "印刷复合膜、标签、缠绕包装、胶带"],
            ["BOPET||双向拉伸聚酯", "良好", "有可热封牌号", "很高", "极佳", "高",
             "热转印基膜、标签面材、镀铝结构"],
            ["CPP||流延聚丙烯", "很好", "自身可热封", "低至中等", "良好", "高（蒸煮级）",
             "软袋、蒸煮包装、复合热封层"],
            ["BOPA||双向拉伸尼龙", "中等", "有可热封牌号", "中等", "良好", "高",
             "抗穿刺包装、真空与蒸煮结构"],
            ["BOPS||双向拉伸聚苯乙烯", "中等", "否", "高", "良好", "低",
             "热成型托盘、展示包装、印刷应用"],
            ["镀铝 / 涂布||真空镀铝或功能涂布薄膜", "很高", "有可热封牌号", "取决于基材", "取决于涂层",
             "取决于基材", "高阻隔包装、绒感与防雾表面"],
        ],
        "matrix_title": "哪种包装用哪种薄膜",
        "matrix_legend": "● 常规选择　　○ 可行　　— 通常不用",
        "matrix_head": ["包装或应用", "BOPP", "BOPET", "CPP", "BOPA", "胶带 / 热转印"],
        "matrix_rows": [
            ["零食与糖果袋", "●", "○", "●", "○", "—"],
            ["面包、花束与礼品包装", "●", "○", "—", "—", "—"],
            ["自立袋与蒸煮袋", "○", "●", "●", "●", "—"],
            ["标签与缠绕标签", "●", "●", "○", "—", "—"],
            ["热转印色带", "—", "●", "—", "—", "●"],
            ["纸箱封箱胶带", "●", "○", "—", "—", "●"],
            ["镀铝高阻隔结构", "●", "●", "○", "○", "—"],
            ["复合与印刷保护", "●", "●", "○", "○", "—"],
        ],
        "questions_title": "决定选型的五个问题",
        "questions": [
            ("要阻挡什么，或保留什么？",
             "水汽、氧气、香气与光线分别指向不同的结构。干燥零食关注水汽，咖啡与坚果还要关注氧气。"),
            ("包装本身需要热封吗？",
             "如果薄膜就是热封层，就需要可热封牌号（CPP 或可热封 BOPP），而不是还需要再复合的基膜。"),
            ("包装要经历什么？",
             "蒸煮、冷冻、真空、运输中的摩擦——这些对力学性能要求的影响，远大于价格差异。"),
            ("如何印刷？",
             "电晕处理后的 BOPP 与 BOPET 印刷清晰；处理度、处理面与处理后的时效决定油墨是否留得住。"),
            ("您的产线实际能接受什么？",
             "纸芯尺寸、卷径、幅宽与设备热封窗口是硬约束。性能再好的薄膜，尺寸不对也会停线。"),
        ],
        "note": ("本页是选型起点，而非规格书。把包装描述发给我们，技术团队会给出结构与牌号建议，"
                 "并提供样品在您的产线上验证。"),
    },
}

# ------------------------------------------------------------- catalogue ---
CATALOGUE_INTRO = {
    "en": ("Every reference in the catalogue is a film we produce or convert ourselves: BOPP, BOPET "
           "and CPP base films, thermal transfer ribbon material, adhesive tapes, coating films and "
           "the machines and consumables that go with them. Filter by family or search by grade, "
           "model or application — each page carries the specification, the applications and the "
           "ordering route."),
    "zh": ("目录中的每一个型号都由我们自己生产或加工：BOPP、BOPET 与 CPP 基膜、热转印色带材料、胶粘带、"
           "涂布膜，以及配套的设备与耗材。可按产品族筛选，或按牌号、型号、应用检索——每个页面都包含规格、"
           "应用场景与订货方式。"),
}

# ------------------------------------------------------------- home copy ---
HOME_LEDE = {
    "en": ("Asia Pacific Industry Group manufactures BOPP, BOPET and CPP films — heat-seal, "
           "lamination, metallised, tear-tape and thermal-transfer grades — on its own lines in "
           "Hefei, Anhui, and ships them to packaging and printing converters in more than 80 "
           "countries."),
    "zh": ("亚太工业集团在安徽合肥自有产线生产 BOPP、BOPET 与 CPP 薄膜，涵盖热封、复合、镀铝、"
           "易撕胶带与热转印等牌号，供应全球 80 多个国家的包装与印刷转换企业。"),
}

HOME_HERO_NOTE = {
    "en": "Samples and trial reels available · reply within one working day",
    "zh": "可提供样品与试机卷 · 一个工作日内回复",
}

HOME_WHY_TITLE = {
    "en": "A grade that holds from the first reel to the millionth",
    "zh": "从第一卷到百万卷，规格始终如一",
}

HERO_H1 = {
    "en": "Engineered <em>BOPP, BOPET &amp; CPP</em> films, made on our own lines",
    "zh": "<em>BOPP、BOPET 与 CPP 薄膜</em>，合肥自有产线制造",
}
