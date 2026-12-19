"""Read the generated effects and test the one-time reward branches.

This deliberately small interpreter models only the operations used by this
script. It assumes fully controlled test states and does not launch the game.
"""
import collections
import itertools
import json
import math
import re

from spec import ROOT
from test_engine import parse, asdict

C = ROOT / 'mod/common'
definitions = asdict(parse(C / 'scripted_effects/lty_rewards.txt'))
ideas = asdict(asdict(asdict(parse(C / 'ideas/lty_permanent_awards.txt'))['ideas'])['hidden_ideas'])
decisions = asdict(asdict(parse(C / 'decisions/lty_special_decisions.txt'))['lty_airwaves'])
nodes = json.loads((ROOT / 'build/nodes.json').read_text(encoding='utf-8'))
translations = json.loads((ROOT / 'tools/english.json').read_text(encoding='utf-8'))
loc = json.loads((ROOT / 'build/rewards.json').read_text(encoding='utf-8'))
engine = (C / 'scripted_effects/lty_engine.txt').read_text(encoding='utf-8')
assert [x for x in nodes if nodes[x]['reward']] == [x[11:] for x in definitions if x.startswith('lty_reward_')]
assert set(re.findall('\\blty_reward_(\\w+) = yes', engine)) == {x for x in nodes if nodes[x]['reward']}
assert list(translations) == list(nodes) and len(translations) == 55
assert all(len(pair) == 2 and all(pair) for pair in loc.values())
for k, item in translations.items():
    assert item['title'] and len(item['title']) <= 26 and item['desc']
    assert bool(item['reward']) == bool(nodes[k]['reward'])
    assert all(x.isascii() and ';' not in x and '"' not in x for x in item.values())


DECISION_RATES = {
    'stability_factor': .05,
    'industrial_capacity_factory': .05,
    'resistance_growth_on_our_occupied_states': .20,
    'compliance_growth_on_our_occupied_states': -.20,
}

class State:

    def __init__(self):
        self.slots = 0
        self.buildings = collections.Counter()
        self.flags = set()

