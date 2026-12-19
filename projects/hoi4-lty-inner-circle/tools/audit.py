"""Offline release checks for the LTY package. No changes to the mod or game."""
import hashlib
import json
import re
import struct
from collections import Counter
from pathlib import Path

from spec import ROOT, MOD, BUILD, nodes, members
from engine import choices as choice_routes, choice_pictures, choice_sprite
from layout import focus_scale,focus_size

errors, stats = [], {}


def require(condition, message):
    if not condition:
        errors.append(str(message))


def missing(label, requested, available):
    absent = sorted(set(requested) - set(available))
    if absent:
        errors.append(f'{label} ({len(absent)}): ' + ', '.join(absent))


# Preserve repeated fields. A bare item in a list (e.g. descriptor tags)
# receives an empty key. Never count braces or # inside a quoted string.
token = re.compile(r'#[^\n]*|"(?:\\.|[^"\\\r\n])*"|[{}=<>!]|[^\s"{}=<>!#]+|["]')


def parse(source):
    tokens = [s for s in token.findall(source) if not s.startswith('#')]
    assert '"' not in tokens, 'unterminated string'
    stack, i = [[]], 0
    while i < len(tokens):
        k, i = tokens[i], i + 1
        if k == '}':
            assert len(stack) > 1, 'unmatched }'
            stack.pop()
            continue
        assert k not in ('{', '=', '>', '<', '!'), f'unexpected {k} at token {i}'
        if i == len(tokens) or tokens[i] not in ('=', '>', '<', '!'):
            stack[-1].append(('', k.strip('"')))
            continue
        i += 1
        if i < len(tokens) and tokens[i] == '=':
            i += 1
        assert i < len(tokens) and tokens[i] != '}', f'missing value for {k}'
        v, i = tokens[i], i + 1
        child = [] if v == '{' else v.strip('"')
        stack[-1].append((k, child))
        if isinstance(child, list):
            stack.append(child)
    assert len(stack) == 1, 'missing }'
    return stack[0]


def walk(seq):
    for k, v in seq:
        yield k, v
        if isinstance(v, list):
            yield from walk(v)


def duplicates(label, values):
    for k, n in Counter(values).items():
        require(n == 1, f'duplicate {label}: {k} ({n})')


files = {p.relative_to(MOD).as_posix(): p for p in MOD.rglob('*') if p.is_file()}
missing('required file', ['descriptor.mod', 'events/lty_choice_events.txt',
    'interface/lty_inner_circle.gui', 'interface/lty_topbar_button.gui', 'interface/lty_inner_circle.gfx',
    'common/scripted_guis/lty_inner_circle_gui.txt', 'common/scripted_localisation/lty_scripted_loc.txt',
    'common/decisions/lty_special_decisions.txt', 'common/decisions/categories/lty_decision_categories.txt',
    'common/game_rules/lty_game_rules.txt'], files)
forbidden = [s for s in files if s.lower().startswith('common/national_focus/')]
require(not forbidden, f'forbidden focus overrides: {forbidden}')
trees = {}
for name, path in files.items():
    if path.suffix.lower() in ('.txt', '.gui', '.gfx', '.mod'):
        try:
            trees[name] = parse(path.read_text(encoding='utf-8-sig'))
        except (AssertionError, UnicodeError) as exc:
            errors.append(f'{name}: {exc}')


def group(prefix):
    return [item for name, seq in trees.items() if name.startswith(prefix) for item in seq]


def definitions(folder):
    entries = group('common/' + folder + '/')
    duplicates(folder, (k for k, _ in entries))
    return dict(entries)


all_items = list(walk(group('')))
values = [(k, v) for k, v in all_items if isinstance(v, str)]
stats.update(files=len(files), parsed_scripts=len(trees), nodes=len(nodes), members=len(members))
index_path = ROOT.parent / 'hoi4/.local/game_index.json'
idx = json.loads(index_path.read_text(encoding='utf-8')) if index_path.is_file() else {}
require(bool(idx), f'game index unavailable: {index_path}')
effects = definitions('scripted_effects')
triggers = definitions('scripted_triggers')
calls = {k for k, v in values if k.startswith('lty_') and v in ('yes', 'no')}
missing('scripted call', calls, effects.keys() | triggers.keys())
missing('member effects', [f'lty_{action}_{m}' for m in members for action in ('hire', 'tick')], effects)
missing('reward effects', ['lty_reward_' + n for n, data in nodes.items() if data['reward']], effects)
flags = {v for k, v in values if k == 'set_country_flag'}
missing('completion flag', ['lty_done_' + n for n in nodes], flags)
missing('read-only flags', [v for k, v in values if k == 'has_country_flag' and v.startswith('lty_')], flags)
variables = {var for k, seq in all_items if k == 'set_variable' and isinstance(seq, list) for var, _ in seq}
reads = {var for k, seq in all_items if k == 'check_variable' and isinstance(seq, list)
         for var, _ in seq if var.startswith('lty_')}
