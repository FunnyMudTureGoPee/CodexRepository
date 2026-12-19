from pathlib import Path
import json, re
ROOT=Path(__file__).resolve().parents[1]
BUILD=ROOT/'build'
MOD=ROOT/'mod'
BUILD.mkdir(exist_ok=True)
spec=(ROOT/'CODEX_HANDOFF_SPEC.md').read_text(encoding='utf-8-sig').split('## 四、')[1].split('## 五、')[0]
members={}
nodes={}
for line in spec.splitlines():
    s=line.strip()
    match=re.match(r'#### (\d+)\. (.*?)（\x60(\w+)',s)
    if match:
        num,name,key=match.groups()
        members[key]=dict(id=int(num),key=key,name=name,tab=(int(num)-1)//3+1,role=s.split('——')[-1].split('【')[0])
    if s.startswith('- **入阁'):
        members[key]['initial']=s.split('：',1)[1]
    m=re.search(r'\*\*T([123])([AB]?)《(.*?)》（(\d+)日',s)
    t=re.search(r'\*\*\x60lty_((?:end_|finale_)\w+)\x60《(.*?)》',s)
    if m or t:
        if m:
            tier,side,title,days=m.groups()
            code='v4 ym vj sg es sy ai yh rk qy pt sl'.split()[int(num)-1]
            nid=f'{code}_t{tier}{side.lower()}'
            assert 'lty_' not in s or 'lty_'+nid in s
            owner=key
        else:
            nid,title=t.groups()
            tier,side,days,owner=(4 if nid.startswith('end') else 5),'',140,None
        assert nid not in nodes
        n=nodes[nid]=dict(id=nid,title=title,member=owner,tab=members[key]['tab'] if int(tier)<5 else 0,tier=int(tier),side=side.lower(),days=int(days),reward='',traits='')
    if '*描述*：' in s:
        n['desc']=s.split('*描述*：',1)[1].strip().removeprefix('「').removesuffix('」')
    if '*一次性*：' in s:
        n['reward']=s.split('*一次性*：')[1].split('*特质追加*：')[0].rstrip('； ')
    if '*特质追加*：' in s or '*永久国家精神*：' in s:
        n['traits']=s.split(' *永久国家精神*：')[-1].split('*特质追加*：')[-1]
assert len(nodes)==spec.count('*描述*：') and all(n['traits'] and n['desc'] for n in nodes.values())
# Current balance supersedes the handoff numbers. Preserve the original
# story, days, graph and award identities, but export only current traits.
balance=json.loads((ROOT/'tools/balance.json').read_text(encoding='utf8'))
assert set(balance)==set(members)|set(nodes)
for key,values in balance.items():
    assert values and all(isinstance(v,(int,float)) and v for v in values.values())
    if key in members:
        members[key]['initial']=values
    else:
        nodes[key]['traits']=values
nodes['end_p1']['reward']=nodes['end_p1']['reward'].replace('120','100')
nodes['yh_t2a']['reward']=nodes['yh_t2a']['reward'].replace('25%','15%')
def export():
    for name,data in [('nodes',nodes),('members',members)]:
        (BUILD/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':
    export()
    print(len(nodes), ' '.join(nodes))
