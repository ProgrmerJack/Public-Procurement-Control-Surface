# China green public procurement: primary-text verification

Retrieved 2026-12-04. Copies of the source pages are in `/home/user/zdata/china_gpp/`, with SHA-256 hashes in `SHA256SUMS.txt`. The CSV summary is `/home/user/zdata/china_gpp/instruments.csv`.

Tags:
- **[read]**: I opened the official page or file and quote it verbatim.
- **[snippet]**: the claim rests on search-engine snippets only.

Translations are my own working translations.

Access notes:
- ccgp.gov.cn returned HTTP 403 with a CDN "ws-action: bot" header. I did not try to get around it, and used gov.cn, mof.gov.cn and ndrc.gov.cn copies of the same texts instead.
- npc.gov.cn and flk.npc.gov.cn did not serve readable statute text. The Government Procurement Law text comes from a MOF (jrs.mof.gov.cn) copy. The Tendering Law text comes from the Beijing municipal government portal and the MOFCOM law database. The Tendering Law regulation comes from the Ministry of Justice's national administrative-regulations database (xzfg.moj.gov.cn).
- cnca.gov.cn returned 403 to curl, so I read it through the web-fetch tool and did not save it.

---

## 1. 财库〔2019〕9号: execution mechanism for energy-saving and environmental-label products

- **Title:** 关于调整优化节能产品、环境标志产品政府采购执行机制的通知 [read]
- **Issuers:** 财政部、发展改革委、生态环境部、市场监管总局 (MOF, NDRC, MEE, SAMR) [read]
- **Date:** 成文日期 2019-02-01. In effect from 2019-04-01 (第六条: "本通知自2019年4月1日起执行"). [read]
- **Repeals:** It stopped the 22nd environmental-label list (财库〔2018〕70号) and the 24th energy-saving list (财库〔2018〕73号). [read]
- **Legal status:** a departmental normative document (部门规范性文件). gov.cn files it as 国务院部门文件, 公文种类 通知. [read]
- **In force on 2026-12-04:** I found no repeal.
  - The MOF Treasury Department (国库司) "规章制度" listing for 2023-2026 shows no replacement. [read]
  - MOF's 2025 statistics bulletin still reports "强制采购、优先采购节能节水产品" (see §8). [read]
  - MOF has not published a consolidated list of normative documents in force, so "in force" is my inference from these facts.
- **Buyers covered:** addressed to "有关中央预算单位，各省、自治区、直辖市、计划单列市财政厅（局）…" [read]. Through GPL Art. 2, it applies to all government-procurement purchasers at every level that use fiscal funds (各级国家机关、事业单位和团体组织).
- **Mechanism, quoted:**
  - "对政府采购节能产品、环境标志产品实施品目清单管理。…确定实施政府优先采购和强制采购的产品类别…以品目清单的形式发布并适时调整。不再发布'节能产品政府采购清单'和'环境标志产品政府采购清单'。" [read]
    - EN: Catalogue-based management. The products subject to preferential or mandatory purchase are published as category catalogues; product-by-product lists are discontinued.
  - "采购人拟采购的产品属于品目清单范围的，采购人及其委托的采购代理机构应当依据国家确定的认证机构出具的、处于有效期之内的节能产品、环境标志产品认证证书，对获得证书的产品实施政府优先采购或强制采购。" [read]
    - EN: Where a product falls in a catalogue category, purchasers shall give preferential or mandatory purchase to certified products, based on valid certificates from state-designated certification bodies.
  - "对于未列入品目清单的产品类别，鼓励采购人综合考虑节能、节水、环保、循环、低碳、再生、有机等因素…在采购需求中提出相关绿色采购要求" [read]
    - EN: For categories outside the catalogues, purchasers are *encouraged* to set green requirements.
- **Numeric targets:** none.
- **Mandatory or preferential:** both. Which items are mandatory is set by the catalogues (see §2 and §3).

## 2. 财库〔2019〕19号: energy-saving product catalogue (节能产品政府采购品目清单)

