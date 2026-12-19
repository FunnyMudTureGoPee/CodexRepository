# 声律中枢 v1.3.5　测试记录

[四人调整与分支对照](LTY-1.3.5-Changes.md)　[互动国策树与比较表](LTY-1.3.5-Balance.html)　[国策及事件审阅稿](LTY-1.3.5-Review.md)

## 一、实际游戏

本机 HOI4 1.20.2.1，标准倍率。采用瑞典独立新开局，使用额外测试脚本将进度推进至阶段末，调用正式国策的完成与重算效果。两次均逐文件核对游戏加载的 226 份文件，额外的测试脚本不随模组交付。

| 实测内容 | 结果 |
| --- | --- |
| 拾光 | 选择 T2B 后生产效率上限 +10%，接 T3B 累计 +15%。初始效率 +5%，三阶累计军厂产出 +10%，未计工业全权。 |
| AI | 三阶科研速度 +15%，生产效率上限 +3%。模拟旧版 +12% 读档，刷新至 +15%。 |
| 摇滚，有情报 DLC | 入阁建网 +15%，T1 累计建网 +30%、特工和线人情报 +20%、宣传 +20%，T2 加强意识形态 +30%。T3 角色净战支 +10%。 |
| 摇滚，关闭三项 DLC | 未获得情报行动字段，入阁、T1、T2 累计侦察分别为 +10%、+25%、+40%。T3 净战支 +10%。 |
| V4J 军事路线 | T1、T2、T3A 额外上限依次为 1 师与 1 中队、2 师与 1 中队、4 师与 3 中队。T3A 所需紧张度 −50%，所需师数 −60%，陆军和空军经验获取各 +20%。 |
| V4J 自由港路线 | 关闭 La Résistance、Arms Against Tyranny 和 Götterdämmerung 后，T3B 读到 2 师与 1 中队、紧张度 −40%、师数门槛 −50%、生产效率上限 +8%。 |
| 撤职与重算 | 摇滚和 V4J 离任后新增字段全部归零。模拟旧值后连续初始化两次，生产效率上限、志愿军与战支刷新至目标值，未重置原来的情报权益标记。 |
| 日志 | 常规配置与原版基线同为 40 条。关闭三项 DLC 与同配置原版基线同为 41 条。忽略时间戳后逐项、逐次一致，没有新增游戏错误。 |

实机读取在任修正、分支与本地化，未实际向第三国派遣部队或完成一次间谍行动。加成没有改写外交许可、战争状态或受援方限制。

## 二、回归检查

| 范围 | 结果 |
| --- | --- |
| 范围核对 | 比对 v1.3.4 的角色及节点数值。仅摇滚入阁及四位成员共十项国策的在任属性发生变化。所有一次性奖励与分支替代奖励一致，发奖文件原样保留。 |
| 旧版迁移 | 旧脚本生成 12 条路线，含拾光 8 种组合。5 个阶段 × 3 个席位 × 3 档规则 × 8 种 DLC 组合，共 4,320 个状态。核对重算、撤职、进度及已得权益。另测 240 组情报编制和解密兼容情形。 |
| 修正与事件 | 2,592 组动态修正测试共 432,864 次字段检查，1,272 个一次性奖励组合，1,488 个通知场景。原有 57 篇完成事件与 13 篇抉择保持原文。 |
| 双语与界面 | 简中、英文各 2,513 键。对照四人调整项的 1,260 条本地化数值，9,736 项文本检查通过。228 个完成事件版本共 1,368 项版面测量，无溢出或缺字。 |
| 互动对照 | 37 条完整路线，832 种阶段、模式和环境组合，6,955 个计算值与实装脚本一致。另测 16,416 种国策、强度、战争状态、DLC 和选址组合。独立 Edge 验证四人分支、倍率、表格筛选及对照面板。 |
| HOI4 Skill | 逻辑审计 0 问题。缺失本地化、精灵及纹理各 0。严格校验仍有 27 条中文标题提示，与 v1.3.4 逐条一致。涉及 #09、#33、#40 的【】体电文标题被当作占位符，保留已核对的原文。 |

## 三、交付范围

模组内 10 个文件改变，其他 216 个文件与 v1.3.4 完全相同。未改 GUI、美术、原版、历史、任免价格、旧版文档、个人存档或启动器播放集。项目的旧版重建脚本及便携包未参与本次更新。

| 相对路径 | SHA-256 |
| --- | --- |
| mod/common/dynamic_modifiers/lty_dynamic_modifiers.txt | 22fc93415f5c4ee3cd1e2886c2b5fd24d3f80a2c7b86e2d05083e481a09d190f |
| mod/common/scripted_effects/lty_engine.txt | b5166c319bb4be109d90e2d6042b3ef280f4c95f5b4b09a20e7714e24dd00a11 |
| mod/common/scripted_effects/lty_recalc_modifiers.txt | 9ae18e976f89e17b29cac0b98f32529fcbb759052a5836862c9d00f20f985d59 |
| mod/common/scripted_localisation/lty_traits.txt | 3a9a7bb887b16a4aecb1694df6db8d417987942c045dd6eff0e5306fb68ed232 |
| mod/descriptor.mod | dcd3923777e57faddcd443211d07df317be252f4362a817a2dabfffbe4d120de |
| mod/localisation/english/lty_fallback_l_english.yml | 60ba0e543d538fdad5a6eb7555bc208beea69cc47eb376b8465a0237ab8bb214 |
| mod/localisation/english/lty_reports_l_english.yml | 621b51773ffa700f93740aabb608f561ecd93f6a1b4d2ac036278c10cd9707fe |
| mod/localisation/simp_chinese/lty_core_l_simp_chinese.yml | 27763fd6be75780ae86b05cab770571fd351d29e7f3b5e3d0fcb52c0b82d0862 |
| mod/localisation/simp_chinese/lty_focuses_l_simp_chinese.yml | 5846bb0d44c622ca39e9ce67e3a54a5a1ee831108858e4031d9b4b0035f64f5c |
| mod/localisation/simp_chinese/lty_reports_l_simp_chinese.yml | a961ad444003d377badaa8b525701cba712b250733b73ded095fe0dbf94d91ca |
