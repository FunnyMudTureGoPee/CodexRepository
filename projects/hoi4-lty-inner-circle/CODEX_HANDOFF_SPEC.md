# 《钢铁雄心4》通用 Mod 完整开发与美术规格书：洛天依核心圈（声律中枢）

> **交棒说明**：本规格书已完全定稿，涵盖 **12 人（4×3）立体拓扑核心圈设计、全部国策的精确 HOI4 引擎 modifier 与完整简中游戏内文案、通用零冲突技术架构、仿原版德国核心圈 Scripted GUI 规范、以及基于官方人设与实拍图的 12 位角色视觉特征锚定与风格化 Icon 美术指南**。
> **配套参考素材**：
> - `docs/refs/models/` — 全部 12 位最终成员的官方 3D 模型实拍图（共 16 张，含拾光黑白双色、摇滚洛三色及第 12 席越冰船备选图）
> - `docs/refs/style/` — 风格参考图（`style_ref_01_rock_card.jpg`、`style_ref_02_quanyu_card.jpg`）

---

## 一、核心规则与设计原则

### 1.1 通用性与兼容底线
- **全国家通用、零侵入**：**严禁修改任何原版或 DLC 国家的 `common/national_focus/*.txt` 文件**。所有核心圈内容通过独立 Scripted GUI + `on_actions` + `dynamic_modifiers` + `events` + 少量主动决议实现，兼容原版全部国家及大多数大型 Mod。
- **目标版本与 DLC 优雅兜底**：面向 **HOI4 1.15 / 1.16（*Götterdämmerung*）**；无硬性 DLC 依赖，凡涉及以下 DLC 特性必须用 `if = { limit = { has_dlc = "..." } ... else = { ... } }` 兜底：
  - *La Résistance*：情报机构建立/升级、`upgrade_psycho_warfare`（心理战）、`operative_slot`、`operation_outcome` → 兜底为 `decryption_factor` / `recon_factor` / 政治点数。
  - *Arms Against Tyranny*：国际市场采购价/交易修正、MIO 资金与科研加成 → 兜底为 `local_resources_factor` / `industrial_capacity_factory` / `research_speed_factor`。
  - *Götterdämmerung*：研究设施建造、`production_speed_facility_factor`、专项计划突破进度、科学家经验 → 兜底为雷达建速、`research_speed_factor`、核产或额外科技加速卡。
- **仅玩家启用**：所有 `on_actions` 与系统入口严格判定 `is_ai = no`，AI 完全不运行该系统。
- **双语本地化**：主语言 `l_simp_chinese`（采用本规格书内全部已定稿的完整标题与描述文案），同步生成 `l_english` 兜底防止英文客户端显示裸 Key。

### 1.2 核心圈玩法与数值机制
1. **3 个自由槽位（开局全开）**：
   - 开局即开放 **槽位 1 / 槽位 2 / 槽位 3**，无类别锁定、无复杂羁绊系统；同一成员不可同时占据两个槽位。
   - **任命花费**：`50 PP`（完成全局大结局 A《中枢集权》后减半为 `25 PP`）。
   - **撤换代价**：`50 PP`（大结局 A 后为 `25 PP`）+ 该槽位进入 **90 天冷却**（大结局 A 后缩短为 **45 天**）。
   - **断点进度保留**：成员在推进某国策途中被撤换时，**保存其已推进天数（`lty_prog_<key>`）**，再次任命时从断点无缝续跑。
2. **统一简洁的「一次性奖励 + 角色绑定特质」架构**：
   - **一次性奖励**（赠送工厂、船坞、研究设施、科技加速卡、免费建立情报机构与「心理战」升级、卡车/火车、PP/三军经验、解锁主动决议）→ 完成国策即**永久获得**。
   - **持续性加成与代价** → **全部直接绑定在该角色身上**，每完成一个节点即向该角色的特质追加词条；**角色坐在 3 个槽位之一即生效，撤下即停用**（类似原版德国核心圈鲍曼/施佩尔/希姆莱/赫斯的核心顾问特质）。
   - **全局大结局（底部共享二选一）** → 完成后挂载为**永久国家精神（`lty_dm_finale`）**，不占槽位。
3. **数值规范与 Game Rule 强度调节**：
   - 所有百分比数值均已按 **`5% / 10%`** 整倍数规范化（仅每日顺从度与每日 PP 保留原版标准小数）。
   - `common/game_rules/lty_game_rules.txt` 提供 `LTY_INNER_CIRCLE_BALANCE`：
     - `HARDCORE`（硬核平衡 `0.75x`）
     - `STANDARD`（标准核心圈 `1.0x` · **默认**）
     - `RELAXED`（应援强化 `1.5x`）
   - 仅缩放百分比/小数词条；整数项（特工槽、志愿军师/中队数、工厂/船坞数）不缩放。

---

## 二、技术架构与状态机设计

### 2.1 Mod 标准目录树
```text
hoi4_lty_inner_circle/
├── descriptor.mod
├── common/
│   ├── decisions/
│   │   ├── categories/lty_decision_categories.txt   # 仅挂极少数解锁的主动决议（国民慰问、电波文化攻势）
│   │   └── lty_special_decisions.txt
│   ├── dynamic_modifiers/
│   │   └── lty_dynamic_modifiers.txt                # lty_dm_slot_1 / _2 / _3（3位在任角色特质） + lty_dm_finale（大结局）
│   ├── game_rules/
│   │   └── lty_game_rules.txt
│   ├── on_actions/
│   │   └── lty_on_actions.txt                       # on_startup / on_daily / on_war / on_peace
│   ├── scripted_effects/
│   │   ├── lty_engine.txt                           # 任命、撤换、日推进、跨人共享/互斥终极调度
│   │   ├── lty_recalc_modifiers.txt                 # 唯一真相源：按 flags 重算 3 槽位动态修正 + 大结局
│   │   └── lty_rewards.txt                          # 全部 12 人 + 8 终极 + 2 大结局的一次性奖励与 DLC 兜底
│   ├── scripted_guis/
│   │   └── lty_inner_circle_gui.txt
│   ├── scripted_localisation/
│   │   └── lty_scripted_loc.txt                     # 动态槽位名、当前推进国策、完整悬停 Tooltip
│   └── scripted_triggers/
│       └── lty_triggers.txt
├── events/
│   └── lty_choice_events.txt                        # 各分支节点的抉择事件（均设 timeout_days = 14 自动选 A 兜底）
├── interface/
│   ├── lty_topbar_button.gui
│   ├── lty_inner_circle.gui
│   └── lty_inner_circle.gfx
├── gfx/interface/lty/
│   ├── portraits/                                   # 12+4 张鎏金珐琅塔罗牌立绘（156x210）
│   ├── focuses/                                     # 复古金属珐琅风格化国策图标（90x90）
│   ├── spirits/                                     # 槽位与终章民族精神图标（60x60）
│   └── ui/                                          # 面板底图、三态节点框、连线、进度条
└── localisation/
    ├── simp_chinese/
    │   ├── lty_core_l_simp_chinese.yml
    │   ├── lty_focuses_l_simp_chinese.yml
    │   └── lty_events_l_simp_chinese.yml
    └── english/
        └── lty_fallback_l_english.yml
```

### 2.2 动态民族精神挂载方案（清晰直观、零漂移）
- 在 `common/dynamic_modifiers/lty_dynamic_modifiers.txt` 中定义 **4 个动态民族精神**：
  1. `lty_dm_slot_1`（动态名称与图标可显示「核心圈 · 槽位一」）
  2. `lty_dm_slot_2`（显示「核心圈 · 槽位二」）
  3. `lty_dm_slot_3`（显示「核心圈 · 槽位三」）
  4. `lty_dm_finale`（完成底部全域大结局后永久挂载：「声律中枢 · 终章」）
- **为什么按 3 个槽位分别挂载动态修正？**
  - 玩家在政治界面悬停任意一个槽位民族精神时，**能清晰看到该槽位在任天依当前累积的全部绑定特质词条**（类似原版查看某位核心大臣的完整升级词条），互不混杂、随时可查！
  - 空槽位自动 `remove_dynamic_modifier`，绝不占图标位。