missing('uninitialised checks', reads, variables)
hooks = dict(dict(group('common/on_actions/')).get('on_actions', []))
missing('on-action', ['on_daily', 'on_startup', 'on_war', 'on_peace'], hooks)
docs = Path(idx.get('game_root', '')) / 'common/on_actions/_documentation.md'
missing('unregistered hook', hooks, re.findall(r'\bon_\w+', docs.read_text(encoding='utf-8-sig')) if docs.is_file() else [])
for k, v in hooks.items():
    require(('is_ai', 'no') in walk(v), f'{k}: no human-only gate')
dm = definitions('dynamic_modifiers')
spirits = ['slot_1', 'slot_2', 'slot_3', 'finale']
require(set(dm) == {'lty_dm_' + s for s in spirits}, 'expected three slot modifiers and one finale')
for name, entries in dm.items():
    duplicates(name + ' field', (k for k, _ in entries))
    require(('is_ai', 'no') in walk(entries), name + ': no human-only gate')
fields = {k for seq in dm.values() for k, v in seq if k not in ('enable', 'icon')}
missing('unknown dynamic modifier field', fields, idx.get('modifiers', []))
missing('uninitialised DM value', [v for seq in dm.values() for k, v in seq if k in fields], variables)
missing('unknown DM', [v for k, v in values if k in ('modifier', 'remove_dynamic_modifier') and v.startswith('lty_')], dm)
ideas = {key for k, seq in group('common/ideas/') if k == 'ideas' for _, group_ in seq for key, _ in group_}
missing('unknown idea', [v for k, v in values if k in ('has_idea', 'add_ideas', 'remove_ideas')], ideas)
stats.update(scripted_calls=len(calls), effects=len(effects), triggers=len(triggers), hooks=list(hooks),
             dynamic_modifiers=len(dm), dynamic_fields=len(fields))

# Text keys, variable substitutions and dynamic text functions.
def localisation(lang):
    entries = {}
    for name, p in files.items():
        if not name.startswith('localisation/' + lang + '/') or p.suffix != '.yml':
            continue
        raw = p.read_bytes()
        require(raw.startswith(b'\xef\xbb\xbf'), f'{name}: no BOM')
        try:
            lines = raw.decode('utf-8-sig').splitlines()
        except UnicodeError as exc:
            errors.append(f'{name}: {exc}')
            continue
        require(lines and lines[0].strip() == 'l_' + lang + ':', f'{name}: invalid header')
        for i, text in enumerate(lines[1:], 2):
            if not text.strip() or text.lstrip().startswith('#'):
                continue
            match = re.fullmatch(r'\s+([\w.]+):\d*\s+"((?:[^"\\]|\\.)*)"\s*(?:#.*)?', text)
            if not match:
                errors.append(f'{name}:{i}: invalid key or quoting')
                continue
            key, value = match.groups()
            require(key not in entries, f'{name}:{i}: duplicate {key}')
            require(value.strip(), f'{name}:{i}: empty translation {key}')
            require(value.count('§') == 2 * value.count('§!'), f'{name}:{i}: unbalanced colour')
            if key.startswith('GFX_lty_'):
                require(value == key, f'{name}:{i}: sprite name changed by localisation')
            require(value.count('$') % 2 == 0 and value.count('[') == value.count(']'), f'{name}:{i}: token imbalance')
            entries[key] = value
    return entries


zh, en = localisation('simp_chinese'), localisation('english')
functions = [dict(seq)['name'] for k, seq in group('common/scripted_localisation/') if k == 'defined_text']
duplicates('scripted text', functions)
missing('Chinese translation', en, zh)
missing('English translation', zh, en)
required = set(dm) | set(ideas)
for key, lang in (('simp_chinese', zh), ('english', en)):
    stats[key] = len(lang)
    for name, data in lang.items():
        refs = re.findall(r'\$([\w.]+)(?:\|[^$]*)?\$', data)
        missing(name + ' substitutions', refs, lang)
        if name in zh and key == 'english':
            pattern = r'\[[^][]+\]|\$[^$]+\$'
            require(sorted(re.findall(pattern, zh[name])) == sorted(re.findall(pattern, data)), f'{name}: unequal placeholders')
