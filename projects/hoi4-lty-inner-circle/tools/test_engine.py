"""Exercise generated Clausewitz effects, not a duplicate scheduling algorithm.
External rewards are counted, not simulated. This does not emulate HOI4's renderer or rounding."""
import re,operator,collections,json
from engine import MOD,BUILD,nodes,members,goals,choices,N
def parse(path):
    src=re.sub(r'(?m)#.*','',path.read_text(encoding='utf-8-sig'))
    tokens=iter(re.findall(r'"[^"]*"|[{}=<>]|[^\s{}=<>"]+',src))
    def group(nested=False):
        a=[]
        for k in tokens:
            if k=='}':
                assert nested
                return a
            op,v=next(tokens),next(tokens)
            assert op in ('=','<','>'),(k,op,v)
            a.append((k,op,group(True) if v=='{' else v.strip('"')))
        assert not nested
        return a
    return group()
def asdict(seq): return {k:v for k,_,v in seq}
trig=asdict(parse(MOD/'common/scripted_triggers/lty_triggers.txt'))
effects=asdict(parse(MOD/'common/scripted_effects/lty_engine.txt')+parse(MOD/'common/scripted_effects/lty_recalc_modifiers.txt'))
on=asdict(asdict(parse(MOD/'common/on_actions/lty_on_actions.txt'))['on_actions'])
events={asdict(v)['id']:v for k,_,v in parse(MOD/'events/lty_choice_events.txt') if k=='country_event'}
cmp={'=':operator.eq,'<':operator.lt,'>':operator.gt}
class Country:
    def __init__(self,rule='STANDARD',dlc=True,ai=False):
        self.ai=ai; self.pp=5000; self.rule=rule; self.war=False; self.offensive=False; self.dlc=dlc
        self.vars={'deployed_navy_manpower_k':10,'max_manpower_k':200}
        self.flags=set();self.dm=set();self.ideas=set();self.rewards=collections.Counter();self.events=[]
        self.call('init')
    def num(self,x):
        if x in self.vars:return self.vars[x]
        return float(x)
    def check(self,t):
        k,op,v=t
        if k=='is_ai':return self.ai==(v=='yes')
        if k=='has_war':return self.war==(v=='yes')
        if k=='has_offensive_war':return (self.war and self.offensive)==(v=='yes')
        if k=='has_dlc':return v in self.dlc if isinstance(self.dlc,set) else self.dlc
        if k=='has_game_rule':return asdict(v)['option']==self.rule
        if k=='has_political_power':return cmp[op](self.pp,self.num(v))
        if k=='has_country_flag':return v in self.flags
        if k=='has_variable':return v in self.vars
        if k=='has_dynamic_modifier':return (v if isinstance(v,str) else asdict(v)['modifier']) in self.dm
        if k=='has_idea':return v in self.ideas
        if k=='check_variable':
            a,o,b=v[0]
            return cmp[o](self.vars.get(a,0),self.num(b))
        if k=='AND':return self.test(v)
        if k=='OR':return any(map(self.check,v))
        if k=='NOT':return not self.test(v)
        if k in trig:return self.test(trig[k])==(v=='yes')
        raise ValueError(t)
    def test(self,v):return all(map(self.check,v))
    def run(self,seq):
        hit=False
        for k,op,v in seq:
            if k in ('if','else_if','else'):
                if k=='if':hit=False
                if not hit and (k=='else' or self.test(v[0][2])):
                    hit=True
                    self.run(v if k=='else' else v[1:])
            elif k in effects:self.run(effects[k])
            elif k.startswith('lty_reward_'):self.rewards[k[11:]]+=1
            elif k in ('lty_sync_permanent_awards','force_update_dynamic_modifier'):pass
            elif k=='country_event':self.events.append(asdict(v)['id'])
            elif k=='set_country_flag':self.flags.add(v)
            elif k=='clr_country_flag':self.flags.discard(v)
            elif k=='add_ideas':self.ideas.add(v)
            elif k=='remove_ideas':self.ideas.discard(v)
            elif k=='add_political_power':self.pp+=self.num(v)
            elif k=='add_dynamic_modifier':self.dm.add(asdict(v)['modifier'])
            elif k=='remove_dynamic_modifier':self.dm.discard(asdict(v)['modifier'])
            elif k=='round_variable':self.vars[v]=round(self.num(v))
            elif k=='clamp_variable':
                var=asdict(v)['var'];self.vars[var]=max(0,min(1,self.vars[var]))
            elif k in ('set_variable','add_to_variable','multiply_variable','divide_variable'):
                a,_,b=v[0]; n=self.num(b)
                self.vars[a]=n if k=='set_variable' else {'add_to_variable':operator.add,'multiply_variable':operator.mul,'divide_variable':operator.truediv}[k](self.num(a),n)
            else:raise ValueError((k,v))
    def call(self,k):self.run(effects['lty_'+k])
    def days(self,n):
        for _ in range(n):self.run(asdict(on['on_daily'])['effect'])
    def choose(self,c,side):
        eid='lty_choice.'+str(list(choices).index(c)+1)
        assert eid in self.events and self.test(asdict(events[eid])['trigger']), (c,self.flags)
        opt=[v for k,_,v in events[eid] if k=='option']['ab'.index(side)]
        self.run(asdict(opt)['hidden_effect'])
    def v(self,k):return self.vars['lty_'+k]
    def has(self,k):return 'lty_'+k in self.flags
    def hire(self,k):self.call('hire_'+k)
    def remove(self,s):self.call('remove_'+str(s))
    def recalc(self):self.call('recalculate_all_modifiers')
    def pick_finale(self,side):
        """Simulate the player opening the board and clicking the actual button."""
        ctl=asdict(parse(MOD/'common/scripted_guis/lty_inner_circle_gui.txt')[0][2])
        if not self.has('open'):
            self.run(asdict(asdict(ctl['lty_topbar_window_controller'])['effects'])['lty_open_click'])
        panel=asdict(ctl['lty_inner_circle_window_controller'])
        button='lty_node_finale_'+side+'_pick'
        assert self.test(panel['visible'])
        for part in ('_visible','_click_enabled'):
            assert self.test(asdict(panel['triggers'])[button+part])
        self.run(asdict(panel['effects'])[button+'_click'])
