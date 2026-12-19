"""Build both languages of the node and portrait tooltips from chapter IV."""
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import json
import re

from spec import ROOT, BUILD, MOD, members, nodes
from modifiers import owners, dlc

TOOLS = ROOT / 'tools'
english = json.loads((TOOLS / 'english.json').read_text(encoding='utf8'))
labels = json.loads((TOOLS / 'labels.json').read_text(encoding='utf8'))
rows = json.loads((BUILD / 'modifiers.json').read_text(encoding='utf8'))
result, scripts = {}, {}
profiles = {
    'v4': ('V4', 'Cabinet Secretary'),
    'yuming': ('Eastern Melody', 'Cultural Exchange and Local Government'),
    'v4j': ('V4J', 'Diplomacy, Arms Trade and Peace Talks'),
    'shiguang': ('Shiguang', 'Industry and Energy Planning'),
    'eshifu': ('Chef E', 'Agriculture and Military Supply'),
    'sanyueyu': ('March Rain', 'Recovery, Field Medicine and Home Defence'),
    'ai': ('AI', 'Director of the National Academy of Sciences'),
    'yehangxing': ('Night Star', 'Intelligence, Aviation and Rockets'),
    'rock': ('Rock Luo', 'Anti-war Activist and Psychological Warfare Specialist'),
    'quanyu': ('Imperial Banner', 'Chief of Staff for Joint and Armoured Operations'),
    'potianguang': ('Daybreak', 'Assault Troops and Special Forces'),
    'sailor': ('Sailor', 'Naval Academy and Maritime Affairs'),
}
# Player-facing reward text. Only percentages scale. Numbers of grants,
# equipment, buildings, days, personnel and points are deliberately literal.
reward_zh = {
    'v4_t1': '政治点数 +50。',
    'v4_t2a': '稳定度 +5%。',
    'v4_t3a': '核心地区获得 2 座民用工厂。解锁可重复决议「国民慰问」，花费 35 政治点数，60 日内稳定度和军用工厂产出各 +5%，冷却 180 日。',
    'v4_t2b': '政治点数 +75，指挥点数 +30。',
    'v4_t3b': '政治点数 +100。',
    'ym_t1': '稳定度、战争支持度各 +5%。',
    'ym_t2': '政治点数 +60。',
    'ym_t3': '稳定度 +5%。',
    'vj_t1': '政治点数 +60。',
    'vj_t2': '获得 2 座民用工厂和 1 次工业或装备科研加成（100%）。',
    'end_p1': '政治点数 +100。',
    'end_p2': '政治点数 +100，获得 1 次综合科研加成（100%）。',
    'sg_t1a': '获得 2 座民用工厂。',
    'sg_t2a': '获得 1 座合成炼油厂、1 座民用工厂和 1 次工业或合成资源科研加成（100%）。',
    'sg_t3a': '随机选择 2 个核心州，各增加 2 个建筑槽。',
    'sg_t1b': '获得 2 座军用工厂。',
    'sg_t2b': '获得 2 座军用工厂和 1 次工业生产科研加成（100%）。',
    'sg_t3b': '获得 2 座军用工厂。',
    'es_t1': '稳定度 +5%。',
    'es_t2': '获得 150 辆卡车和 25 列火车。',
    'es_t3': '获得 250 辆卡车和 35 列火车。',
    'sy_t1': '稳定度 +5%。',
    'sy_t2': '获得 500 件支援装备和 1 次野战医院或工兵连科研加成（100%）。',
    'sy_t3': '获得 2 座民用工厂。',
    'end_i1': '获得 2 座军用工厂和 1 座合成炼油厂。一次工业研究可减免 1.5 年超前惩罚。',
    'end_i2': '获得 2 座民用工厂，2 个核心州各增加 2 个建筑槽。',
    'ai_t1': '获得 1 次电子学科研加成（100%）。',
    'ai_t2': '在核心州建成 1 座陆战研究设施。未启用 Götterdämmerung 或找不到合适选址时，改为 2 次电子或工业科研加成（100%）。',
    'ai_t3': '一次电子或核物理研究可减免 2 年超前惩罚。另获得 1 次工业科研加成（100%）。',
    'yh_t1': '免费建立情报机构（若尚未建立）并解锁空军部门，永久增加 1 个特工槽。未启用 La Résistance 时，改为解密 +20% 和 1 级雷达站。',
    'yh_t2a': '永久再增加 1 个特工槽。未启用 La Résistance 时，改为解密 +15%。',
    'yh_t3a': '获得 1 次雷达或空军科研加成（100%）。',
    'yh_t2b': '获得 1 次空军、火箭或喷气技术科研加成（100%）。',
    'yh_t3b': '获得 1 次战略轰炸或远程航空科研加成（100%）。',
    'rk_t1': '免费建立情报机构（若尚未建立）并解锁「心理战」，永久增加 1 个特工槽。未启用 La Résistance 时，改为解密 +20% 和 75 政治点数。',
    'rk_t2': '政治点数 +75。',
    'rk_t3': '获得 1 次综合科研加成（100%）。',
    'end_s1': '获得 1 次核能或空天科研加成（100%），并在核心州建成 1 座核研究设施。未启用 Götterdämmerung 或找不到合适选址时，设施改为 1 次电子或工业科研加成（100%）。',
    'end_s2': '政治点数 +100。解锁可重复决议「电波文化攻势」，花费 35 政治点数，60 日内我方沦陷区抵抗增长 +20%、顺从度增长 -20%，冷却 180 日。',
    'qy_t1': '陆海空军经验各 +35，指挥点数 +30。',
    'qy_t2': '指挥点数 +40，战争支持度 +5%。',
    'qy_t3': '获得 1 次装甲或机械化科研加成（100%）。',
    'pt_t1': '陆军经验 +40。',
    'pt_t2': '获得 1 次火炮或特种作战科研加成（100%）。',
    'pt_t3': '陆军经验 +50，战争支持度 +5%。',
    'sl_t1': '沿海建成 2 座海军船坞，海军经验 +40。',
    'sl_t2': '获得 60 艘运输船和 1 次海军科研加成（100%）。',
    'sl_t3a': '沿海再建成 2 座海军船坞。',
    'sl_t3b': '获得 1 次潜艇或两栖作战科研加成（100%），另获 1 次电子或工业科研加成（100%）。',
    'end_m1': '指挥点数 +60，陆海空军经验各 +30。任一军种可享受 1 次学说花费减免（50%）。',
    'end_m2': '陆海空军经验各 +40，战争支持度 +10%。',
}
assert set(reward_zh) == {k for k, n in nodes.items() if n['reward']}
assert set(english) == set(nodes) and set(profiles) == set(members)
# Green/red denote the benefit to the player, independently of arithmetic sign.
lower_is_better = set("""
air_chief_cost_factor air_doctrine_cost_factor air_equipment_upgrade_xp_cost
air_manpower_requirement_factor air_night_penalty air_weather_penalty annex_cost_factor
army_chief_cost_factor army_fuel_consumption_factor attrition autonomy_gain_global_factor
cic_to_overlord_factor command_abilities_cost_factor compliance_growth_on_our_occupied_states
consumer_goods_factor conversion_cost_civ_to_mil_factor economy_cost_factor experience_loss_factor
generate_wargoal_tension guarantee_cost heat_attrition_factor high_command_cost_factor
improve_relations_maintain_cost_factor invasion_preparation join_faction_tension
justify_war_goal_time land_doctrine_cost_factor land_equipment_upgrade_xp_cost lend_lease_tension
license_purchase_cost military_leader_cost_factor mobilization_laws_cost_factor
naval_critical_effect_factor naval_doctrine_cost_factor navy_chief_cost_factor sub_visibility critical_receive_chance truck_attrition_factor
navy_weather_penalty operation_cost org_loss_when_moving political_advisor_cost_factor
production_lack_of_resource_penalty_factor puppet_cost_factor refit_ic_cost required_garrison_factor
resistance_damage_to_garrison resistance_growth resistance_target send_volunteer_divisions_required
send_volunteers_tension subversive_activites_upkeep supply_consumption_factor theorist_cost_factor
trade_laws_cost_factor training_time_factor winter_attrition_factor
""".split())
assert lower_is_better <= labels.keys()
conditions = {
    'peace': ('和平时期', 'At peace'),
    'defense': ('纯防御战', 'Defensive wars only'),
    'offense': ('参与侵略战', 'Any offensive war'),
    'lar': ('La Résistance', 'La Résistance'),
    'no_lar': ('未启用 La Résistance', 'Without La Résistance'),
    'aat': ('Arms Against Tyranny', 'Arms Against Tyranny'),
    'no_aat': ('未启用 Arms Against Tyranny', 'Without Arms Against Tyranny'),
    'gtd': ('Götterdämmerung', 'Götterdämmerung'),
    'no_gtd': ('未启用 Götterdämmerung', 'Without Götterdämmerung'),
}
rates = {'hard': Decimal('.75'), 'relaxed': Decimal('1.5'), 'normal': Decimal(1)}


