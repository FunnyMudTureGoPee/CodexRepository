"""Build a portable local test archive and compare every member with the validated tree."""
from spec import *
from engine import choice_pictures
from zipfile import ZipFile, ZIP_DEFLATED
from hashlib import sha256
def report(name):return json.loads((BUILD/f'{name}.json').read_text(encoding='utf-8'))
def release():
    index=report('validation')
    assert index['strict_code_index'] and index['ok'] and index['total_errors']==index['total_warnings']==0
    assert Path(index['mod_root']).resolve()==MOD.resolve()
    assert report('audit')['ok'] and report('logic')['ok']
    assert report('audit')['stats']['completion_events']==len(nodes)
    assert report('completion/fit')['ok'] and report('completion/test')['nodes']==len(nodes)
    gfx,language=report('gfx'),report('loc')
    assert not any(gfx[n] for n in ('missing_textures_count','missing_sprites_count','unregistered_images_count'))
    assert [v['id'] for v in gfx['orphan_sprites']]==['GFX_lty_portrait_yuebingchuan']
    assert language['missing_count']==0 and language['token_issue_count']==0
    assert all(len(item['files'])==2 and {p.split('/')[1] for p in item['files']}=={'simp_chinese','english'} for item in language['duplicate'])
    dist=ROOT/'dist'
    dist.mkdir(exist_ok=True)
    base='lty_inner_circle'
    desc=(MOD/'descriptor.mod').read_text(encoding='utf-8').rstrip()+'\n'
    (dist/f'{base}.mod').write_text(desc+f'path="{MOD.as_posix()}"\n',encoding='utf-8',newline='\n')
    version=re.search(r'(?m)^version="(\d+\.\d+\.\d+)"$',desc)[1]
    zipfile=dist/f'LTY-Inner-Circle-{version}-HOI4-1.20.zip'
    relief=report('painted/relief_map')
    assert len({(item['group'],item['node']) for item in relief})==70
    files={base+'/'+f.relative_to(MOD).as_posix():f.read_bytes() for f in sorted(MOD.rglob('*')) if f.is_file()}
    assert len(files)==report('audit')['stats']['files']
    files[base+'.mod']=(desc+f'path="mod/{base}"\n').encode('utf-8')
    assert all('/national_focus/' not in k and not k.endswith(('.json','.py','.ps1','.exe','.dll','.zip')) for k in files)
    with ZipFile(zipfile,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for name,data in files.items():z.writestr(name,data)
    with ZipFile(zipfile,'r') as z:
        assert not z.testzip() and sorted(z.namelist())==sorted(files)
        for name,data in files.items():assert data==z.read(name)
        for item in relief:
            path=f"{base}/gfx/interface/lty/{item['group']}/{item['node']}.tga"
            assert sha256(z.read(path)).hexdigest()==item['sha256'], path
        medical=z.read(base+'/gfx/interface/lty/focuses/sy_t2.tga')
        assert medical==(ROOT/'docs/relief/tga-90/sy_t2.tga').read_bytes()
        for key in [*nodes,*choice_pictures]:
            tile='gfx/interface/events/lty/'+key+'.tga'
            assert z.read(base+'/'+tile)==(BUILD/'completion/pictures'/tile).read_bytes()
        print('Verified',len(nodes),'completion emblems and',len(choice_pictures),'pairs against the event artwork.')
        print('Verified 70 relief icons in archive including the two-braid March Rain.')
    digest=sha256(zipfile.read_bytes()).hexdigest()
    (dist/'SHA256SUMS.txt').write_text(''.join(
        f'{sha256(p.read_bytes()).hexdigest()}  {p.name}\n'
        for p in sorted(dist.glob('LTY-Inner-Circle-*-HOI4-1.20.zip'))),encoding='ascii')
    print('Verified all',len(files),'files in',zipfile,'SHA-256',digest)
if __name__=='__main__':release()