def run():
    seen=set()
    for k in members:
        for side in 'ab':
            c=Country()
            c.hire(k)
            for step in range(4):
                if c.has('wait_choice_'+k):c.choose(k if step<3 else 'agenda_'+k,side)
                target=next(i for i,num in N.items() if num==c.v('next_'+k))
                n=nodes[target]
                assert n['tier']==step+1 and (n['member']==k or target in goals[k])
                c.days(n['days']-1)
                assert not c.has('done_'+target)
                c.days(1)
                assert c.has('done_'+target)
                seen.add(target)
                assert bool(n['reward'])==(c.rewards[target]==1)
            assert c.has('owner_'+target+'_'+k) and c.v('t4_count')==1 and c.v('next_'+k)==0
            snapshot=c.vars.copy(); c.recalc()
            assert c.vars==snapshot
            c.remove(1)
            assert not c.dm and not c.ideas
            c.hire(k);c.days(2)
            assert c.v('t4_count')==1 and all(x==1 for x in c.rewards.values())
    for side in 'ab':
        c=Country()
        for k in ('v4','v4j','yuming'):c.hire(k)
        c.days(70);c.choose('v4','a')
        c.days(105);c.choose('v4j','b')
        c.days(105);c.choose('agenda_yuming','a')
        c.days(140)
        assert c.has('owner_end_p1_v4') and c.has('owner_end_p2_v4j')
        assert c.v('t4_count')==2 and c.v('next_yuming')==0
        assert 'lty_choice.12' not in c.events and c.v('next_finale')==0
        c.days(180)
        assert c.v('next_finale')==c.v('prog_finale')==0
        c.pick_finale(side);c.days(139)
        assert 'lty_dm_finale' not in c.dm
        c.days(1);seen.add('finale_'+side)
        before=c.pp
        for s in (1,2,3): c.remove(s)
        assert c.dm=={'lty_dm_finale'} and c.v('cooldown_1')==(45 if side=='a' else 90)
        assert before-c.pp==(75 if side=='a' else 150)
        c.days(int(c.v('cooldown_1')));c.hire('v4')
        assert before-c.pp==(100 if side=='a' else 200)
    assert seen==set(nodes),set(nodes)-seen
    c=Country(ai=True);c.hire('rock');c.days(3)
    assert not c.flags and c.pp==5000 and not c.dm
    c=Country();c.pp=49.9;c.hire('v4');assert not c.v('slot_1_id')
    c.pp=50;c.hire('v4');c.remove(1);assert c.v('slot_1_id')==1 and c.pp==0
    c.pp=500;c.hire('v4');assert c.pp==500
    c.days(41);c.remove(1);c.days(20);c.hire('v4');assert c.v('slot_2_id')==1
    c.days(29);assert c.has('ask_v4') and c.rewards['v4_t1']==1
    c.days(14);assert c.v('next_v4')==N['v4_t2a']
    c.call('choose_v4_b');assert c.v('next_v4')==N['v4_t2a']
    c=Country()
    for k in ('shiguang','eshifu','sanyueyu'):c.hire(k)
    c.choose('shiguang','b');c.days(280);c.choose('agenda_shiguang','a');c.choose('agenda_eshifu','b')
    c.days(142);assert c.v('t4_count')==1 and c.has('owner_end_i1_shiguang') and not c.has('done_end_i2')
    # The first political mandate is claimed while the second applicant is on leave.
    c=Country();c.hire('v4');c.days(70);c.choose('v4','b');c.hire('yuming')
    c.days(280);c.choose('agenda_yuming','a');c.days(40);c.remove(2);c.days(30)
    assert c.has('owner_end_p1_v4') and c.v('next_yuming')==N['end_p2'] and c.v('prog_yuming')==0
    c.hire('yuming');c.days(140)
    assert c.has('owner_end_p2_yuming') and not c.has('ask_finale')
    c.remove(1);c.remove(3);c.days(14);c.days(140)
    assert not c.dm and c.v('next_finale')==0
    c.pick_finale('a');c.days(140)
    assert c.dm=={'lty_dm_finale'} and c.has('done_finale_a')
    # Rival mandates complete in slot order and a stale event cannot unlock the opposite charter.
    c=Country();c.hire('sailor');c.hire('quanyu');c.hire('potianguang')
    c.days(175);c.choose('sailor','b');c.days(105)
    for k,side in [('sailor','b'),('quanyu','a'),('potianguang','a')]:c.choose('agenda_'+k,side)
    c.days(141);c.call('choose_agenda_quanyu_a')
    assert c.has('owner_end_m2_sailor') and c.v('t4_count')==1 and not c.has('done_end_m1') and c.v('next_quanyu')==0
    for rule,scale in [('HARDCORE',.75),('STANDARD',1),('RELAXED',1.5)]:
        for dlc in (True,False):
            c=Country(rule,dlc)
            for k in ['sanyueyu','v4j','rock']:c.hire(k)
            c.days(175);c.choose('v4j','a');c.days(105)
            assert abs(c.v('s1_consumer_goods_factor')+.1*scale)<1e-6
            for w in [True,False]:
                c.war=w;c.run(asdict(on['on_war' if w else 'on_peace'])['effect'])
                assert abs(c.v('s1_consumer_goods_factor')+(0 if w else .1*scale))<1e-6
            assert c.v('s2_air_volunteer_cap')==2 and c.v('s2_send_volunteer_size')==2
            assert c.v('s3_operative_slot')==int(dlc)
    print('PASS: 55 nodes, 24 paths, T4 contention, both finales, AI, cooldowns, pauses, timeout, 3 scales x 2 DLC profiles, war and peace.')
if __name__=='__main__':run()
