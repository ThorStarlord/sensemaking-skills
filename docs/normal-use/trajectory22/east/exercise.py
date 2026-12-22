import sys, runpy, tempfile, subprocess, json
from pathlib import Path
from bridge import expand, resume, sha256
fixture = runpy.run_path('tests/test_call_migration.py')
trial, git = fixture['trial'], fixture['git']
old = fixture['REQUIRED']
new = "def price(amount): return amount"
first, last = 'price(value=5)', 'price(amount=5)'
with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as scratch:
    d = Path(scratch)
    _, blocked = trial(d, old, new, first, last)
    print(blocked['status'], blocked['reasons'])
    bridge = expand(old, new, blocked)
    (d/'second').mkdir()
    root, plan = trial(d/'second', old, bridge, first, last, "assert price(value=5)==5")
    print(plan['status'], plan['reasons'])
    assert plan['status']=='ORDER_FOUND'
    for step in plan['steps']:
        git(root, 'apply', '-', data=step['patch'].encode())
        for path in ['client.py','late.py']:
            subprocess.run([sys.executable,'-B',path],cwd=root,check=True)
        print(step['path'])
    actual = (root/'api.py').read_text()
    digest = sha256(actual.encode()).hexdigest()
    record = dict(expanded=digest,target=sha256(new.encode()).hexdigest(),supported=['late','client'])
    record = json.loads(json.dumps(record))
    assert resume(actual,record,new,dict(late=first,client=last)) == ('KEEP',['late'])
    assert resume(actual,record,new,dict(client=last)) == ('CHECK_SUPPORT',['late'])
    assert resume(actual,record,new,dict(client=last),['late'])[0]=='REVIEW_CONTRACTION'
    assert resume(actual+'#',record,new,dict(client=last))[0]=='REPLAN'
    assert resume(actual,record,new,dict(client='price(*x)',late=first))[0]=='UNKNOWN'
    subprocess.run([sys.executable,'-B','-c',"""from api import price
assert price(None) is price(amount=None) is price(value=None) is None
for kw in [{},dict(value=1,amount=2)]:
    try: price(**kw)
    except TypeError: pass
    else: raise AssertionError
"""], cwd=root,check=True)
    (root/'api.py').write_text(new+'\n')
    result = subprocess.run([sys.executable,'-B','late.py'],cwd=root,capture_output=True)
    assert result.returncode and b"unexpected keyword argument" in result.stderr
    print('early contraction breaks late.py as predicted')
    for invalid in [new+' + 1',new.replace('amount)', 'amount=0)')]:
        try: expand(old,invalid,blocked)
        except ValueError: pass
        else: raise AssertionError
