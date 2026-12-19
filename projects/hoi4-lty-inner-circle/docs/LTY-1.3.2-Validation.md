# 洛天依核心圈（声律中枢） · v1.3.2 修订与验收

[逐项终审稿](LTY-1.3.2-Review.md)　[修订规范](CODEX_V132_REVISION_SPEC.md)　[拾光跨列预览](LTY-1.3.2-GUI.png)　[抉择图标上下排列预览](LTY-1.3.2-Choice.png)　[完成事件预览](LTY-1.3.2-Completion.png)

## 交付范围

目标为本机 HOI4 1.20.2.1。修订前工作目录的内部版本号为 1.4.1。已核对与 1.3.1 共用的机制和简中文案，保留当前直角连线、放大图标、完成事件使用国策图标和无额外详情面板的交互。内部版本号改为 1.3.2，继续支持 1.20.*。

项目内更新 29 个已有文件，新增 2 张拾光抉择图。只向 docs 导出本记录、审阅稿和界面预览。未覆盖原版国策，未改动启动器外部描述符、重建工具或发行包。启动器的外部版本标签仍是 1.4.1，路径直接指向本项目 mod。旧重建工具仍对应旧版，执行原项目 Rebuild.ps1 会覆盖本次修订。

## 数值与实际作用

| 节点 | 修订项 | 硬核 | 标准 | 应援 |
| --- | --- | --- | --- | --- |
| #08 | 抵抗目标，本阶增量 | −7.5% | −10% | −15% |
| #25 | 纯防御战稳定度 | +7.5% | +10% | +15% |
| #25 | 参与侵略战稳定度 | −11.25% | −15% | −22.5% |
| #34 | 有 La Résistance 时的情报行动成效 | +11.25% | +15% | +22.5% |
| #36 | 本阶情报行动成效 | 无 | 无 | 无 |
| #38 | 有 La Résistance 时加强意识形态任务成果，无该 DLC 时提高侦察能力 | +15% | +20% | +30% |
| #30 | 缺 Götterdämmerung 或无选址时的电子或工业科研加成 | 2 次 75% | 2 次 100% | 2 次 150% |

- #08 移除原有宗主国民用工厂词条。标准档叠加履职初始特质后抵抗目标合计 −20%，本路线每日顺从度增长合计 +0.05。
- #25 保留战和状态刷新，和平时清除两项战时稳定度修正。回应悬停明细同时展示两项适用条件。
- #30 有条件时建造 1 座空军研究设施。选址、建造、回退标记和通知均使用 air_facility 语义。#40 仍为核研究设施。
- #34、#36 三个席位均已核对。未启用 La Résistance 时不叠加行动成效。
- #38 检查了三个席位的 boost_ideology_mission_factor 注册、清零、按条件累加和倍率缩放。仅 #32、#33、#37 的永久奖励保留特工槽。

## 拾光、任免与旧档

本机以隔离的测试用户目录启动，测试脚本在玩家国家调用实际委任、抉择和日推进效果，在阶段末将计数加速至最后一天。待选事件由正常效果发出，记录计时器、六个节点状态及界面取用的立绘和徽章。日志检查不包含手点弹窗或截屏识别。

| 实测环境 | 推进编号 | 立绘及徽章 | 结果 |
| --- | --- | --- | --- |
| 本机默认 DLC，La Résistance 已启用 | 15 → 19 → 17 | 白 → 黑 → 白 | 依次进入 .1、.13、.14、.7，各 14 日 |
| 禁用全部 46 个 DLC 描述文件 | 18 → 16 → 20 | 黑 → 白 → 黑 | 同序触发。未选下一阶时两侧都可选 |

两次运行均逐条比较对应的原版 error.log，忽略时间戳。默认配置原版及测试均为 40 行，禁用 DLC 时均为 12 行，无新增条目。测试脚本留在隔离目录，未写入交付包。

脚本模拟覆盖拾光全部 8 条组合、三阶各自超时默认 A、解任续任、两个全权和旧档 16、17、19、20 四个断点。按已推进 41/105 日恢复，初始化保留进度和政治点数，再推进 64 日只发放一次奖励，并进入下一抉择。未加载个人历史存档。完成任意两项全权后，终章等待 365 天也不会自动选定。旧事件 .12 仅接续旧档。

## 文案及界面

12 位成员的铭牌、职衔、评语、前置委任提示和 16 项任免与席位词条已核对。55 条标题与描述、55 篇完成事件和回应、13 篇独立抉择按规范核对。国策铭牌显示说明与效果，已完成图标提供原生回顾悬停。完成弹窗直接从故事首段开始，保留原有分段。去掉成员、阶段、天数、奖励列表和操作提示，悬停回应按钮可查看完整效果。终章解锁仍由核心圈入口与底栏提示。