- **唯一真相源重算 (`lty_recalculate_all_modifiers = yes`)**：
  - 每次**任命、撤换、节点完成、`on_war`、`on_peace`**调用；
  - 将 `lty_s1_*`、`lty_s2_*`、`lty_s3_*` 所有后端变量归零 → 读取 `lty_slot_X_id` 对应的在任成员与已完成节点 flags 累加词条（三月雨的和平期消费品实时判定 `has_war = no`）→ 对非整数词条统一乘以 `lty_scale_factor` → 自动增删对应动态修正。

### 2.3 自动推进与跨人共享/互斥终极调度逻辑
- **成员 ID 映射（`1`–`12`）**：
  - 页签 1（政局与外交）：`1=v4`, `2=yuming`, `3=v4j`
  - 页签 2（工业与民生）：`4=shiguang`, `5=eshifu`, `6=sanyueyu`
  - 页签 3（科研与暗战）：`7=ai`, `8=yehangxing`, `9=rock`
  - 页签 4（三军与锋芒）：`10=quanyu`, `11=potianguang`, `12=sailor`（或替换 `yuebingchuan`）
- **自动推进状态机（`on_daily`，仅 `is_ai = no`）**：
  - 遍历 3 个槽位，若该槽位在任成员存在下一个可执行节点（个人 T1/T2/T3，或已满足前置的**页签级 T4 共享/互斥终极**，或任意 2 个 T4 完成后解锁的**底部全域大结局**），且未处于等待弹窗状态（`lty_wait_choice_<key>`），则 `lty_prog_<key> += 1`。
  - **节点选择规则**：
    - 遇到**个人互斥分岔**（拾光入阁 T1A/T1B、V4 完成 T1 后 T2A/T2B、夜航星完成 T1 后 T2A/T2B、V4J 与水手服完成 T2 后 T3A/T3B）→ 立刻弹出专属抉择事件（`timeout_days = 14`，超时默认选 A 并自动开跑）。
    - 遇到**页签级 T4 共享/互斥终极**：
      - 页签 1（`end_p1 国内政务全权` / `end_p2 多边和谈全权`）：V4 完成 T3 自动推 `end_p1`；V4J 完成 T3 自动推 `end_p2`；乐鸣东方完成 T3 时若两者皆未完成则弹出二选一事件，若仅剩一个未完成则自动推进剩余那个！**每个共享终极全档仅可完成一次，完成后永久归属推进它的那位角色！**
      - 页签 2（`end_i1 总体战经济体制` ⚔️ `end_i2 国泰民安福祉纲领`）：页签内**互斥二选一**；拾光/饿师傅完成 T3 且本页签尚未定纲时弹出二选一，三月雨完成 T3 直接推进 `end_i2`；一旦任意一人完成其中一个，另一个锁定，已完成终极绑定给完成者。
      - 页签 3（`end_s1 奇迹专项工程` / `end_s2 无形战线霸权`）：AI 完成 T3 推 `end_s1`，摇滚洛完成 T3 推 `end_s2`，夜航星完成 T3B 推 `end_s1`、完成 T3A 推 `end_s2`（若目标已被另一人完成则跳过）。
      - 页签 4（`end_m1 三军联合参谋` ⚔️ `end_m2 百战精锐军官团`）：页签内**互斥二选一**；任意一人完成 T3 且本页签尚未定纲时弹出二选一，完成后绑定给推进者。
    - 遇到**底部全域大结局**（`finale_a 中枢集权` ⚔️ `finale_b 众声协奏`）：累计完成任意 **2 个**页签级 T4 终极后触发全局事件二选一，由当前任意在任（或空余自动队列）成员耗时 `140日` 推进完成，挂载永久国家精神 `lty_dm_finale`。

---

## 三、仿原版德国核心圈的 4×3 Scripted GUI 布局规格

- **入口按钮（`lty_topbar_button.gui`）**：置于顶部信息栏/政治界面显著位置，点击开关主窗口，悬浮提示当前 3 槽位推进进度与空槽提醒。
- **主窗口（`lty_inner_circle_window`，建议 `1040 × 740` px，居中可拖动）**：
  - **顶栏**：标题「天依共鸣中枢 · 核心圈」+ 当前 Game Rule 倍率标签 + 关闭按钮。
  - **3 槽位状态条**（3 张横向卡片）：每张卡显示在任天依的珐琅立绘缩略图、姓名、当前正在自动推进的国策标题、进度条（`当前天数 / 总天数`）与 `撤换 (50 PP)` 按钮（冷却中显示剩余天数）。
  - **4 个分类页签按钮**：`政局与外交 (3)` / `工业与民生 (3)` / `科研与暗战 (3)` / `三军与锋芒 (3)`。
  - **主树画布（固定 3 列立体树形布局，彻底不拥挤！）**：
    - 顶部第 0 行：3 位成员的 **鎏金珐琅塔罗牌肖像按钮**（点击可直接任命入空槽，悬停显示该角色当前累计绑定特质总览）；
    - 第 1~3 行：各自专属的 T1 / T2 / T3 国策图标与清晰连线（支持单线竖连与双线分岔互斥标志 `⚔`）；
    - 第 4 行：本页签的 **2 个跨人共享/互斥 T4 终极国策图标**（带清晰跨列斜连线，复刻原版《众神黄昏》核心圈观感！）；
    - 第 5 行（全页签常驻底栏）：**全域大结局二选一**（`中枢集权 · 绝对共鸣` ⚔️ `众声协奏 · 开放内阁`，达到 2 个 T4 时点亮！）。
  - **节点三态视觉**：未解锁（暗灰）/ 自动推进中（天依蓝 `#66CCFF` 鎏金高亮）/ 已完成（暖金完成框）；拾光在选定白/黑路线后、摇滚洛在不同阶段可动态切换对应卡面立绘！

---

## 四、全部 12 位成员 + 8 终极 + 2 大结局精确数据与完整文案

> 下表所有数值均为 `1.0x` 标准档，全部百分比严格按 `5% / 10%` 取整，所有简中文案均为可直接写入 `lty_focuses_l_simp_chinese.yml` 的定稿内容。

### 页签一：政局与外交（3 位）

#### 01. V4 公式服（`v4` · 官模 `#002`）—— 正统建制 · 内阁书办大总管【T2 提前分岔】
- **入阁初始特质**：`political_power_gain = 0.15`，`stability_factor = 0.05`
- **T1《设立书办处》（70日 · `lty_v4_t1`）**
  - *描述*：「随着国家事务日渐繁杂，各部委间公文积压与推诿扯皮已成为施政的重大掣肘。任命这位行事严谨的正统派组建直属书办处，正是为了重塑行政秩序——即便大家私下嘀咕她贴满天依蓝标签的归档规矩太过严苛，但效率提升已是肉眼可见。」
  - *一次性*：`add_political_power = 50`
  - *特质追加*：`political_power_factor = 0.10`，`political_advisor_cost_factor = -0.15`，`trade_laws_cost_factor = -0.15`，`mobilization_laws_cost_factor = -0.15`，`economy_cost_factor = -0.15`
- **T2A《技术文官团》（105日 · `lty_v4_t2a` · 与 T2B 互斥）**
  - *描述*：「庞大的国家基建与战时预算亟需一支专业的技术官僚队伍把关。打破旧派阀的铁饭碗固然会引发议会牢骚，但她已向我们证明：把账目交给懂工期、算得清成本的实干派，省下的资金远比想象中可观。」
  - *一次性*：`add_stability = 0.05`
  - *特质追加*：`political_advisor_cost_factor = -0.20`，`consumer_goods_factor = -0.10`，`production_speed_buildings_factor = 0.10`，`stability_factor = 0.10`
- **T3A《国民广播公债》（105日 · `lty_v4_t3a` · 接 T2A）**
  - *描述*：「扩充建设与战时动员面临财政缺口，强行增税势必引发民间怨言。依托文官系统建立覆盖城乡的公共广播网并发行互助公债，以温和透明的公信力凝聚民心，远比生硬摊派来得持久。」
  - *一次性*：核心地区赠 **2 座民用工厂** + 解锁可重复决议「国民慰问」（35 PP / 180日冷却，60日内稳定+5%、产出+5%）
  - *特质追加*：`mobilization_speed = 0.30`，`war_support_factor = 0.10`，`political_power_gain = 0.10`
