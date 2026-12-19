"""Compile the calibrated member and agenda rows. Run spec.py first."""
from collections import defaultdict
from pathlib import Path
from decimal import Decimal
import json
from contextlib import contextmanager

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
COMMON = ROOT / "mod/common"
INDEX = ROOT.parent / "hoi4/.local/game_index.json"
members = json.loads((BUILD / "members.json").read_text(encoding="utf-8"))
nodes = json.loads((BUILD / "nodes.json").read_text(encoding="utf-8"))
spec = {k: m["initial"] for k, m in members.items()} | {k: n["traits"] for k, n in nodes.items()}
dlc = {"lar": "La Resistance", "aat": "Arms Against Tyranny", "gtd": "Gotterdammerung"}
integer = {"send_volunteer_size", "air_volunteer_cap", "operative_slot", "max_command_power", "no_supply_grace"}
owners = {
    "end_p1": ("v4", "yuming"), "end_p2": ("yuming", "v4j"),
    "end_i1": ("shiguang", "eshifu"), "end_i2": ("shiguang", "eshifu", "sanyueyu"),
    "end_s1": ("ai", "yehangxing"), "end_s2": ("yehangxing", "rock"),
    "end_m1": ("quanyu", "potianguang", "sailor"), "end_m2": ("quanyu", "potianguang", "sailor")
}
# Equipment-only and crew-dependent effects cannot be country DM fields.
naval, submarine = "lty_navy_relief", "sub_visibility"
phases = {"peace": 0, "defense": 1, "offense": 2}
rates = {"hard": "0.75", "normal": "1", "relaxed": "1.5"}


def rows(key, source):
    for term, value in source.items():
        field, _, condition = term.partition("@")
        if field in integer:
            assert type(value) is int, (key, term, value)
        yield dict(field=field, value=value, condition=condition or "always")


modifiers = {key: list(rows(key, src)) for key, src in spec.items()}
fields = sorted({r["field"] for key, items in modifiers.items() if not key.startswith("finale_") for r in items} - {submarine, naval})
final_fields = sorted({r["field"] for key, items in modifiers.items() if key.startswith("finale_") for r in items})
loc = {}
# Keep inert IDs so loading a pre-1.3 save can remove its previous card bonuses.
retired = [f"lty_research_support_{tier}_{slug}" for tier in (1,3) for slug in rates]
for idea in retired:
    loc[idea] = ["旧科学院研究组", "Former Academy Research Group"]
    loc[idea+"_desc"] = ["研究经费现以单次科研奖励发放。", "The Academy now issues individual research grants."]
subs = {f"lty_submarines_{slug}": (rate, Decimal(rate)*Decimal(str(spec["sl_t3b"][submarine]))) for slug,rate in rates.items()}
for idea in subs:
    loc[idea] = ["海校潜航训练", "Naval Academy Diving Drills"]
    loc[idea+"_desc"] = ["水手服在任时，潜艇更难被探测。","Submarines are harder to detect while Sailor holds office."]


class Script:
    def __init__(self):
        self.lines = []
        self.level = 0

    def emit(self, s=""):
        self.lines.append(("\t" * self.level + s).rstrip())

    @contextmanager
    def block(self, name):
        self.emit(name + " = {")
        self.level += 1
        yield
        self.level -= 1
        self.emit("}")

    @contextmanager
    def when(self, test, kind="if"):
        with self.block(kind):
            self.emit(f"limit = {{ {test} }}")
            yield

    def save(self, path):
        assert self.level == 0
        path = COMMON / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(self.lines) + "\n", encoding="utf-8", newline="\n")


def make_dms():
    s = Script()
    for slot in (1, 2, 3, None):
        name, prefix = (f"slot_{slot}", f"lty_s{slot}") if slot else ("finale", "lty_f")
        with s.block("lty_dm_" + name):
            s.emit(f"icon = GFX_idea_lty_{name}")
            s.emit("enable = { is_ai = no }")
            for field in (fields if slot else final_fields):
                s.emit(f"{field} = {prefix}_{field}")
        s.emit()
    s.save("dynamic_modifiers/lty_dynamic_modifiers.txt")


