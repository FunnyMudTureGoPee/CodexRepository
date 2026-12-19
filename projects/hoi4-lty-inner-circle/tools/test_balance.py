"""Check the calibrated panel totals against reachable paths in the built mod.

The target values come from balance_comparison_before_after.md (1.0x).
Keep them independent of the compiler's modifier rows and of how a total is
split between appointment, personal nodes and the page's final mandate.
"""
import json
from math import isclose
from spec import BUILD

from test_engine import Country, MOD, N, asdict, members, on, parse
from test_rewards import World, ideas


RULES = {'STANDARD': (1, 'normal'), 'HARDCORE': (.75, 'hard'), 'RELAXED': (1.5, 'relaxed')}
DLC = {'La Resistance', 'Arms Against Tyranny', 'Gotterdammerung'}
FIXED = {'send_volunteer_size', 'air_volunteer_cap', 'operative_slot', 'max_command_power', 'no_supply_grace'}
SPIRITS = asdict(parse(MOD / 'common/dynamic_modifiers/lty_dynamic_modifiers.txt'))

# Each row gives the actual T4 choices in event order, or the automatic T4.
PATHS = {
    'v4': ('p1',), 'yuming': ('p1', 'p2'), 'v4j': ('p2',),
    'shiguang': ('i1', 'i2'), 'eshifu': ('i1', 'i2'), 'sanyueyu': ('i2',),
    'ai': ('s1',), 'yehangxing': ('s2', 's1'), 'rock': ('s2',),
    'quanyu': ('m1', 'm2'), 'potianguang': ('m1', 'm2'), 'sailor': ('m1', 'm2'),
}