for n, data in nodes.items():
    key = 'lty_' + n
    required.update([key, key + '_tt', key + '_desc'])
    if key in zh:
        require(zh[key] == data['title'] and zh.get(key + '_desc') == data['desc'], f'{key}: chapter IV text differs')
for n in members:
    required.update(['lty_member_' + n, 'lty_member_' + n + '_tt'])
require(len(nodes) == 55 and len(members) == 12, 'unexpected specification totals')
events = [v for k, v in group('events/') if k == 'country_event']
event_ids = [dict(event).get('id', '') for event in events]
duplicates('event', event_ids)
choices = [eid for eid in event_ids if eid.startswith('lty_choice.')]
reports = {f'lty_complete.{pos}':node for pos,node in enumerate(nodes,1)}
require(len(choices)==12 and set(event_ids)==set(choices)|set(reports),'unexpected event set')
require(('add_namespace', 'lty_complete') in group('events/'), 'completion namespace missing')
require(('add_namespace', 'lty_choice') in group('events/'), 'event namespace missing')
for eid, event in zip(event_ids, events):
    d = dict(event)
    options = [dict(x).get('name', '') for k, x in event if k == 'option']
    if eid in reports:
        key=reports[eid]
        require(d.get('is_triggered_only')=='yes' and ('is_ai','no') in d.get('trigger',[]),f'{eid}: player only')
        require(('has_country_flag','lty_done_'+key) in d.get('trigger',[]),f'{eid}: missing completion gate')
        require(('has_country_flag','lty_unread_'+key) in d.get('trigger',[]),f'{eid}: missing receipt gate')
        require(d.get('picture','')=='GFX_report_event_lty_complete_events_lty_'+key,f'{eid}: wrong image')
        require(options==[eid+'.a'] and dict(d.get('option',[]))=={
            'name':eid+'.a','custom_effect_tooltip':'lty_notice_'+key+'_tt',
            'hidden_effect':[('clr_country_flag','lty_unread_'+key)]},f'{eid}: must only acknowledge')
        required.update([d.get('title',''),d.get('desc',''),*options])
        continue
    _,a,b=list(choice_routes.values())[int(eid.split('.')[1])-1]
    require(d.get('picture')==choice_sprite(a,b),f'{eid}: missing A/B focus picture')
    require(options == [eid + '.a', eid + '.b'], f'{eid}: wrong options')
    require(d.get('timeout_days') == '14' and d.get('is_triggered_only') == 'yes', f'{eid}: trigger or timeout')
    for lang,entries in [('zh',zh),('en',en)]:
        if eid=='lty_choice.12':
            require('自动采用' not in entries[eid+'.d'] and 'automatically' not in entries[eid+'.d'],
                    'retired finale event must not promise an automatic route')
            continue
        notice=entries.get(eid+'.d','').split(r'\n\n')[-1]
        first=entries.get(eid+'.a','')
        require('14' in notice and bool(first) and first in notice and '§' not in notice,
                f'{eid} {lang}: deadline must use paper body text and name the first option')
    require(('is_ai', 'no') in walk(d.get('trigger', [])), f'{eid}: no human-only gate')
    required.update([d.get('title', ''), d.get('desc', ''), *options])
event_calls = {dict(v).get('id', '') for k, v in walk(group('common/')) if k == 'country_event' and isinstance(v, list)}
missing('event def', event_calls, event_ids)
missing('unreachable event', event_ids, event_calls)
decision_ids = {k for category, seq in group('common/decisions/') if category == 'lty_airwaves'
                for k, val in seq if k.startswith('lty_')}
require(len(decision_ids) == 6, 'expected two decisions with three rule variants each')
for k in decision_ids | {'lty_airwaves'}:
    required.update([k, k + '_desc'])
for k, v in values:
    if k.lower() in ('text', 'buttontext', 'tooltip', 'tooltiptext', 'instanttext', 'custom_effect_tooltip',
                     'pdx_tooltip',
                     'localization_key', 'title', 'desc', 'group') or k == 'name' and v.startswith(('lty_research_', 'LTY_RULE_', 'lty_choice.')):
        if v.startswith(('lty_', 'LTY_', 'GFX_lty_', 'GFX_idea_lty_')):
            required.add(v)