- **T2B《统摄军政任免》（105日 · `lty_v4_t2b` · 与 T2A 互斥）**
  - *描述*：「过去将军事高层任免完全交由军部自决，导致各军种各自为政、与国家大政脱节。将总司令、三军部长与理论家的任命背书收归书办处统筹，既能大幅压低人事摩擦成本，又能把指挥链牢牢握在最高层手中。」
  - *一次性*：`add_political_power = 75`，`add_command_power = 30`
  - *特质追加*：`political_advisor_cost_factor = -0.30`，`theorist_cost_factor = -0.30`，`high_command_cost_factor = -0.30`，`army_chief_cost_factor = -0.30`，`navy_chief_cost_factor = -0.30`，`air_chief_cost_factor = -0.30`，`political_power_gain = 0.15`，`command_power_gain_mult = 0.25`
- **T3B《战时紧急授权》（105日 · `lty_v4_t3b` · 接 T2B）**
  - *描述*：「非常时期需要非常决断。赋予书办处绕开冗长议会程序、直接颁布动员与战时法令的紧急授权，让国家在危机关头能够瞬间切换至高度集中的战争体制，迅速集结起庞大兵员。」
  - *一次性*：`add_political_power = 100`
  - *特质追加*：`max_command_power = 30`，`political_power_factor = 0.15`，`trade_laws_cost_factor = -0.15`，`mobilization_laws_cost_factor = -0.15`，`economy_cost_factor = -0.15`，`conscription_factor = 0.15`，`war_support_factor = 0.15`，`training_time_factor = -0.10`

#### 02. 乐鸣东方（`yuming` · 官模 `#053`）—— 多元共融 · 跨文化交流与地方治理大臣【直通线】
- **入阁初始特质**（无初始顺从度）：`stability_factor = 0.05`，`required_garrison_factor = -0.15`，`resistance_target = -0.10`
- **T1《文化交流署》（70日 · `lty_ym_t1`）**
  - *描述*：「单靠高压驻军与强制同化维持新附地区的秩序不仅成本高昂，更会不断滋生仇恨。她主张发掘不同族群在艺术、音乐与生活习俗中的共通之处，以公开对话和文化互鉴化解隔阂——街头剑拔弩张的气氛很快便缓和了下来。」
  - *一次性*：`add_stability = 0.05`，`add_war_support = 0.05`
  - *特质追加*：`resistance_growth = -0.20`，`resistance_damage_to_garrison = -0.20`，`required_garrison_factor = -0.10`
- **T2《地方代表会议》（105日 · `lty_ym_t2`）**
  - *描述*：「任何一片土地的治理与经济复苏，都离不开熟悉当地情况的本土人才。与其将地方工商业与文教界推向地下反抗组织，不如邀请他们进入地方代表会议共同议政——当自身文化与生计受到尊重时，合作便水到渠成。」
  - *一次性*：`add_political_power = 60`
  - *特质追加*：`compliance_growth = 0.03`，`non_core_manpower = 0.05`，`local_resources_factor = 0.10`，`autonomy_gain_global_factor = -0.20`
- **T3《多元自治与融合》（105日 · `lty_ym_t3`）**
  - *描述*：「在尊重地方语言与传统的前提下推动教育互通、保障平等就业并统筹附庸邦联的防务与关税。无论是直辖治理还是自治盟邦，这片多元交融的土地都将稳步转化为国家最可靠的兵源、产能与战略纵深。」
  - *一次性*：`add_stability = 0.05`
  - *特质追加*：`compliance_growth = 0.03`（合理封顶 `+0.06`），`non_core_manpower = 0.05`（总计 `+10%`），`required_garrison_factor = -0.15`（总计 `-40%`），`cic_to_overlord_factor = 0.15`，`industrial_capacity_factory = 0.10`

#### 03. V4J 公式服（`v4j` · 官模 `#096`）—— 跨海特使 · 多边外交、军备外贸与和谈代表【T3 抉择】
- **入阁初始特质**：`improve_relations_maintain_cost_factor = -0.50`，`opinion_gain_monthly_factor = 0.50`，`opinion_gain_monthly_same_ideology_factor = 0.50`，`trade_opinion_factor = 0.25`
- **T1《跨海特使团》（70日 · `lty_vj_t1`）**
  - *描述*：「传统外务省拘泥于僵硬的外交辞令，屡屡在多边博弈中错失良机。派遣这位深谙跨国沟通之道的特使组建直属使节团，正是为了打开各阵营间的秘密对话窗口——几场务实的私下会晤，往往能谈下令外界意想不到的协议。」
  - *一次性*：`add_political_power = 60`
  - *特质追加*：`trade_opinion_factor = 0.25`，`guarantee_cost = -0.30`，`join_faction_tension = -0.25`，`faction_trade_opinion_factor = 0.30`
- **T2《引进外国专家》（105日 · `lty_vj_t2`）**
  - *描述*：「在军备竞赛日趋白热化的当下，完全闭门摸索先进工艺会让我们丧失先机。尽管聘请外籍顾问团与购买生产许可需要前期外交筹码，但她已向内阁保证：用体面的待遇与互惠商约换取成熟图纸，能为我们省下数年的研发弯路。」
  - *一次性*：赠 **1 张 100% 工业/装备加速卡** + **2 座民用工厂**
  - *特质追加*：`license_purchase_cost = -0.45`，`license_production_speed = 0.25`，`research_sharing_per_country_bonus_factor = 0.25`，`trade_laws_cost_factor = -0.30`
- **T3A《海外军事观察团》（105日 · `lty_vj_t3a` · 与 T3B 互斥）**
  - *描述*：「全球各地爆发的局部战事既是动荡，也是检验战法与扩大外交影响力的绝佳舞台。以军事观察与国际协防名义派出成建制陆空志愿兵团，既能直接左右他国战局，又能为我军攒下极其宝贵的早期实战经验。」
  - *特质追加*：`send_volunteer_size = 4`，`air_volunteer_cap = 2`（**中队计数，2 中队 = 200 架**），`send_volunteers_tension = -0.50`，`send_volunteer_divisions_required = -0.50`，`experience_gain_army_factor = 0.15`，`experience_gain_air_factor = 0.15`
- **T3B《自由港与军备外贸》（105日 · `lty_vj_t3b` · 与 T3A 互斥）**
  - *描述*：「借鉴老牌军工出口国的成功经验，把沿海商埠打造成面向全球的免税自由港与国际军备交易枢纽。通过低价购入急需装备、对外出口富余军火并扩大贸易顺差，我们能用全世界的订单为本国经济源源不断输血。」
  - *特质追加*：`consumer_goods_factor = -0.10`，`production_factory_efficiency_gain_factor = 0.10`，`license_purchase_cost = -0.20`；若拥有 AAT DLC 追加国际市场采购折扣/交易额提升（无 AAT 兜底 `local_resources_factor = 0.15`）

#### 页签一 · 跨人共享终极（T4 · 140日）
- **`lty_end_p1`《国内政务全权》**（V4 或 乐鸣东方 完成 T3 后推进，完成即归该人）：
  - *描述*：「将国内繁杂的政务与地方统筹完全托付于她，起初看似是一次大胆的放权。但她在过往危机中的稳健表现早已赢得内阁信任——有她稳住国内基本盘，最高层便能专注于更宏大的战略布局。」
  - *一次性*：`add_political_power = 120`；*特质追加*：`political_power_gain = 0.10`，`political_power_factor = 0.10`，`stability_factor = 0.10`，`war_support_factor = 0.05`
- **`lty_end_p2`《多边和谈全权》**（乐鸣东方 或 V4J 完成 T3 后推进，完成即归该人）：
  - *描述*：「战场上的胜利终究要在谈判桌上落袋为安，而漫长的战后秩序更考验跨文化斡旋的智慧。授予其代表国家主掌对外和谈与多边协定的全权，令任何列强在谈判桌前都不得不认真权衡我们的条件。」
  - *一次性*：`add_political_power = 100` + **1 张 100% 综合科技加速卡**；*特质追加*：`annex_cost_factor = -0.20`，`puppet_cost_factor = -0.25`，`lend_lease_tension = -0.40`，`send_volunteer_size = 1`

---

### 页签二：工业与民生（3 位）

