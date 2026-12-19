"""Prevent regression to a growth multiplier on Eastern Melody's T2/T3."""
import json
from math import isclose
import re
from spec import BUILD, MOD, members
from test_engine import Country, asdict, parse


def run():
    dms=asdict(parse(MOD/'common/dynamic_modifiers/lty_dynamic_modifiers.txt'))
    for slot in (1,2,3):
        fields=asdict(dms[f'lty_dm_slot_{slot}'])
        assert fields['compliance_gain']==f'lty_s{slot}_compliance_gain'
        assert 'compliance_growth' not in fields
        assert fields['compliance_growth_on_our_occupied_states']==f'lty_s{slot}_compliance_growth_on_our_occupied_states'
    lang={}
    for name in ('english','simp_chinese'):
        lang[name]={k:text for f in (MOD/'localisation'/name).glob('*.yml')
            for k,text in re.findall(r'(?m)^\s+([\w.]+):0 "(.*)"',f.read_text(encoding='utf-8-sig'))}
    cases=0
    for rule,slug,first,total in [('STANDARD','normal',.02,.05),('HARDCORE','hard',.015,.0375),
                                  ('RELAXED','relaxed',.03,.075)]:
        for stage,increment in [('ym_t2',first),('ym_t3',round(total-first,5))]:
            for language,term in [('english','Daily compliance gain'),('simp_chinese','每日顺从度增长')]:
                for key in (f'lty_perks_{stage}_{slug}',f'lty_bound_{stage}_{slug}_base',
                            f'lty_notice_{stage}_{slug}_base',f'lty_notice_{stage}_{slug}_base_detail'):
                    text=re.sub('§.', '',lang[language][key])
                    assert re.search(re.escape(f'{term} +{increment}')+r'(?![0-9%.])',text), (key,text)
        for slot in (1,2,3):
            for dlc in (False,True):
                c=Country(rule,dlc)
                for person in ('v4j','eshifu')[:slot-1]:c.hire(person)
                c.hire('yuming')
                assert c.v(f'slot_{slot}_id')==members['yuming']['id']
                field=f's{slot}_compliance_gain'
                def check(amount):
                    assert all(isclose(c.v(f's{s}_compliance_gain'),amount if s==slot else 0)
                               for s in (1,2,3))
                check(0)
                c.days(70);check(0)
                for stage,amount in [('ym_t2',first),('ym_t3',total)]:
                    c.days(104);check(0 if stage=='ym_t2' else first)
                    c.days(1);check(amount)
                    assert c.has('done_'+stage)
                    # Simulate an old save with an attached spirit, earned flags and
                    # the old unreferenced rate variable, but no additive one.
                    del c.vars['lty_'+field]
                    c.vars[f'lty_s{slot}_compliance_growth']=amount
                    previous=(c.pp,c.events.copy(),c.rewards.copy(),c.flags.copy(),c.v('prog_yuming'))
                    c.call('init');check(amount)
                    c.recalc();c.recalc();check(amount)
                    assert previous==(c.pp,c.events,c.rewards,c.flags,c.v('prog_yuming'))
                    cases+=1
                c.remove(slot);check(0)
                c.days(90);c.hire('yuming');check(total)
    return dict(ok=True,stage_checks=cases,slots=3,profiles=3,old_save_refresh=True,
                daily_gain_standard=[0,0,.02,.05],dismissed=0)


if __name__=='__main__':
    result=run()
    dest=BUILD/'gain'
    dest.mkdir(exist_ok=True)
    (dest/'testing.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print('Eastern Melody PASS',result)
