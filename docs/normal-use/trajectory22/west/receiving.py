"""Recover a changed roadmap's new observations, reviews and displaced checks."""
import json, subprocess, sys
from pathlib import Path

def profile(c):
    return c['attributes']['continuity_v1']

def load(ref):
    p=json.loads(Path(ref+'.json').read_text())
    if p['truncated'] is not False or p['operation']!='continuity-context':
        raise ValueError('incomplete context')
    if p['target_ref']!=git('rev-parse',ref).strip():
        raise ValueError('wrong revision')
    rows={c['id']:c for c in p['claims']}
    if len(rows)!=len(p['claims']): raise ValueError('duplicate record')
    cur={i:rows[i] for i in p['continuity']['current_ids']}
    road,=[i for i,c in cur.items() if profile(c).get('stage')=='development-roadmap'
           and profile(c)['standing']=='active']
    return road,cur

def git(*args):
    return subprocess.check_output(['git','-C',sys.argv[1],*args],text=True)

def recover(before,after):
    old,prior=before
    new,cur=after
    if old==new:return []
    if profile(cur[new]).get('previous_state')!=old:
        raise ValueError('requires adjacent roadmap decisions')
    delta=set(profile(cur[new])['consumes'])-set(profile(prior[old])['consumes'])
    result=[]
    for i,c in cur.items():
        a=profile(c)
        if a.get('stage')!='verification' or a['standing'] not in ('verified','observed'):continue
        if i in delta:
            result.append(('Incoming evidence',i))
            result.extend(('Review of incoming evidence',j) for j,d in cur.items()
                          if profile(d).get('stage')=='review' and i in profile(d)['consumes'])
        elif old in a['consumes'] and i in prior:
            result.append(('Earlier check still current, reassess applicability',i))
    return result

if __name__=='__main__':
    base,now=load('313c1c8'),load('3d47419')
    assert recover(base,base)==recover(now,now)==[]
    hits=recover(base,now)
    for role,i in sorted(hits):
        c=now[1][i]
        print('##',role,i,'\n')
        for ref in c['evidence_refs']:
            _,path,_,line=ref.split(':')
            source=git('show','3d47419:'+path).splitlines()[int(line)-1]
            print(ref,'\n\n',source,'\n')
        print('Effect.',profile(c)['effect'],'\n\nLimit.',profile(c)['claim_ceiling'],'\n')
    assert {i.split(':')[1][:4] for _,i in hits}=={'53ca','8abb','1abf'}