- **Title:** 关于印发节能产品政府采购品目清单的通知 [read]
- **Issuers:** 财政部、发展改革委. Dated 2019-04-02. [read]
- **Copies:**
  - MOF original: gks.mof.gov.cn/ztztz/zhengfucaigouguanli/201904/t20190402_3211404.htm
  - Attachment PDF P020190404409422168443.pdf. It is byte-identical to the NDRC copy W020190910596127605503.pdf (same MD5).
- **Legal status:** departmental normative document. Instruction: "请遵照执行" (please comply). [read]
- **In force:** no replacement catalogue is in the MOF Treasury Department listing through 2026-11. [read]
- **Mark used:** "★" only. The PDF contains no "☆". [read]
  - Footnote 3: "以"★"标注的为政府强制采购产品。" — Items marked ★ are products under mandatory government procurement. [read]
  - Footnote 1: "节能产品认证应依据相关国家标准的最新版本，依据国家标准中二级能效（水效）指标。" — Energy-saving certification uses the grade-2 efficiency threshold of the latest national standard. [read]
- **★ (mandatory) items, as extracted from the PDF** [read]. The PDF has 17 ★ marks in all.
  1. ★A02010104 台式计算机 (desktop computers)
  2. ★A02010105 便携式计算机 (notebook computers)
  3. ★A02010107 平板式微型计算机 (tablet computers)
  4. ★A0201060102 激光打印机 (laser printers)
  5. ★A0201060104 针式打印机 (dot-matrix printers)
  6. ★A0201060401 液晶显示器 (LCD monitors)
  7. ★A02052301 制冷压缩机 (refrigeration compressors), comprising:
     - 冷水机组 (chillers)
     - 水源热泵机组 (water-source heat pumps)
     - 溴化锂吸收式冷水机组 (lithium-bromide absorption chillers)
  8. ★A02052305 空调机组 (air-conditioning units), comprising:
     - 多联式空调 >14000W (multi-split, cooling capacity above 14,000 W)
     - 单元式空调 >14000W (unitary air conditioners above 14,000 W)
  9. ★A02052309 专用制冷、空调设备 (special refrigeration and AC equipment): 机房空调 (server-room air conditioners)
  10. ★A020609 镇流器 (ballasts): 管型荧光灯镇流器 (tubular fluorescent-lamp ballasts)
  11. ★A0206180203 空调机 (household and small air conditioners), comprising:
      - 房间空气调节器 (room air conditioners)
      - 多联式 ≤14000W (multi-split, 14,000 W or less)
      - 单元式 ≤14000W (unitary, 14,000 W or less)
  12. ★电热水器 (electric water heaters, within A02061808 热水器)
  13. ★普通照明用双端荧光灯 (double-capped fluorescent lamps for general lighting, within A020619 照明设备)
  14. ★A020910 电视设备: A02091001 普通电视设备（电视机） (televisions)
  15. ★A020911 视频设备: A02091107 视频监控设备 – 监视器 (video-surveillance monitors)
  16. ★A060805 便器: 坐便器、蹲便器、小便器 (toilets, squat toilets, urinals)
  17. ★A060806 水嘴 (taps)
- **Unstarred, so preferential only** [read]:
  - 喷墨打印机 (inkjet printers), 扫描仪 (scanners), 投影仪 (projectors), 多功能一体机 (multifunction devices)
  - 离心泵 (centrifugal pumps), 冷却塔 (cooling towers), 电机 (motors), 配电变压器 (distribution transformers)
  - 电冰箱 (refrigerators), 洗衣机 (washing machines)
  - 燃气热水器 (gas water heaters), 热泵热水器 (heat-pump water heaters), 太阳能热水系统 (solar water-heating systems)
  - LED道路/隧道照明 (LED road and tunnel lighting), LED筒灯 (LED downlights), 非定向自镇流LED灯 (non-directional self-ballasted LED lamps)
  - 商用燃气灶具 (commercial gas cookers), 便器冲洗阀 (toilet flush valves), 淋浴器 (showers)

