from layout import *
ui=[]
dynamic=[]
actions=[]
checks=[]
properties=[]
loc={}
evt={}
def word(k,zh,en=None):
    loc[k]=[zh,zh if en is None else en]
    return k
def player_key(value):
    # A player_context window has no scoped text localizer. Let ordinary
    # localisation resolve scripted text inside named keys, including tooltips.
    if value.startswith('[') and value.endswith(']'):
        return word('lty_gui_'+value[1:-1].lower(),value)
    return value
def dynamic_text(k,rows,default):
    def opt(test,value):
        return block('text','trigger = { '+test+' }' if test else '',f'localization_key = "{value}"')
    dynamic.append(block('defined_text','name = '+k,*(opt(a,b) for a,b in rows),opt('',default)))
    return '['+k+']'
def show(name,test):
    if test: checks.append(block(name+'_visible',test))
def box(name,x,y):return f'name = "{name}"\nposition = {{ x = {x} y = {y} }}'
def pic(name,spr,x,y,test='',scale=1,tip='',image='',frame=''):
    props=join('image = "'+image+'"' if image else '', 'frame = '+frame if frame else '')
    if props:properties.append(block(name,props))
    show(name,test)
    ui.append(block('iconType',box(name,x,y),f'spriteType = "GFX_lty_{spr}"','scale = '+str(scale) if scale!=1 else '',
              'pdx_tooltip = "'+player_key(tip)+'"' if tip else 'alwaystransparent = yes'))
def button(name,spr,x,y,act,tip='',test='',enabled=''):
    show(name,test)
    actions.append(block(name+'_click',cond(yes(enabled),act)))
    if enabled:checks.append(block(name+'_click_enabled',enabled))
    ui.append(block('buttonType',box(name,x,y),'quadTextureSprite = "GFX_lty_ui_'+spr+'"',
             'pdx_tooltip = "'+player_key(tip)+'"' if tip else '','clicksound = click_default'))
def text(name,x,y,w,key,test='',font='hoi_16mbs',style='center'):
    show(name,test)
    ui.append(block('instantTextBoxType',box(name,x,y),f'font = "{font}"',f'text = "{player_key(key)}"',
         'format = '+style,'maxWidth = '+str(w),'maxHeight = 24','alwaystransparent = yes'))
def gui(name,pos,w,h,top=False):
    base=block('containerWindowType',box(name,*pos),f'size = {{ width = {w} height = {h} }}',
         'orientation = center_up' if top else 'orientation = center\nmoveable = yes\nclick_to_front = yes',
         '' if top else 'background = { name = "lty_board" spriteType = "GFX_lty_ui_board" }',*ui)
    sg=block(name+'_controller','context_type = player_context','window_name = "'+name+'"',
          'parent_window_token = top_bar' if top else '','ai_enabled = { always = no }',
          block('visible','is_ai = no','' if top else has('open')),block('effects',*actions),
          block('triggers',*checks) if checks else '',block('properties',*properties) if properties else '')
    for a in (ui,actions,checks,properties):a.clear()
    return block('guiTypes',base),sg
