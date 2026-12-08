import sys,json,copy,tempfile,subprocess,os,sqlite3
from pathlib import Path
os.chdir(Path(__file__).resolve().parent.parent)
sys.path.insert(0,str(Path('scripts').resolve()))
import workflow
from workflow import validate,find,save,load,migrate,db_path
base=json.loads(Path('references/workflow.example.json').read_text());validate(base)
for change in [lambda d:d.update(status='completed'),lambda d:d['todos'][1].update(id=d['todos'][0]['id']),lambda d:d['todos'][0].update(status='blocked'),lambda d:d.update(updated_at='yesterday')]:
 d=copy.deepcopy(base);change(d)
 try:validate(d)
 except ValueError:pass
 else:raise AssertionError('accepted invalid checkpoint')
done=copy.deepcopy(base);done.update(status='completed',next_action=None)
for t in done['todos']:t.update(status='completed',note='Acceptance verified')
validate(done)
with tempfile.TemporaryDirectory() as tmp:
 home=Path(tmp)/'home';os.environ['HOME']=str(home);env=os.environ.copy()
 root=Path(tmp)/'work';root.mkdir();assert not db_path().exists()
 stored=copy.deepcopy(base);stored['workspace']=str(root);stored['baseline']=[]
 invalid=copy.deepcopy(stored);invalid['status']='completed'
 try:save(invalid)
 except ValueError:pass
 else:raise AssertionError('save accepted invalid checkpoint')
 assert not db_path().exists()
 save(stored);assert db_path()==home/'.local/state/impy/workflow.sqlite3' and db_path().is_file()
 assert load(stored['workflow_id'])==stored;assert find(root)==[stored['workflow_id']]
 other=copy.deepcopy(stored);other['workflow_id']='other';other['workspace']='/somewhere/else';other['goal']='other goal'
 save(other);changed=copy.deepcopy(stored);changed['goal']='changed';save(changed)
 assert load('other')['goal']=='other goal' and load(stored['workflow_id'])['goal']=='changed'
 assert find(root)==[stored['workflow_id']] and 'other' in find('/somewhere/else')
 save({**done,'workspace':str(root)})
 assert load(base['workflow_id'])['next_action'] is None and load(base['workflow_id'])['todos'][0]['note']=='Acceptance verified'
 try:save(invalid)
 except ValueError:pass
 else:raise AssertionError('save accepted invalid checkpoint')
 assert load(base['workflow_id'])['next_action'] is None and load('other')['goal']=='other goal'
 legacy=root/'legacy.json';legacy.write_text(json.dumps(stored));migrate(legacy)
 assert legacy.exists() and load(stored['workflow_id'])==stored and load('other')['workflow_id']=='other'
 conn=sqlite3.connect(db_path());assert conn.execute('PRAGMA journal_mode').fetchone()[0]=='delete'
 assert conn.execute('PRAGMA user_version').fetchone()[0]==1;conn.close()
 script='scripts/workflow.py';src=root/'doc.json';src.write_text(json.dumps(stored))
 saved=subprocess.run([sys.executable,script,'save',str(src)],capture_output=True,text=True,env=env)
 assert saved.returncode==0 and str(db_path()) in saved.stdout,saved.stderr
 checked=subprocess.run([sys.executable,script,'validate',stored['workflow_id']],capture_output=True,text=True,env=env)
 assert checked.returncode==0 and checked.stdout.strip()=='Valid checkpoint',checked.stderr
 piped=subprocess.run([sys.executable,script,'save'],input=json.dumps(stored),capture_output=True,text=True,env=env)
 assert piped.returncode==0,piped.stderr
 found=subprocess.run([sys.executable,script,'find',str(root)],capture_output=True,text=True,env=env)
 assert found.returncode==0 and found.stdout.splitlines()==[stored['workflow_id']],found.stdout
 rejected=subprocess.run([sys.executable,script,'validate','missing'],capture_output=True,text=True,env=env)
 assert rejected.returncode!=0 and 'No workflow missing' in rejected.stderr
 stale_home=Path(tmp)/'stale';os.environ['HOME']=str(stale_home)
 stale=db_path();stale.parent.mkdir(parents=True)
 conn=sqlite3.connect(stale);conn.execute('PRAGMA user_version=2');conn.commit();conn.close()
 try:find(root)
 except ValueError as error:assert 'unsupported checkpoint version 2' in str(error)
 else:raise AssertionError('accepted unsupported database')
print('PASS: active/completed, four invalid states, fixed sqlite database, discovery, migrate')
skill=Path('SKILL.md').read_text();desc=skill.split('---',2)[1]
assert 'Do not use for a generic fix' in desc and '看了个乐子' in desc
assert 'Linus review' in desc and 'invokes Impy, impy, or 乐子' in desc
assert 'not a pass' in skill and 'workflow.sqlite3' in skill and 'Do not invent time estimates' in skill
analysis=Path('references/analysis.md').read_text()
assert '[Conclusion]' in analysis and '[Facts]' in analysis and '[Inferences]' in analysis and '[Unknowns]' in analysis
assert 'Omit empty sections' in analysis
print('PASS: description exclusions, gotchas, analysis output')
import re
for p in [Path('SKILL.md'),*Path('references').glob('*.md')]:
 for link in re.findall(r'\]\(([^)]+)\)',p.read_text()):assert (p.parent/link).exists(),(p,link)
print('PASS: all links')