## 3. 财库〔2019〕18号: environmental-label product catalogue (环境标志产品政府采购品目清单)

- **Title:** 关于印发环境标志产品政府采购品目清单的通知 [read]
- **Issuers:** 财政部、生态环境部. Dated 2019-03-29. [read]
- **Source:** gks.mof.gov.cn/ztztz/zhengfucaigouguanli/201903/t20190329_3209183.htm, attachment P020190329702478575295.pdf.
- **Legal status:** departmental normative document ("请遵照执行"). [read]
- **In force:** same reasoning as §2.
- **Scope:** 50 catalogue lines. They cover:
  - computers, printers and copiers, projectors
  - light vehicles: lorries, cars, minibuses and special vehicles (HJ2532)
  - commercial and room air conditioning, solar collectors, indoor lighting, TVs
  - furniture
  - sanitary ceramics and taps
  - textiles, copy paper (incl. recycled), toner cartridges (incl. remanufactured)
  - panels, cement, ready-mix concrete, wall boards, ceramic tiles, waterproofing
  - coatings, doors and windows, sealants, plastic products

  Each line carries an HJ environmental-label standard. Footnote: "环境标志产品认证应依据相关标准的最新版本". [read]
- **Mandatory or preferential: PREFERENTIAL ONLY.**
  - The attachment contains no "★" or "☆" mark (0 occurrences). [read]
  - Under 9号, only catalogue categories designated for mandatory purchase are mandatory. The 18号 attachment does not itself say "优先采购", so "preferential" is the reading under 9号 when no mark is present.
  - MOF's 2025 statistics confirm the practice: "优先采购环保产品812.68亿元" — environmental products are reported as preferential purchases only (§8). [read]
- **Mandatory items:** none.

## 4. Green building materials and green buildings in government-procured construction

### 4a. 财库〔2020〕31号: pilot
- **Title:** 关于政府采购支持绿色建材促进建筑品质提升试点工作的通知 [read]
- **Issuers:** 财政部、住房和城乡建设部. Dated 2020-10-13. [read]
- **Legal basis:** GPL and its implementing regulation. [read]
- **Pilot cities:** 6.
  - "试点城市为南京市、杭州市、绍兴市、湖州市、青岛市、佛山市。" — The pilot cities are Nanjing, Hangzhou, Shaoxing, Huzhou, Qingdao and Foshan. [read]
- **Projects covered:** 医院、学校、办公楼、综合体、展览馆、会展中心、体育馆、保障性住房等新建政府采购工程 — new government-procured hospitals, schools, office buildings, complexes, exhibition halls, convention centres, gymnasiums, affordable housing and the like. [read]
- **Duration:** "试点时间为2年，相关工程项目原则上应于2022年12月底前竣工。" — A 2-year pilot; projects to be completed in principle by end-2022. [read]
- **Wording:** "采购人要在编制采购文件和拟定合同文本时将满足《基本要求》的有关规定作为实质性条件，直接采购或要求承包单位使用符合规定的绿色建材产品。" [read]
  - EN: Compliance with the Basic Requirements must be a *substantive condition* in procurement documents and contracts. This is effectively mandatory within pilot projects.
- **Status:** the pilot period has ended, and later notices superseded it (4b and 4c). Not in force as a standalone instrument (inference).

### 4b. 财库〔2022〕35号: first expansion to 48 cities
- **Title:** 关于扩大政府采购支持绿色建材促进建筑品质提升政策实施范围的通知 [read]
- **Issuers:** 财政部、住房城乡建设部、工业和信息化部. Dated 2022-10-12. [read]
- **Scope:** "自2022年11月起，在北京市朝阳区等48个市（市辖区）实施…（含此前6个试点城市…）…含适用招标投标法的政府采购工程项目。…到2025年实现政府采购工程项目政策实施的全覆盖。" [read]
  - EN: From November 2022 the policy applies in 48 cities or urban districts, including the 6 pilots. It covers government-procured construction projects, including those subject to the Tendering and Bidding Law. "Full coverage" by 2025 means full coverage *of government-procured construction projects within those cities*, not nationwide.
