"""Assemble bilingual text, sprite definitions and one-to-one texture manifest."""
from layout import *
import shutil,hashlib,struct,csv
def read(stem):return json.loads((BUILD/(stem+'.json')).read_text(encoding='utf8'))
def scripts():
    out=MOD/'gfx/interface/lty'
    art={k:portraits(k) for k in members}
    medals={name for variants in art.values() for _,name in variants}
    dynamic_medals={name for variants in art.values() if len(variants)>1 for _,name in variants}
    # Verify the generated art before copying anything into the mod.
    for part,required in [('medals',medals),('focuses',set(nodes))]:
        actual={p.stem for p in (BUILD/'painted'/part).glob('*.tga')}
        if required!=actual:
            raise ValueError(f'{part}: missing {sorted(required-actual)}, unexpected {sorted(actual-required)}')
    for part in ('portraits','focuses','medals','spirits'):
        src=BUILD/('art' if part=='spirits' else 'painted')/part
        dest=out/part;dest.mkdir(exist_ok=True,parents=True)
        for file in src.glob('*.tga'):shutil.copyfile(file,dest/file.name)
    regs=[];rows=[];gfxloc={}
    for p in sorted(out.glob('*/*.tga')):
        folder=p.parent.name
        prefix={'portraits':'GFX_lty_portrait_','focuses':'GFX_lty_focus_','medals':'GFX_lty_medal_',
                'spirits':'GFX_idea_lty_','ui':'GFX_lty_ui_'}[folder]
        key=prefix+p.stem
        rel=p.relative_to(MOD).as_posix()
        frames=31 if p.stem=='progress' else 1
        regs.append(block('spriteType','name = "'+key+'"','texturefile = "'+rel+'"','noOfFrames = '+str(frames)))
        data=p.read_bytes()
        w,h=struct.unpack_from('<HH',data,12)
        rows.append([key,rel,w,h,frames,nodes.get(p.stem,{}).get('title',''),hashlib.sha256(data).hexdigest()])
        if folder=='portraits' or p.stem=='empty' or (folder=='medals' and p.stem in dynamic_medals):
            gfxloc[key]=[key,key]
    write('interface/lty_inner_circle.gfx',block('spriteTypes',*regs))
    with (ROOT/'docs/ASSETS.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f); writer.writerow(['GFX','relative_path','width','height','frames','node_title','sha256']);writer.writerows(rows)
    return gfxloc
def localisation(gfxloc):
    core=read('ui')|read('rewards')|read('support_loc')|gfxloc
    focuses=read('tooltip')
    for k in members:
        tt='lty_member_'+k+'_tt'
        focuses[tt]=[v.replace('[LtyHireHint]','[LtySeatHint'+k+']') for v in focuses[tt]]
    events={}
    def coreloc(k,z,e):core[k]=[z,e]
    coreloc('LTY_RULE_GROUP','声律中枢','Resonance Council')
    coreloc('LTY_RULE_TITLE','洛天依核心圈 · 强度','Tianyi Inner Circle · Strength')
    for label,z,e,value in [('STANDARD','标准核心圈','Standard','1.0'),('HARDCORE','硬核平衡','Hardcore','0.75'),('RELAXED','应援强化','Encore','1.5')]:
        coreloc('LTY_RULE_'+label,z+'  ×'+value,e+'  ×'+value)
        coreloc('LTY_RULE_'+label+'_DESC',f'核心圈正负百分比与小数词条乘以 {value}，整数奖励、花费、席位数及所需时间不变。',
            f'Multiply fractional bonuses and penalties by {value}. Whole quantities, costs, seats and durations stay fixed.')
    for s in slots:
        coreloc(f'lty_dm_slot_{s}',f'核心圈 · 槽位{"一二三"[s-1]}',f'Inner Circle · Seat {s}')
        coreloc(f'lty_dm_slot_{s}_desc',f'[LtyName{s}]\n[LtyTask{s}]   [LtyDays{s}]\n特质随任命生效，离任时自动撤回。',f'[LtyName{s}]\n[LtyTask{s}]   [LtyDays{s}]\nThese traits apply while the councillor holds office.')
    coreloc('lty_dm_finale','声律中枢 · 终章','Resonance Council · Finale')
    coreloc('lty_dm_finale_desc','议定的终章已成为长久国策，无需占用核心圈席位。','The final settlement stands regardless of who sits on the council.')
    detail=[
        ('两张工业蓝图','Two Industrial Blueprints','拾光展开两份图纸。一份在阳光下绘出炼油塔与新城，另一份在夜色中铺开连绵的军工车间。第一笔拨款将决定此后的工业路线。','Shiguang unrolls two plans. One shows refineries and new towns in the sun, the other a line of arsenals lit through the night. Our first appropriation sets the course.'),
        ('书办处的下一道命令','The Next Cabinet Order','案牍清完了，书办处的去向却还没有落定。她把工程师的预算案和军部的人事名册并排放在桌上。','The in-tray is empty. Our secretary places an engineer’s budget and a register of military appointments side by side. Which should the Secretariat take up?'),
        ('夜空里的两种信号','Two Signals in the Night','深夜的耳机里，一边是敌台换频前的杂音，另一边是火箭试车的倒数。夜航星只能把最精干的一班人派往一处。','The headphones carry a burst of enemy static and the countdown to a rocket test. Night Star can send her best team to only one of them.'),
        ('海关外的来信','Letters from Overseas','同一班邮船带来了两封邀请函。海外演习欢迎观察团列席，邻国的自由港则在等候我们的商贸代表。','Two invitations arrived on the same steamer. Our observers can attend manoeuvres abroad, or our trade delegation can negotiate access to a free port.'),
        ('海校的毕业航线','A Course for the Graduates','海图铺满了讲台。学员们可以登上改装后的主力舰，也可以跟随潜艇和登陆艇驶向敌军的补给线。','The chart covers the lectern. The cadets can board refitted capital ships or sail for enemy supply lines in submarines and landing craft.'),
        ('和声落向何处','A Mandate for the Council','地方议会希望乐鸣东方接过内政大印，海外使节却盼着她主持下一轮和谈。每项全权只能授予一人。','The provinces offer Eastern Melody the seal of domestic office. Our envoys want her to chair the next peace talks. Each mandate can belong to just one councillor.'),
        *[('工厂的两班汽笛','Two Factory Whistles','一列货车等在岔道口。钢材可以送往兵工厂，也可以运去建造新住宅。率先完成的纲领将决定全国的取舍。','A freight train waits at a junction. Its steel can supply an arsenal or build new homes. The first charter completed sets national policy.')]*2,
        *[('总参谋部的争论','The General Staff Debates','三军代表争论到天亮。是先建一座统一的指挥所，还是把经费用来培养前线军官？最先完成的一案将成为三军总纲。','The services debate until dawn. Do we fund a joint command post or train the next generation of field officers? The first plan completed binds all three services.')]*3,
        ('终章 · 同一首歌','Finale · One Song','两项全权已经落实。最后一份议案摊开在灯下，十二把椅子围着同一张桌。今后，是由中枢定下每一拍，还是让更多声音加入合奏？','Two mandates are in force. A final motion lies under the lamp, surrounded by twelve chairs. Will the Council set every beat or invite more voices into the ensemble?')]
    for i,(k,(_,a,b)) in enumerate(choices.items(),1):
        name='lty_choice.'+str(i)
        title,etitle,desc,edesc=detail[i-1]
        events[name+'.t']=[title,etitle]
        if k=='finale':
            # Save compatibility for the old popup. Both responses leave the
            # actual decision to the two controls at the bottom of the board.
            events[name+'.d']=['终章现由您在核心圈底部亲自选定。点击任一终章的徽章或铭牌，即可开始 140 日的议程。您可以随时决定，暂不选择不会推进。','The finale is now chosen on the council panel. Click either emblem or nameplate at the bottom to begin the 140-day agenda. There is no deadline.']
            events[name+'.a']=['稍后再议','Decide later']
            events[name+'.b']=['打开核心圈','Open the council']
            continue
        # Event paper is light. Inherit its dark body text in both languages.
        first_zh,first_en=focuses['lty_'+a]
        events[name+'.d']=[
            desc+f'\n\n14 日内未作选择，将自动采用「{first_zh}」。',
            edesc+f'\n\nIf you make no choice within 14 days, “{first_en}” will be selected automatically.']
        for side,key in [('a',a),('b',b)]:
            events[name+'.'+side]=focuses['lty_'+key]
    def emit(language,stem,entries,col):
        output=['l_'+language+':']
        for name,items in entries.items():
            v=items[col].replace('\r','').replace('\n',r'\n').replace('"',r'\"')
            output.append(' '+name+':0 "'+v+'"')
        write(f'localisation/{language}/lty_{stem}_l_{language}.yml','\n'.join(output),True)
    for stem,entries in [('core',core),('events',events),('focuses',focuses)]:
        emit('simp_chinese',stem,entries,0)
    en=core|events|focuses
    assert len(en)==len(core)+len(events)+len(focuses)
    emit('english','fallback',en,1)
    print(len(en),'keys per language')
if __name__=='__main__':localisation(scripts())