class World:

    def __init__(self, rule, dlc):
        self.rule = rule
        self.dlc = dlc
        self.flags = set()
        self.ideas = set()
        self.stats = collections.Counter()
        self.states = [State(), State()]
        self.eq = collections.Counter()
        self.ai = False
        self.agency = False
        self.upgrades = set()
        self.bonuses = []
        self.offsite = collections.Counter()

    def check(self, t, s=None):
        k, op, v = t
        if k == 'is_ai':
            return self.ai == (v == 'yes')
        if k == 'has_intelligence_agency':
            return self.agency == (v == 'yes')
        if k == 'has_done_agency_upgrade':
            return v in self.upgrades
        if k == 'has_dlc':
            return v in self.dlc
        if k == 'has_game_rule':
            return asdict(v)['option'] == self.rule
        if k == 'has_country_flag':
            return v in self.flags
        if k == 'has_state_flag':
            return v in s.flags
        if k == 'has_idea':
            return v in self.ideas
        if k == 'any_owned_state':
            return any((self.test(v, one) for one in self.states))
        if k in ('is_core_of', 'is_fully_controlled_by'):
            return v == 'PREV' and s is not None
        if k == 'is_coastal':
            return v == 'yes' and s is not None
        if k == 'free_building_slots':
            return s is not None
        if k == 'radar_station':
            return s.buildings[k] < int(v)
        if k == 'can_construct_building':
            return s is not None and 'Gotterdammerung' in self.dlc
        if k == 'OR':
            return any((self.check(i, s) for i in v))
        if k == 'NOT':
            return not self.test(v, s)
        raise ValueError(t)

    def test(self, seq, s=None):
        return all((self.check(t, s) for t in seq))

    def run(self, seq, s=None):
        passed = False
        for k, op, v in seq:
            if k in ('if', 'else_if', 'else'):
                if k == 'if':
                    passed = False
                if not passed and (k == 'else' or self.test(v[0][2], s)):
                    passed = True
                    self.run(v if k == 'else' else v[1:], s)
            elif k in definitions:
                self.run(definitions[k], s)
            elif k == 'set_country_flag':
                self.flags.add(v)
            elif k == 'clr_country_flag':
                self.flags.discard(v)
            elif k == 'add_ideas':
                self.ideas.add(v)
            elif k == 'remove_ideas':
                self.ideas.discard(v)
            elif k == 'set_state_flag':
                s.flags.add(v)
            elif k == 'clr_state_flag':
                s.flags.discard(v)
            elif k in ('random_owned_state', 'every_owned_state'):
                for state in self.states:
                    if self.test(v[0][2], state):
                        self.run(v[1:], state)
                        if k == 'random_owned_state':
                            break
            elif k == 'add_extra_state_shared_building_slots':
                s.slots += int(v)
            elif k == 'add_building_construction':
                s.buildings[asdict(v)['type']] += int(asdict(v)['level'])
            elif k == 'add_offsite_building':
                self.offsite[asdict(v)['type']] += int(asdict(v)['level'])
            elif k == 'construct_building_in_random_province':
                s.buildings[v[0][0]] += 1
            elif k == 'create_intelligence_agency':
                assert 'La Resistance' in self.dlc
                self.agency = True
            elif k == 'upgrade_intelligence_agency':
                assert self.agency and 'La Resistance' in self.dlc
                self.upgrades.add(v)
            elif k in ('add_tech_bonus', 'add_doctrine_cost_reduction'):
                self.bonuses.append(asdict(v))
            elif k == 'add_equipment_to_stockpile':
                self.eq[asdict(v)['type']] += int(asdict(v)['amount'])
            elif k in ('add_political_power', 'add_command_power', 'army_experience', 'navy_experience',
                       'air_experience', 'add_war_support', 'add_stability'):
                self.stats[k] += float(v)
            else:
                raise ValueError((k, v))

    def award(self, nid):
        self.flags.add('lty_done_' + nid)
        self.run(definitions['lty_reward_' + nid])

    def snap(self):
        return (set(self.flags), set(self.ideas), dict(self.stats), dict(self.eq), list(self.bonuses),
                set(self.upgrades), dict(self.offsite), self.agency,
                [(s.slots, dict(s.buildings), set(s.flags)) for s in self.states])


def check_totals(rule, dlc):
    world = World(rule, dlc)
    for nid in ('v4_t3a', 'vj_t2', 'sg_t1a', 'sg_t2a', 'sg_t1b', 'sg_t2b', 'sg_t3b',
                'sy_t3', 'end_i1', 'end_i2', 'sl_t1', 'sl_t3a'):
        world.award(nid)
    assert world.states[0].buildings == {
        'industrial_complex': 11, 'arms_factory': 8, 'synthetic_refinery': 2, 'dockyard': 4,
    }
    for nid in ('qy_t1', 'qy_t2', 'pt_t1', 'pt_t3', 'end_m1', 'end_m2'):
        world.award(nid)
    assert world.stats['army_experience'] == 195
    assert world.stats['navy_experience'] == 145
    assert world.stats['air_experience'] == 105
    assert world.stats['add_command_power'] == 130
    assert sum(world.test(asdict(v)['visible']) for v in decisions.values()) == 1
    world.award('end_s2')
    assert sum(world.test(asdict(v)['visible']) for v in decisions.values()) == 2

