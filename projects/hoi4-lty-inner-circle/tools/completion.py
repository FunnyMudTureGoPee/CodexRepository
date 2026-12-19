"""Compile player-only completion reports with the installed HOI4 event-card writer.

Only data is supplied to the event writer. Each completion has a stable ID, so
an older popup can never start describing a different member's latest work.
"""
from __future__ import annotations
import csv
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from engine import ROOT, BUILD, MOD, N, nodes, members, block, write, choice_pictures, choice_sprite
import tooltip as tt

WORK = BUILD / 'completion'
PICTURES = WORK / 'pictures'
CLI = Path.home()/'.codex/skills/hoi4-mod-maker/bin/windows-x64/hoi4skill.exe'
COPY = json.loads((ROOT/'tools/dispatches.json').read_text(encoding='utf-8-sig'))
NS = 'lty_complete'
HOVER = ('悬停下方选项可查看效果明细。','Hover over the response for details.')
INVITE = ('终章已解锁。可随时在核心圈底部点选，无时间限制。','Finales unlocked. Choose one at the bottom of the council at any time.')
GFX = Path('interface/lty_complete_event_pictures.gfx')
EVENTS = Path('events/lty_complete_events.txt')
assert list(COPY)==list(N) and len(N)==55


def variants(key):
    """(variant, trait condition, trigger). Specific cases precede the default."""
    if key in ('sg_t3a','end_i2'):
        return [('pending','base','has_country_flag = lty_pending_slots_'+key),('base','base','')]
    if key in ('ai_t2','end_s1'):
        kind='land' if key=='ai_t2' else 'nuclear'
        cases=[('built','gtd',f'has_dlc = "{tt.dlc["gtd"]}" NOT = {{ has_country_flag = lty_report_fallback_{kind}_facility }}'),
               ('no_site','gtd',f'has_dlc = "{tt.dlc["gtd"]}"')]
        if key=='end_s1':
            cases=[('ai_'+case,'ai_gtd','has_country_flag = lty_owner_end_s1_ai '+test)
                   for case,_,test in cases]+cases
        return cases+[('no_gtd','no_gtd','')]
    active=next((r['condition'] for r in tt.rows[key] if r['condition'] in tt.dlc),None)
    if not active:
        return [('base','base','')]
    cases=[(active,active,f'has_dlc = "{tt.dlc[active]}"')]
    if key=='yh_t1':
        cases.append(('no_site','no_lar','has_country_flag = lty_report_fallback_radar'))
    return cases+[('no_'+active,'no_'+active,'')]


def grant(key,rate,case,lang):
    """One-time results, including substitution already selected at award time."""
    pct=tt.number(rate*100)+'%'
    if key in ('sg_t3a','end_i2'):
        factories=('民用工厂 +2。','2 civilian factories. ')[lang] if key=='end_i2' else ''
        slots=(('4 个建筑槽待收复核心州后补发。','4 slots pending control of a core state.')
               if case=='pending' else ('核心州合计增加 4 个建筑槽。','4 building slots in core territory.'))
        return factories+slots[lang]
    if key in ('sl_t1','sl_t3a'):
        return (('海军船坞 +2，海军经验 +40。','2 dockyards and +40 navy XP.') if key=='sl_t1'
                else ('海军船坞 +2。','2 dockyards.'))[lang]
    if key=='ai_t2':
        return (('陆战研究设施 +1。','1 land warfare research facility.') if case=='built' else
                (f'设施改为 2 次电子或工业科研加成（{pct}）。',f'In lieu of the facility, 2 × {pct} for electronics or industry.'))[lang]
    if key=='end_s1':
        case=case.removeprefix('ai_')
        site=(('核研究设施 +1。','1 nuclear facility. ') if case=='built' else
              (f'设施改为 1 次电子或工业科研加成（{pct}）。',f'In lieu of the facility, 1 × {pct} for electronics or industry. '))
        return site[lang]+(f'另获 1 次核能或空天科研加成（{pct}）。',f'Also 1 × {pct} for nuclear or aerospace research.')[lang]
    if key in ('yh_t1','yh_t2a','rk_t1'):
        if case=='lar':
            return {
                'yh_t1':('情报机构及空军部门已就绪，永久特工槽 +1。','Agency and Air Force Department ready. +1 permanent operative slot.'),
                'yh_t2a':('永久特工槽 +1。','+1 permanent operative slot.'),
                'rk_t1':('情报机构已就绪，已解锁「心理战」，永久特工槽 +1。','Agency ready. Psychological Warfare unlocked. +1 permanent operative slot.')
            }[key][lang]
        dec=tt.number(rate*(15 if key=='yh_t2a' else 20))+'%'
        extra={'yh_t2a':('',''),'rk_t1':('政治点数 +75。','+75 political power.'),
               'yh_t1':((f'雷达站改为 1 次雷达或电子科研加成（{pct}）。',f'1 × {pct} radar or electronics research bonus instead of radar.')
                         if case=='no_site' else ('雷达站 +1 级。','+1 radar level.'))}
        return (('永久解密能力 +'+dec+'。','Permanent decryption +'+dec+'. ')[lang]+extra[key][lang]).strip()
    text=tt.reward(key,rate,lang)
    if key=='v4_t3a':
        text=text.replace('核心地区获得','获得').replace('in core territory','').replace(' .','.')
    return text


