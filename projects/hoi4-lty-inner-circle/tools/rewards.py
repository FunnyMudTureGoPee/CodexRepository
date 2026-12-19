"""Compile chapter IV's one-time rewards and active decisions. Run after spec.py."""
import json
from pathlib import Path
from textwrap import indent


ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build'
COMMON = ROOT / 'mod/common'
NODES = json.loads((BUILD / 'nodes.json').read_text(encoding='utf-8'))
LOC = {}
LAR = 'has_dlc = "La Resistance"'
GTD = 'has_dlc = "Gotterdammerung"'
RULE = 'LTY_INNER_CIRCLE_BALANCE'
RATES = {'hardcore': .75, 'relaxed': 1.5, 'standard': 1.0}


def number(value):
    return f'{value:.5f}'.rstrip('0').rstrip('.') or '0'


def loc(key, zh, en):
    assert key not in LOC or LOC[key] == [zh, en]
    LOC[key] = [zh, en]
    return key


def lines(*parts):
    return '\n'.join(part for part in parts if part)


def block(key, *body):
    return lines(key + ' = {', indent(lines(*body), '\t'), '}')


def cond(test, body, otherwise=None):
    return lines(block('if', block('limit', test), body), block('else', otherwise) if otherwise else '')


def rule(level):
    if level == 'standard':
        return block('NOT', block('OR', rule('hardcore'), rule('relaxed')))
    return 'has_game_rule = { rule = %s option = %s }' % (RULE, level.upper())


def by_rate(make):
    return lines(block('if', block('limit', rule('hardcore')), make(.75)),
                 block('else_if', block('limit', rule('relaxed')), make(1.5)),
                 block('else', make(1.0)))


def script(relative, content):
    assert content.count('{') == content.count('}')
    path = COMMON / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content + '\n', encoding='utf-8', newline='\n')


def stock(item, amount):
    return block('add_equipment_to_stockpile', f'type = {item}', f'amount = {amount}', 'producer = THIS')


def xp(amount):
    return lines(*(f'{service}_experience = {amount}' for service in ('army', 'navy', 'air')))


def percent(**effects):
    return by_rate(lambda rate: lines(*(f'add_{k} = {number(rate*v)}' for k, v in effects.items())))


def pp(amount):
    return f'add_political_power = {amount}'


def cp(amount):
    return f'add_command_power = {amount}'


def tech(key, zh, en, categories, uses=1, ahead=0, doctrine=False):
    # Repeated categories inside ONE effect make a single shared-use card.
    name = loc('lty_research_' + key, zh, en)
    action = 'add_doctrine_cost_reduction' if doctrine else 'add_tech_bonus'
    def make(rate):
        stat = ('cost_reduction = ' + number(.50 * rate) if doctrine else
                'ahead_reduction = ' + number(ahead) if ahead else
                'bonus = ' + number(rate))
        return block(action, f'name = {name}', stat, f'uses = {uses}',
                     *(f'category = {cat}' for cat in categories.split()))
    return make(1) if ahead else by_rate(make)


GENERAL = ('industry electronics infantry_tech infantry_weapons artillery motorized_equipment '
           'armor support_tech naval_equipment air_equipment light_air medium_air heavy_air '
           'naval_air rocketry nuclear jet_technology radar_tech train_tech ship_modules_tech '
           'plane_modules_tech synth_resources cat_special_forces_generic')
CONTROL = 'is_fully_controlled_by = PREV'
CORE = lines(CONTROL, 'is_core_of = PREV')


def place(where, effects, fallback):
    # on_daily can be entered under a different ROOT. PREV here is always the
    # recipient of the reward, one level above the owned-state scope.
    return cond(block('any_owned_state', where),
                block('random_owned_state', block('limit', where), effects), fallback)


def construction(kind):
    return block('add_building_construction', f'type = {kind}', 'level = 1', 'instant_build = yes')


def factory(kind):
    # Allocate each factory separately so even two states with one free space
    # apiece can receive a two-factory grant. Fall back to off-map capacity.
    coastal = 'is_coastal = yes' if kind == 'dockyard' else ''
    # HOI4 1.20 counts queued construction already when locked slots are included.
    space = block('free_building_slots', 'building = ' + kind, 'size > 0',
                  'include_locked = yes')
    in_state = lines('add_extra_state_shared_building_slots = 1', construction(kind))
    fallback = block('add_offsite_building', 'type = ' + kind, 'level = 1')
    if coastal:
        fallback = place(lines(CONTROL, coastal, space), in_state, fallback)
    return place(lines(CORE, coastal, space), in_state, fallback)