#### 04. 拾光（`shiguang` · 官模 `#059` 白 / `#058` 黑）—— 黑白双轨工业与能源总规划师【T1 进门即分黑白！】
- **入阁初始特质**：`production_speed_buildings_factor = 0.10`，`production_factory_efficiency_gain_factor = 0.10`
- **【白拾光线 `#059`】**：
  - **T1A《白昼建制与能源》（70日 · 进门与 T1B 互斥）**：
    - *描述*：「工业扩张最大的隐忧在于各省基建脱节及油胶资源受制于人。她换上洁白规划装，决定先从民用底座与合成炼油设施入手，清理冗长审批并夯实和平期的能源与基建根基。」
    - *一次性*：赠 **2 座民用工厂**；*特质追加*：`production_speed_industrial_complex_factor = 0.15`，`production_speed_synthetic_refinery_factor = 0.30`，`local_resources_factor = 0.15`，`production_speed_infrastructure_factor = 0.20`，`production_speed_rail_way_factor = 0.20`
  - **T2A《工业区划与化工》（105日）**：
    - *描述*：「老工业区狭窄的用地与脆弱的橡胶供给正卡住扩张上限。强行重划工业园区并扩大合成化工产能虽耗资不菲，但测算表明这笔投入将令全国经济容量跃升一个台阶。」
    - *一次性*：赠 **1 座合成炼油厂 + 1 座民用工厂** + **1 张 100% 工业/合成加速卡**；*特质追加*：`global_building_slots_factor = 0.20`，`fuel_gain_factor_from_states = 0.35`，`max_fuel_factor = 0.25`，`consumer_goods_factor = -0.10`（若需额外合成橡胶可给核心州化工科技/精炼产出）
  - **T3A《白昼民建全权》（105日）**：
    - *描述*：「洁白蓝图全面铺开：民用资本滚雪球、能源自给与预留好机床接口的低成本民转军预案同步落成，让国家既富于和平，又能随时从容步入大战。」
    - *一次性*：随机 2 个核心州各 `+2` 建筑槽；*特质追加*：`production_speed_industrial_complex_factor = 0.15`，`conversion_cost_civ_to_mil_factor = -0.35`，`consumer_goods_factor = -0.10`，`production_speed_buildings_factor = 0.10`
- **【黑拾光线 `#058`】**：
  - **T1B《战时军需署》（70日 · 进门与 T1A 互斥）**：
    - *描述*：「和平幻想只会让我们在钢铁洪流面前措手不及。她换上冷峻黑装直接进驻私营兵工厂督办军品订单——谁敢拿军费糊弄，午饭前厂长就得换人。」
    - *一次性*：赠 **2 座军用工厂**；*特质追加*：`production_speed_arms_factory_factor = 0.15`，`industrial_capacity_factory = 0.10`，`production_factory_efficiency_gain_factor = 0.15`
  - **T2B《军品标准化令》（105日）**：
    - *描述*：「杂乱的零部件口径屡屡拖垮前线后勤与新式装备换产。一纸军令废除各厂旧标准后，流水线如节拍器般精准咬合，产能上限与换产保留同步暴涨。」
    - *一次性*：赠 **2 座军用工厂** + **1 张 100% 工业生产加速卡**；*特质追加*：`production_factory_max_efficiency_factor = 0.15`，`line_change_production_efficiency_factor = 0.25`，`production_factory_start_efficiency_factor = 0.10`
  - **T3B《暗夜军备全权》（105日）**：
    - *描述*：「全面接管全国兵工厂、改装车间与军工设计局预算分配——哪怕战略资源吃紧，也要靠替代工艺与高速改装把源源不断的钢铁洪流送上战场。」
    - *一次性*：赠 **2 座军用工厂**；*特质追加*：`industrial_capacity_factory = 0.20`，`production_factory_max_efficiency_factor = 0.10`，`equipment_conversion_speed = 0.35`，`production_lack_of_resource_penalty_factor = -0.25`，`military_industrial_organization_funds_gain = 0.25`（无 AAT 兜底 `production_factory_efficiency_gain_factor = 0.15`）

#### 05. 饿师傅（`eshifu` · 官模 `#079`）—— 全国农政与全军兵站总监【直通线】
- **入阁初始特质**：`consumer_goods_factor = 0.05`（民食代价）；`attrition = -0.10`，`monthly_population = 0.15`
- **T1《全国农粮署》（70日 · `lty_es_t1`）**：
  - *描述*：「重工业扩张挤占了过多农业与食品加工预算，导致民生吃紧、兵员体质下滑。尽管财政派抱怨她在预算会上寸步不让，但“先让百姓与战士吃饱饭”这一朴素道理终究赢得了支持。」
  - *一次性*：`add_stability = 0.05`；*特质追加*：`monthly_population = 0.15`，`supply_consumption_factor = -0.10`，`stability_factor = 0.05`
- **T2《整编野战兵站》（105日 · `lty_es_t2`）**：
  - *描述*：「各军团自管辎重导致的物资浪费与前线断粮屡见不鲜。设立直属兵站总队并统一配发野战炊事车与铁道冷链，能大幅减轻恶劣地形下的非战斗减员，稳住一线军心。」
  - *一次性*：赠 `150` 卡车与 `25` 火车；*特质追加*：`production_speed_supply_node_factor = 0.30`，`attrition = -0.10`，`supply_grace = 24`，`army_morale_factor = 0.15`
- **T3《千里铁道与粮仓》（105日 · `lty_es_t3`）**：
  - *描述*：「同步扩建后方丰产粮仓与前线铁道兵站网。即便这需要略微追加民食消费品开支，换来大军深入荒原雨林三天断补仍能生龙活虎、后方人口蓬勃增长的战略底气，依然物超所值。」
  - *一次性*：赠 `250` 卡车与 `35` 火车；*特质追加*：`consumer_goods_factor = 0.05`（总代价 `+10%`），`supply_grace = 24`（总计 `+48h`），`supply_consumption_factor = -0.10`，`attrition = -0.10`，`production_speed_rail_way_factor = 0.25`，`supply_node_range = 0.15`，`monthly_population = 0.20`，`winter_attrition_factor = -0.15`，`heat_attrition_factor = -0.15`

#### 06. 三月雨（`sanyueyu` · 官模 `#024`）—— 复兴、野战医疗与本土防卫领袖【直通线】
- **入阁初始特质**：`war_support_factor = -0.05`；`industry_repair_factor = 0.25`，`casualty_trickleback = 0.10`（和平时期额外：`consumer_goods_factor = -0.05`）
- **T1《休养生息与抚恤》（70日 · `lty_sy_t1`）**：
  - *描述*：「盲目鼓吹对外扩张只会透支民生元气，而战争伤亡更会让无数家庭陷入绝望。她力主压低好战宣传，把有限财政转向城镇修缮、伤兵抚恤与和平民用生产——国家需要这份珍视生命的温度。」
  - *一次性*：`add_stability = 0.05`；*特质追加*：`industry_free_repair_factor = 0.30`，`experience_loss_factor = -0.15`，`weekly_casualties_war_support = 0.002`，和平时期 `consumer_goods_factor = -0.05`
- **T2《野战医疗与民防》（105日 · `lty_sy_t2`）**：
  - *描述*：「反对无谓侵略绝不意味着放弃自卫，更不能坐视守护家园的战士因缺乏救护而白白牺牲。她一面在交通要冲构筑纵深民防工事，一面将标准化野战救护车配属到一线步兵营。」
  - *一次性*：赠 **1 张野战医院/工程连 100% 加速卡** + `500` 支援装备；*特质追加*：`casualty_trickleback = 0.15`，`production_speed_bunker_factor = 0.25`，`production_speed_anti_air_building_factor = 0.25`，`army_core_attack_factor = 0.10`，`army_core_defence_factor = 0.10`，`defensive_war_stability_factor = 0.25`
- **T3《和平复兴与守土》（105日 · `lty_sy_t3`）**：
  - *描述*：「和平一日便全力种田休养，一旦外敌踏入半步便寸土不让——进一步压低主动挑衅的战争狂热，换来极致的和平低消费品、满编归建的精锐老兵与令侵略者绝望的本土防线。」
  - *一次性*：赠 **2 座民用工厂**；*特质追加*：`war_support_factor = -0.10`（总代价 `-15%`），和平时期 `consumer_goods_factor = -0.10`（和平总计 `-20%`），`industry_free_repair_factor = 0.25`，`casualty_trickleback = 0.15`，`experience_loss_factor = -0.15`，`army_core_attack_factor = 0.10`，`army_core_defence_factor = 0.10`，`max_dig_in_factor = 0.20`