def trait_lines(key,rate,profile,lang):
    # Render the branch applicable to this country, retaining explicit peace qualifiers.
    sep=('，',', ')[lang]
    if profile=='base':
        return tt.stats(key,rate,lang).splitlines()
    if profile=='ai_gtd':
        return [tt.stats(key,rate,lang,'gtd','ai'),('设施建速已计入机密研究基地','Facility speed already granted at stage 2')[lang]]
    entries=tt.stats(key,rate,lang,profile).split(sep)
    return [sep.join(entries[i:i+2]) for i in range(0,len(entries),2)]


def compose(key,rate,case,profile,lang):
    n=nodes[key]
    if n['member']:
        k=n['member']
        who=(members[k]['name'],tt.profiles[k][0])[lang]
        byline=(f'{who}  ·  第{n["tier"]}阶段',f'{who}  ·  Stage {n["tier"]}')[lang]
    elif n['tier']==4:
        byline=('全权归属','Mandate awarded to')[lang]+'  [LtyOwner'+key+']'
    else:
        byline=('声律中枢  ·  全域终章','Resonance Council  ·  Finale')[lang]
    byline+=('  ·  '+str(n['days'])+(' 日',' days')[lang])
    story=COPY[key][lang]
    gift=grant(key,rate,case,lang)
    details=trait_lines(key,rate,profile,lang)
    headline=('任内新增','In office') if n['tier']<5 else ('永久生效','Permanent')
    paper=[byline,story,'']
    tip=[]
    if gift:
        short={'v4_t3a':('民用工厂 +2，解锁「国民慰问」决议。','2 civilian factories. A Message of Solidarity unlocked.'),
               'end_s2':('政治点数 +100，解锁「电波文化攻势」决议。','+100 PP. Culture on the Airwaves unlocked.')}
        paper.append(('一次性奖励   ','Award   ')[lang]+short.get(key,(gift,gift))[lang])
        tip+=[('§H一次性奖励§!','§HOn completion§!')[lang],gift]
    tip+=[('§H仅完成者在任时生效§!','§HActive while the finisher holds office§!')[lang]
          if n['tier']!=5 else ('§H永久国家精神§!','§HPermanent national spirit§!')[lang],*details]
    summary=('，',', ')[lang].join(re.sub('§.', '',s) for s in details)
    paper.append(headline[lang]+'   '+summary)
    if key=='finale_a':
        terms=('任免各需 25 政治点数，撤换冷却缩短至 45 日。','Appointments and dismissals now cost 25 PP. Cooldown falls to 45 days.')[lang]
        paper.append(terms)
        tip.append(terms)
    paper.append('[LtyMandateFooter]' if n['tier']==4 else HOVER[lang])
    return '\n'.join(paper),'\n'.join(tip)


