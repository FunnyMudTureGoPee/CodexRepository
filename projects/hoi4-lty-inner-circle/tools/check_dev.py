"""Check an installed development entry without changing the player's playset or saves.

    python3.13 -B tools/check_dev.py "path/to/mod/lty_inner_circle.mod"
"""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile
from spec import MOD, ROOT, BUILD, members
from test_engine import Country, asdict, parse, N


def test_buttons():
    """Execute the handlers from the built player_context GUI in the offline simulator."""
    controllers=asdict(parse(MOD/'common/scripted_guis/lty_inner_circle_gui.txt')[0][2])
    top=asdict(controllers['lty_topbar_window_controller'])
    panel=asdict(controllers['lty_inner_circle_window_controller'])
    actions=asdict(top['effects']+panel['effects'])
    conditions=asdict(panel['triggers'])
    used=set()
    def click(c,key):
        assert c.test((top if key=='lty_open' else panel)['visible']),key
        for suffix in ('_visible','_click_enabled'):
            assert c.test(conditions.get(key+suffix,[])),key
        c.run(actions[key+'_click'])
        used.add(key+'_click')
    ai=Country(ai=True)
    assert not ai.test(top['visible']) and not ai.test(panel['visible'])
    for person,member in members.items():
        c=Country()
        assert not c.test(panel['visible'])
        click(c,'lty_open')
        click(c,'lty_tab_'+str(member['tab'])+'_button')
        pp=c.pp
        click(c,'lty_member_'+person+'_hire')
        assert c.pp==pp-50 and c.v('slot_1_id')==member['id']
        click(c,'lty_close')
        assert not c.test(panel['visible'])
        click(c,'lty_open')
        click(c,'lty_open')
        assert not c.test(panel['visible'])
    c=Country()
    click(c,'lty_open')
    click(c,'lty_tab_1_button')
    click(c,'lty_member_v4_hire')
    click(c,'lty_member_v4j_hire')
    click(c,'lty_tab_3_button')
    click(c,'lty_member_yehangxing_hire')
    c.days(70)
    assert 'lty_choice.2' in c.events and c.has('ask_v4')
    c.days(13)
    assert c.has('ask_v4')
    c.days(1)
    assert c.v('next_v4')==N['v4_t2a']
    for s in (1,2,3):
        click(c,f'lty_s{s}_fire')
        assert c.v(f'cooldown_{s}')==90
    for side in 'ab':
        c=Country()
        c.vars['lty_t4_count']=2
        click(c,'lty_open')
        click(c,'lty_node_finale_'+side+'_pick')
        assert c.v('next_finale')==N['finale_'+side] and c.v('prog_finale')==0
    assert set(actions)==used
    return len(used)


def run(launcher):
    folder=launcher.parent.parent
    def metadata(path):
        # Only top-level strings are needed. A descriptor also contains bare tags.
        return dict(re.findall(r'(?m)^\s*(\w+)\s*=\s*"([^"]*)"',path.read_text(encoding='utf-8-sig')))
    descriptor=metadata(launcher)
    internal=metadata(MOD/'descriptor.mod')
    assert Path(descriptor['path']).resolve()==MOD.resolve(), 'Launcher points elsewhere'
    for field in ('name','version','supported_version'):
        assert descriptor[field]==internal[field],field
    config=json.loads((folder/'dlc_load.json').read_text(encoding='utf-8-sig'))
    enabled=any(Path(m).name==launcher.name for m in config.get('enabled_mods',[]))
    archive=ROOT/'dist'/f"LTY-Inner-Circle-{internal['version']}-HOI4-1.20.zip"
    files={p.relative_to(MOD).as_posix():p for p in MOD.rglob('*') if p.is_file()}
    with ZipFile(archive) as pack:
        assert {m.split('/',1)[1] for m in pack.namelist() if m.startswith('lty_inner_circle/')}==set(files)
        for name,source in files.items():
            assert source.read_bytes()==pack.read('lty_inner_circle/'+name),name
    setup=folder/'logs/setup.log'
    observed=[]
    if setup.exists():
        observed=[line.strip() for line in setup.read_text(encoding='utf-8-sig',errors='replace').splitlines()
                  if '/lty_' in line]
    current=bool(observed and setup.stat().st_mtime>=max(p.stat().st_mtime for p in files.values()))
    result=dict(launcher=str(launcher),source=str(MOD),version=internal['version'],enabled_in_dlc_load=enabled,
                files_checked=len(files),simulated_handlers=test_buttons(),first_v4_choice='lty_v4_t2a',
                setup_log_mentions=observed,setup_log_newer_than_build=current)
    (BUILD/'dev.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('launcher',type=Path)
    run(parser.parse_args().launcher.resolve(strict=True))