def make_support():
    s = Script()
    with s.block("ideas"), s.block("hidden_ideas"):
        for idea in [*retired, *subs]:
            with s.block(idea):
                s.emit("removal_cost = -1")
                s.emit("allowed = { always = no }")
                s.emit("allowed_civil_war = { always = no }")
                if idea in retired:
                    s.emit("cancel = { always = yes }")
                else:
                    s.emit("cancel = { is_ai = yes }")
                    with s.block("equipment_bonus"), s.block("ship_hull_submarine"):
                        s.emit("instant = yes")
                        s.emit(f"sub_visibility = {subs[idea][1].normalize()}")
    s.save("ideas/lty_research_support.txt")


def apply_rows(s, prefix, key, owner=None):
    grouped = defaultdict(list)
    for row in modifiers[key]:
        field, value = row["field"], row["value"]
        if field == submarine:
            continue
        # AI already has +15% on appointment and +15% from T2. S1 gives
        # Night Star the same second tranche, never a third tranche to AI.
        if key == "end_s1" and owner == "ai" and field == "production_speed_facility_factor":
            continue
        if field == naval:
            field = "crew_rate"
        grouped[row["condition"]].append(f"add_to_variable = {{ {prefix}_{field} = {value} }}")
    for line in grouped["always"]:
        s.emit(line)
    for phase, value in phases.items():
        if grouped[phase]:
            with s.when(f"check_variable = {{ lty_war_state = {value} }}"):
                for line in grouped[phase]:
                    s.emit(line)
    for cond, name in dlc.items():
        if not grouped[cond]:
            assert not grouped["no_" + cond], (key, cond)
            continue
        with s.when(f'has_dlc = "{name}"'):
            for line in grouped[cond]:
                s.emit(line)
        if grouped["no_" + cond]:
            with s.block("else"):
                for line in grouped["no_" + cond]:
                    s.emit(line)


def attach(s, name):
    with s.when(f"NOT = {{ has_dynamic_modifier = {name} }}"):
        s.emit(f"add_dynamic_modifier = {{ modifier = {name} }}")


def detach(s, name):
    with s.when(f"has_dynamic_modifier = {name}", "else_if"):
        s.emit(f"remove_dynamic_modifier = {{ modifier = {name} }}")


def rebuild_slot(s, slot):
    prefix = f"lty_s{slot}"
    s.emit(f"# Seat {slot}: clear every contribution before evaluating the occupant.")
    for field in fields + ["crew_rate"]:
        s.emit(f"set_variable = {{ {prefix}_{field} = 0 }}")
    with s.when(f"check_variable = {{ lty_slot_{slot}_id > 0 }}"):
        for key, person in members.items():
            with s.when(f"check_variable = {{ lty_slot_{slot}_id = {person['id']} }}", "if" if person["id"] == 1 else "else_if"):
                s.emit(f"# {key}")
                apply_rows(s, prefix, key)
                for node, data in nodes.items():
                    if data["member"] == key:
                        with s.when(f"has_country_flag = lty_done_{node}"):
                            apply_rows(s, prefix, node)
                    if key in owners.get(node, ()):
                        with s.when(f"has_country_flag = lty_done_{node} has_country_flag = lty_owner_{node}_{key}"):
                            apply_rows(s, prefix, node, key)
                if key == "sailor":
                    # The engine exposes no naval crew cost factor. Convert the
                    # assigned share to a reversible, seat-local recruitment factor.
                    s.emit(f"multiply_variable = {{ {prefix}_crew_rate = lty_navy_share }}")
                    s.emit(f"add_to_variable = {{ {prefix}_conscription_factor = {prefix}_crew_rate }}")
        for field in fields:
            if field not in integer:
                s.emit(f"multiply_variable = {{ {prefix}_{field} = lty_scale_factor }}")
        attach(s, f"lty_dm_slot_{slot}")
    detach(s, f"lty_dm_slot_{slot}")
    s.emit()