# The comparison sheet includes T4 for the political and science pages.
# Industry and military are measured immediately before T4.
COMMON = {
    'v4': dict(political_advisor_cost_factor=-.30, trade_laws_cost_factor=-.20,
               mobilization_laws_cost_factor=-.20, economy_cost_factor=-.20),
    'yuming': dict(compliance_gain=.05, required_garrison_factor=-.25, non_core_manpower=.05,
                   resistance_target=-.10, resistance_growth=-.15, resistance_damage_to_garrison=-.15,
                   industrial_capacity_factory=.05, local_resources_factor=.10),
    'v4j': dict(improve_relations_maintain_cost_factor=-.40, opinion_gain_monthly_factor=.40,
                license_production_speed=.20, research_sharing_per_country_bonus_factor=.20,
                annex_cost_factor=-.15, puppet_cost_factor=-.20),
    'shiguang': dict(production_speed_buildings_factor=.10, production_factory_efficiency_gain_factor=.10),
    'eshifu': dict(consumer_goods_factor=.05, conscription_factor=.10, army_org_factor=.05,
                   stability_factor=.10, supply_consumption_factor=-.15, attrition=-.20,
                   truck_attrition_factor=-.20, no_supply_grace=36, production_speed_supply_node_factor=.25,
                   production_speed_rail_way_factor=.20, supply_node_range=.10, army_morale_factor=.15),
    'sanyueyu': dict(war_support_factor=-.10, consumer_goods_factor=-.10, industry_repair_factor=.35,
                     industry_free_repair_factor=.35, casualty_trickleback=.25, experience_loss_factor=-.20,
                     army_core_attack_factor=.10, army_core_defence_factor=.10, max_dig_in_factor=.15,
                     production_speed_bunker_factor=.20, production_speed_anti_air_building_factor=.20),
    'ai': dict(research_speed_factor=.15, production_speed_facility_factor=.30,
               special_project_speed_factor=.25, scientist_xp_gain_factor=.15, production_factory_max_efficiency_factor=.05,
               decryption_factor=.15, military_industrial_organization_research_bonus=.10),
    'yehangxing': dict(operation_outcome=.20, air_superiority_efficiency=.15, air_equipment_upgrade_xp_cost=-.20),
    'rock': dict(war_support_factor=-.10, justify_war_goal_time=.30, stability_factor=-.05, operative_slot=2,
                 propaganda_mission_factor=.25, subversive_activites_upkeep=-.30,
                 resistance_growth_on_our_occupied_states=.35, research_speed_factor=.10,
                 political_power_factor=.15, consumer_goods_factor=-.05, defensive_war_stability_factor=.25,
                 army_core_defence_factor=.10),
    'quanyu': dict(high_command_cost_factor=-.20, army_chief_cost_factor=-.25, navy_chief_cost_factor=-.25,
                   air_chief_cost_factor=-.25, land_doctrine_cost_factor=-.15, naval_doctrine_cost_factor=-.15,
                   air_doctrine_cost_factor=-.15, justify_war_goal_time=-.25, generate_wargoal_tension=-.25,
                   command_abilities_cost_factor=-.20, army_org_factor=.10, army_armor_attack_factor=.10,
                   army_armor_defence_factor=.05, army_speed_factor=.10, army_fuel_consumption_factor=-.10,
                   org_loss_when_moving=-.15),
    'potianguang': dict(army_attack_factor=.10, breakthrough_factor=.15, army_artillery_attack_factor=.15,
                        fortification_damage=.20, planning_speed=.15, equipment_capture_factor=.10,
                        land_reinforce_rate=.03, army_core_attack_factor=.10, army_core_defence_factor=.10,
                        special_forces_cap=.15, special_forces_attack_factor=.10, special_forces_defence_factor=.10,
                        acclimatization_cold_climate_gain_factor=.20, acclimatization_hot_climate_gain_factor=.20),
    'sailor': dict(naval_critical_effect_factor=-.25, critical_receive_chance=-.15,
                   production_speed_dockyard_factor=.15, navy_max_range_factor=.15, convoy_escort_efficiency=.15,
                   conscription_factor=.10, training_time_factor=-.10, research_speed_factor=.05),
}
BRANCHES = {
    'v4': (
        dict(political_power_gain=.25, political_power_factor=.15, consumer_goods_factor=-.05,
             production_speed_buildings_factor=.05, mobilization_speed=.20),
        dict(political_power_gain=.30, political_power_factor=.20, high_command_cost_factor=-.25,
             command_power_gain_mult=.20, conscription_factor=.10)),
    'v4j': (
        dict(license_purchase_cost=-.35, send_volunteer_size=3, air_volunteer_cap=2),
        dict(license_purchase_cost=-.50, cic_construction_boost_factor=.15, consumer_goods_factor=-.05,
             production_factory_efficiency_gain_factor=.10)),
    'shiguang': (
        dict(production_speed_industrial_complex_factor=.15, production_speed_synthetic_refinery_factor=.25,
             fuel_gain_factor_from_states=.20, global_building_slots_factor=.15, consumer_goods_factor=-.10,
             conversion_cost_civ_to_mil_factor=-.25),
        dict(production_speed_arms_factory_factor=.15, industrial_capacity_factory=.15,
             production_factory_max_efficiency_factor=.15, line_change_production_efficiency_factor=.15,
             equipment_conversion_speed=.25, military_industrial_organization_funds_gain=.15)),
    'yehangxing': (
        dict(air_manpower_requirement_factor=.10, operative_slot=2, decryption_power_factor=.35,
             air_mission_efficiency=.10, air_night_penalty=-.20),
        dict(air_manpower_requirement_factor=.15, operative_slot=1, decryption_power_factor=.20,
             air_mission_efficiency=.15, air_strategic_bomber_bombing_factor=.15, air_range_factor=.15,
             production_speed_rocket_site_factor=.25)),
    'sailor': (
        dict(industrial_capacity_dockyard=.15, refit_speed=.25, positioning=.15),
        dict(convoy_raiding_efficiency_factor=.20, invasion_preparation=-.20)),
}
MANDATES = {
    'p1': dict(political_power_gain=.05, political_power_factor=.05, stability_factor=.05, war_support_factor=.05),
    'p2': dict(annex_cost_factor=-.15, puppet_cost_factor=-.20, lend_lease_tension=-.30, send_volunteer_size=1),
    'i1': dict(industrial_capacity_factory=.05, production_speed_arms_factory_factor=.10,
               production_speed_supply_node_factor=.15, attrition=-.05),
    'i2': dict(consumer_goods_factor=-.05, stability_factor=.10, conscription_factor=.05,
               industry_repair_factor=.20, surrender_limit=.10),
    's1': dict(special_project_speed_factor=.15, scientist_xp_gain_factor=.15, production_speed_facility_factor=.15, research_speed_factor=0),
    's2': dict(operation_outcome=.15, operation_cost=-.20, propaganda_mission_factor=.15,
               intel_network_gain_factor=.15, compliance_growth_on_our_occupied_states=-.20),
    'm1': dict(initiative_factor=.10, coordination_bonus=.10, air_cas_present_factor=.10,
               planning_speed=.10, max_planning=.10, command_power_gain_mult=.15),
    'm2': dict(army_org_factor=.05, experience_gain_factor=.20, army_speed_factor=.05,
               air_weather_penalty=-.15, navy_weather_penalty=-.15, training_time_factor=-.10),
}
FINALES = {
    'a': dict(political_power_gain=.15, stability_factor=.05, war_support_factor=.05),
    'b': dict(production_speed_buildings_factor=.05, research_speed_factor=.05, industrial_capacity_factory=.05,
              industrial_capacity_dockyard=.05, conscription_factor=.05),
}