#### 页签二 · 跨人互斥总纲（T4 · 140日 · 工业民生二选一）
- **`lty_end_i1`《总体战经济体制》**（拾光 / 饿师傅 完成 T3 后可选，与 `lty_end_i2` 互斥）：
  - *描述*：「外部威胁已经不容许我们继续按部就班。是时候将全国工厂、炼油设施与铁道兵站彻底并入统一战时经济体系，把每一分资源都化作支撑全面战争的硬实力。」
  - *一次性*：赠 **2 座军工 + 1 座合成炼油厂** + **1 张 1.5 年超前工业卡**；*特质追加*：`industrial_capacity_factory = 0.15`，`production_speed_arms_factory_factor = 0.15`，`production_speed_supply_node_factor = 0.25`，`attrition = -0.10`
- **`lty_end_i2`《国泰民安福祉纲领》**（拾光 / 饿师傅 / 三月雨 完成 T3 后可选，与 `lty_end_i1` 互斥）：
  - *描述*：「国家真正的底气从来不是透支出来的短期产能，而是富庶安稳的后方与打不垮的人口元气。确立以民生福祉与持久韧性为核心的长期国策，让我们的国本在任何风暴中屹立不倒。」
  - *一次性*：赠 **2 座民工** + 2 核心州各 `+2` 建筑槽；*特质追加*：`consumer_goods_factor = -0.10`，`stability_factor = 0.10`，`monthly_population = 0.25`，`industry_repair_factor = 0.30`，`surrender_limit = 0.15`

---

### 页签三：科研与暗战（3 位）

#### 07. AI 公式服（`ai` · 官模 `#003`）—— 国家最高科学院院长【直通线】
- **入阁初始特质**：`research_speed_factor = 0.05`，`production_speed_facility_factor = 0.20`（无 GTD 兜底 `production_speed_radar_station_factor = 0.20`）
- **T1《改组国家科学院》（70日 · `lty_ai_t1`）**：
  - *描述*：「过去各高校与军研院各自封闭、重复立项，白白浪费了大量经费与人才。将全国科研机构统一收归最高科学院并由她主持改组，从此预算不再看头衔高低，只看黑板上的推导与实验数据。」
  - *一次性*：赠 **1 张 100% 电子学科技加速卡**；*特质追加*：`research_speed_factor = 0.05`，电子/物理定向科研 `+15%`，`decryption_factor = 0.15`，`scientist_xp_gain_factor = 0.25`（兜底 `research_speed_factor = 0.05`）
- **T2《机密研究基地》（105日 · `lty_ai_t2`）**：
  - *描述*：「前沿物理与尖端武器试验既需要庞大基础设施，又必须绝对保密。为此我们在内陆山谷划定封闭禁区、直通铁路专线——为了赢得下一代技术竞赛，给予科学院这种特权是必要的。」
  - *一次性*：核心地区建成 **1 座研究设施**（无 GTD 兜底赠 **2 张 100% 电子/工业加速卡**）；*特质追加*：`production_speed_facility_factor = 0.20`（兜底雷达 `+25%`），专项突破进度 `+20%`（兜底科研 `+5%`），`production_factory_max_efficiency_factor = 0.10`
- **T3《超前理论攻关》（105日 · `lty_ai_t3`）**：
  - *描述*：「仅仅紧跟世界主流技术并不足以确保安全，我们必须敢于资助那些领先时代数年的前瞻理论。集中算力攻克超前研究壁垒，让我们得以在敌人还在改进旧式装备时，提前跨入下一个技术纪元。」
  - *一次性*：赠 **电子/物理 2 年超前减免卡** + **1 张 100% 工业科技加速卡**；*特质追加*：`research_speed_factor = 0.10`，电子/物理定向再 `+10%`，`military_industrial_organization_research_bonus = 0.15`（兜底 `research_speed_factor = 0.05`）

#### 08. 夜航星（`yehangxing` · 官模 `#057`）—— 战略情报、空军与火箭部长【T2 提前分岔】
- **入阁初始特质**：`decryption_power_factor = 0.15`，`air_mission_efficiency = 0.05`，`production_speed_air_base_factor = 0.20`，`production_speed_radar_station_factor = 0.20`，`air_manpower_requirement_factor = 0.05`
- **T1《战略情报与空防》（70日 · `lty_yh_t1`）**：
  - *描述*：「现代战争的第一波打击往往来自毫无征兆的夜空与暗处。整合分散的侦察译电班底并同步扩建边境雷达网与军用机场，正是为了在危机降临前抢先看清对手每一架战机与每一份密电的动向。」
  - *一次性*：免费建/升情报机构 + **特工槽 `+1`**（兜底解密 `+20%` + 1 级雷达）；*特质追加*：`intel_network_gain_factor = 0.15`，`operation_outcome = 0.15`，`experience_gain_air_factor = 0.15`，`air_equipment_upgrade_xp_cost = -0.25`
- **T2A《全维情报暗网》（105日 · 与 T2B 互斥）**：
  - *描述*：「与其在战场上用鲜血去试探敌人虚实，不如把情报触角直接铺进对方的兵工厂、机场与参谋部。增派特工与强化密码破译的投入或许看不见硝烟，却能在开战第一天便让对手防线形同虚设。」
  - *一次性*：**特工槽再 `+1`**（兜底解密 `+25%`）；*特质追加*：`decryption_power_factor = 0.25`，`operation_outcome = 0.20`，`civilian_intel_factor = 0.20`，`airforce_intel_factor = 0.20`
- **T3A《暗夜破译与巡航》（105日 · 接 T2A）**：
  - *描述*：「将绝密译电情报直接接入前线空军指挥塔，让机群在最漆黑的夜色中精准猎杀敌军薄弱环节——在情报与夜间航空的双重压制下，黑夜将彻底成为我方的掩护。」
  - *一次性*：赠 **1 张 100% 雷达/空军加速卡**；*特质追加*：`air_night_penalty = -0.25`，`air_mission_efficiency = 0.15`，`air_superiority_efficiency = 0.15`，`air_manpower_requirement_factor = 0.05`
- **T2B《火种航空与火箭》（105日 · 与 T2A 互斥）**：
  - *描述*：「传统陆军派仍迷信钢铁洪流，对高空制空权与火箭技术嗤之以鼻。但她深知未来的胜负必将定于大气层边缘，力排众议签下拨款——即便为此必须抽调大批精锐人力充实空勤地勤也在所不惜。」
  - *一次性*：赠 **1 张 100% 空军/火箭/喷气加速卡**；*特质追加*：`production_speed_rocket_site_factor = 0.35`，火箭/空天专项科研 `+20%`，`air_mission_efficiency = 0.15`，`air_superiority_efficiency = 0.15`，`air_manpower_requirement_factor = 0.10`
- **T3B《战略空天打击》（105日 · 接 T2B）**：
  - *描述*：「彻底夺取苍穹霸权并把战火烧到敌人后方工厂，是结束漫长消耗战的最快途径。以更高人力维护代价为赌注，全面强化远程战机、战略轰炸与空军王牌培养——只要机群升空，天空便只属于我们。」
  - *一次性*：赠 **1 张 100% 战略轰炸/远程航空加速卡**；*特质追加*：`air_mission_efficiency = 0.10`，`air_superiority_efficiency = 0.10`，`air_strategic_bomber_bombing_factor = 0.20`，`air_range_factor = 0.20`，`air_ace_generation_chance_factor = 0.25`，`air_manpower_requirement_factor = 0.10`

#### 09. 摇滚洛（`rock` · 官模 `#126/#115/#114`）—— 反战反建制心理战旗手【直通线】
- **入阁初始特质**：`war_support_factor = -0.10`，`justify_war_goal_time = 0.25`，`stability_factor = -0.05`（反战反建制代价）；`political_power_factor = 0.10`，`resistance_growth_on_our_occupied_states = 0.25`
- **T1《地下心理战据点》（70日 · `lty_rk_t1`）**：
  - *描述*：「正规外交与审查机构永远无法理解年轻一代的叛逆语言。尽管保守派抱怨放任摇滚乐队与反战集会会削弱好战情绪，但当她证明可以把这股浪潮打包输出给敌国青年时，情报部门果断为其免费拨付了「心理战」专款。」
  - *一次性*：无情报机构则免费建立，并**免费解锁「心理战」升级（`upgrade_psycho_warfare`）** + **特工槽 `+1`**（无 LaR 兜底解密 `+20%` + `75 PP`）；*特质追加*：`boost_ideology_mission_factor = 0.25`，`intel_network_gain_factor = 0.15`