def rebuild_finale(s):
    for field in final_fields:
        s.emit(f"set_variable = {{ lty_f_{field} = 0 }}")
    with s.when("OR = { has_country_flag = lty_done_finale_a has_country_flag = lty_done_finale_b }"):
        with s.when("has_country_flag = lty_done_finale_a"):
            apply_rows(s, "lty_f", "finale_a")
        with s.block("else"):
            apply_rows(s, "lty_f", "finale_b")
        for field in final_fields:
            s.emit(f"multiply_variable = {{ lty_f_{field} = lty_scale_factor }}")
        attach(s, "lty_dm_finale")
    detach(s, "lty_dm_finale")


def sync_support(s):
    for idea in retired:
        with s.when(f"has_idea = {idea}"):
            s.emit(f"remove_ideas = {idea}")
    for idea, (rate, _) in subs.items():
        with s.when(f"lty_active_sailor = yes has_country_flag = lty_done_sl_t3b check_variable = {{ lty_scale_factor = {rate} }}"):
            with s.when(f"NOT = {{ has_idea = {idea} }}"):
                s.emit(f"add_ideas = {idea}")
        with s.when(f"has_idea = {idea}", "else_if"):
            s.emit(f"remove_ideas = {idea}")


def make_recalc():
    s = Script()
    with s.block("lty_recalculate_all_modifiers"), s.when("is_ai = no"):
        with s.when("has_offensive_war = yes"):
            s.emit("set_variable = { lty_war_state = 2 }")
        with s.when("has_war = yes", "else_if"):
            s.emit("set_variable = { lty_war_state = 1 }")
        with s.block("else"):
            s.emit("set_variable = { lty_war_state = 0 }")
        # Hold the ratio steady between changes to the deployed crew. Reading
        # back the nation-wide cap every time would feed a bonus into itself.
        with s.when("OR = { NOT = { has_variable = lty_navy_snapshot_k } NOT = { check_variable = { lty_navy_snapshot_k = deployed_navy_manpower_k } } }"):
            s.emit("set_variable = { lty_navy_snapshot_k = deployed_navy_manpower_k }")
            s.emit("set_variable = { lty_navy_share = 0 }")
            with s.when("check_variable = { max_manpower_k > 0 }"):
                s.emit("set_variable = { lty_navy_share = lty_navy_snapshot_k }")
                s.emit("divide_variable = { lty_navy_share = max_manpower_k }")
                s.emit("clamp_variable = { var = lty_navy_share min = 0 max = 1 }")
        for slot in (1, 2, 3):
            rebuild_slot(s, slot)
        rebuild_finale(s)
        sync_support(s)
        s.emit("force_update_dynamic_modifier = yes")
    s.save("scripted_effects/lty_recalc_modifiers.txt")


def export():
    assert len(members) == 12 and len(nodes) == 55
    assert set(fields).issuperset(integer)
    assert not (set(final_fields) & integer)
    assert all(row["condition"] in {"always", *phases, *dlc, *("no_"+k for k in dlc)}
               for group in modifiers.values() for row in group)
    index = json.loads(INDEX.read_text(encoding="utf-8"))
    missing = (set(fields) | set(final_fields)) - set(index["modifiers"])
    assert not missing, missing
    assert {"electronics","nuclear"} <= set(index["technology_categories"])
    for name, data in (("modifiers",modifiers), ("support_loc",loc)):
        (BUILD / (name + ".json")).write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n",encoding="utf-8")
    make_dms()
    make_support()
    make_recalc()
    print(f"{len(modifiers)} trait groups, {sum(map(len, modifiers.values()))} rows, "
          f"{len(set(fields) | set(final_fields))} engine fields, {len(subs)} submarine equipment variants")