def form():
    tip=json.loads((BUILD/'tooltip.json').read_text(encoding='utf-8'))
    word('lty_title','天依共鸣中枢 · 核心圈','TIANYI   /   RESONANCE COUNCIL')
    word('lty_exit','关闭核心圈','Close the council')
    word('lty_rate_std','标准核心圈  ×1.0','Standard   ×1.0')
    word('lty_rate_high','应援强化  ×1.5','Encore   ×1.5')
    word('lty_rate_low','硬核平衡  ×0.75','Hardcore   ×0.75')
    word('lty_empty','空席','Vacant')
    word('lty_ready','点击下方徽章任命','Select a badge below')
    word('lty_complete','任内议程已完成','Agenda complete')
    word('lty_wait','等待抉择','Awaiting a choice')
    word('lty_cool','调整中','Reorganising')
    word('lty_strike','本页终极互斥，先完成者定纲','Exclusive mandates. The first to finish sets policy.')
    word('lty_share','共享终极各限一次，归完成者所有','Each mandate belongs to its first finisher.')
    word('lty_need','§R政治点数不足§!','§RInsufficient political power§!')
    word('lty_busy','§Y暂无可用槽位§!','§YNo available seat§!')
    word('lty_price','50 PP')
    word('lty_cheap','25 PP')
    word('lty_remove_price','撤换  50 PP','Dismiss  50 PP')
    word('lty_remove_cheap','撤换  25 PP','Dismiss  25 PP')
    word('lty_removal','撤换花费 50 政治点数，席位冷却 90 日。\n保留个人进度和一次性奖励，暂停任职特质。','Spend 50 political power to vacate the seat for 90 days.\nProgress and one-time rewards remain. Active traits lapse.')
    word('lty_removal_a','撤换花费 25 政治点数，席位冷却 45 日。\n保留个人进度和一次性奖励，暂停任职特质。','Spend 25 political power to vacate the seat for 45 days.\nProgress and one-time rewards remain. Active traits lapse.')
    word('lty_hire','点击任命至首个空席，花费 [LtyCost]。','Click to appoint to the first open seat for [LtyCost].')
    word('lty_serving','§C在任中§!   需要更换成员时，请使用顶部对应席位的撤换按钮。','§CIn office§!   Use the dismissal button on the matching seat to make a change.')
    word('lty_end_wait','点击任一终章开始','Click either finale')
    word('lty_finale_locked','完成任意两项全权后解锁','Complete two mandates to unlock')
    word('lty_finale_pick','点击图标或铭牌开始。无需政治点数，不占席位。\n选定后另一项锁定，不能改选。','Click the emblem or nameplate to begin. No PP or seat is required.\nYour choice locks the other finale and cannot be changed.')
    word('lty_finale_progress_tt','推进中  [?lty_prog_finale|0] / 140 日','In progress  [?lty_prog_finale|0] / 140 days')
    word('lty_finale_invite','§G全域终章已解锁。点击底部任一终章开始，无选择时限。§!','§GFinales unlocked. Click either finale at the bottom to start. No deadline.§!')
    word('lty_end_lock','终极  [?lty_t4_count|0] / 2','Mandates  [?lty_t4_count|0] / 2')
    word('lty_end_done','终章已生效','Finale in force')
    word('lty_end_progress','终章  [?lty_prog_finale|0] / 140 日','Finale  [?lty_prog_finale|0] / 140 days')
    word('lty_finale_caption','全域终章','GRAND FINALE')
    for k,z,e in [('active','推进中','In progress'),('done','已完成','Completed'),('off','待推进','Pending'),('locked','路线已锁定','Route locked')]:
        word('lty_state_'+k,z,e)
    dynamic_text('LtyCost',[(cost,'lty_cheap')],'lty_price')
    dynamic_text('LtyHireHint',[(NOT(OR(*(effect(f'free_{s}') for s in slots))),'lty_busy'),(NOT(effect('can_pay')),'lty_need')],'lty_hire')
    dynamic_text('LtyRemoveHint',[(cost,'lty_removal_a')],'lty_removal')
    dynamic_text('LtyRemoveLabel',[(cost,'lty_remove_cheap')],'lty_remove_price')
    dynamic_text('LtyRate',[(rule('HARDCORE'),'lty_rate_low'),(rule('RELAXED'),'lty_rate_high')],'lty_rate_std')
    ready=effect('can_start_finale')
    dynamic_text('LtyFinaleStatus',[(OR(cost,done('finale_b')),'lty_end_done'),(ready,'lty_end_wait'),(cv('next_finale',0,'>'),'lty_end_progress')],'lty_end_lock')
    summary='\n'.join(f'§H0{s}§!  [LtyName{s}]  /  [LtyTask{s}]   [LtyDays{s}]' for s in slots)
    word('lty_entry_tt','§Y天依共鸣中枢 · 核心圈§!\n'+summary+'\n\n点击查看人选、任命与议程。','§YTianyi · Resonance Council§!\n'+summary+'\n\nClick to manage the council.')
    word('lty_entry_ready',*(t+'\n\n'+hint for t,hint in zip(loc['lty_entry_tt'],loc['lty_finale_invite'])))
    entry=dynamic_text('LtyEntryTip',[(ready,'lty_entry_ready')],'lty_entry_tt')
    button('lty_open','open',0,0,join(effect('init'),cases([(has('open'),clear('open'))],flag('open'))),entry)
    pic('lty_finale_available','ui_choice_marker',41,0,ready)
    top,s1=gui('lty_topbar_window',(-29,78),58,39,True)
    write('interface/lty_topbar_button.gui',top)
    text('lty_heading',240,6,560,'lty_title',font='hoi_20b')
    text('lty_rate',75,9,220,'[LtyRate]',style='left')
    text('lty_fee',750,9,218,word('lty_fee_text','任免   [LtyCost]','Cabinet changes   [LtyCost]'),style='right')
    button('lty_close','close',988,5,clear('open'),'lty_exit')
    def art_for(k,kind):
        # The 156x210 seat cards and 90x90 appointment medals change in sync.
        return [(test,f'GFX_lty_{kind}_{image}') for test,image in portraits(k)]
    for s,x in zip(slots,sx):
        slot=f'slot_{s}_id'
        occupied=cv(slot,0,'>')
        cool=cv(f'cooldown_{s}',0,'>')
        dynamic_text(f'LtyName{s}',[(cv(slot,m['id']),'lty_member_'+k) for k,m in members.items()],'lty_empty')
        dynamic_text(f'LtyTask{s}',[(cool,'lty_cool'),(cv(slot,0),'lty_ready'),(cv(f's{s}_timer',0,'>'),'lty_wait')]+
              [(cv(f's{s}_next',num),'lty_'+i) for i,num in N.items() if nodes[i]['tier']<5],'lty_complete')
        f=f'lty_s{s}'
        word(f+'_cool',f'[?lty_cooldown_{s}|0] 日',f'[?lty_cooldown_{s}|0] d')
        word(f+'_wait',f'[?{f}_timer|0] 日',f'[?{f}_timer|0] d')
        word(f+'_days',f'[?{f}_prog|0] / [?{f}_total|0] 日',f'[?{f}_prog|0] / [?{f}_total|0] d')
        dynamic_text(f'LtyDays{s}',[(cool,f+'_cool'),(cv(f's{s}_timer',0,'>'),f+'_wait'),(cv(f's{s}_total',0,'>'),f+'_days')],word('lty_dash','—'))
        dynamic_text(f'LtyCard{s}',[(cv(slot,m['id'])+' '+test,sp) for k,m in members.items() for test,sp in art_for(k,'portrait')],'GFX_lty_ui_empty')
        dynamic_text(f'LtyCardTip{s}',[(cv(slot,m['id']),'lty_member_'+k+'_tt') for k,m in members.items()],'lty_entry_tt')
        pic(f+'_portrait','ui_empty',x+7,40,scale=.36,tip=f'[LtyCardTip{s}]',image=f'[LtyCard{s}]')
        text(f+'_member',x+78,42,235,word(f+'_name',f'§H0{s}§!   [LtyName{s}]'),font='hoi_18mbs',style='left')
        text(f+'_task',x+78,67,236,f'[LtyTask{s}]',style='left')
        text(f+'_time',x+213,44,105,f'[LtyDays{s}]',style='right')
        pic(f+'_progress','ui_progress',x+76,100,frame=f'lty_s{s}_frame')
        button(f+'_fire','dismiss',x+210,90,effect('remove_'+str(s)),'[LtyRemoveHint]',occupied,effect('can_remove_'+str(s)))
        text(f+'_fire_label',x+210,94,112,'[LtyRemoveLabel]',occupied)
    for t,(cn,en) in enumerate([('政局与外交','State & Diplomacy'),('工业与民生','Industry & Welfare'),('科研与暗战','Science & Intelligence'),('三军与锋芒','Armed Forces')],1):
        key=word('lty_tab_'+str(t),cn+'  (3)',en+'  (3)')
        x=16+(t-1)*253
        test=cv('tab',t)
        button(key+'_button','tab',x,124,setv('tab',t),'lty_strike' if t in (2,4) else 'lty_share')
        pic(key+'_light','ui_tab_on',x,124,test)
        text(key+'_label',x,130,250,key,font='hoi_18mbs')
        pic(key+'_links','ui_links_'+str(t),0,0,test)
    for k,m in members.items():
        x=cols[(m['id']-1)%3]
        tab=cv('tab',m['tab'])
        root='lty_member_'+k
        images=art_for(k,'medal')
        prop=dynamic_text('LtyMedal'+k.capitalize(),images[:-1],images[-1][1]) if len(images)>1 else ''
        pic(root+'_art',images[-1][1].removeprefix('GFX_lty_'),x-45,medal_y,tab,image=prop)
        mandate=OR(*(own(i,k) for i in goals[k]))
        for state,test in [('active',active(k)),('locked',AND(NOT(active(k)),NOT(mandate))),('done',AND(NOT(active(k)),mandate))]:
            pic(root+'_'+state,'ui_'+state+'_170',x-85,member_bar_y,tab+' '+test)
        pause=word(root+'_resuming',f'保留进度  [?lty_prog_{k}|0] / [?lty_total_{k}|0] 日\\n[LtyHireHint]',f'Saved progress  [?lty_prog_{k}|0] / [?lty_total_{k}|0] days\\n[LtyHireHint]')
        dynamic_text('LtySeatHint'+k,[(active(k),'lty_serving'),(cv('prog_'+k,0,'>'),pause)],word('lty_hire_hint','[LtyHireHint]'))
        text(root+'_label',x-80,member_bar_y+4,160,root,tab)
        button(root+'_hire','hit',x-85,medal_y,effect('hire_'+k),root+'_tt',tab,effect('can_hire_'+k))
    for i,n in nodes.items():
        x,y,w=placement(i)
        tab=cv('tab',n['tab']) if n['tab'] else ''
        root='lty_node_'+i
        conds=[(done(i),'done'),(working(i),'active')]
        other=''
        if n['side']:
            other=has('route_'+n['member']+'_'+('a' if n['side']=='b' else 'b'))
        if n['tier']==4 and n['tab'] in (2,4):other=done(i[:-1]+('2' if i[-1]=='1' else '1'))
        if n['tier']==5:
            alt='finale_a' if i.endswith('b') else 'finale_b'
            other=OR(done(alt),nextis('finale',alt))
        if other:conds.append((other,'locked'))
        if n['tier']==5:
            state=dynamic_text('LtyState'+i,[(done(i),'lty_state_done'),
                (working(i),'lty_finale_progress_tt'),(other,'lty_state_locked'),
                (ready,'lty_finale_pick')],'lty_finale_locked')
        else:
            state=dynamic_text('LtyState'+i,[(a,'lty_state_'+b) for a,b in conds],'lty_state_off')
        if n['tier']==4:
            suffix=dynamic_text('LtyOwner'+i,[(own(i,k),'lty_member_'+k) for k in owners(i)],'lty_dash')
            state+='    /    '+suffix
        node_tt=word(root+'_tt',*[a+'\n\n§H'+state+'§!' for a in tip['lty_'+i+'_tt']])
        states=[('active',working(i)),('done',done(i))]
        if n['tier']==5:states.append(('ready',ready))
        states.append(('locked',NOT(OR(*(v for _,v in states)))))
        for stat,test in states:
            show_when=tab+' '+test
            if stat!='locked':pic(root+'_'+stat+'_ring','ui_'+stat+'_ring',x-37,icon_center(i)[1]-37,show_when)
            pic(root+'_'+stat+'_bar',f'ui_{stat}_{w}',x-w//2,bar_y(i),show_when,tip=node_tt)
        pic(root+'_icon','focus_'+i,x-focus_size(i)//2,y,scale=focus_scale(i),tip=node_tt,test=tab)
        label='lty_'+i
        if w==148:
            short={'v4_t2a':'Civil Service','v4_t3a':'Radio Bonds','v4_t2b':'Appointments','v4_t3b':'War Powers','vj_t3a':'Observers','vj_t3b':'Free Ports','sg_t1a':'Daylight Works','sg_t2a':'Chemical Zones','sg_t3a':'Civil Mandate','sg_t1b':'War Supplies','sg_t2b':'Standardisation','sg_t3b':'Arms Mandate','yh_t2a':'Covert Network','yh_t3a':'Night Patrol','yh_t2b':'Rocketry','yh_t3b':'Long-Range Air','sl_t3a':'Blue Water','sl_t3b':'Wolf Packs'}
            label=word(label+'_small',n['title'],short[i])
        text(root+'_title',x-w//2+3,bar_y(i)+5,w-6,label,tab)
        if n['tier']==5:
            # Put a single hit target above the icon, nameplate and caption.
            button(root+'_pick','pick_finale',x-w//2,y,effect('start_'+i),node_tt,ready,ready)
    text('lty_end_title',419,641,202,'lty_finale_caption',font='hoi_20b')
    text('lty_end_time',407,673,226,'[LtyFinaleStatus]')
    main,s2=gui('lty_inner_circle_window',(-520,-360),1040,720)
    write('interface/lty_inner_circle.gui',main)
    write('common/scripted_guis/lty_inner_circle_gui.txt',block('scripted_gui',s1,s2))
    write('common/scripted_localisation/lty_scripted_loc.txt','\n\n'.join(dynamic))
    (BUILD/'ui.json').write_text(json.dumps(loc,indent=2,ensure_ascii=False),encoding='utf-8')
if __name__=='__main__':form()