- **T2《跨境短波电台》（105日 · `lty_rk_t2`）**：
  - *描述*：「既然对手用高墙与审查禁锢民智，我们就必须把最不驯服的鼓点送过国境线。在边境架设大功率短波电台虽让军方鹰派更加头疼，却能以极低成本瓦解敌国青年忠诚度，并激发国内青年打破陈规的创造力。」
  - *一次性*：`add_political_power = 75`；*特质追加*：`subversive_activites_upkeep = -0.35`，`resistance_growth_on_our_occupied_states = 0.25`，`research_speed_factor = 0.10`，`operative_slot = 1`（兜底 `recon_factor = 0.20`）
- **T3《青年思想解放》（105日 · `lty_rk_t3`）**：
  - *描述*：「摇滚的灵魂是拒绝盲从权威、敢于向陈旧教条说不。将这股反叛朝气引入大学与公民社会，虽让政府发动侵略的政治成本更高，却换来了空前的科技创造力、文化软实力与誓死捍卫自由家园的底气。」
  - *一次性*：赠 **1 张 100% 综合科技加速卡**；*特质追加*：`justify_war_goal_time = 0.15`（总代价 `+40%`），`research_speed_factor = 0.05`（总计 `+15%`），`political_power_factor = 0.15`，`consumer_goods_factor = -0.10`，`defensive_war_stability_factor = 0.30`，`army_core_defence_factor = 0.15`

#### 页签三 · 跨人共享双终极（T4 · 140日）
- **`lty_end_s1`《奇迹专项工程》**（AI 或 夜航星T3B 推进）：
  - *描述*：「常规军备竞赛的消耗永无止境，唯有率先突破足以改写时代规则的终极专项工程，才能在列强林立的世界中立于不败之地。集中全国顶尖科学家与机密设施倾力冲刺，时代的技术天平即将向我们倾斜。」
  - *一次性*：核心地区建成 **1 座研究设施/火箭发射场** + **1 张 100% 核能/空天前沿加速卡**；*特质追加*：专项突破进度 `+35%`（兜底科研 `+10%` & 核产 `+25%`），`production_speed_facility_factor = 0.30`，`research_speed_factor = 0.05`
- **`lty_end_s2`《无形战线霸权》**（夜航星T3A 或 摇滚洛 推进）：
  - *描述*：「最致命的打击往往发生在第一声炮响之前。将隐蔽谍报网、密码破译与跨境心理战融为一体后，敌国的高墙与审查已形同虚设——我们正站在暗处，悄然改写对手的民心与命运。」
  - *一次性*：`add_political_power = 100` + 解锁可重复决议「电波文化攻势」；*特质追加*：`operation_outcome = 0.25`，`operation_cost = -0.25`，`boost_ideology_mission_factor = 0.30`，`intel_network_gain_factor = 0.25`，`compliance_growth_on_our_occupied_states = -0.30`

---

### 页签四：三军与锋芒（3 位）

#### 10. 权御天下（`quanyu` · 官模 `#113`）—— 最高统帅部与装甲闪击总参谋长【直通线】
- **入阁初始特质**：`high_command_cost_factor = -0.20`，`experience_gain_army = 0.05`，`experience_gain_navy = 0.05`，`experience_gain_air = 0.05`，`command_power_gain_mult = 0.15`
- **T1《统帅幕府整编》（70日 · `lty_qy_t1`）**：
  - *描述*：「陆海空三军长期各守旧例、争抢军费，导致建军初期学说更新缓慢。由这位极具决断力的统帅重整大本营幕府并统一操典，正是为了迅速扫除军中积弊——想拿到新年度拨款，先在沙盘演习里交出答卷。」
  - *一次性*：三军经验各 `+35`、`add_command_power = 30`；*特质追加*：`experience_gain_army_factor = 0.15`，`land_doctrine_cost_factor = -0.20`，`naval_doctrine_cost_factor = -0.20`，`air_doctrine_cost_factor = -0.20`，`military_leader_cost_factor = -0.20`，`army_chief_cost_factor = -0.30`，`navy_chief_cost_factor = -0.30`，`air_chief_cost_factor = -0.30`
- **T2《先手战略决断》（105日 · `lty_qy_t2`）**：
  - *描述*：「在瞬息万变的棋局上，等待议会慢条斯理地辩论完三轮早已错失战机。赋予统帅部先手宣战决断权与临机指挥权限，确保我们在对手完成动员前便能抢先亮出锋芒，以严整组织力压垮敌人。」
  - *一次性*：`add_command_power = 40`，`add_war_support = 0.05`；*特质追加*：`justify_war_goal_time = -0.35`，`generate_wargoal_tension = -0.30`，`command_abilities_cost_factor = -0.25`，`army_org_factor = 0.15`
- **T3《装甲机械化闪击》（105日 · `lty_qy_t3`）**：
  - *描述*：「想要避免重演上一次大战的血腥堑壕泥潭，唯有以高机动装甲与机械化集群实施雷霆穿插、分割包围。集中设计经验打造装甲铁拳并优化陆军燃油调度，用速度与穿甲彻底碾碎旧式防线！」
  - *一次性*：赠 **1 张 100% 装甲/机械化加速卡**；*特质追加*：`army_armor_attack_factor = 0.15`，`army_armor_defence_factor = 0.10`，`army_speed_factor = 0.15`，`army_fuel_consumption_factor = -0.15`，`org_loss_when_moving = -0.20`，`land_equipment_upgrade_xp_cost = -0.30`

#### 11. 破天光（`potianguang` · 官模 `#064`）—— 正面野战攻坚与特种精锐总司令【直通线】
- **入阁初始特质**：`army_attack_factor = 0.05`，`army_core_attack_factor = 0.05`，`army_core_defence_factor = 0.05`
- **T1《野战突击军团》（70日 · `lty_pt_t1`）**：
  - *描述*：「过去把精锐兵员分散填进静态守备线的做法，白白消磨了陆军的进攻锐气。由她抽调骨干组建直属主力突击军团，旨在打造一支敢打硬仗的正面铁拳——校场上战鼓擂响的那一刻，全军士气便已判若两军。」
  - *一次性*：`army_experience = 40`；*特质追加*：`army_attack_factor = 0.05`，`breakthrough_factor = 0.10`，`planning_speed = 0.15`
- **T2《步炮协同与特种》（105日 · `lty_pt_t2`）**：
  - *描述*：「平原决战需要重炮与步兵精密协同，而高山、丛林与严冬同样挡不住精锐突击兵的脚步。一面强推步炮火力网与战地装备缴获，一面扩编全气候特种精锐，让任何地形都无法阻挡野战军团推进。」
  - *一次性*：赠 **1 张 100% 火炮/特种加速卡**；*特质追加*：`army_artillery_attack_factor = 0.20`，`equipment_capture_factor = 0.10`，`special_forces_cap = 0.20`，`special_forces_attack_factor = 0.15`，`special_forces_defence_factor = 0.15`，`acclimatization_cold_climate_gain_factor = 0.25`，`acclimatization_hot_climate_gain_factor = 0.25`
- **T3《雷霆破阵兵团》（105日 · `lty_pt_t3`）**：
  - *描述*：「敌人企图用钢筋水泥堡垒把我们拖入消耗战。将最猛烈的攻坚火力集中于突破口，同时严整战阵守住每一寸新占防线——战鼓轰鸣之处，任何固若金汤的防线都将化作破阵史上的注脚。」
  - *一次性*：`army_experience = 50`，`add_war_support = 0.05`；*特质追加*：`army_attack_factor = 0.10`，`breakthrough_factor = 0.15`，`fortification_damage = 0.25`，`army_core_attack_factor = 0.10`，`army_core_defence_factor = 0.10`，`land_reinforce_rate = 0.05`

