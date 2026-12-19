# 洛天依核心圈（声律中枢） · v1.3.3 验收记录

[交互国策树与效果对比](LTY-1.3.3-Balance.html)　[国策和事件审阅稿](LTY-1.3.3-Review.md)　[直辖线](LTY-1.3.3-GUI-A.png)　[盟邦线](LTY-1.3.3-GUI-B.png)　[分支抉择](LTY-1.3.3-Choice.png)　[图标巡检](LTY-1.3.3-Icon-Audit.png)

## 本轮数值修订

权御天下从入阁之日起为陆、海、空三军分别提供每日经验。标准档每军从 +0.05 调整到 +0.2，解任时停止。#42 的一次性三军经验各 +35、指挥点数 +30 及在任陆军经验获取系数保持不变。

| 强度 | 每日陆军经验 | 每日海军经验 | 每日空军经验 | 30 日每军合计 |
| --- | --- | --- | --- | --- |
| 硬核 ×0.75 | +0.15 | +0.15 | +0.15 | +4.5 |
| 标准 ×1.0 | +0.2 | +0.2 | +0.2 | +6 |
| 应援 ×1.5 | +0.3 | +0.3 | +0.3 | +9 |

脚本模拟覆盖 3 个席位、3 档倍率和 2 种 DLC 配置，共 18 组。旧档首次执行初始化时按原席位与强度重算，设置 lty_balance_qy_xp_02 标记。再次初始化不重复执行本次刷新。已核对在任、解任、续任、议程进度、已发放奖励及政治点数。另核对中英文 138 处数值显示。本轮改动限于两份游戏脚本与五份本地化文件。已使用本机 HOI4 独立测试目录验证权御天下的三军每日经验，三档读数分别为每军 0.15、0.2 和 0.3。完成 #42 后标准档直接加值仍为 0.2，陆军经验获取系数单独显示为 +15%。在模拟的已任职旧档状态下，执行初始化后每军从 0.05 刷新至 0.2，解任后归零。游戏日志与原版基线比对未发现新增错误。

## 交互对比