- **Mandatory wording:** "纳入政策实施范围的政府采购工程涉及使用《需求标准》中的绿色建材的，应当全部采购和使用符合相关标准的建材。" [read]
  - EN: Where a covered project uses a material listed in the Demand Standard, it *shall* procure and use only compliant materials.
- **Numeric targets** [read]:
  - 48 cities;
  - 工程进度款支付比例不低于已完工程价款的80% (progress payments of at least 80% of the value of completed work);
  - 全面建设二星级以上绿色建筑 (build two-star or higher green buildings across the board).
- **Status:** 4c expanded the policy and replaced the 2022 Demand Standard. 4c contains no express repeal clause. All 48 cities appear in the 2024 list of 101 (checked by script). [read]

### 4c. 财库〔2024〕36号: further expansion to 101 cities (current instrument)
- **Title:** 关于进一步扩大政府采购支持绿色建材促进建筑品质提升政策实施范围的通知 [read]
- **Issuers:** 财政部、住房城乡建设部、工业和信息化部. 成文日期 2024-12-31. Published on the MOF site 2025-01-10. [read]
- **Basis:** 国办发〔2024〕33号. [read]
- **Scope:** "自2025年1月1日起，在北京市朝阳区等101个市（市辖区）实施…纳入政策实施范围的项目包括医院、学校、办公楼、综合体、展览馆、会展中心、体育馆、保障性住房以及旧城改造项目等政府采购工程项目，含适用招标投标法的政府采购工程项目。鼓励各政策实施城市将其他政府投资项目纳入实施范围。" [read]
  - EN: From 2025-01-01 the policy applies in 101 cities or districts. It covers government-procured construction of hospitals, schools, office buildings, complexes, exhibition halls, convention centres, gymnasiums, affordable housing and old-city renovation, including projects under the Tendering Law. Other government-invested projects are *encouraged* to join.
- **Mandatory wording:** "政府采购工程项目使用的建材属于《需求标准》明确为"必选类"的，应当全部采购和使用符合相关标准的绿色建材；属于…"可选类"的，政策实施城市可…自主选择…选用种类应不低于建筑项目所涉及的建材种类的40%。" [read]
  - EN: Materials in the "mandatory class" *shall all* be compliant green materials. For the "optional class", cities choose freely, but at least 40% of the material sub-classes a project uses must be green.
- **Mandatory-class (必选类) items:** from section 4 of the Demand Standard (2025 edition), annex 2. [read]
  - 钢结构构件 (structural steel components; mandatory only for steel-structure buildings)
  - 混凝土结构构件 (precast concrete structural components; mandatory only for prefabricated-concrete buildings)
  - 预拌混凝土 (ready-mix concrete)
  - 预拌砂浆 (ready-mix mortar)
  - 钢筋 (hot-rolled rebar)
  - 门窗 (doors and windows, incl. fittings, profiles and insulating glass)
  - 保温隔热材料 (thermal insulation: rock wool, XPS, EPS, glass wool, insulated decorative panels)
  - 隔墙材料 (partition-wall materials)
  - 涂料 (wall coatings: water-based wall paint, inorganic dry-powder coatings)
- **Counting rule** (Demand Standard 2.0.2, note): a material counts as green when it makes up at least 80% of that sub-class by quantity. [read]
- **City count:** 101 in annex 1, checked by count. The 6 pilot cities and all 48 cities of 2022 are included. [read]
- **Nationwide?** No. Coverage is still the named list of 101 cities and districts.
  - No 2025 or 2026 notice extending coverage nationwide appears in the MOF Treasury Department regulation listing (checked through 2026-11-12). [read]
  - 国办发〔2024〕33号 says only "并适时研究进一步扩大政策实施范围" (and will study a further expansion in due course). [read]
  - CNCA/SAMR, 2026-08-20: "该政策已覆盖全国101个城市，落地1080个政府采购工程项目，绿色建材采购总额达3800亿元" — the policy covers 101 cities nationwide, has reached 1,080 government-procured construction projects, and green-material purchases total 380 billion yuan. [read via web-fetch; not saved because curl got 403]
