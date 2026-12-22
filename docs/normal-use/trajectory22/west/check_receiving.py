from receiving import *
from copy import deepcopy
base,now=load('313c1c8'),load('3d47419')
def checks(pair):
    return [i for _,i in recover(base,pair)]
assert len(checks(now))==3
for prefix,expected in [('devstate:1abf',2),('devstate:53ca',2)]:
    changed=deepcopy(now)
    del changed[1][next(i for i in changed[1] if i.startswith(prefix))]
    assert len(checks(changed))==expected
    assert all(not i.startswith(prefix) for i in checks(changed))
assert 'Prefer native completion' in git('show','3d47419:.sensemaking/evidence/2026-12-22-partner.md')
assert 'Use native completion directly' in git('show','3d47419:docs/normal-use/partner-trial/README.md')
assert 'Self-application exposed' in Path('3d47419.md').read_text()
assert 'Inspect dependencies outside call shapes' not in Path('3d47419.md').read_text()
print('Passed changed review, prior check removal, source cross-check, baseline distinction')