def test_generated():
    """Compare the emitted effects with the input table, including mixed DLC profiles."""
    import itertools
    import math
    from test_engine import Country, asdict, parse

    class Profile(Country):
        def check(self, t):
            key, _, value = t
            return value in self.dlc if key == "has_dlc" else super().check(t)

    dm = asdict(parse(COMMON / 'dynamic_modifiers/lty_dynamic_modifiers.txt'))
    assert set(dm) == {'lty_dm_slot_1', 'lty_dm_slot_2', 'lty_dm_slot_3', 'lty_dm_finale'}
    for slot in (1, 2, 3, None):
        data = asdict(dm[f'lty_dm_slot_{slot}' if slot else 'lty_dm_finale'])
        targets = fields if slot else final_fields
        assert set(data) == set(targets) | {'enable', 'icon'}
        assert data['enable'] == [('is_ai', '=', 'no')]
        prefix = f'lty_s{slot}' if slot else 'lty_f'
        assert all(data[k] == f'{prefix}_{k}' for k in targets)
    labels = json.loads((ROOT / 'tools/labels.json').read_text(encoding='utf8'))
    assert set(labels) == {r['field'] for group in modifiers.values() for r in group}
    assert {f for f, label in labels.items() if label[2] == 'int'} == integer
    supports = parse(COMMON / 'ideas/lty_research_support.txt')
    hidden = asdict(asdict(asdict(supports)['ideas'])['hidden_ideas'])
    assert set(hidden) == set(retired) | set(subs)
    for name, support in hidden.items():
        body = asdict(support)
        assert 'research_bonus' not in body
        if name in retired:
            assert body['cancel'] == [('always', '=', 'yes')]
        else:
            assert body['cancel'] == [('is_ai', '=', 'yes')]
            assert asdict(asdict(body['equipment_bonus'])['ship_hull_submarine']) == {
                'instant':'yes', 'sub_visibility':str(subs[name][1].normalize())}

    count = 0
    for bits in itertools.product((False, True), repeat=3):
        enabled = {name for name, b in zip(dlc.values(), bits) if b}
        for rule, rate in [('STANDARD', 1), ('HARDCORE', .75), ('RELAXED', 1.5)]:
            for phase in phases:
                conds = {key if name in enabled else 'no_' + key for key, name in dlc.items()}
                conds.add('always')
                conds.add(phase)
                for actor, m in members.items():
                    for slot in (1, 2, 3):
                        c = Profile(rule=rule, dlc=enabled)
                        c.vars[f'lty_slot_{slot}_id'] = m['id']
                        c.war = phase != 'peace'
                        c.offensive = phase == 'offense'
                        keys = [actor]
                        # Synthetic maximum: exercise all terms, even mutually exclusive
                        # branches. test_engine.py covers the reachable paths separately.
                        for key, node in nodes.items():
                            if node['member'] == actor or actor in owners.get(key, ()):
                                keys.append(key)
                                c.flags.add(f'lty_done_{key}')
                                if key in owners:
                                    c.flags.add(f'lty_owner_{key}_{actor}')
                        expected = defaultdict(float)
                        for key in keys:
                            for row in modifiers[key]:
                                if row['condition'] not in conds:
                                    continue
                                field, value = row['field'], row['value']
                                if actor=='ai' and key=='end_s1' and field=='production_speed_facility_factor':
                                    continue
                                if field == naval:
                                    field = 'conscription_factor'
                                    value *= c.vars['deployed_navy_manpower_k'] / c.vars['max_manpower_k']
                                expected[field] += value * (1 if field in integer else rate)
                        c.recalc()
                        assert c.dm == {f'lty_dm_slot_{slot}'}
                        for field in fields:
                            actual = c.v(f's{slot}_{field}')
                            assert math.isclose(actual, expected[field], abs_tol=1e-9), (
                                actor, slot, enabled, rule, phase, field, actual, expected[field])
                        assert len(c.ideas) == int(actor == 'sailor')
                        if c.ideas:
                            assert math.isclose(float(subs[next(iter(c.ideas))][1]), expected[submarine])
                        before = c.vars.copy()
                        c.recalc()
                        assert c.vars == before
                        c.vars[f'lty_slot_{slot}_id'] = 0
                        c.recalc()
                        assert not c.dm and not c.ideas
                        assert all(c.v(f's{slot}_{field}') == 0 for field in fields)
                        count += 1
    for side in ('a', 'b'):
        c = Profile()
        c.flags.add('lty_done_finale_' + side)
        c.recalc()
        assert c.dm == {'lty_dm_finale'}
        assert all(c.v('f_' + row['field']) == row['value'] for row in modifiers['finale_' + side])
    print(f"PASS: {count} profiles, {count * len(fields)} field checks, both finales.")


if __name__ == "__main__":
    import sys
    if '--test' in sys.argv:
        test_generated()
    else:
        export()