missing('loc keys', required, zh.keys() & en.keys())
strings = '\n'.join([v for k, v in values] + list(zh.values()) + list(en.values()))
missing('undefined scripted text', re.findall(r'\[(?:\w+\.)?((?:Get)?Lty\w+)\]', strings, re.I), functions)
missing('unknown variable', re.findall(r'\[\?(?:\w+\.)?(lty_\w+)', strings), variables)
missing('frame variable', [v for k, v in values if k == 'frame' and v.startswith('lty_')], variables)
stats.update(scripted_text=len(functions), events=len(events), decisions=len(decision_ids))

# Match every GUI hook within its own root window.
for k,v in walk(group('common/scripted_effects/')):
    if k=='free_building_slots':
        require(not {('include_locked','yes'),('include_constructions','yes')} <=
                {(key,value) for key,value in v if isinstance(value,str)},
                'free_building_slots: include_locked already counts construction in 1.20')
stats.update(event_deadlines=(len(choices)-1)*2, choice_events=len(choices)-1,
             legacy_events=1, completion_events=len(reports))
stats['player_texts']=stats['player_tooltips']=0
windows, buttons, controls = {}, {}, {}
for path, seq in trees.items():
    if path.endswith('.gui'):
        for key,value in walk(seq):
            key=key.lower()
            require(key not in ('context_aware_text','context_aware_tooltip'),
                    f'{path}: scoped localisation is unavailable in this player window')
            if key in ('text','pdx_tooltip'):
                require(value in zh and value in en, f'{path}: expected bilingual key, got {value}')
                stats['player_texts' if key=='text' else 'player_tooltips']+=1
            if key=='instanttextboxtype':
                require('text' in dict(value), f'{path}: text control missing text')
        for _, container in seq:
            for _, window in container:
                ident = dict(window).get('name', '')
                require(bool(ident) and ident not in windows, f'bad GUI window: {ident}')
                names = [v for k, v in walk(window) if k.lower() == 'name']
                duplicates(ident, names)
                windows[ident] = set(names)
                buttons[ident] = {dict(widget)['name'] for kind, widget in window if kind.lower() == 'buttontype'}
                if ident == 'lty_inner_circle_window':
                    controls = {dict(widget)['name']:dict(widget) for _,widget in window
                                if isinstance(widget,list) and 'name' in dict(widget)}
bound = set()
for _, root in group('common/scripted_guis/'):
    for panel, body in root:
        window = dict(body).get('window_name', '')
        bound.add(window)
        require(window in windows, f'unresolved window {panel}: {window}')
        require(('is_ai', 'no') in dict(body).get('visible', []), f'{panel}: no human-only gate')
        missing(window + ' button effect', [key + '_click' for key in buttons.get(window, ())],
                dict(dict(body).get('effects', [])))
        for section, bindings in body:
            if section not in ('triggers', 'effects', 'properties'):
                continue
            duplicates(window + '/' + section, (k for k, _ in bindings))
            for key, _ in bindings:
                name = key if section == 'properties' else re.sub(r'_(?:(?:right|shift|alt|control)_)*(?:click_enabled|visible|click|enabled)$', '', key)
                require(name in windows.get(window, ()), f'{window}.{section}: unknown control {key}')
missing('unbound window', windows, bound)
require(len(windows) >= 2, 'GUI windows not ready')
board = windows.get('lty_inner_circle_window', ())
missing('node control', [f'lty_node_{nid}_{suffix}' for nid in nodes
        for suffix in ('icon', 'title', 'locked_bar', 'active_bar', 'done_bar')], board)
missing('appointment control', [f'lty_member_{m}_hire' for m in members], board)
missing('manual finale buttons', ['lty_node_finale_a_pick','lty_node_finale_b_pick'],
        buttons.get('lty_inner_circle_window',()))
stats['windows'] = {n: len(v) - 1 for n, v in windows.items()}

# Verify the actual TGA data rather than trusting the filename or extension.
gfx = {}
for path, seq in trees.items():
    if path.endswith('.gfx'):
        for _, block in walk(seq):
            if not isinstance(block, list):
                continue
            d = {k.lower(): v for k, v in block}
            if 'texturefile' in d:
                k = d.get('name', '')
                require(k and k not in gfx, 'duplicate sprite: ' + k)
                gfx[k] = (d['texturefile'].replace('\\', '/'), d.get('noofframes', '1'))
portraits = (members.keys() - {'shiguang', 'rock'}) | {'shiguang_white', 'shiguang_black', 'rock_pink',
                                                     'rock_purple', 'rock_black', 'yuebingchuan'}