def expand_slots():
    # Distinct draws without replacement; a one-core minor still gets all four.
    first = 'lty_first_expansion_state'
    pick = 'add_extra_state_shared_building_slots = 2'
    other = lines(CORE, 'NOT = { has_state_flag = %s }' % first)
    marked = block('limit', 'has_state_flag = ' + first)
    return lines(block('random_owned_state', block('limit', CORE), pick, 'set_state_flag = ' + first),
                 place(other, pick, block('every_owned_state', marked, pick)),
                 block('every_owned_state', marked, 'clr_state_flag = ' + first))


def pending_expansions():
    # Two distinct sources can accrue during the same exile. Do not overwrite
    # one with the other, or grant buildings in another country's territory.
    consume = [cond('has_country_flag = lty_pending_slots_' + nid,
                    lines('clr_country_flag = lty_pending_slots_' + nid, 'lty_expand_slots = yes'))
               for nid in ('sg_t3a', 'end_i2')]
    check = lines('is_ai = no', 'has_country_flag = lty_pending_slots', block('any_owned_state', CORE))
    return block('lty_flush_pending_slots', cond(check, lines(*consume, 'clr_country_flag = lty_pending_slots')))


def request_expansion(nid):
    return lines('set_country_flag = lty_pending_slots_' + nid, 'set_country_flag = lty_pending_slots',
                 'lty_flush_pending_slots = yes')


def facility(kind, fallback):
    # Record the branch actually paid. Testing for a free site again after
    # construction would misreport a successful last-site build as a fallback.
    fallback = lines('set_country_flag = lty_report_fallback_' + kind, fallback)
    return cond(GTD, place(lines(CORE, 'can_construct_building = ' + kind),
                           block('construct_building_in_random_province', kind + ' = 1'),
                           fallback), fallback)


def agency(upgrade, fallback):
    return cond(LAR,
                lines(cond('has_intelligence_agency = no', 'create_intelligence_agency = yes'),
                      cond('NOT = { has_done_agency_upgrade = %s }' % upgrade,
                           'upgrade_intelligence_agency = ' + upgrade)),
                fallback)


def permanent_awards():
    # Only three chapter IV rewards survive dismissal. Their hidden ideas have
    # no minister slot, no cabinet portrait and no coupling to the active queue.
    ideas, sync = [], []
    for nid, fraction, zh, en in (
        ('yh_t1', .20, '空防译电班', 'Air Defence Signals Desk'),
        ('yh_t2a', .15, '海外暗网', 'Overseas Network'),
        ('rk_t1', .20, '心理战专款', 'Psychological Warfare Fund'),
    ):
        for variant in ('operative', *RATES):
            key = loc(f'lty_award_{nid}_{variant}_idea', zh, en)
            operative = variant == 'operative'
            if operative:
                check = LAR
                value = 'operative_slot = 1'
                loc(key + '_desc', '常设情报职位随部门保留，核心圈换届不影响编制。',
                    'A permanent intelligence post remains funded across cabinet changes.')
            else:
                check = lines('NOT = { %s }' % LAR, rule(variant))
                value = 'decryption_factor = ' + number(fraction * RATES[variant])
                loc(key + '_desc', '译电人员获得长期经费，继续承担截收和解码工作。',
                    'Permanent funding keeps the signals team intercepting and decoding messages.')
            ideas.append(block(key, 'allowed = { always = no }', 'allowed_civil_war = { always = no }',
                               'cancel = { is_ai = yes }',
                               'removal_cost = -1', block('modifier', value)))
            # Run only on award and player-control transitions. Never stack an
            # existing idea or reissue a factory, upgrade, technology or PP.
            sync.append(cond(lines('is_ai = no', f'has_country_flag = lty_done_{nid}', check),
                             cond('NOT = { has_idea = %s }' % key, f'add_ideas = {key}'),
                             cond(f'has_idea = {key}', f'remove_ideas = {key}')))
    script('ideas/lty_permanent_awards.txt', block('ideas', block('hidden_ideas', *ideas)))
    return block('lty_sync_permanent_awards', *sync)