def add(key, texts):
    pair = list(texts)
    assert len(pair) == 2
    assert key not in result or result[key] == pair, key
    assert all('"' not in t and '\r' not in t and t.count('§!') == len(re.findall(r'§[A-Za-z0-9]', t)) for t in pair), pair
    result[key] = pair
    return key


def number(x):
    return format(x.normalize(), 'f')


def effect(field, value, rate, lang):
    name = labels[field][lang]
    kind = labels[field][2]
    amount = Decimal(str(value))
    if kind != 'int':
        amount *= rate
    if kind == 'percent':
        amount *= 100
    digits = ('+' if amount > 0 else '') + number(amount) + ('%' if kind == 'percent' else '')
    color = 'G' if (amount > 0) != (field in lower_is_better) else 'R'
    return f'{name} §{color}{digits}§!'


def stats(key, rate, lang, profile=None, person=None):
    """Nodes explain both DLC outcomes. Portraits show the active combination only."""
    groups = defaultdict(lambda: defaultdict(Decimal))
    for row in rows[key]:
        if key=='end_s1' and person=='ai' and row['field']=='production_speed_facility_factor':
            continue
        test = row['condition']
        if profile is not None:
            if test not in ('always', profile):
                continue
            test = 'always'
        groups[test][row['field']] += Decimal(str(row['value']))
    # Shared values precede the alternative DLC packages. Collapse an identical
    # pair into the unconditional line so the player never sees it counted twice.
    for test in dlc:
        other = 'no_' + test
        if test in groups and groups.get(other) == groups[test]:
            for field, amount in groups.pop(test).items():
                groups['always'][field] += amount
            del groups[other]
    lines = []
    for test in ['always', *conditions]:
        if test not in groups:
            continue
        group = groups[test]
        prefix = '' if test == 'always' else f'§H{conditions[test][lang]}§!  '
        values = [effect(field, value, rate, lang) for field, value in group.items()]
        sep = ('，', ', ')[lang]
        if profile is not None:
            lines.append(sep.join(values))
        else:
            # Two stats per line leave room for long English names at standard scale.
            for pos in range(0, len(values), 2):
                lines.append((prefix if pos == 0 else '') + sep.join(values[pos:pos+2]))
    return '\n'.join(lines)