[国策推演](LTY-1.3.3-Balance.html)　[成员横比](LTY-1.3.3-Balance.html#compare)　[阶段成长](LTY-1.3.3-Balance.html#growth)

- 页面内置当前版本的国策、美术、奖励与效果数据，离线可用。点击成员查看入阁特质，点击后续国策自动补齐相应路线。拾光可逐阶改选。共享全权可指定归属。终章独立预览。
- 表格各列独立推演，支持按词条排序、条件筛选、CSV 导出和点击查来源。一次性奖励与持续加成单列，附属国协约依当前有效阶级展示。海军人力折抵默认按 0% 部署比例计算，实际占比可在环境设置中调整。
- 单独解析游戏数值，遍历 104 种入阁与阶段组合、4 组环境和 2 种显示方式，832 组结果的 6,813 项数值与页面计算一致。另检查了 57 项国策的 16,416 组规则、战争、DLC 和选址组合。桌面和手机宽度已检查，浏览器测试覆盖分支、全权归属、自选对比、排序、搜索和 CSV 数据生成。
- 此页面是本轮的数值快照，不读取个人存档。每日加值的换算仅按固定天数计算，未将经验获取系数或一次性奖励计入。

## 顺从度与自治度

国策、在任特质及回应悬停中的每日顺从度恢复为百分号显示。compliance_gain 直接增加每日顺从度，compliance_growth 系数不变。附属国每日自治度同时列出点数和对应进度，每级按 1,000 点折算。标准档两阶累计 −0.5 点（−0.05%），与二阶协约的自治度获取系数 −20% 分别计算。

此前在本机 HOI4 1.20.2.1 的隔离测试中，固定同一占领州、政策及顺从度，调用实际推进效果，读取引擎的 compliance_speed、modifier@compliance_gain 和 modifier@compliance_growth。以下为标准档实测。

| 取样阶段 | 州每日实际增长 | 核心圈直接加值 | 增长系数 |
| --- | ---: | ---: | ---: |
| 文化交流署完成 | 0.03667% | 0% | 0 |
| 地方代表会议完成 | 0.05667% | +0.02% | 0 |
| 疆域直辖融合完成 | 0.08667% | +0.05% | 0 |
| 解任 | 0.03667% | 0% | 0 |

用户截图中的数值也可复算。原版 common/defines/00_defines.lua 中的日基础值为 0.075，满顺从衰减为 −0.083。common/occupation_laws/occupation_laws.txt 中的军事督管实际为 −0.045，界面只显示到 −0.04%。在顺从度 0.95% 时，0.075 + 0.050 − 0.045 − 0.083 × 0.0095 ≈ 0.07921，与截图的每日 0.079% 一致。

## 分支、旧档与联动

- 保留入阁与 #06 文化交流署。70 日后触发 lty_choice.6，14 日未选进入 A 线。A 线 #07 → #08 → #13，B 线 #56 → #57 → #14。目标全权已有人完成时，本线结束。解任期间暂停个人推进。
- 三个席位、三档倍率、A/B 与默认选择共 27 组。另含 8 个全权争夺案例和 13 种旧档状态。旧编号 7、8 保留进度，完成、已发奖与未读标记迁往 A 线。旧版待选全权按 A 线处理，已经开始或完成的 P2 保留。旧档为构造状态模拟，没有改动个人存档。
- B 线实机选择后，编号依次为 56、57、14。附属国每日自治度修正从 −0.2 点（−0.02%）变为 −0.5 点（−0.05%），顺从度加值为 0%。实际测试中同一附属国的自治进度依次为 0.500、0.350、0.150，民用工厂移交增量从 0.10 变为 0.15。二阶替换一阶。解任时撤回，换席重新委任后恢复。
- 六种附属国精神的 42 个数值和 9 个关系及日历钩子均已核对。原版释放、和谈傀儡化、独立或自治等级变化走对应钩子，同时有每日、每月检查。触发钩子时即时同步。脚本直接执行 puppet、end_puppet 等命令可能跳过原版事件。实测这种情况下，独立后的卢森堡在首次每日检查时已无协约，后加入的摩洛哥在宗主国首次每日检查时已获得当前协约，解任后全部清空。未通过界面手动召开和谈，和谈钩子、易主与多玩家情形使用模拟验证。
- 在隔离目录测试默认 DLC 与禁用全部 DLC 的配置。与各自原版 error.log 逐行比较并忽略时间戳，均未新增错误。发布内容不含测试钩子或强制变更国家关系的指令。

## 脚本、本地化与版面

| 范围 | 结果 |
| --- | --- |
| 26 份脚本及界面定义 | 57 个节点、13 篇抉择、1 篇旧终章兼容提示、57 篇完成事件。无语法、调用、动态变量或未定义本地化错误 |
| 三槽动态修正 | 2,592 组配置，430,272 次字段检查。三槽 subjects_autonomy_gain 均注册、清零、缩放。五个附属国专用字段均不在玩家槽位 |
| 发奖与防重 | 3 档 × 8 个 DLC 组合，1,272 次奖励调用，另有 1,488 组完成事件与奖励检查。通过 AI 拒绝、重复领取、已完成和后加入附属国检查 |
| 文本一致性 | 简中与英文各 2,493 键，9,688 项核对通过。四篇完成正文、回应与第 6 号抉择按规范原文同步。保留第 7 篇原稿的“对面记记录的文书” |
| 主树 | 中间宽条 x=412，y=323，宽 216。分支左侧 x=362、右侧 x=530，y=408/493，宽 148。相邻列留白 24 像素。第一页 30 段直角线、3 处互斥 |
| 悬停与弹窗 | 57 项回顾、171 组三档节点说明及 228 组回应明细均已测量。360 像素宽下简中回顾最高 396，节点 486，明细 270。完成弹窗中英文共 1,368 项测量，简中正文最高 187/230，回应最宽 320/340，抉择选项最宽 256/340 |
| 图像注册 | 194 个精灵和 194 张纹理，缺失 0。71 个事件图片绑定、28 个抉择图标上下位置均已核对 |

显示检查使用本机游戏字体字宽及行高。预览按实际 GUI 控件或事件图位离线排版，未遍历全部系统和游戏缩放设置。

hoi4-mod-maker 全量严格扫描仍将 #09、#33、#40 的三种电文抬头“【…】”误识别为作者占位符。27 条提示逐条与本轮改动前的 v1.3.3 基线一致，新增错误 0、警告 0。保留既有叙事原文，另以独立解析器核实对应中英文键、引用和事件正文。

## 图标巡检

![乐鸣东方四枚新图标](LTY-1.3.3-Icons.png)

[四枚图标高清透明底原图](LTY-1.3.3-Yuming-HD.png)　[直辖线](LTY-1.3.3-GUI-A.png)　[盟邦线](LTY-1.3.3-GUI-B.png)　[抉择事件](LTY-1.3.3-Choice.png)

保留成员徽章与 #06 琵琶开场。四枚新图沿用乐鸣东方的银紫短发、金花簪、粉色飘带和蓝紫宽袖，以深色勾线与平涂表现四个场景。#07 天依俯身指向河道，#08 迎风指引渡桥，#56 展示带火漆印的宪章，#57 在机车旁挥动信号旗。国策使用 90 × 90 纹理，完成弹窗使用 210 × 176 透明图位，抉择使用同一对国策图标并按 A 上 B 下排列。

已逐列核对另外 11 位成员。V4 的两条路线及 V4J、三月雨、AI 的连段仍以人像为主，权御天下与破天光也有连续人物构图。现有图标可借蓝图、印章、望远镜、医疗包、科研装置、装甲与火炮区分。本次把重绘限制在指定四个节点，其他成员资产保持原样。[查看完整巡检图](LTY-1.3.3-Icon-Audit.png)

本次美术修订仅替换 4 张国策图、4 张完成事件图和 1 张双选图。按游戏原生尺寸离线预览，并对照 71 个事件的图像绑定与 28 个双选位置。未更改游戏规则、数值与事件正文。

## 文件范围

下表累计列出 v1.3.3 相对 v1.3.2 的差异，包含本轮数值调整。共更新 21 个文件，新增 13 个文件，移出 5 个已被替代的旧图。未改动任何原版或 DLC 国策。项目内部版本为 1.3.3，外部启动器描述符仍标记 1.3.2，加载路径指向本项目 mod。项目原重建脚本与旧发行包未更新，直接运行旧版 Rebuild.ps1 会覆盖当前成果。

| 文件 | 变更 | SHA-256 前 16 位 |
| --- | --- | --- |
| [mod/common/dynamic_modifiers/lty_dynamic_modifiers.txt](../mod/common/dynamic_modifiers/lty_dynamic_modifiers.txt) | 更新 | 756f5108d2d52790 |
| [mod/common/ideas/lty_subject_yuming.txt](../mod/common/ideas/lty_subject_yuming.txt) | 新增 | 69bbc3f8a581378a |
| [mod/common/on_actions/lty_subject_yuming.txt](../mod/common/on_actions/lty_subject_yuming.txt) | 新增 | 39c6134ad27e8433 |
| [mod/common/scripted_effects/lty_engine.txt](../mod/common/scripted_effects/lty_engine.txt) | 更新 | aa65fcc79dabacd9 |
| [mod/common/scripted_effects/lty_recalc_modifiers.txt](../mod/common/scripted_effects/lty_recalc_modifiers.txt) | 更新 | 0ac819839fab2f2f |
| [mod/common/scripted_effects/lty_rewards.txt](../mod/common/scripted_effects/lty_rewards.txt) | 更新 | 0b6b24e65beb38db |
| [mod/common/scripted_effects/lty_subject_yuming.txt](../mod/common/scripted_effects/lty_subject_yuming.txt) | 新增 | 974c9d196d66970d |
| [mod/common/scripted_guis/lty_inner_circle_gui.txt](../mod/common/scripted_guis/lty_inner_circle_gui.txt) | 更新 | 501da67ca2016da6 |
| [mod/common/scripted_localisation/lty_notices.txt](../mod/common/scripted_localisation/lty_notices.txt) | 更新 | 4417f306302f0e15 |
| [mod/common/scripted_localisation/lty_scripted_loc.txt](../mod/common/scripted_localisation/lty_scripted_loc.txt) | 更新 | 76e4e14ee18824c8 |
| [mod/common/scripted_localisation/lty_traits.txt](../mod/common/scripted_localisation/lty_traits.txt) | 更新 | 3f627475a11b9051 |
| [mod/common/scripted_triggers/lty_subject_yuming.txt](../mod/common/scripted_triggers/lty_subject_yuming.txt) | 新增 | d6c012fffaa751cb |
| [mod/descriptor.mod](../mod/descriptor.mod) | 更新 | 2be15fff11aa8dc0 |
| [mod/events/lty_choice_events.txt](../mod/events/lty_choice_events.txt) | 更新 | 76421837c6dd3221 |
| [mod/events/lty_complete_events.txt](../mod/events/lty_complete_events.txt) | 更新 | 0288d8f5e9c3f80a |
| [mod/gfx/interface/events/lty/pair_ym_t2a_ym_t2b.tga](../mod/gfx/interface/events/lty/pair_ym_t2a_ym_t2b.tga) | 新增 | 9e50e7fef8a3b699 |
| [mod/gfx/interface/events/lty/ym_t2a.tga](../mod/gfx/interface/events/lty/ym_t2a.tga) | 新增 | 72d6e12285fd2d9b |
| [mod/gfx/interface/events/lty/ym_t2b.tga](../mod/gfx/interface/events/lty/ym_t2b.tga) | 新增 | 8051b9d55d0d756a |
| [mod/gfx/interface/events/lty/ym_t3a.tga](../mod/gfx/interface/events/lty/ym_t3a.tga) | 新增 | 6c3d4aba99426224 |
| [mod/gfx/interface/events/lty/ym_t3b.tga](../mod/gfx/interface/events/lty/ym_t3b.tga) | 新增 | 12c63a3ee806b3d2 |
| [mod/gfx/interface/lty/focuses/ym_t2a.tga](../mod/gfx/interface/lty/focuses/ym_t2a.tga) | 新增 | dac32ba83fe29ed9 |
| [mod/gfx/interface/lty/focuses/ym_t2b.tga](../mod/gfx/interface/lty/focuses/ym_t2b.tga) | 新增 | 971c6325fbcf2f4e |
| [mod/gfx/interface/lty/focuses/ym_t3a.tga](../mod/gfx/interface/lty/focuses/ym_t3a.tga) | 新增 | 43c2703d3c134ecd |
| [mod/gfx/interface/lty/focuses/ym_t3b.tga](../mod/gfx/interface/lty/focuses/ym_t3b.tga) | 新增 | f83a26e2325ccb7d |
| [mod/gfx/interface/lty/ui/links_1.tga](../mod/gfx/interface/lty/ui/links_1.tga) | 更新 | 499dd5ae78e79362 |
| [mod/interface/lty_complete_event_pictures.gfx](../mod/interface/lty_complete_event_pictures.gfx) | 更新 | b1b8f82715dddc8d |
| [mod/interface/lty_inner_circle.gfx](../mod/interface/lty_inner_circle.gfx) | 更新 | 90b7c5e63381572d |
| [mod/interface/lty_inner_circle.gui](../mod/interface/lty_inner_circle.gui) | 更新 | d190a75a35706c64 |
| [mod/localisation/english/lty_fallback_l_english.yml](../mod/localisation/english/lty_fallback_l_english.yml) | 更新 | f9448f1fd485730a |
| [mod/localisation/english/lty_reports_l_english.yml](../mod/localisation/english/lty_reports_l_english.yml) | 更新 | 2b846ed8136a5d2b |
| [mod/localisation/simp_chinese/lty_core_l_simp_chinese.yml](../mod/localisation/simp_chinese/lty_core_l_simp_chinese.yml) | 更新 | f4315648f23cbaa8 |
| [mod/localisation/simp_chinese/lty_events_l_simp_chinese.yml](../mod/localisation/simp_chinese/lty_events_l_simp_chinese.yml) | 更新 | 77759f6eff136bcc |
| [mod/localisation/simp_chinese/lty_focuses_l_simp_chinese.yml](../mod/localisation/simp_chinese/lty_focuses_l_simp_chinese.yml) | 更新 | 396032aaabfe506d |
| [mod/localisation/simp_chinese/lty_reports_l_simp_chinese.yml](../mod/localisation/simp_chinese/lty_reports_l_simp_chinese.yml) | 更新 | 256ee59bd8ec891b |
| mod/gfx/interface/events/lty/pair_end_p1_end_p2.tga | 已替代 | 6cf7c8394d67dfe9 |
| mod/gfx/interface/events/lty/ym_t2.tga | 已替代 | ed35527c38a4292b |
| mod/gfx/interface/events/lty/ym_t3.tga | 已替代 | 5efc71a99d027782 |
| mod/gfx/interface/lty/focuses/ym_t2.tga | 已替代 | dd4034f549cf929f |
| mod/gfx/interface/lty/focuses/ym_t3.tga | 已替代 | 91b51aa2580f8ee0 |
