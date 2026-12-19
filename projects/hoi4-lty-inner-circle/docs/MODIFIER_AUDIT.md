# 声律中枢 1.3.0 · 数值与引擎核验

## 从配置到游戏

[原规格解析](../tools/spec.py)保留角色、标题、叙事、工期及节点归属。[校准表](../tools/balance.json)列出各节点独立增量，覆盖原交接文档的旧数值。字段名后可附带 DLC、和平、纯防御、参战进攻条件。[修正生成器](../tools/modifiers.py)编译为 [305 条生效记录](../build/modifiers.json)和[重算效果](../mod/common/scripted_effects/lty_recalc_modifiers.txt)。双语工具提示及简报读取同一份记录。

玩家三个席位和终章分别拥有独立的[动态民族精神](../mod/common/dynamic_modifiers/lty_dynamic_modifiers.txt)。每次重算从零开始，读取在任者、节点完成标记、全权归属与战争状态。非整数条目累计后乘一次倍率，特工、志愿军、志愿航空中队、指挥点上限和携行补给小时保持固定。额外的潜艇装备加成按同一倍率切换，离任即移除。

## 1.20.2.1 的实际字段

| 对照项 | 实现与边界 |
| --- | --- |
| 顺从度 | 乐鸣东方使用 `compliance_gain`，T2 和 T3 每日分别增加 0.02 和 0.03，满级三档为 0.0375、0.05 和 0.075。我方沦陷区的反向增长系数是另一个独立效果。 |
| 三月雨 | 战争支持和稳定度使用 `war_support_factor`、`stability_factor`。有进攻战时优先套用进攻档，只有防御战时切回防御档。首次参战、增加战争关系、和平都触发检查，日结比较快照，处理多线局部停战。 |
| 科研 | 旧版 6 个定向研究精神仅保留无效果的兼容 ID，重算移除。电子与核物理只用一次性科研卡。全局科研不受 DLC 开关影响。专项加速沿用国家字段 `special_project_speed_factor`，没有直接发放突破点。 |
| 科学家经验 | 原版 `common/scientist_traits/00_traits.txt` 使用 `scientist_xp_gain_factor`。本机实验中直接给科学家添加动态修正未读到效果。S1 使用持有者所在的国家槽位，实机国家修正读值从 0 增至 0.15，离任后归零。原版文档将此字段列为角色类，尚未验证单个科学家的实际经验增量。 |
| 潜艇和损管 | 以 `ship_hull_submarine` 的即时装备修正设置 `sub_visibility`，原版见 `common/ideas/australia.txt`。遭受暴击概率改用 `critical_receive_chance`，原版见 `common/ideas/china.txt`。 |
| 海军人力 | 未找到国家级舰船编制人力需求系数。按水手服入阁、T1、T2 分别折抵 10%、5%、10%。累计折抵为 `0.25 × clamp(deployed_navy_manpower_k / max_manpower_k, 0, 1)`，加到任职槽的适役人口系数。分母为零时不折抵。服役人数变化才更新占比，避免重复重算放大收益。 |
| 国际市场 | 未找到国家级采购单价折扣。V4J B 线沿用 `cic_construction_boost_factor = 0.15` 影响市场建设加成，无 AAT 时资源获取 +15%。生产许可费在 T2 和 T3B 分别减 35% 和 15%。 |
| 心理战 | 用 `propaganda_mission_factor` 增强政治宣传。摇滚洛 T1 +10%、S2 +15%。原版 `upgrade_psycho_warfare` 的 +25% 独立保留。没有情报 DLC 时，夜航星的常设特工编制替换为 T1 解密 +20%、T2A 解密 +15%，不再同时叠加同一项的席位补偿。 |
| 补给 | `no_supply_grace` 分为 12、24 小时，`truck_attrition_factor` 为 −20%。人口增长已从全部席位移除。 |

## 验证记录

- [引擎模拟](../tools/test_engine.py)覆盖 55 个节点、断点、限时分支、任免、竞争和手选终章。[校准验收](../tools/test_balance.py)另用独立预期值检查 25 条可达路线和三档强度，验证全权增量、旧档重算、无 DLC 科研和潜艇装备效果。[标准档累计值](../build/balance/standard.json)以原始小数记载。
- 12 人 × 3 槽 × 3 倍率 × 8 种 DLC 组合 × 3 种战争状态共 2,592 组。逐字段测试构造包含互斥分支的全标记以覆盖全部 167 个动态字段，共核对 432,864 项，同时检查重复重算和撤换清零。
- [本机隔离测试](../build/balance/result.json)使用加载 1936 年战役的独立副本。测试脚本模拟旧存档标记并切换任职、战争与倍率，未进入发布包。乐鸣东方只设置 T2 和 T3 以隔离每日增长，完整路线的驻军值见校准验收。对照原版日志，启用 DLC 时双方均为 40 条，禁用列表中 46 个 DLC 时双方均为 12 条，忽略时间戳后均未新增错误。
- 实机抽查了国家修正和脚本读数，未逐场测量战斗结算。尤其是原版文档标记为指挥官类的攻坚伤害 `fortification_damage`，还需战斗对照验证。

在项目根目录执行 `./Rebuild.ps1` 可重新生成并验证发布包。单独验证校准目标可执行 `python3.13 -B tools/test_balance.py`。