def reward(key, rate, lang):
    text = (reward_zh.get(key, ''), english[key]['reward'])[lang]
    if not text:
        return ''
    # Research cards and percentage effects scale, reduction years do not.
    return re.sub(r'(\d+(?:\.\d+)?)%', lambda m: number(Decimal(m[1]) * rate) + '%', text)


def node_effects(key, rate, lang):
    n = nodes[key]
    lines = []
    gift = reward(key, rate, lang)
    if gift:
        lines += [('§H一次性奖励§!', '§HOn completion§!')[lang], gift]
    if n['tier'] == 5:
        heading = ('永久国家精神', 'Permanent national spirit')
    elif n['tier'] == 4:
        heading = ('仅完成者在任时生效', 'Active while the finisher holds office')
    else:
        heading = ('任职特质追加', 'Added while in office')
    lines += [f'§H{heading[lang]}§!', stats(key, rate, lang)]
    if key == 'end_s1':
        lines.append(('AI 公式服已在 T2 获得本项设施建速，二者不叠加。','The facility bonus does not stack with AI’s stage 2 bonus.')[lang])
    if key == 'sy_t2':
        lines.append(('同时参与攻防战争时按侵略战计算。','An offensive war takes precedence over concurrent defensive wars.')[lang])
    if key == 'finale_a':
        lines.append(('任命和撤换各需 §G25§! 政治点数，槽位冷却缩短至 §G45§! 日。',
                      'Appointments and removals cost §G25§! PP each. Slot cooldown falls to §G45§! days.')[lang])
    return '\n'.join(lines)