def decisions():
    category = loc('lty_airwaves', '声律中枢 · 公共广播', 'Resonance Council · Public Broadcasting')
    loc(category + '_desc', '地方电台和短波发射站听候调度。广播计划获批后，即使经办人离任也可再次开播。',
        'Local stations and shortwave transmitters stand ready. Approved broadcasts remain available after their sponsors leave office.')
    definitions = [
        ('public_relief', 'generic_civil_support', '国民慰问', 'A Message of Solidarity',
         '把车间里的家书、医院的报平安电和各地的互助消息编成晚间节目。让每个家庭知道，邻人仍在并肩工作。',
         'Read letters from the workshops, messages from hospitals and news of mutual aid on the evening programme. No household should feel alone.',
         {'stability_factor': .05, 'industrial_capacity_factory': .05}),
        ('cultural_offensive', 'generic_political_discourse', '电波文化攻势', 'Culture on the Airwaves',
         '把熟悉的歌声送过封锁线，借点播节目重建被占领家园的联系，让抵抗者知道还有人在收听。',
         'Carry familiar songs across the blockade. A request programme links occupied communities and lets the resistance know someone is listening.',
         {'resistance_growth_on_our_occupied_states': .20, 'compliance_growth_on_our_occupied_states': -.20}),
    ]
    script('decisions/categories/lty_decision_categories.txt',
           block(category, 'icon = generic_propaganda',
                 block('visible', 'is_ai = no',
                       block('OR', *(f'has_country_flag = lty_{item[0]}_unlocked' for item in definitions)))))
    contents = []
    for name, icon, zh, en, zh_desc, en_desc, modifiers in definitions:
        for stage, rate in RATES.items():
            key = loc('lty_' + name + ('' if stage == 'standard' else '_' + stage), zh, en)
            loc(key + '_desc', zh_desc, en_desc)
            contents.append(block(
                key, 'icon = ' + icon,
                block('visible', 'is_ai = no', f'has_country_flag = lty_{name}_unlocked', rule(stage)),
                block('available', 'is_ai = no'),
                'ai_will_do = { base = 0 }', 'cancel_trigger = { is_ai = yes }',
                'cost = 35', 'days_remove = 60', 'days_re_enable = 180', 'fire_only_once = no',
                block('modifier', *(f'{k} = {number(v*rate)}' for k, v in modifiers.items()))))
    script('decisions/lty_special_decisions.txt', block(category, *contents))