def panel(country, spirit='lty_dm_slot_1'):
    """Read bound variables through the active spirit and normalize to the sheet's 1x units."""
    assert spirit in country.dm
    scale, _ = RULES[country.rule]
    return {field: country.num(var) / (1 if field in FIXED else scale)
            for field, _, var in SPIRITS[spirit] if field not in ('icon', 'enable')}


def check(label, actual, expected):
    for field, target in expected.items():
        assert field in actual and isclose(actual[field], target, abs_tol=1e-9), (
            label, field, 'actual', actual.get(field), 'expected', target)


def finish(country, person):
    # test_engine covers every day. Skip to the last day but run the real
    # completion, reward, ownership and recalculation through on_daily.
    assert country.v('total_' + person) > 0
    country.vars['lty_prog_' + person] = country.v('total_' + person) - 1
    country.days(1)


def check_wars(country):
    # An offensive war ending can leave the country in another, defensive war.
    for war, offensive, support, stability in (
        (True, False, .10, .25), (True, True, -.15, -.25),
        (True, False, .10, .25), (False, False, -.10, 0),
    ):
        changed = country.war != war
        country.war, country.offensive = war, offensive
        if changed:
            country.run(asdict(on['on_war' if war else 'on_peace'])['effect'])
        else:
            country.days(1)
        check((country.rule, 'sanyueyu', war, offensive), panel(country),
              dict(war_support_factor=support, stability_factor=stability,
                   defensive_war_stability_factor=0, consumer_goods_factor=0 if war else -.10))


def check_navy(country, side):
    # Baseline conscription was checked with zero deployed crew. Now deploy 20%.
    country.vars['deployed_navy_manpower_k'] = country.vars['max_manpower_k'] * .20
    country.days(1)
    check((country.rule, 'sailor', side), panel(country), dict(conscription_factor=.10 + .25 * .20))
    rate, suffix = RULES[country.rule]
    key = 'lty_submarines_' + suffix
    assert country.ideas == ({key} if side == 'b' else set())
    if side == 'b':
        support = next(body for path in (MOD / 'common/ideas').glob('lty_*.txt')
                       for name, _, body in asdict(asdict(parse(path))['ideas']).get('hidden_ideas', [])
                       if name == key)
        bonus = asdict(asdict(support)['equipment_bonus'])
        assert 'submarine' not in bonus
        assert isclose(float(asdict(bonus['ship_hull_submarine'])['sub_visibility']), -.15 * rate)


def check_path(rule, actor, side, choice, mandate):
    label = (rule, actor, side, mandate)
    country = Country(rule)
    country.vars['deployed_navy_manpower_k'] = 0
    country.hire(actor)
    for tier in range(4):
        if actor == 'ai':
            check((label, tier), panel(country),
                  dict(research_speed_factor=(.05, .10, .10, .15)[tier],
                       production_speed_facility_factor=(.15, .15, .30, .30)[tier],
                       special_project_speed_factor=(0, 0, .10, .10)[tier]))
            assert not country.ideas
        if tier < 3:
            if country.has('wait_choice_' + actor):
                country.choose(actor, side)
            finish(country, actor)

    before = panel(country)
    if actor == 'sanyueyu':
        check_wars(country)
    if actor == 'sailor':
        check_navy(country, side)
    if len(PATHS[actor]) == 2 and actor != 'yehangxing':
        country.choose('agenda_' + actor, choice)
    node = 'end_' + mandate
    assert country.v('next_' + actor) == N[node], label
    prior = panel(country)
    finish(country, actor)
    assert country.has('owner_' + node + '_' + actor), label
    after = panel(country)
    delta = {field: value - prior[field] for field, value in after.items()}
    target = MANDATES[mandate].copy()
    if actor == 'ai':
        # T2 already supplies the second +15%. S1 cannot add it a third time.
        target['production_speed_facility_factor'] = 0
        assert not country.ideas
    check(label, delta, target)
    expected = COMMON[actor].copy()
    if actor in BRANCHES:
        expected.update(BRANCHES[actor]['ab'.index(side)])
    if actor in ('yehangxing', 'rock'):
        # Seats and permanent agency awards are separate in the game.
        world = World(rule, DLC)
        for key in country.rewards:
            world.award(key)
        for name in world.ideas:
            after['operative_slot'] += float(asdict(asdict(ideas[name])['modifier'])['operative_slot'])
        if actor == 'rock':
            assert 'upgrade_psycho_warfare' in world.upgrades
    check(label, after if mandate[0] in 'ps' else before, expected)
    result = {k:round(v,6) for k,v in after.items() if v}
    if actor == 'sailor':
        # Naval recruitment relief was exercised at a 20% crew share.
        result['conscription_factor'] = round(result['conscription_factor']-.25*.20,6)
        result['lty_navy_relief'] = .25
        if side=='b':
            result['sub_visibility'] = -.15
    return result