| 检验项目 | 结果 |
| --- | --- |
| 脚本结构及引用 | 22 份脚本与界面定义。括号、引号、作用域引用及动态变量注册检查通过。逻辑审计 0 项问题 |
| 本地化 | 简中、英文各 2,409 键，同语种重复 0，缺键 0。简中 1,409 项对照通过，39 个禁用词检索无命中 |
| 此前版本引擎测试 | 精简正文前读取并核对 55 份回顾、55 篇事件正文和 55 份回应效果，共 165 项通过 |
| 本次正文精简 | 离线逐一比对中英共 444 条正文与回顾原文，444 条回应效果均与修改前一致。1,440 组奖励与文本分支模拟通过。已运行的游戏会话未中断，本次未复测游戏内显示 |
| 数值与发奖 | 2,592 组修正配置、430,272 次字段核对，1,224 次奖励调用，覆盖三档与 8 种 DLC 组合。重复领奖和 AI 参与均被阻止 |
| GFX | 190 个精灵、190 张纹理。55 个国策图标及 69 项事件的图片绑定通过。无缺图、缺精灵或未注册纹理。原有备用立绘 yuebingchuan 未使用 |
| 铭牌与顶栏 | 最长简中铭牌 96/160 像素，两位编号与姓名合计最大 139/149 像素，进度独占 90 像素。55 个节点标题在各自宽度内 |
| 完成弹窗 | 222 个变体，中英文合计 1,332 次测量。简中标题最宽 236/551，正文最高 187/230，回应最宽 320/340 像素。英文正文最高 64/230 |
| 抉择弹窗 | 含旧档提示共 14 组，简中正文最高 102/230，选项最宽 128/340 像素。两种语言均未测出溢出 |
| 悬停阅读 | 以 360 像素宽预排，简中回顾最高 396 像素，三档铭牌提示最高 432 像素。拾光所在页 33 段直角连线、4 处互斥，三阶两列坐标保持不变 |

排版按本机位图字体字宽、行高和原版弹窗尺寸测算。前置提示的全角空格按一字宽保守计入。界面预览为离线合成，未遍历所有系统字体和游戏缩放设置。

![工业与民生页的拾光第三阶民建路线](LTY-1.3.2-GUI.png)

## 抉择事件图标上下排列

13 个抉择事件和 1 个旧档提示共用 11 组双图。上方图标对应第一项，下方图标对应第二项，顺序由事件内实际选项决定。沿用原版 210 × 176 图位，在同一列布置两枚 82 × 82 的国策图标。两条直角细线分别指向右侧按钮。已从成品 TGA 回读核对 28 个位置，检查了透明边距和纸夹遮挡。此项仅做离线布局检查，主树分支、55 张单项完成图和事件脚本保持不变。

## 原文及工具提示

- 按逐字要求保留 #07 的“对面记记录的文书”。#30、#34 括注是编辑指令，已落实到效果，未作为游戏叙事展示。
- hoi4-mod-maker 的严格检查仍报告 27 项本地化占位符提示。全部来自规范原文的中文方头括号。#09「【加密电文 · 呈外交与商贸协调室】」4 处、#33「【分析简报 · 附页三】」7 处、#40「【七号支线调度日志 · 23:40】」16 处，包含不同倍率及 DLC 变体。对照原文与游戏引擎读取结果，三处均为固定的电文抬头，故保留。其余错误与警告均为 0。

## 交付文件核对

下列文件均相对项目根目录。SHA-256 为对应文件内容哈希的前 16 位。