def define(fn,options):
    return block('defined_text','name = '+fn,
        *(block('text','trigger = { '+test+' }' if test else '', 'localization_key = '+target)
          for test,target in options))


def write_catalog(previews):
    """Readable bilingual references for the normal rule with DLC and valid sites."""
    out=['# 声律中枢 · 55 份国策完成简报','',
         '以下按标准倍率、三项 DLC 启用且可安排建设时的效果展示。共享全权的得主仅作示例，实际文案读取本国完成者。游戏内悬停回应可查看详细数值和决议说明。','']
    tabs=['全域终章','政局与外交','工业与民生','科研与暗战','三军与锋芒']
    prev=None
    for k,node in nodes.items():
        if node['tab']!=prev:
            prev=node['tab']
            out+=['## '+tabs[prev],'']
        p=next(p for p in previews if p['id']==k and p['variant'].startswith('normal_')
               and p['variant']!='normal_pending')
        out+=['### '+p['title'][0],'']
        for lang in (0,1):
            if lang:
                out+=['<details><summary>'+p['title'][1]+'</summary>','']
            out.extend(['  \n'.join(p['body'][lang].splitlines()[:-1]),'','**'+p['option'][lang]+'**',''])
            if lang:out+=['</details>','']
    (ROOT/'docs/COMPLETIONS.md').write_text('\n'.join(out),encoding='utf8',newline='\n')


def content(pictures):
    texts={'lty_report_hover':HOVER,'lty_report_choose_finale':INVITE}
    functions=[define('LtyMandateFooter',[('lty_can_start_finale = yes','lty_report_choose_finale'),
                                         ('','lty_report_hover')])]
    cards=[]
    previews=[]
    for k,num in N.items():
        n=nodes[k]
        base=f'{NS}.{num}'
        prefix={4:('全权确立','Mandate'),5:('终章完成','Finale')}.get(n['tier'],('国策完成','Completed'))
        title=[prefix[0]+' · '+n['title'],prefix[1]+' · '+tt.english[k]['title']]
        options=COPY[k][2:]
        assert len(options)==2 and all(options)
        fn='LtyReport'+tt.camel(k)
        hover='LtyReceipt'+tt.camel(k)
        pages,details=[],[]
        for slug,rate in tt.rates.items():
            for case,profile,trigger in variants(k):
                cond=' '.join(filter(None,[tt.rate_trigger(rate),trigger]))
                variant=slug+'_'+case
                stem=f'lty_notice_{k}_{variant}'
                body,full=zip(*(compose(k,rate,case,profile,j) for j in (0,1)))
                assert not any('§' in v for v in body)
                texts[stem]=body
                texts[stem+'_detail']=full
                pages.append((cond,stem))
                details.append((cond,stem+'_detail'))
                proof=list(body)
                if n['tier']==4:
                    people= (('ai',) if case.startswith('ai_') else ('yehangxing',)) if k=='end_s1' else tt.owners[k]
                    for j in (0,1):
                        longest=max(((members[p]['name'],tt.profiles[p][0])[j] for p in people),key=len)
                        proof[j]=proof[j].replace('[LtyOwner'+k+']',longest).replace('[LtyMandateFooter]',INVITE[j])
                previews.append(dict(id=k,variant=variant,title=title,body=proof,option=options))
        assert not pages[-1][0] and all(q for q,_ in pages[:-1])
        functions.extend((define(fn,pages),define(hover,details)))
        texts[base+'.t']=title
        texts[base+'.d']=[f'[{fn}]']*2
        texts[base+'.a']=options
        tip=f'lty_notice_{k}_tt'
        texts[tip]=[f'[{hover}]']*2
        cards.append('\n'.join([
            '事件：'+title[0], '类型：国家事件', '命名空间：'+NS, '标题：'+title[0],
            '描述：'+texts[base+'.d'][0], '图片：'+pictures[k],
            f'触发：is_ai = no has_country_flag = lty_done_{k} has_country_flag = lty_unread_{k}',
            '选项A：'+options[0], '效果A：custom_effect_tooltip = '+tip,
            f'隐藏效果A：clr_country_flag = lty_unread_{k}']))
    (WORK/'pages.json').write_text(json.dumps(previews,ensure_ascii=False,indent=2),encoding='utf8')
    write_catalog(previews)
    (WORK/'cards.txt').write_text('\n\n'.join(cards)+'\n',encoding='utf8')
    return texts,functions