def check_migration():
    country = Country()
    for member in ('ai','yuming','eshifu'):
        country.hire(member)
    for node in ('ai_t1','ai_t2','ai_t3','end_s1','ym_t1','ym_t2','ym_t3','finale_a'):
        country.flags.add('lty_done_'+node)
    country.flags.update({'lty_owner_end_s1_ai','lty_paid_end_s1'})
    country.flags.remove('lty_balance_130')
    country.ideas.add('lty_research_support_3_normal')
    country.vars.update(lty_prog_eshifu=34,lty_cooldown_2=0,lty_s1_research_speed_factor=.3,
                        lty_s2_compliance_gain=.06,lty_f_political_power_gain=.25)
    snapshot=(country.pp,country.rewards.copy(),country.events.copy(),country.flags.copy())
    country.call('init')
    country.call('init')
    assert country.has('balance_130') and not country.ideas
    assert snapshot==(country.pp,country.rewards,country.events,country.flags-{'lty_balance_130'})
    assert country.v('prog_eshifu')==34 and country.v('cooldown_2')==0
    check('migration',panel(country),COMMON['ai'])
    check('migration',panel(country,'lty_dm_slot_2'),COMMON['yuming'])
    check('migration',panel(country,'lty_dm_finale'),FINALES['a'])
    country.remove(1)
    assert country.v('s1_scientist_xp_gain_factor')==0
    assert country.v('s1_production_speed_facility_factor')==0
    assert country.v('s2_compliance_gain')==.05


def check_finale(rule, side):
    country = Country(rule)
    country.vars['lty_t4_count'] = 2
    country.pick_finale(side)
    finish(country, 'finale')
    fee = 25 if side == 'a' else 50
    pp = country.pp
    country.hire('v4')
    country.remove(1)
    assert country.pp == pp - 2 * fee and country.v('cooldown_1') == (45 if side == 'a' else 90)
    assert country.dm == {'lty_dm_finale'}
    values = panel(country, 'lty_dm_finale')
    check((rule, side), values, {field: FINALES[side].get(field, 0) for field in values} | FINALES[side])


def check_rewards(rule):
    for key, expected in [('end_i1', {'arms_factory': 2, 'synthetic_refinery': 1}),
                          ('end_i2', {'industrial_complex': 2}), ('end_s1', {'nuclear_facility': 1})]:
        world = World(rule, DLC)
        world.award(key)
        assert sum((state.buildings for state in world.states), start=world.offsite) == expected, key
        if key == 'end_s1':
            assert sum(int(card['uses']) for card in world.bonuses) == 1
    world = World(rule, DLC)
    world.award('end_p1')
    assert world.stats['add_political_power'] == 100
    world = World(rule, DLC)
    world.award('ai_t1')
    world.award('ai_t3')
    assert {'electronics', 'nuclear'} <= {card['category'] for card in world.bonuses}


def run():
    check_migration()
    totals = {}
    assert set(PATHS) == set(COMMON) == set(members)
    assert {key for paths in PATHS.values() for key in paths} == set(MANDATES)
    for slot in (1, 2, 3):
        fields = asdict(SPIRITS[f'lty_dm_slot_{slot}'])
        assert {'monthly_population', 'compliance_growth', 'navy_visibility'}.isdisjoint(fields)
    count = 0
    for rule in RULES:
        for actor, mandates in PATHS.items():
            for side in ('ab' if actor in BRANCHES else 'a'):
                for choice, mandate in zip('ab', mandates):
                    if actor == 'yehangxing' and side != choice:
                        continue
                    actual=check_path(rule, actor, side, choice, mandate)
                    key=f'{actor}_{side}_{mandate}'
                    if rule=='STANDARD':
                        totals[key]=actual
                    else:
                        assert totals[key]==actual, key
                    count += 1
        for side in FINALES:
            check_finale(rule, side)
        check_rewards(rule)
        # Missing facility/MIO DLC must not convert directed science into global research.
        country = Country(rule, dlc=False)
        country.hire('ai')
        for tier, research in enumerate((.05, .10, .10, .15, .15)):
            if tier:
                finish(country, 'ai')
            check((rule, 'no DLC', tier), panel(country),
                  dict(research_speed_factor=research, production_speed_facility_factor=0,
                       special_project_speed_factor=0, scientist_xp_gain_factor=0))
            assert not country.ideas
    assert len(totals)==25
    out=BUILD/'balance'
    out.mkdir(exist_ok=True)
    (out/'standard.json').write_text(json.dumps(dict(routes=totals,finales=FINALES,verified=count,
        old_save=True,units='Standard rate, full mandates, no deployed crew, peace, DLC enabled. One-time operative slots included.'),
        indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(f'PASS: {count} calibrated paths, 12 members, 8 mandates, both finales, '
          'three war states and three scales, with and without science DLC.')


if __name__ == '__main__':
    run()