#### 12. 水手服（`sailor` · 官模 `#076`，可选替换为 `越冰船`）—— 少年海校、远洋海权与青年教育【T3 抉择】
- **入阁初始特质**：`navy_manpower_requirement_factor = -0.10`，`production_speed_dockyard_factor = 0.10`，`conscription_factor = 0.05`，`research_speed_factor = 0.05`
- **T1《扩建少年海校》（70日 · `lty_sl_t1`）**：
  - *描述*：「现代海军与国防工业最缺的并非空有一腔热血的新兵，而是懂机械、通航海与无线电的年轻技术苗子。支持这位活力满满的代表改革沿海海校与中学实训课程，顺势扩建沿海船台，很快让青年争相投身蔚蓝事业。」
  - *一次性*：沿海赠 **2 座船坞**、`navy_experience = 40`；*特质追加*：`navy_manpower_requirement_factor = -0.10`，`production_speed_dockyard_factor = 0.10`，`training_time_factor = -0.10`，`conscription_factor = 0.10`，`stability_factor = 0.05`
- **T2《损管操典与远航》（105日 · `lty_sl_t2`）**：
  - *描述*：「造出一艘主力舰需要数年，但一次疏忽引发的弹药库殉爆只需几秒；而缺乏护航的舰队更无法走出近海。别看她平时像个邻家优等生，真上了训练舰考堵漏与远洋航行，手里那块秒表掐得比老舰长还严。」
  - *一次性*：赠 `60` 运输船 + **1 张 100% 海军科技加速卡**；*特质追加*：`naval_critical_effect_factor = -0.30`，`naval_critical_score_chance_factor = -0.15`，`navy_max_range_factor = 0.20`，`convoy_escort_efficiency = 0.20`，`navy_manpower_requirement_factor = -0.10`
- **T3A《蓝水主力与改装》（105日 · 与 T3B 互斥）**：
  - *描述*：「若想在大洋深处与传统海军列强正面交锋，既要让海校学员进船坞协助将老式战舰低成本现代化改装，也要用高效船坞与主力舰学说稳步建立蓝水舰队优势。」
  - *一次性*：沿海再赠 **2 座船坞**；*特质追加*：`industrial_capacity_dockyard = 0.25`，`refit_speed = 0.35`，`refit_ic_cost = -0.25`，`positioning = 0.20`，`navy_capital_ship_attack_factor = 0.10`
- **T3B《狼群破交与两栖》（105日 · 与 T3A 互斥）**：
  - *描述*：「与海军霸主硬拼战列舰吨位并不划算，不如用神出鬼没的潜艇狼群绞杀对手海上生命线，同时结合海校培养的高素质理工青年，打造出其不意的跨海两栖登陆奇兵！」
  - *一次性*：赠 **1 张 100% 潜艇/两栖加速卡 + 1 张 100% 电子/工业加速卡**；*特质追加*：`convoy_raiding_efficiency_factor = 0.30`，`sub_visibility = -0.20`，`invasion_preparation = -0.25`，`amphibious_invasion = 0.20`，`research_speed_factor = 0.05`，`stability_factor = 0.05`

#### 页签四 · 三军互斥总纲（T4 · 140日 · 陆海空二选一）
- **`lty_end_m1`《三军联合参谋》**（权御天下 / 破天光 / 水手服 均可推进，与 `lty_end_m2` 互斥）：
  - *描述*：「陆海空三军各自为战的旧时代必须画上句号。设立凌驾于各军种之上的联合参谋长联席会议，将空中支援、地面集群与海上力量编织成同频共振的立体作战体系。」
  - *一次性*：`add_command_power = 60`、三军经验各 `+30` + **1 张三军学说 50% 加速卡**；*特质追加*：`initiative_factor = 0.20`，`coordination_bonus = 0.20`，`air_cas_present_factor = 0.15`，`planning_speed = 0.20`，`max_planning = 0.15`，`command_power_gain_mult = 0.30`
- **`lty_end_m2`《百战精锐军官团》**（权御天下 / 破天光 / 水手服 均可推进，与 `lty_end_m1` 互斥）：
  - *描述*：「制度再精密，最终扣动扳机、在火线临机决断的依然是将领与士兵。打破资历天花板，将战火淬炼出的百战精英推向三军核心岗位，打造一支在任何恶劣气候与绝境中都能碾压对手的铁血劲旅。」
  - *一次性*：三军经验各 `+40`、`add_war_support = 0.10`；*特质追加*：`army_org_factor = 0.15`，`experience_gain_factor = 0.30`，`army_speed_factor = 0.10`，`air_weather_penalty = -0.20`，`naval_weather_penalty_factor = -0.20`，`naval_critical_effect_factor = -0.10`，`training_time_factor = -0.10`

---

### 全核心圈底部大结局（完成任意 2 个 T4 后自动解锁 · 140日 · 永久国家精神 `lty_dm_finale`）
- **`lty_finale_a`《中枢集权 · 绝对共鸣》**（与 B 互斥）：
  - *描述*：「历经数年磨合，核心圈已证明自己是国家最高效的决策引擎。正式将国家关键权柄制度化地集中于声律中枢，大幅压缩内阁调整阻力，让最高意志得以毫无滞涩地传达到帝国的每一个角落。」
  - *永久国家精神*：`political_power_gain = 0.25`，`stability_factor = 0.10`，`war_support_factor = 0.10`，且核心圈槽位撤换冷却降至 **`45日`**、任命/撤换花费减半（**`25 PP`**）。
- **`lty_finale_b`《众声协奏 · 开放内阁》**（与 A 互斥）：
  - *描述*：「核心圈的使命不是把持权力，而是点燃整个国家的创造力。在完成历史性建制改革后，向全社会开放技术、工业与教育红利，让每一位国民都在时代的宏大协奏中释放出无穷潜能。」
  - *永久国家精神*：`production_speed_buildings_factor = 0.10`，`research_speed_factor = 0.10`，`industrial_capacity_factory = 0.10`，`industrial_capacity_dockyard = 0.10`，`conscription_factor = 0.10`。

---

## 五、12 位成员视觉特征锚定表与美术风格化规范

### 5.1 统一美术风格（严格区分：原版 HOI4 国策 Icon 结构 × 无脸珐琅风格化）
- **核心纠偏参考图（请优先严格对齐这两张 HOI4 实景结构图！）**：
  - `docs/refs/style/ref_hoi4_character_focus_icons.jpg`（人物勋章类国策图标标准结构）
  - `docs/refs/style/ref_hoi4_policy_focus_icons.jpg`（政策与终极徽章类国策图标标准结构）
  - `docs/refs/style/style_ref_01_rock_card.jpg` & `style_ref_02_quanyu_card.jpg`（**仅作为扁平珐琅色块、无脸极简线条与配色美学参考，严禁把国策图标画成长方形黑底塔罗牌或全身站姿！**）
- **人物/任命/成员顶部图标（`90×90` 透明底异形勋章，及核心圈顶部肖像按钮）**：
  - **结构完全沿用 HOI4 原版《众神黄昏》核心圈勋章**：**透明背景**（无长方形边框！）+ 圆形/菱形/六边形做旧金属斜边勋章 + 天依蓝 `#66CCFF`/角色主题色珐琅桂冠或飘带；
  - **内部人物**：仅取**无脸极简珐琅半身胸像（头肩构图）**，保留精准发型、发饰与领口特征；
  - **破边小物件**：仅在勋章底边叠放 1 件精炼小型象征物（印章、围棋与战旗、小笼包蒸笼、吉他琴头等），确保缩至 `90×90` px 依旧清晰锐利。
- **政策与终极国策图标（`90×90` 透明底异形徽章，`gfx/interface/lty/focuses/`）**：
  - **绝不放全身人物与长方形卡框**，严格沿用 HOI4 原版齿轮、六角勋章、翼饰、盾徽结构；
  - 内部以**做旧金属斜边 + 扁平高对比珐琅色块**呈现对应政策的象征器物（工厂与炼油塔、原子轨与火箭、广播喇叭与电吉他、剑锚翼盾徽等）。
- **立绘大卡面（若槽位卡需要 `156×210` 肖像）**：同样保持干净构图与统一无脸珐琅金属质感，避免杂乱花边与切图串边。

### 5.2 全部 12 位成员官方人设与视觉特征锚定表（严格对照 `docs/refs/models/`）