| 相对路径 | 状态 | SHA-256 前缀 |
| --- | --- | --- |
| [mod/common/dynamic_modifiers/lty_dynamic_modifiers.txt](../mod/common/dynamic_modifiers/lty_dynamic_modifiers.txt) | 更新 | 19902d74537d8c33 |
| [mod/common/scripted_effects/lty_engine.txt](../mod/common/scripted_effects/lty_engine.txt) | 更新 | 6f5a2c79da3bfbfd |
| [mod/common/scripted_effects/lty_recalc_modifiers.txt](../mod/common/scripted_effects/lty_recalc_modifiers.txt) | 更新 | ef2e6e81a878599e |
| [mod/common/scripted_effects/lty_rewards.txt](../mod/common/scripted_effects/lty_rewards.txt) | 更新 | 907112da1ef4b11a |
| [mod/common/scripted_localisation/lty_notices.txt](../mod/common/scripted_localisation/lty_notices.txt) | 更新 | 780eedce6837863b |
| [mod/common/scripted_localisation/lty_scripted_loc.txt](../mod/common/scripted_localisation/lty_scripted_loc.txt) | 更新 | 5c45fbab0df35639 |
| [mod/common/scripted_localisation/lty_traits.txt](../mod/common/scripted_localisation/lty_traits.txt) | 更新 | 5cb20f4fee3b563d |
| [mod/common/scripted_triggers/lty_triggers.txt](../mod/common/scripted_triggers/lty_triggers.txt) | 更新 | 3f8493449221eda6 |
| [mod/descriptor.mod](../mod/descriptor.mod) | 更新 | 01864a78e0f6e6bb |
| [mod/events/lty_choice_events.txt](../mod/events/lty_choice_events.txt) | 更新 | 5c5f65478d43549e |
| [mod/events/lty_complete_events.txt](../mod/events/lty_complete_events.txt) | 更新 | b3c5b9eb3d449640 |
| [mod/gfx/interface/events/lty/pair_end_i1_end_i2.tga](../mod/gfx/interface/events/lty/pair_end_i1_end_i2.tga) | 更新 | 825bf92e5adbc9ef |
| [mod/gfx/interface/events/lty/pair_end_m1_end_m2.tga](../mod/gfx/interface/events/lty/pair_end_m1_end_m2.tga) | 更新 | 276a0d00fafaa0e8 |
| [mod/gfx/interface/events/lty/pair_end_p1_end_p2.tga](../mod/gfx/interface/events/lty/pair_end_p1_end_p2.tga) | 更新 | 6cf7c8394d67dfe9 |
| [mod/gfx/interface/events/lty/pair_finale_a_finale_b.tga](../mod/gfx/interface/events/lty/pair_finale_a_finale_b.tga) | 更新 | 96f39e8b6a491462 |
| [mod/gfx/interface/events/lty/pair_sg_t1a_sg_t1b.tga](../mod/gfx/interface/events/lty/pair_sg_t1a_sg_t1b.tga) | 更新 | fe5d8d3afe6505cb |
| [mod/gfx/interface/events/lty/pair_sg_t2a_sg_t2b.tga](../mod/gfx/interface/events/lty/pair_sg_t2a_sg_t2b.tga) | 新增 | 5889202a680518af |
| [mod/gfx/interface/events/lty/pair_sg_t3a_sg_t3b.tga](../mod/gfx/interface/events/lty/pair_sg_t3a_sg_t3b.tga) | 新增 | f6aaa07146ab7bc2 |
| [mod/gfx/interface/events/lty/pair_sl_t3a_sl_t3b.tga](../mod/gfx/interface/events/lty/pair_sl_t3a_sl_t3b.tga) | 更新 | e3309d7e51b07688 |
| [mod/gfx/interface/events/lty/pair_v4_t2a_v4_t2b.tga](../mod/gfx/interface/events/lty/pair_v4_t2a_v4_t2b.tga) | 更新 | 77cee0d38bba0b0b |
| [mod/gfx/interface/events/lty/pair_vj_t3a_vj_t3b.tga](../mod/gfx/interface/events/lty/pair_vj_t3a_vj_t3b.tga) | 更新 | 7cf395b0e8159646 |
| [mod/gfx/interface/events/lty/pair_yh_t2a_yh_t2b.tga](../mod/gfx/interface/events/lty/pair_yh_t2a_yh_t2b.tga) | 更新 | 02465298ed7076da |
| [mod/gfx/interface/lty/ui/links_2.tga](../mod/gfx/interface/lty/ui/links_2.tga) | 更新 | a7c3a47e6b55c91a |
| [mod/interface/lty_complete_event_pictures.gfx](../mod/interface/lty_complete_event_pictures.gfx) | 更新 | 825841178b891796 |
| [mod/interface/lty_inner_circle.gui](../mod/interface/lty_inner_circle.gui) | 更新 | 6a098c4768c5f38c |
| [mod/localisation/english/lty_fallback_l_english.yml](../mod/localisation/english/lty_fallback_l_english.yml) | 更新 | 335ed8301469cde2 |
| [mod/localisation/english/lty_reports_l_english.yml](../mod/localisation/english/lty_reports_l_english.yml) | 更新 | 9219d6a3bc2da930 |
| [mod/localisation/simp_chinese/lty_core_l_simp_chinese.yml](../mod/localisation/simp_chinese/lty_core_l_simp_chinese.yml) | 更新 | f0df4d2b22eddbee |
| [mod/localisation/simp_chinese/lty_events_l_simp_chinese.yml](../mod/localisation/simp_chinese/lty_events_l_simp_chinese.yml) | 更新 | 8f19c30ed46e64af |
| [mod/localisation/simp_chinese/lty_focuses_l_simp_chinese.yml](../mod/localisation/simp_chinese/lty_focuses_l_simp_chinese.yml) | 更新 | bc21b47392c817f6 |
| [mod/localisation/simp_chinese/lty_reports_l_simp_chinese.yml](../mod/localisation/simp_chinese/lty_reports_l_simp_chinese.yml) | 更新 | 03d67fc990b74642 |
| [docs/LTY-1.3.2-Choice.png](../docs/LTY-1.3.2-Choice.png) | 新增 | aaf8296884c0fba2 |
| [docs/LTY-1.3.2-GUI.png](../docs/LTY-1.3.2-GUI.png) | 新增 | 9c7848bce3691dcd |
| [docs/LTY-1.3.2-Review.md](../docs/LTY-1.3.2-Review.md) | 新增 | 202e63ef75cb7c19 |
| [docs/LTY-1.3.2-Completion.png](../docs/LTY-1.3.2-Completion.png) | 新增 | ad90066f95c9631e |
