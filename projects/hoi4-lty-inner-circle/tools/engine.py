"""Compile Chapter 2's country-scoped scheduler. No country tags or national focuses."""
from spec import *
from textwrap import indent

def join(*sections): return '\n'.join(x for x in sections if x)
def block(head,*parts): return head+' = {\n'+indent(join(*parts),'\t')+'\n}'
def cond(test,*parts,kind='if'): return block(kind,'limit = { '+test+' }',*parts)
def cases(items,default=''):
    result=[cond(test,body,kind='else_if' if i else 'if') for i,(test,body) in enumerate(items)]
    if default: result.append(block('else',default))
    return join(*result)
def write(path,content,bom=False):
    f=MOD/path
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(content.strip()+'\n',encoding='utf-8-sig' if bom else 'utf-8',newline='\n')
def has(k): return 'has_country_flag = lty_'+k
def flag(k): return 'set_country_flag = lty_'+k
def clear(k): return 'clr_country_flag = lty_'+k
def NOT(test): return 'NOT = { '+test+' }'
def OR(*a): return 'OR = { '+' '.join(a)+' }'
def AND(*a): return 'AND = { '+' '.join(a)+' }'
def cv(k,v,op='='): return f'check_variable = {{ lty_{k} {op} {v} }}'
def setv(k,v): return f'set_variable = {{ lty_{k} = {v} }}'
def plus(k,v=1): return f'add_to_variable = {{ lty_{k} = {v} }}'
def active(k): return 'lty_active_'+k+' = yes'
def done(i): return has('done_'+i)
def wait(k): return has('wait_choice_'+k)
def pending(c): return has('ask_'+c)
def own(i,k):return has('owner_'+i+'_'+k)
def effect(n): return 'lty_'+n+' = yes'
def rule(x): return 'has_game_rule = { rule = LTY_INNER_CIRCLE_BALANCE option = '+x+' }'
def yes(i):return 'is_ai = no '+i
N={k:i for i,k in enumerate(nodes,1)}
slots=(1,2,3)
cost=done('finale_a')
goals=dict(v4=['end_p1'],yuming=['end_p1','end_p2'],v4j=['end_p2'],
           shiguang=['end_i1','end_i2'],eshifu=['end_i1','end_i2'],sanyueyu=['end_i2'],
           ai=['end_s1'],yehangxing=['end_s2','end_s1'],rock=['end_s2'],
           quanyu=['end_m1','end_m2'],potianguang=['end_m1','end_m2'],sailor=['end_m1','end_m2'])
personal={k:[i for i,n in nodes.items() if n['member']==k] for k in members}
choices={
    'shiguang':('shiguang','sg_t1a','sg_t1b'),
    'v4':('v4','v4_t2a','v4_t2b'),
    'yehangxing':('yehangxing','yh_t2a','yh_t2b'),
    'v4j':('v4j','vj_t3a','vj_t3b'),
    'sailor':('sailor','sl_t3a','sl_t3b'),
    **{'agenda_'+k:(k,*goals[k]) for k in ('yuming','shiguang','eshifu','quanyu','potianguang','sailor')},
    'finale':('finale','finale_a','finale_b')}
# The two options share their actual focus artwork in the native event slot.
def pair_key(a,b):return 'pair_'+a+'_'+b
choice_pictures={pair_key(a,b):(a,b) for _,a,b in choices.values()}
def choice_sprite(a,b):return 'GFX_report_event_lty_complete_events_lty_'+pair_key(a,b)
def targets(k):return personal[k]+goals[k]
def nextis(k,i):return cv('next_'+k,N[i])
def select(k,i):
    return join(setv('next_'+k,N[i] if i else 0),setv('total_'+k,nodes[i]['days'] if i else 0))
def reset(k,i=None): return join(setv('prog_'+k,0),select(k,i))
def ask(c):
    k=choices[c][0]
    return join(reset(k),flag('wait_choice_'+k),flag('ask_'+c),setv('timer_'+k,14),
                'country_event = { id = lty_choice.'+str(list(choices).index(c)+1)+' }')