- **Other numbers:** progress payments of at least 80% [read].
- **Status:** in force.

### Context: 国办发〔2024〕33号 (State Council General Office three-year action plan, 2024–2026), dated 2024-06-29
- "对获得绿色产品认证或符合政府绿色采购需求标准的产品实施优先采购或者强制采购" — products with green-product certification or meeting green procurement demand standards get preferential or mandatory purchase. This is a policy direction: I found no implementing MOF notice for "green products" generally. [read]
- "由48个城市（市辖区）扩大到100个城市（市辖区），要求医院、学校、办公楼…政府采购工程项目强制采购符合标准的绿色建材" — expand from 48 to 100 cities, and require mandatory purchase of compliant green building materials for government-procured hospitals, schools, office buildings and similar projects. [read]

## 5. New-energy vehicles: 财办库〔2024〕269号 (corrected citation)

- **Exact title:** 关于进一步明确新能源汽车政府采购比例要求的通知 [read]
- **Number:** 财办库〔2024〕269号. It is issued by the MOF **General Office (财政部办公厅)**, not as a 财库 notice. [read]
- **Dates:**
  - signed 2024-12-19 [read];
  - posted on the MOF Treasury Department site 2024-12-31 [read];
  - announced by Xinhua and gov.cn on 2024-12-30 ("财政部30日对外发布通知") [read].