def define(fn, cases):
    assert fn not in scripts
    lines = ['defined_text = {', '\tname = ' + fn]
    for test, key in cases:
        assert key in result or key == '""', key
        lines.append('\ttext = {')
        if test:
            lines.append('\t\ttrigger = { ' + test + ' }')
        lines.extend(['\t\tlocalization_key = ' + key, '\t}'])
    lines.append('}')
    scripts[fn] = '\n'.join(lines)
    return '[' + fn + ']'


def camel(key):
    return ''.join(part.capitalize() for part in key.split('_'))


def rate_trigger(rate):
    return '' if rate == 1 else f'check_variable = {{ lty_scale_factor = {rate} }}'


def build_node(key):
    n = nodes[key]
    title = n['title'], english[key]['title']
    desc = n['desc'], english[key]['desc']
    base = 'lty_' + key
    add(base, title)
    add(base + '_desc', desc)
    cases = []
    for suffix, rate in rates.items():
        effect_key = add(f'lty_perks_{key}_{suffix}', (node_effects(key, rate, lang) for lang in range(2)))
        cases.append((rate_trigger(rate), effect_key))
    table = define('LtyPerks' + camel(key), cases)
    duration = (f'{n["days"]} 日', f'{n["days"]} days')
    add(base + '_tt', (f'§Y{title[lang]}§!   §H{duration[lang]}§!\n{desc[lang]}\n\n{table}' for lang in range(2)))


def portrait_section(person, key):
    initial = person == key
    test = '' if initial else f'has_country_flag = lty_done_{key}'
    if key in owners:
        test += f' has_country_flag = lty_owner_{key}_{person}'
    # Choose the active alternative, falling through to "without" when DLC is absent.
    profiles = [('base', '')]
    observed = {r['condition'] for r in rows[key]} - {'always'}
    if observed & {'defense','offense','peace'}:
        assert observed <= {'defense','offense','peace'}
        profiles = [('offense', 'has_offensive_war = yes'), ('defense', 'has_war = yes'), ('peace', '')]
    elif observed:
        positive = next(t for t in observed if not t.startswith('no_'))
        assert observed <= {positive, 'no_' + positive}
        profiles = [(positive, f'has_dlc = "{dlc[positive]}"'), ('no_' + positive, '')]
    cases = []
    for suffix, rate in rates.items():
        for active, trigger in profiles:
            pair = []
            for lang in range(2):
                title = ('初始特质', 'On appointment')[lang] if initial else result['lty_' + key][lang]
                values = stats(key, rate, lang, active, person)
                if active in ('peace','defense','offense') and active in observed:
                    title += ' · '+conditions[active][lang]
                pair.append(f'\n§H{title}§!  {values}')
            unique = key+'_ai' if key=='end_s1' and person=='ai' else key
            loc = add(f'lty_bound_{unique}_{suffix}_{active}', pair)
            cases.append((' '.join(t for t in (test, rate_trigger(rate), trigger) if t), loc))
    if not initial:
        cases.append(('', '""'))
    return define('LtyTrait' + camel(person) + camel(key), cases)


def build_portrait(person):
    m = members[person]
    name = m['name'], profiles[person][0]
    role = m['role'].strip(), profiles[person][1]
    base = 'lty_member_' + person
    add(base, name)
    earned = [k for k, n in nodes.items() if n['member'] == person or person in owners.get(k, ())]
    earned.sort(key=lambda k: nodes[k]['tier'])
    earned_text = ''.join(portrait_section(person, key) for key in [person, *earned])
    add(base + '_tt', (f'§Y{name[lang]}§!   {role[lang]}\n{earned_text}\n\n[LtyHireHint]' for lang in range(2)))


def export():
    for key in nodes:
        build_node(key)
    for person in members:
        build_portrait(person)
    functions = set(re.findall(r'\[(Lty\w+)\]', '\n'.join(t for row in result.values() for t in row)))
    assert functions == set(scripts) | {'LtyHireHint'}
    text = '\n\n'.join(scripts.values()) + '\n'
    assert text.count('{') == text.count('}')
    target = MOD / 'common/scripted_localisation/lty_traits.txt'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding='utf-8', newline='\n')
    (BUILD / 'tooltip.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf8')
    print(f'{len(result)} bilingual keys, {len(scripts)} scripted localisation functions.')


if __name__ == '__main__':
    export()