def cli(*args):
    run=subprocess.run([str(CLI),*map(str,args)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',errors='replace')
    if run.returncode:
        raise RuntimeError(run.stdout[-2000:])


def publish():
    cli('register-gfx-icons','--mod-root',PICTURES,'--prefix',NS,'--category','event','--output',WORK/'graphics.json')
    gfx=json.loads((WORK/'graphics.json').read_text(encoding='utf8'))
    pics={Path(e['texturefile']).stem:e['sprite_name'] for e in gfx['entries']}
    assert set(pics)==set(nodes)|set(choice_pictures) and len(set(pics.values()))==len(pics) and not gfx['assets_skipped']
    for key,(a,b) in choice_pictures.items():
        assert pics[key]==choice_sprite(a,b),(key,pics[key])
    texts,functions=content(pics)
    # Isolate the card writer from previous runs and the separate choice namespace.
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        stage=Path(temp)
        shutil.copyfile(MOD/'descriptor.mod',stage/'descriptor.mod')
        shutil.copytree(PICTURES/'interface',stage/'interface')
        cli('apply-event-cards','--input',WORK/'cards.txt','--mod-root',stage,'--prefix',NS)
        raw=(stage/EVENTS).read_text(encoding='utf-8-sig')
        ids=re.findall(r'(?m)^\s*id\s*=\s*(\S+)',raw)
        assert ids==[f'{NS}.{num}' for num in N.values()] and raw.count('is_triggered_only = yes')==len(N)
        assert raw.count('is_ai = no')==len(N) and 'tag =' not in raw
        loc,=(stage/'localisation/simp_chinese').glob('*.yml')
        generated=dict(re.findall(r'(?m)^\s*([\w.]+):\d*\s+"([^"]*)"',loc.read_text(encoding='utf-8-sig')))
        assert len(generated)==3*len(N)
        for key,value in generated.items():
            if texts[key][0]!=value: raise ValueError((key,value,texts[key][0]))
        shutil.copyfile(stage/EVENTS,MOD/EVENTS)
        shutil.copyfile(PICTURES/GFX,MOD/GFX)
    # Preserve the writer's exact event keys alongside the bilingual data-driven reports.
    write('common/scripted_localisation/lty_notices.txt','\n\n'.join(functions))
    for col,lang in enumerate(('simp_chinese','english')):
        lines=['l_'+lang+':']
        for key,vals in texts.items():
            text=vals[col].replace('\n',r'\n')
            assert '"' not in text and text.strip()
            lines.append(f' {key}:0 "{text}"')
        write(f'localisation/{lang}/lty_reports_l_{lang}.yml','\n'.join(lines),True)
    rows=[]
    for entry in gfx['entries']:
        rel=entry['texturefile']
        path=MOD/rel
        path.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(PICTURES/rel,path)
        art_nodes=choice_pictures.get(path.stem,(path.stem,))
        label=' / '.join(nodes[key]['title'] for key in art_nodes)
        rows.append([entry['sprite_name'],rel,210,176,1,label,hashlib.sha256(path.read_bytes()).hexdigest()])
    manifest=ROOT/'docs/ASSETS.csv'
    with manifest.open(encoding='utf-8-sig',newline='') as f:
        rest=[row for row in csv.reader(f) if not row[0].startswith('GFX_report_event_'+NS+'_')]
    with manifest.open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows(rest+rows)
    print(f'Published {len(ids)} completion cards, {len(rows)} event images and {len(texts)} bilingual keys.')


if __name__=='__main__':
    publish()