def main():
    done = 0
    DLC = ['La Resistance', 'Gotterdammerung', 'Arms Against Tyranny']
    for rule, rate in [('STANDARD', 1), ('HARDCORE', 0.75), ('RELAXED', 1.5)]:
        for units in itertools.product((0, 1), repeat=3):
            dlc = {x for x, v in zip(DLC, units) if v}
            lar = 'La Resistance' in dlc
            gtd = 'Gotterdammerung' in dlc
            for nid, data in nodes.items():
                if not data['reward']:
                    continue
                world = World(rule, dlc)
                world.ai = True
                world.award(nid)
                assert world.snap()[1:] == World(rule, dlc).snap()[1:]
                assert 'lty_paid_' + nid not in world.flags
                world.ai = False
                world.award(nid)
                assert 'lty_paid_' + nid in world.flags
                before = world.snap()
                world.award(nid)
                assert before == world.snap(), nid
                if nid == 'yh_t1':
                    assert world.agency == lar
                    assert ('upgrade_airforce_department' in world.upgrades) == lar
                    assert (world.states[0].buildings['radar_station'] == 1) == (not lar)
                if nid == 'rk_t1':
                    assert world.agency == lar
                    assert ('upgrade_psycho_warfare' in world.upgrades) == lar
                    assert world.stats['add_political_power'] == (0 if lar else 75)
                if nid in ('yh_t1', 'yh_t2a', 'rk_t1'):
                    assert len(world.ideas) == 1
                    spirit = asdict(asdict(ideas[next(iter(world.ideas))])['modifier'])
                    if lar:
                        assert float(spirit['operative_slot']) == 1
                    else:
                        assert math.isclose(float(spirit['decryption_factor']), rate * (.15 if nid == 'yh_t2a' else .20))
                    world.ai = True
                    world.run(definitions['lty_sync_permanent_awards'])
                    assert not world.ideas
                    world.ai = False
                    world.run(definitions['lty_sync_permanent_awards'])
                    assert world.ideas == before[1]
                if nid in ('ai_t2', 'end_s1'):
                    assert (world.states[0].buildings['land_facility' if nid == 'ai_t2' else 'nuclear_facility'] == 1) == gtd
                    assert sum((int(b['uses']) for b in world.bonuses)) == ((0 if nid == 'ai_t2' else 1) if gtd else 2)
                for item in world.bonuses:
                    assert item['name'] in loc
                    if 'bonus' in item:
                        assert float(item['bonus']) == rate
                    if 'cost_reduction' in item:
                        assert float(item['cost_reduction']) == 0.5 * rate
                    if 'ahead_reduction' in item:
                        assert float(item['ahead_reduction']) == (2 if nid == 'ai_t3' else 1.5)
                for key in ('add_stability', 'add_war_support'):
                    if key in world.stats:
                        assert math.isclose(world.stats[key], rate * (0.1 if nid == 'end_m2' else 0.05))
                if nid in ('v4_t3a', 'end_s2'):
                    visible = [k for k, v in decisions.items() if world.test(asdict(v)['visible'])]
                    assert len(visible) == 1 and visible[0] in loc
                    decision = asdict(decisions[visible[0]])
                    assert (decision['days_remove'], decision['days_re_enable'], decision['cost']) == ('60', '180', '35')
                    for field, val in asdict(decision['modifier']).items():
                        assert math.isclose(float(val), rate * DECISION_RATES[field])
                    world.ai = True
                    assert not world.test(decision['visible'])
                    assert not world.test(decision['available'])
                    assert world.test(decision['cancel_trigger'])
                done += 1
            check_totals(rule, dlc)
            w = World(rule, dlc)
            w.states = []
            w.award('sg_t3a')
            w.award('end_i2')
            assert 'lty_pending_slots' in w.flags
            w.states = [State(), State()]
            w.run(definitions['lty_flush_pending_slots'])
            w.run(definitions['lty_flush_pending_slots'])
            assert all((s.slots == 4 and (not s.flags) for s in w.states)) and 'lty_pending_slots' not in w.flags
            w = World(rule, dlc)
            w.states = [State()]
            w.award('sg_t3a')
            assert w.states[0].slots == 4 and (not w.states[0].flags)
            w = World(rule, dlc)
            for k in ('es_t2', 'es_t3', 'sl_t2', 'sy_t2'):
                w.award(k)
            assert w.eq == {'motorized_equipment_1': 400, 'train_equipment_1': 60, 'convoy_1': 60, 'support_equipment_1': 500}
            w = World(rule, dlc)
            for k in ('yh_t1', 'yh_t2a', 'rk_t1'):
                w.award(k)
            assert len(w.ideas) == 3
    print('Passed', done, 'one-time reward invocations over 3 rules x 8 DLC sets, duplicate claim and AI rejection,'
          ' plus per-profile exile, one-core, building, military, equipment and agency checks.')


if __name__ == '__main__':
    main()
