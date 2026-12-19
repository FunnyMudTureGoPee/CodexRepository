"""Read the emitted scripts and exercise notices without running the game."""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import re

from spec import MOD, BUILD, nodes, members
from engine import N
from test_engine import Country, parse, asdict, effects
from test_rewards import World
from tooltip import dlc, owners, rates, camel
from preview import select_key

WORK=BUILD/'completion'
blocks={asdict(v)['id']:v for k,_,v in parse(MOD/'events/lty_complete_events.txt') if k=='country_event'}
def eid(k):return 'lty_complete.'+str(N[k])
def notices(c):return [i for i in c.events if i.startswith('lty_complete.')]
def shown(c,k):return c.test(asdict(blocks[eid(k)])['trigger'])


def read(c,k):
    assert shown(c,k) and c.events.count(eid(k))==1, k
    before=c.pp,c.vars.copy(),c.rewards.copy(),c.dm.copy(),c.events.copy(),c.flags-{'lty_unread_'+k}
    buttons=[v for field,_,v in blocks[eid(k)] if field=='option']
    assert len(buttons)==1
    button=asdict(buttons[0])
    assert set(button)=={'name','custom_effect_tooltip','hidden_effect'}
    assert button['custom_effect_tooltip']=='lty_notice_'+k+'_tt'
    c.run(button['hidden_effect'])
    assert not shown(c,k)
    assert before==(c.pp,c.vars,c.rewards,c.dm,c.events,c.flags)


def walk(seq):
    for k,_,v in seq:
        yield k,v
        if isinstance(v,list):yield from walk(v)


def check_routes():
    assert set(blocks)=={eid(k) for k in nodes}
    for name,body in effects.items():
        for field,sub in walk(body):
            if field=='country_event' and asdict(sub)['id'] in blocks:
                assert name.startswith('lty_tick_') and asdict(sub)['hours']=='1'
    seen=set()
    for member in members:
        for side in 'ab':
            c=Country()
            c.hire(member)
            for step in range(4):
                if c.has('wait_choice_'+member):
                    c.choose(member if step<3 else 'agenda_'+member,side)
                key=next(k for k,num in N.items() if num==c.v('next_'+member))
                c.days(nodes[key]['days']-1)
                assert not shown(c,key) and not c.has('done_'+key)
                c.days(1)
                assert c.has('done_'+key) and shown(c,key)
                if step==3:
                    assert select_key(c,'LtyOwner'+key)=='lty_member_'+member
                read(c,key)
                seen.add(key)
            c.remove(1)
            c.hire(member)
            c.recalc()
            c.days(5)
            assert len(notices(c))==4
    for side in 'ab':
        c=Country()
        for k in ('v4','v4j','yuming'):c.hire(k)
        c.days(70)
        assert len(notices(c))==3
        assert c.events.index('lty_choice.2')<c.events.index(eid('v4_t1'))
        for k in ('ym_t1','v4_t1','vj_t1'):read(c,k)
        assert c.has('ask_v4') and c.v('timer_v4')==14
        c.choose('v4','a');c.days(105);c.choose('v4j','b');c.days(105);c.choose('agenda_yuming','a')
        c.days(140)
        # Two mandates, one loser and one immediate finale choice.
        assert len(notices(c))==11 and 'lty_choice.12' not in c.events
        for k in ('end_p1','end_p2'):read(c,k)
        c.days(150)
        assert len(notices(c))==11 and c.v('next_finale')==0
        c.pick_finale(side)
        c.days(140)
        k='finale_'+side
        read(c,k)
        seen.add(k)
        assert c.has('done_'+k) and 'lty_dm_finale' in c.dm and len(notices(c))==12
        assert all(q==1 for q in Counter(notices(c)).values())
    assert seen==set(nodes)
    c=Country()
    for k in ('shiguang','eshifu','sanyueyu'):c.hire(k)
    c.choose('shiguang','b');c.days(280);c.choose('agenda_shiguang','a');c.choose('agenda_eshifu','b')
    c.days(142)
    assert notices(c).count(eid('end_i1'))==1 and eid('end_i2') not in notices(c)
    assert select_key(c,'LtyOwnerend_i1')=='lty_member_shiguang'
    c=Country()
    c.hire('v4');c.days(41);c.remove(1);c.days(20)
    assert not notices(c)
    c.hire('v4');c.days(29);c.remove(2)
    assert shown(c,'v4_t1')
    read(c,'v4_t1')
    c.days(14)
    assert c.v('next_v4')==N['v4_t2a'] and len(notices(c))==1
    # Old saves carry completed flags only. Recalculation must never backfill popups.
    c=Country()
    c.flags.update('lty_done_'+k for k in nodes)
    c.recalc();c.days(2)
    assert not notices(c) and not any(shown(c,k) for k in nodes)
    ai=Country(ai=True)
    ai.flags.update(c.flags|{'lty_unread_'+k for k in nodes})
    ai.days(90)
    assert not ai.events and not any(shown(ai,k) for k in nodes)