def stop_ask(c):
    k=choices[c][0]
    return join(clear('wait_choice_'+k),clear('ask_'+c),setv('timer_'+k,0))
def available(i):
    if i[4] in 'im':
        return AND(NOT(done(i[:-1]+'1')),NOT(done(i[:-1]+'2')))
    return NOT(done(i))
def after(k,i):
    n=nodes[i]
    if n['tier']<3:
        opts=[j for j in personal[k] if nodes[j]['tier']==n['tier']+1 and (not n['side'] or nodes[j]['side']==n['side'])]
        return reset(k,opts[0]) if len(opts)==1 else ask(k)
    if n['tier']==3:
        if k in ('shiguang','eshifu','quanyu','potianguang','sailor'):
            return cases([(available(goals[k][0]),ask('agenda_'+k))],reset(k))
        if k=='yuming':
            a,b=goals[k]
            return cases([(AND(available(a),available(b)),ask('agenda_'+k)),(available(a),reset(k,a)),(available(b),reset(k,b))],reset(k))
        j=goals[k][0 if n['side']!='b' or k!='yehangxing' else 1]
        return cases([(available(j),reset(k,j))],reset(k))
    if n['tier']==5:return reset(k)
    # Cancel only contested paths. A paused member cannot later cash in a locked T4.
    out=[reset(k),flag('owner_'+i+'_'+k),plus('t4_count')]
    for other,go in goals.items():
        if i not in go or other==k:continue
        affected=[j for j in go if j==i or i[4] in 'im']
        tests=[nextis(other,j) for j in affected]
        c='agenda_'+other
        if c in choices: tests.append(pending(c))
        reroute=reset(other)
        if other=='yuming':
            other_end=next(j for j in go if j!=i)
            reroute=cases([(available(other_end),reset(other,other_end))],reset(other))
        out.append(cond(OR(*tests),stop_ask(c) if c in choices else '',reroute))
    return join(*out)

def can_start_finale():
    # The count may have passed two several years before the player decides.
    return AND('is_ai = no',cv('t4_count',1,'>'),cv('next_finale',0),
               NOT(done('finale_a')),NOT(done('finale_b')))