| 编号与角色 | 参考图文件（`docs/refs/models/`） | 核心外观与服饰锚定特征 | 配色主调 | 塔罗牌破框象征物 & Icon 视觉元素 |
| :---: | :--- | :--- | :--- | :--- |
| **01 V4 公式服** | `01_v4_official_002.jpg` | 银灰发、标志性八字双环辫 + 浅蓝蝴蝶结发饰；无袖立领白蓝旗袍风短裙、胸前明黄领带、颈部翡翠碧玉坠、腰间中国结飘带；分离式深灰长袖套 + 不对称深蓝长短袜 + 蓝白短靴。 | `#66CCFF` 天依蓝 + 纯白 + 明黄 + 藏青 | 鎏金天平、碧玉书办印玺、天依蓝公文飘带 |
| **02 乐鸣东方** | `02_yuming_dongfang_053.jpg` | 银白短发盘古典金簪珠钗发冠；冰蓝与粉紫渐变宽袖华服，袖口米白金纹织带、胸前彩珠璎珞、长裙摆水波暗纹与金属流苏挂饰。 | 冰蓝 + 浅粉 + 银白 + 鎏金 | 丝竹乐器剪影、地球经纬花纹、交汇五线谱绸带 |
| **03 V4J 公式服** | `03_v4j_official_096.jpg` | 蓝灰长发配白羽/蝴蝶结侧发饰；甜美日系白色一字肩荷叶袖上衣（带樱桃刺绣）、明黄南瓜花边短裤、蓝白过膝长筒袜与蝴蝶结白鞋。 | 奶白 + 淡鹅黄 + 晴空蓝 | 跨海电报信笺、怀表、地球仪与商船航线图 |
| **04A 白拾光** | `04a_shiguang_white_059.jpg` | 灰白长双马尾配蓝白双层蝴蝶结与蓝花发饰；白色露背蓬蓬礼裙、腰间斜挂蓝金缎带与星辰蓝心挂饰、背后大蝴蝶结与蓝白渐变长拖尾、纯白丝袜。 | 纯白 + 宝石蓝 + 淡金 | 洁白建筑蓝图卷轴、合成炼油塔与星环齿轮 |
| **04B 黑拾光** | `04b_shiguang_black_058.jpg` | 同款星辰礼裙黑金版：灰白双马尾配黑花发饰；黑底烫金五线谱星尘蓬蓬裙、腰间白蝴蝶结与金星挂饰、黑金长飘带、菱形镂空黑丝与黑高跟。 | 曜石黑 + 鎏金 + 银白 | 黑金精密游标卡尺、标准化齿轮与军工流水线乐谱 |
| **05 饿师傅** | `05_eshifu_079.jpg` | 灰发双低马尾、**头顶左右两只白嫩小笼包发饰配绿叶 + 交叉木筷发簪**；砖红刺绣宽袖短袄、米白印花百褶裙、**斜挎煎蛋图案小方包**、米色针织堆堆袜与红球布鞋。 | 砖红 + 米白 + 麦芽黄 + 暖褐 | 热气腾腾小笼包蒸笼、交错铁道与野战炊事锅铲 |
| **06 三月雨** | `06_sanyueyu_024.jpg` | 深青灰盘发配双股麻花长辫；复古民国/古风**青黛色盘扣短袄**、黑色百褶短裙（下摆青色细边）、黑丝长袜配**一双亮红色绣花鞋**。 | 青黛绿 + 墨黑 + 胭脂红 | 细雨斜线、青黛油纸伞、红十字野战药箱与要塞轮廓 |
| **07 AI 公式服** | `07_ai_official_003.jpg` | 灰发配**由天蓝渐变为极光紫的半透明发光长发**、环状双辫配几何星光发饰；科幻立领白蓝分体短裙、宽松未来感几何袖套、不对称星空纹深紫长短袜与蓝白高跟。 | 荧光天依蓝 + 极光紫 + 星空蓝 + 银白 | 悬浮全息星轨、原子轨道、精密示波器与晶体棱镜 |
| **08 夜航星** | `08_yehangxing_057.jpg` | 灰白短发配机械耳机发带与超长细飘带；**全黑科幻机能吊带百褶战裙**，带青绿微光指示点、战术腰带与大腿皮质绑带、不对称黑丝与尖头科技战靴。 | 深空黑 + 霓虹青 + 银灰 + 暗金 | 漆黑星轨、划破夜空的火箭尾焰、雷达扫描波与密码带 |
| **09 摇滚洛** | `09a_rock_pink_126.jpg`<br>`09b_rock_purple_115.jpg`<br>`09c_rock_black_114.jpg` | 灰发星形发卡 + 兔耳状双环发饰 + 挑染双马尾；露脐朋克夹克（袖口涂鸦徽章）、铆钉腰带与斜挎字母肩带、不对称金属环皮靴、立麦/黑玫瑰（粉/紫/黑三色）。 | 玫粉 / 暗紫 / 炭黑 + 金属银 + 绯红 | 破框电吉他与立麦、斜飞雨线、短波电台天线与翻录磁带 |
| **10 权御天下** | `10_quanyu_tianxia_113.jpg` | 银灰短发配金色莲花发冠与长蓝飘带；白底金肩甲立领战袍、深蓝烫金不对称长尾战裙、深蓝臂套、不对称白/蓝高筒战靴（直接对应 `style_ref_02_quanyu_card.jpg`！）。 | 藏蓝 + 素白 + 鎏金 + 暗红 | 黑金“龙”字大旗、围棋棋盘、交叉指挥刀与装甲履带纹 |
| **11 破天光** | `11_potianguang_064.jpg` | 灰发高束超长双马尾（发尾绑朱红大环结）、额间朱红抹额与金饰；**红白青三色不对称武士风长袍战裙**、金色护肩与腰带配饰、修身黑裤与金边武靴。 | 朱砂红 + 石青 + 鎏金 + 玄黑 | 赤金战鼓、破晓云纹、重炮炮管与山地冰镐徽章 |
| **12 水手服** *(备选：越冰船)* | `12a_sailor_uniform_076.jpg`<br>*(备选：`12b_yuebingchuan_alt.jpg`)* | **水手服**：深蓝灰发双环辫配红发绳；经典白底藏青水手领短袖、**亮青色大领结**、藏青百褶裙、白色中筒袜与棕色学生皮鞋。<br>*(若换**越冰船**：蓝白雪花尖顶魔女帽、翻涌冰浪大披风、蓝白礼裙与悬浮冰晶琴键。)* | 藏青 + 纯白 + 亮青（水手结） + 暖金 | 鎏金船锚、航海六分仪、海校课本与破浪战舰/潜艇剪影 |

---

## 六、Codex 分阶段交付与自检标准

1. **阶段 1 — 核心引擎与全部 12 人数据逻辑**：
   - 完成 `descriptor.mod`、`lty_game_rules.txt`、`lty_dynamic_modifiers.txt`、`lty_on_actions.txt`、`lty_engine.txt`、`lty_recalc_modifiers.txt`、`lty_rewards.txt`、`lty_choice_events.txt`、`lty_special_decisions.txt`。
   - 必须保证：零语法错误、所有 modifier 字段均为 HOI4 1.15/1.16 合法字段、三大 DLC 均含 `has_dlc` 兜底、三月雨和平消费品随和战切换实时刷新。
2. **阶段 2 — 仿原版 4×3 立体拓扑 Scripted GUI**：
   - 完成 `lty_topbar_button.gui`、`lty_inner_circle.gui`、`lty_inner_circle_gui.txt`、`lty_scripted_loc.txt`。
   - 验证：开局 3 槽位可自由任命与撤换（扣 50 PP + 90 日冷却）、每日自动推进与断点保存、早期/T3 抉择弹窗 14 天超时自动兜底、页签级跨人共享/互斥 T4 节点逻辑与互斥锁死准确、完成任意 2 个 T4 自动解锁底部大结局。
3. **阶段 3 — 本地化与风格化美术占位打包**：
   - 将第四章全部 52 个节点的克制标题与完整生动文案写入 `localisation/simp_chinese/`，并生成 `localisation/english/` 兜底。
   - 生成 V1 可运行的临时立绘与国策图标（可先用脚本基于 `docs/refs/models/` 裁剪加鎏金边框生成 156×210 临时卡面，国策图标注册全部独立 `GFX_lty_focus_*` 并提供完整资产映射清单），确保直接加载进游戏无任何粉红缺图方块！
