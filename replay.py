import json, subprocess, hashlib, pathlib
from audit import assess, cases
root=pathlib.Path(__file__).resolve().parent
image=root/'pack/files.v5'
pin=json.loads((root/'pack/pin.json').read_text())
assert hashlib.sha256(image.read_bytes()).hexdigest()==pin['sha256']
log=json.loads((root/'proof/results.json').read_text())
assert set(log)==set(cases)
for k,entry in log.items():
    a,b,rule=cases[k]
    assert [list(row) for row in a]==entry['tickets']
    assert b==entry['target_pct']
    assert assess(a,b)==(rule,entry['result'])
    assert entry['source']==f'rules/{rule}.md'
    for op in ('verify','cite'):
        data=json.loads(subprocess.check_output([root/'node_modules/.bin/knolo','receipt',op,
            root/'proof'/(k+'.json'),'--pack',image]))
        assert data==entry[op]
    print(k,'OK')