def emit():
    write('descriptor.mod','''name="洛天依核心圈（声律中枢）"
version="1.4.1"
supported_version="1.20.*"
tags={
    "Gameplay"
    "Alternative History"
}''')
    write('common/game_rules/lty_game_rules.txt',block('LTY_INNER_CIRCLE_BALANCE',
        'name = LTY_RULE_TITLE','group = LTY_RULE_GROUP',
        *(block('default' if opt=='STANDARD' else 'option','name = '+opt,'text = LTY_RULE_'+opt,'desc = LTY_RULE_'+opt+'_DESC','allow_achievements = no') for opt in ('STANDARD','HARDCORE','RELAXED'))))
    trig=[block('lty_can_pay','is_ai = no',OR(AND(cost,NOT('has_political_power < 25')),AND(NOT(cost),NOT('has_political_power < 50'))))]
    effects=[block('lty_pay',cases([(cost,'add_political_power = -25')],'add_political_power = -50'))]
    for s in slots:
        trig.append(block(f'lty_free_{s}',cv(f'slot_{s}_id',0),cv(f'cooldown_{s}',0)))
        trig.append(block(f'lty_can_remove_{s}',effect('can_pay'),cv(f'slot_{s}_id',0,'>')))
        effects.append(block(f'lty_remove_{s}',cond(yes(effect(f'can_remove_{s}')),effect('pay'),
                       setv(f'slot_{s}_id',0),cases([(cost,setv(f'cooldown_{s}',45))],setv(f'cooldown_{s}',90)),
                       effect('recalculate_all_modifiers'),effect('update_panels'))))
    for k,m in members.items():
        trig.append(block('lty_active_'+k,OR(*(cv(f'slot_{s}_id',m['id']) for s in slots))))
        trig.append(block('lty_can_hire_'+k,effect('can_pay'),NOT(active(k)),OR(*(effect(f'free_{s}') for s in slots))))
        effects.append(block('lty_hire_'+k,cond(yes(effect('can_hire_'+k)),effect('pay'),
           cases([(effect(f'free_{s}'),setv(f'slot_{s}_id',m['id'])) for s in slots]),
           cond(NOT(has('served_'+k)),flag('served_'+k),ask(k) if k=='shiguang' else reset(k,personal[k][0])),
           effect('recalculate_all_modifiers'),effect('update_panels'))))
    trig.append(block('lty_can_start_finale',can_start_finale()))
    write('common/scripted_triggers/lty_triggers.txt','\n\n'.join(trig))
    start=['is_ai = no',NOT(has('initialized'))]
    init=[flag('initialized'),flag('balance_130'),setv('tab',1),setv('t4_count',0),cases([(rule('HARDCORE'),setv('scale_factor',0.75)),(rule('RELAXED'),setv('scale_factor',1.5))],setv('scale_factor',1))]
    for s in slots:init.extend([setv(f'slot_{s}_id',0),setv(f'cooldown_{s}',0)])
    for k in [*members,'finale']:init.extend([reset(k),setv('timer_'+k,0)])
    # Keep .12 for old saves only. Retire its old timer outside the init guard.
    # The original popup, including its default option, cannot commit a route.
    legacy=cond(yes(NOT(has('manual_finales'))),flag('manual_finales'),
                cond(AND(cv('timer_finale',0,'>'),effect('can_start_finale')),
                     setv('timer_finale',0),clear('wait_choice_finale'),
                     cond(NOT(pending('finale')),flag('ask_finale'),'country_event = { id = lty_choice.12 }')))
    # A pre-1.2.2 save can already have the spirit attached without its new
    # daily-gain variable. Rebuild from earned flags once, without re-hiring.
    missing_gain=OR(*(AND(cv(f'slot_{s}_id',members['yuming']['id']),
                          NOT(f'has_variable = lty_s{s}_compliance_gain')) for s in slots))
    # Old saves keep their occupants, choices, clocks and paid flags.
    refresh_gain=cond(yes(OR(NOT(has('balance_130')),AND(done('ym_t2'),missing_gain))),
                      flag('balance_130'),effect('recalculate_all_modifiers'))
    effects.append(block('lty_init',cond(' '.join(start),*init,effect('recalculate_all_modifiers'),effect('update_panels')),legacy,refresh_gain))
    # UI snapshots are derived values. Only the member's own progress is authoritative.
    update=[]
    for s in slots:
        def copy(k=None):
            return join(*(setv(f's{s}_{var}','lty_'+var+'_'+k if k else 0) for var in ('next','prog','total','timer')))
        update.append(cases([(cv(f'slot_{s}_id',m['id']),copy(k)) for k,m in members.items()],copy()))
        update.extend([setv(f's{s}_frame',1),cond(cv(f's{s}_total',0,'>'),
                setv(f's{s}_frame',f'lty_s{s}_prog'),f'multiply_variable = {{ lty_s{s}_frame = 30 }}',
                f'divide_variable = {{ lty_s{s}_frame = lty_s{s}_total }}',f'round_variable = lty_s{s}_frame',plus(f's{s}_frame'))])
    effects.append(block('lty_update_panels',*update))
    events=['add_namespace = lty_choice']
    for number,(c,(k,a,b)) in enumerate(choices.items(),1):
        options=[]
        for side,i in [('a',a),('b',b)]:
            action='choose_'+c+'_'+side
            if c=='finale':
                effects.append(block('lty_'+action,cond(yes(pending(c)),stop_ask(c),flag('open') if side=='b' else '')))
                effects.append(block('lty_start_finale_'+side,
                    cond(AND(has('open'),effect('can_start_finale')),stop_ask(c),
                         flag('route_finale_'+side),reset(k,i),effect('update_panels'))))
            else:
                effects.append(block('lty_'+action,cond(yes(pending(c)),stop_ask(c),flag('route_'+c+'_'+side),reset(k,i),effect('update_panels'))))
            options.append(block('option',f'name = lty_choice.{number}.{side}','ai_chance = { factor = '+('100' if side=='a' else '0')+' }',
                'custom_effect_tooltip = lty_'+i+'_tt',block('hidden_effect',effect(action))))
        events.append(block('country_event',f'id = lty_choice.{number}',f'title = lty_choice.{number}.t',f'desc = lty_choice.{number}.d',
            'picture = '+choice_sprite(a,b),'is_triggered_only = yes','timeout_days = 14',block('trigger','is_ai = no',pending(c)),*options))
    write('events/lty_choice_events.txt','\n\n'.join(events))
    for k in [*members,'finale']:
        steps=[]
        for i in (targets(k) if k in members else ['finale_a','finale_b']):
            # Flags are set before rewards and checked on both sides of a T4 race.
            guard=available(i) if i.startswith('end_') else NOT(done(i))
            reward=effect('reward_'+i) if nodes[i]['reward'] else ''
            # Only a successful transition can queue a report. Each ID identifies
            # its own node even if all three seats finish within the same tick.
            # Leave the immediate 14-day branch event first in the player's inbox.
            notice=f'country_event = {{ id = lty_complete.{N[i]} hours = 1 }}'
            steps.append((AND(nextis(k,i),guard),join(flag('done_'+i),reward,after(k,i),
                         effect('recalculate_all_modifiers'),flag('unread_'+i),notice)))
        effects.append(block('lty_tick_'+k,cond(yes(cv('next_'+k,0,'>')),plus('prog_'+k),
                    cond(NOT(cv('prog_'+k,'lty_total_'+k,'<')),cases(steps,reset(k))))))
    restore=[AND(cv(f'slot_{s}_id',0,'>'),NOT('has_dynamic_modifier = { modifier = lty_dm_slot_'+str(s)+' }')) for s in slots]
    restore.append(AND(OR(done('finale_a'),done('finale_b')),NOT('has_dynamic_modifier = { modifier = lty_dm_finale }')))
    restore.append(AND(active('sailor'),NOT(cv('navy_snapshot_k','deployed_navy_manpower_k'))))
    # on_war fires only for the first war. Check the snapshot until the
    # last offensive front closes, even if a defensive war is still running.
    restore.append(AND(active('sanyueyu'),OR(
        AND('has_offensive_war = yes',NOT(cv('war_state',2))),
        AND('has_war = yes has_offensive_war = no',NOT(cv('war_state',1))),
        AND('has_war = no',NOT(cv('war_state',0))))))
    daily=[effect('init'),cond(OR(*restore),effect('recalculate_all_modifiers')),
           cond(has('pending_slots'),effect('flush_pending_slots')),
           cond(OR(done('yh_t1'),done('yh_t2a'),done('rk_t1')),effect('sync_permanent_awards'))]
    for s in slots:daily.append(cond(cv(f'cooldown_{s}',0,'>'),plus(f'cooldown_{s}',-1)))
    # Separate countdown guarantees A even if an event is suppressed. Process before any new prompts.
    for c,(k,a,b) in choices.items():
        if c=='finale':continue
        daily.append(cond(pending(c),plus('timer_'+k,-1),cond(cv('timer_'+k,1,'<'),effect('choose_'+c+'_a'))))
    daily.append(effect('tick_finale'))
    for s in slots:
        daily.append(cases([(cv(f'slot_{s}_id',m['id']),effect('tick_'+k)) for k,m in members.items()]))
    daily.append(effect('update_panels'))
    effects.append(block('lty_daily',cond('is_ai = no',*daily)))
    write('common/scripted_effects/lty_engine.txt','\n\n'.join(effects))
    write('common/on_actions/lty_on_actions.txt',block('on_actions',
        block('on_startup',block('effect',block('every_country','limit = { is_ai = no }',effect('init')))),
        block('on_daily',block('effect',cond('is_ai = no',effect('daily')))),
        block('on_war_relation_added',block('effect',
             cond(yes(active('sanyueyu')),effect('recalculate_all_modifiers')),
             block('FROM',cond(yes(active('sanyueyu')),effect('recalculate_all_modifiers'))))),
        *(block(hook,block('effect',cond(yes(has('initialized')),effect('recalculate_all_modifiers')))) for hook in ['on_war','on_peace','on_monthly'])))
if __name__=='__main__': emit()