class LocalisedCountry(Country):
    def check(self,condition):
        if condition[0]=='has_dlc':return condition[2] in self.dlc
        return super().check(condition)


def check_variants():
    table={}
    for lang in ('simp_chinese','english'):
        src=(MOD/f'localisation/{lang}/lty_reports_l_{lang}.yml').read_text(encoding='utf-8-sig')
        table[lang]=dict(re.findall(r'(?m)^ +([\w.]+):0 "(.*)"',src))
    reached=set()
    runs=0
    for rule,scale in (('HARDCORE','hard'),('STANDARD','normal'),('RELAXED','relaxed')):
        for flags in product((False,True),repeat=3):
            enabled={name for name,on in zip(dlc.values(),flags) if on}
            for k,n in nodes.items():
                for displaced in ((False,True) if k in {'ai_t2','end_s1','yh_t1','sg_t3a','end_i2'} else (False,)):
                    c=LocalisedCountry(rule,enabled)
                    w=World(rule,enabled)
                    if displaced:w.states=[]
                    if n['reward']:w.award(k)
                    c.flags.update(w.flags)
                    if k=='end_s1':
                        c.flags.add('lty_owner_end_s1_ai' if dlc['aat'] in enabled else 'lty_owner_end_s1_yehangxing')
                    which=select_key(c,'LtyReport'+camel(k))
                    assert which.startswith(f'lty_notice_{k}_{scale}_')
                    assert select_key(c,'LtyReceipt'+camel(k))==which+'_detail'
                    if k in ('ai_t2','end_s1'):
                        case='no_gtd' if dlc['gtd'] not in enabled else ('no_site' if displaced else 'built')
                        assert which.endswith('_'+case),which
                        if k=='end_s1' and case!='no_gtd':
                            assert ('_ai_' in which) == c.has('owner_end_s1_ai')
                    if k=='yh_t1':
                        case='lar' if dlc['lar'] in enabled else ('no_site' if displaced else 'no_lar')
                        assert which.endswith('_'+case),which
                    if k in ('end_i2','sg_t3a'):
                        assert which.endswith('_pending')==displaced
                    for lang,loc in table.items():
                        assert loc[eid(k)+'.d']=='[LtyReport'+camel(k)+']'
                        assert loc['lty_notice_'+k+'_tt']=='[LtyReceipt'+camel(k)+']'
                        assert '§' not in loc[which] and '\u3000' not in loc[which]
                        assert '§H' in loc[which+'_detail']
                        if k in owners:assert '[LtyOwner'+k+']' in loc[which]
                        if k=='v4_t1':
                            assert '+50' in loc[which] and '+'+str(int(rates[scale]*10) if scale!='hard' else 7.5)+'%' in loc[which]
                        if k=='vj_t3a':assert loc[which].count('+2') >= 2 and '+4' not in loc[which]
                        if k=='finale_a':assert '25' in loc[which] and '45' in loc[which]
                    reached.add(which)
                    runs+=1
    expected={f"lty_notice_{p['id']}_{p['variant']}" for p in json.loads((WORK/'pages.json').read_text(encoding='utf8'))}
    assert reached==expected, expected-reached
    sizes=json.loads((WORK/'fit.json').read_text(encoding='utf8'))
    assert sizes['ok'] and not sizes['unknown_glyphs'] and sizes['variants']==len(expected)
    return dict(nodes=len(nodes),routes=24,variants=len(reached),reward_and_text_cases=runs,
                concurrent_seats=3,mutually_exclusive_mandate=True,finales=2,legacy_saves=True,
                player_only=True,no_award_on_acknowledgement=True)


if __name__=='__main__':
    check_routes()
    result=check_variants()
    (WORK/'test.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print('Completion notifications PASS',result)