def rewards():
    sync = permanent_awards()
    civ = 'lty_grant_civilian = yes'
    mil = 'lty_grant_military = yes'
    dock = 'lty_grant_dockyard = yes'
    chem = 'lty_grant_refinery = yes'
    intel = 'lty_sync_permanent_awards = yes'
    # A permanent unlock is carried by its own country flag. The action has
    # three mutually exclusive rule variants, only one visible in each game.
    relief = 'set_country_flag = lty_public_relief_unlocked'
    broadcast = 'set_country_flag = lty_cultural_offensive_unlocked'
    helpers = [sync, block('lty_grant_civilian', factory('industrial_complex')),
               block('lty_grant_military', factory('arms_factory')),
               block('lty_grant_dockyard', factory('dockyard')),
               block('lty_grant_refinery', factory('synthetic_refinery')),
               block('lty_expand_slots', expand_slots()), pending_expansions()]
    radar = place(lines(CORE, 'radar_station < 6'), construction('radar_station'),
                  lines('set_country_flag = lty_report_fallback_radar',
                        tech('radar', '雷达测绘', 'Radar Survey', 'radar_tech electronics')))
    grants = {
        'v4_t1': pp(50),
        'v4_t2a': percent(stability=.05),
        'v4_t3a': lines(civ, civ, relief),
        'v4_t2b': lines(pp(75), cp(30)),
        'v4_t3b': pp(100),
        'ym_t1': percent(stability=.05, war_support=.05),
        'ym_t2': pp(60),
        'ym_t3': percent(stability=.05),
        'vj_t1': pp(60),
        'vj_t2': lines(tech('experts', '外国专家组', 'Foreign Specialists',
                            'industry infantry_weapons artillery motorized_equipment support_tech armor air_equipment naval_equipment'),
                       civ, civ),
        'end_p1': pp(100),
        'end_p2': lines(pp(100), tech('exchange', '多边科研协定', 'Multilateral Research Pact', GENERAL)),
        'sg_t1a': lines(civ, civ),
        'sg_t2a': lines(chem, civ, tech('chemical', '合成化工园', 'Synthetic Industries',
                                      'industry synth_resources cat_synth_rubber cat_synth_oil')),
        'sg_t3a': request_expansion('sg_t3a'),
        'sg_t1b': lines(mil, mil),
        'sg_t2b': lines(mil, mil, tech('production', '标准化生产', 'Standardised Production', 'cat_production industry')),
        'sg_t3b': lines(mil, mil),
        'es_t1': percent(stability=.05),
        'es_t2': lines(stock('motorized_equipment_1', 150), stock('train_equipment_1', 25)),
        'es_t3': lines(stock('motorized_equipment_1', 250), stock('train_equipment_1', 35)),
        'sy_t1': percent(stability=.05),
        'sy_t2': lines(tech('hospital', '野战医疗与工兵', 'Field Hospitals and Engineers', 'hospital_tech engineers_tech'),
                       stock('support_equipment_1', 500)),
        'sy_t3': lines(civ, civ),
        'end_i1': lines(mil, mil, chem, tech('mobilisation', '工业动员', 'Industrial Mobilisation', 'industry', ahead=1.5)),
        'end_i2': lines(civ, civ, request_expansion('end_i2')),
        'ai_t1': tech('computing', '电子计算研究', 'Electronic Computing', 'electronics'),
        'ai_t2': facility('land_facility', tech('laboratories', '实验室扩建', 'Laboratory Expansion',
                                                'electronics industry', uses=2)),
        'ai_t3': lines(tech('physics', '理论物理', 'Theoretical Physics', 'electronics nuclear', ahead=2),
                       tech('applied', '应用科学', 'Applied Science', 'industry')),
        'yh_t1': lines(agency('upgrade_airforce_department', radar), intel),
        'yh_t2a': intel,
        'yh_t3a': tech('radar_air', '空中雷达', 'Airborne Radar', 'radar_tech air_equipment light_air medium_air heavy_air'),
        'yh_t2b': tech('rocket', '喷气推进', 'Jet Propulsion', 'air_equipment rocketry jet_technology light_air medium_air heavy_air'),
        'yh_t3b': tech('strategic', '远程航空', 'Long-Range Aviation', 'cat_strategic_bomber heavy_air'),
        'rk_t1': lines(agency('upgrade_psycho_warfare', pp(75)), intel),
        'rk_t2': pp(75),
        'rk_t3': tech('scholars', '自由学术交流', 'Free Exchange of Ideas', GENERAL),
        'end_s1': lines(facility('nuclear_facility', tech('frontier', '前沿实验', 'Frontier Experiments',
                                                        'electronics industry')),
                        tech('aerospace', '核能与空天', 'Nuclear and Aerospace Research',
                             'nuclear rocketry jet_technology air_equipment')),
        'end_s2': lines(pp(100), broadcast),
        'qy_t1': lines(xp(35), cp(30)),
        'qy_t2': lines(cp(40), percent(war_support=.05)),
        'qy_t3': tech('mechanised', '装甲机械化', 'Mechanised Warfare', 'armor cat_mechanized_equipment'),
        'pt_t1': 'army_experience = 40',
        'pt_t2': tech('special', '步炮与特战', 'Artillery and Special Forces',
                      'artillery cat_special_forces_generic marine_tech para_tech mountaineers_tech'),
        'pt_t3': lines('army_experience = 50', percent(war_support=.05)),
        'sl_t1': lines(dock, dock, 'navy_experience = 40'),
        'sl_t2': lines(stock('convoy_1', 60), tech('naval', '海军工程', 'Naval Engineering',
                                                'naval_equipment ship_modules_tech')),
        'sl_t3a': lines(dock, dock),
        'sl_t3b': lines(tech('landing', '潜艇与两栖', 'Submarines and Amphibious Warfare', 'ss_tech marine_tech tp_tech'),
                        tech('shipyards', '船厂电子与工艺', 'Shipyard Electronics and Industry', 'electronics industry')),
        'end_m1': lines(cp(60), xp(30), tech('doctrine', '联合参谋演习', 'Joint Staff Exercise',
                                           'land_doctrine naval_doctrine air_doctrine', doctrine=True)),
        'end_m2': lines(xp(40), percent(war_support=.10)),
    }
    assert set(grants) == {nid for nid, data in NODES.items() if data['reward']}
    for nid, effect in grants.items():
        guard = lines('is_ai = no', f'has_country_flag = lty_done_{nid}',
                      'NOT = { has_country_flag = lty_paid_%s }' % nid)
        helpers.append(block(f'lty_reward_{nid}', cond(guard, lines('set_country_flag = lty_paid_' + nid, effect))))
    script('scripted_effects/lty_rewards.txt', '\n\n'.join(helpers))


if __name__ == '__main__':
    decisions()
    rewards()
    (BUILD / 'rewards.json').write_text(json.dumps(LOC, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