medals = portraits - {'yuebingchuan'}
seen, registered = {}, set()
for group_, ids, prefix, size in [('portraits', portraits, 'GFX_lty_portrait_', (156, 210)),
                                  ('medals', medals, 'GFX_lty_medal_', (90, 90)),
                                  ('focuses', nodes, 'GFX_lty_focus_', (90, 90)),
                                  ('spirits', spirits, 'GFX_idea_lty_', (60, 60))]:
    for n in ids:
        seen[prefix + n] = (f'gfx/interface/lty/{group_}/{n}.tga', size)
missing('missing independent sprites', seen, gfx)
for m in members:
    art = controls.get(f'lty_member_{m}_art', {})
    default = {'shiguang':'shiguang_white','rock':'rock_pink'}.get(m,m)
    require(art.get('spriteType')=='GFX_lty_medal_'+default and art.get('scale','1')=='1',
            f'{m}: expected a native-size appointment medal')
for n in nodes:
    art = controls.get(f'lty_node_{n}_icon', {})
    require(art.get('spriteType')=='GFX_lty_focus_'+n and art.get('scale')==str(focus_scale(n)),
            f'{n}: expected the matching {focus_size(n)} px focus sprite')
for key in [*nodes,*choice_pictures]:
    seen['GFX_report_event_lty_complete_events_lty_'+key]=(f'gfx/interface/events/lty/{key}.tga',(210,176))
references = set(re.findall(r'\bGFX_\w+', strings))
references.update('GFX_idea_' + v for k, v in values if k == 'picture' and v.startswith('lty_'))
references.update('GFX_decision_' + ('category_' if v == 'generic_propaganda' else '') + v
                  for k, v in values if k == 'icon' and v.startswith('generic_'))
missing('GFX reference', references, set(idx.get('sprites', [])) | gfx.keys())
hashes = []
for key, (path, frames) in gfx.items():
    registered.add(path)
    if path not in files:
        errors.append(f'{key}: missing {path}')
        continue
    raw = files[path].read_bytes()
    if not path.endswith('.tga') or len(raw) < 18:
        errors.append(f'{key}: invalid TGA file')
        continue
    skip, cmap, mode, w, h, depth, desc = struct.unpack_from('<BBB9xHHBB', raw)
    valid = not cmap and mode == 2 and depth == 32 and desc & 15 == 8
    require(valid and w*h > 0 and len(raw) >= 18 + skip + 4*w*h, f'{key}: invalid 32-bit RGBA TGA')
    require(frames.isdecimal() and int(frames) > 0 and w % int(frames) == 0, f'{key}: bad sprite frames')
    if key == 'GFX_lty_ui_progress':
        require(frames == '31' and (w,h) == (128 * 31, 8), 'expected 31 progress frames of 128x8')
    if key in seen:
        require((path, (w, h)) == seen[key] and frames == '1', f'{key}: wrong file or size')
        alpha = raw[21+skip:18+skip+4*w*h:4]
        require(any(alpha), key + ': entirely transparent')
        if key.startswith(('GFX_lty_medal_', 'GFX_lty_focus_')):
            require(w and not any(alpha[:w]+alpha[-w:]+alpha[::w]+alpha[w-1::w]),key+': clipped outer edge')
            require(max(alpha, default=0)==255 and 0.15 < sum(a>128 for a in alpha)/len(alpha) < 0.88,
                    key+': unusual opaque area for a die-cut badge')
        hashes.append(hashlib.sha256(raw[18+skip:18+skip+4*w*h]).hexdigest())
duplicates('portrait, medal, focus or spirit pixels', hashes)
medical = files.get('gfx/interface/lty/focuses/sy_t2.tga')
approved = ROOT/'docs/relief/tga-90/sy_t2.tga'
if medical and approved.is_file():
    stats['sy_t2_sha256'] = hashlib.sha256(medical.read_bytes()).hexdigest()
    require(stats['sy_t2_sha256']==hashlib.sha256(approved.read_bytes()).hexdigest(),
            'sy_t2: artwork differs from the approved two-braid reference')
else:
    errors.append('sy_t2: missing game texture or two-braid reference')
stats.update(appointment_badges=len(medals), policy_badges=len(nodes))
missing('unregistered textures', [p for p in files if p.endswith('.tga')], registered)
stats.update(sprites=len(gfx), textures=len(registered), distinct_primary_assets=len(set(hashes)))
report = dict(ok=not errors, stats=stats, errors=errors)
(BUILD / 'audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('PASS' if not errors else 'NOT READY', stats)
for error in errors[:15]:
    print(error[:240])
raise SystemExit(int(bool(errors)))