- **Legal status:** departmental normative document. The MOFCOM law database labels it 部门规范性文件 / 现行有效. [snippet]
- **In force:** yes. No later MOF notice changing the ratio appears in the Treasury Department listing through 2026-11. [read]
- **Addressees:** [read]
  - 各省、自治区、直辖市、计划单列市财政厅（局）, 新疆生产建设兵团财政局 (provincial-level finance departments and the XPCC finance bureau);
  - 党中央有关部门 (relevant Party Central Committee departments);
  - 国务院各部委、各直属机构 (State Council ministries and directly affiliated bodies);
  - 全国人大常委会办公厅秘书局, 全国政协办公厅秘书局 (secretariats of the NPC Standing Committee and the CPPCC);
  - 最高法, 最高检 (Supreme People's Court and Supreme People's Procuratorate);
  - 各民主党派中央, 有关人民团体 (democratic-party central committees and relevant people's organisations);
  - 有关集中采购机构 (relevant centralised procurement agencies).

  The obligation falls on each 主管预算单位 (supervising budget unit) and covers its subordinate units. Through the provincial finance departments it reaches local budget units as well.
- **Purchases covered:** 公务用车 (official vehicles) and 车辆租赁服务 (vehicle rental services).
- **Key text:** "主管预算单位应当统筹确定本部门（含所属预算单位）年度新能源汽车政府采购比例，新能源汽车可以满足实际使用需要的，年度公务用车采购总量中新能源汽车占比原则上不低于30%。其中，对于路线相对固定、使用场景单一、主要在城区行驶的机要通信等公务用车，原则上100%采购新能源汽车。采购车辆租赁服务的，应当优先租赁使用新能源汽车。" [read]
  - EN: Each supervising budget unit sets an annual NEV procurement ratio for itself and its subordinate units. Where NEVs can meet actual needs, NEVs shall "in principle" be at least 30% of annual official-vehicle purchases. Official vehicles on fixed routes with a single use, driven mainly in urban areas (e.g. confidential-communications vehicles), are "in principle" to be 100% NEV. Vehicle rental services shall preferentially use NEVs.
- **Mandatory or preferential:** a quota-type obligation ("应当…原则上不低于30%"), qualified by "in principle" and by NEVs meeting actual needs. Rental is preferential ("优先租赁").

## 6. Government Procurement Law and its implementing regulation

- **GPL:**
  - Adopted 2002-06-29. Amended 2014-08-31 (第十二届全国人大常委会第十次会议). In force since 2003-01-01. [read]
  - Legal status: binding national statute (法律). In force on 2026-12-04.
  - A full revision draft (修订草案, 10 chapters, 104 articles) had its first reading at the 23rd session of the 14th NPC Standing Committee on 2026-06-23. Public comment closed 2026-07-25. I found no report of passage. [snippet]
  - **Art. 9:** "政府采购应当有助于实现国家的经济和社会发展政策目标，包括保护环境，扶持不发达地区和少数民族地区，促进中小企业发展等。" [read]
    - EN: Government procurement shall help achieve the state's economic and social development policy objectives, including protecting the environment, supporting underdeveloped and ethnic-minority areas, and promoting SMEs.
    - This is a general policy-objective clause. It sets no mandatory item and no target.
  - **Art. 2, coverage:** "各级国家机关、事业单位和团体组织，使用财政性资金采购依法制定的集中采购目录以内的或者采购限额标准以上的货物、工程和服务" [read]
    - EN: State organs, public institutions and organisations at all levels using fiscal funds to buy goods, works and services that are in the centralised procurement catalogue or above the procurement threshold.
  - **Art. 4:** "政府采购工程进行招标投标的，适用招标投标法。" — Government-procured works that are tendered are governed by the Tendering and Bidding Law. [read]
- **Implementing Regulation (政府采购法实施条例):**
  - 国务院令第658号, promulgated 2015-01-30, effective 2015-03-01. Binding administrative regulation (行政法规). In force. [read]
  - **Art. 6:** "国务院财政部门应当根据国家的经济和社会发展政策，会同国务院有关部门制定政府采购政策，通过制定采购需求标准、预留采购份额、价格评审优惠、优先采购等措施，实现节约能源、保护环境、扶持不发达地区和少数民族地区、促进中小企业发展等目标。" [read]
    - EN: The State Council finance department shall, with other relevant departments, make government procurement policies to achieve energy saving, environmental protection and other goals. The tools named are demand standards, reserved shares, price-evaluation preferences and preferential purchase.
    - Note: the word 强制采购 (mandatory purchase) does not appear in Art. 6.
  - **Art. 7, para. 3:** "政府采购工程以及与工程建设有关的货物、服务，应当执行政府采购政策。" [read]
    - EN: Government-procured works, and goods and services related to construction, *shall* implement government procurement policies.
    - This is the hook that carries green policies into works tendered under the Tendering Law.
  - **Art. 7, para. 1:** tendered works and related goods and services fall under the Tendering Law and its regulation; other methods fall under the GPL. [read]

## 7. Tendering and Bidding Law (招标投标法) and its regulation

- **Law:**
  - Adopted 1999-08-30. Amended 2017-12-27 (第十二届全国人大常委会第三十一次会议). In force since 2000-01-01. [read]
  - Binding statute, in force.
  - A full revision draft (6 chapters, 79 articles) had its first reading on 2026-06-23. I found no report of passage. [snippet]
- **Regulation (招标投标法实施条例):**
  - 国务院令第613号, 2011-12-20. Revised 2017-03-01, 2018-03-19 and 2019-03-02. Effective 2012-02-01. [read]
- **Green content:**
  - Neither text contains any environmental, energy-saving or green procurement requirement. I searched the full texts for 环境/环保/节能/绿色/生态/节约. [read]
    - The law has none.
    - The regulation's only hit is Art. 8(1), "受自然环境限制" (limited by the natural environment), a ground for invited tendering. It is not a green requirement.
  - Art. 3 makes tendering compulsory for "全部或者部分使用国有资金投资或者国家融资的项目" (projects wholly or partly financed with state-owned funds or state financing), but adds no environmental criterion. [read]
- **Where green requirements for state-funded construction come from instead:**
  1. GPL Regulation Art. 7 para. 3, for *government-procured* works only. [read]
  2. 财库〔2022〕35号 and 财库〔2024〕36号, which expressly cover "适用招标投标法的政府采购工程项目" (government-procured construction projects subject to the Tendering Law), in the listed cities only. [read]
  3. Soft policy: 国办发〔2024〕21号 (2024-05-02), §(十七): "编制绿色招标采购示范文本，引导招标人合理设置绿色招标采购标准，对原材料、生产制造工艺等明确环保、节能、低碳要求。鼓励招标人综合考虑…回收和再利用等环节确定评标标准" [read]
     - EN: Prepare model green tender documents; *guide* tenderers to set green criteria; *encourage* life-cycle evaluation criteria.
     - This is guidance, not a mandate.

## 8. Statistics

- **MOF, 2025年全国政府采购简要情况** (Treasury Department, published 2026-09-28) [read]:
  - Total: 33,212.96亿元, about 3.32 trillion yuan.
  - By type: goods 7,953.92亿 (23.95%), works 13,045.08亿 (39.28%), services 12,213.96亿 (36.77%).
  - By organisation: government centralised 18.8%, departmental centralised 3.07%, decentralised 78.12%.
  - By method: open tendering 77.49%, invited tendering 0.89%, competitive negotiation 1.75%, competitive consultation 12.35%, single source 3.12%, request for quotation 0.65%, framework agreements 3.71%.
  - Green, verbatim: "2025年全国强制采购、优先采购节能节水产品384.86亿元，占同类产品采购规模的90.92%；优先采购环保产品812.68亿元，占同类产品采购规模的87.41%。"
    - EN: In 2025, mandatory and preferential purchases of energy- and water-saving products were 38.486 billion yuan, 90.92% of purchases in those product categories. Preferential purchases of environmental-label products were 81.268 billion yuan, 87.41% of the categories.
  - SMEs: 23,081.62亿 (69.49%).
- **Green building materials** (CNCA/SAMR, 2026-08-20): cumulative 3,800亿元 across 1,080 projects in 101 cities. [read via web-fetch]
- **Share of public purchasing under the Tendering and Bidding Law:** I found **no official figure**. [snippet: searches on ndrc.gov.cn, ggzy.gov.cn and gov.cn returned none]
  - The MOF bulletin does not split government-procured works between the Tendering Law and the GPL.
  - The national public-resource trading platform publishes volumes, but I found no annual national figure on an official page.
  - Its "公开招标 77.49%" is the open-tendering share *within* GPL-reported procurement. It is not a Tendering-Law share.

## 9. Other instruments found (not requested)

- **财库〔2025〕32号**, 关于组织开展"政府采购支持公路绿色低碳发展"试点工作的通知, by MOF and MOT, dated 2025-12-18. [read]
  - Covers a 3-year pilot on national, provincial, county and township roads, with acceptance to be applied for by 2028-12-31.
  - Pilot units must make the Basic Requirements "招标（采购）文件中的实质性要求或者设置为加分项" — either a substantive requirement or a scoring bonus in tender documents.
- **财办库〔2026〕12号**, 2026-03-06: announces the first batch of **25** pilot tasks (counted in the annex). [read]
- **财办库〔2023〕52号**: project implementation guide for the green-building-materials policy. Cited in 4c; I did not open it.

## Corrections to the citations given in the brief
1. The NEV circular is **财办库〔2024〕269号**, issued by the MOF General Office and signed 2024-12-19; it was published on 2024-12-30/31. It is not a 财库 notice from 30 December.
2. The ☆ mark does not appear in 财库〔2019〕19号. Only ★ is used, and ★ means mandatory.
3. The 6 → 48 → 101 city counts are confirmed: 2020-31, 2022-35 and 2024-36. Coverage is **not** nationwide as of 2026-12-04.
4. 财库〔2019〕18号 has no mandatory items; it is preferential only.
