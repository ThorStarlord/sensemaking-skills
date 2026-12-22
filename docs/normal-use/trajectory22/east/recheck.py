"""Run from real/ with PYTHONPATH=src python -B docs/normal-use/trajectory22/east/recheck.py"""
import ast, subprocess
from sensemaking_skills.semantic_architecture.prospective_source import build_overlay_call_contract_set
from sensemaking_skills.semantic_architecture.prospective_stage import project_call_contract_stage

ref = '3d4741940d0a26faf5e08e8792a44546c867f997'
api = 'src/sensemaking_skills/semantic_architecture/prospective_stage.py'
caller = 'src/sensemaking_skills/patch_rehearsal.py'
symbol = 'plan_call_migration'
base = {p:subprocess.check_output(['git','show',ref+':'+p]) for p in [api,caller]}
def observe(sources):
    contract = build_overlay_call_contract_set(base, sources, [(api,symbol)], allow_single=True)
    stage = project_call_contract_stage(contract,base,sources,tuple(sources))
    return [c for c in stage['focuses'][0]['calls'] if c['caller_path']==caller]

def witness(sources):
    calls = observe(sources)
    if len(calls) != 1:
        return 'CHECK_COHORT', {}
    c = calls[0]
    if c['assessment']['status'] != 'BINDABLE_BY_DECLARATION':
        return c['assessment']['status'], {}
    defs = [f for f in ast.parse(sources[api]).body if isinstance(f,ast.FunctionDef) and f.name==symbol]
    matches = [n for n in ast.walk(ast.parse(sources[caller])) if isinstance(n,ast.Call)
               and (n.lineno,n.col_offset)==(c['line'],c['column'])]
    if len(defs)!=1 or len(matches)!=1:
        return 'UNKNOWN', {}
    params, call = defs[0].args, matches[0]
    if (params.defaults or params.kwonlyargs or params.vararg or params.kwarg
            or params.posonlyargs or call.keywords or len(params.args)!=len(call.args)
            or any(not isinstance(a,ast.Name) for a in call.args)):
        return 'UNKNOWN', {}
    return 'OBSERVED', {p.arg:a.id for p,a in zip(params.args,call.args)}

def review(sources):
    prior, old = witness(base)
    assert prior=='OBSERVED'
    status, current = witness(sources)
    if status!='OBSERVED':
        return status, {}
    changes = {p:(old.get(p),current.get(p)) for p in sorted(old.keys()|current.keys())
               if old.get(p)!=current.get(p)}
    return ('REVIEW_ARGUMENTS' if changes else 'NO_OBSERVED_ROLE_CHANGE'), changes

if __name__=='__main__':
    from sensemaking_skills.semantic_architecture.prospective_stage import plan_call_migration
    original = b'find_order(call_contract_set, before, candidate_python_sources, unchanged_sources, pieces)'
    assert base[caller].count(original)==1
    for case, replacement, expected in [
        ('format', original.replace(b', ',b',  '), 'NO_OBSERVED_ROLE_CHANGE'),
        ('swap', original.replace(b'before, candidate_python_sources', b'candidate_python_sources, before'), 'REVIEW_ARGUMENTS'),
        ('drop', b'None', 'CHECK_COHORT'),
        ('arity', original.replace(b', pieces',b''), 'SHAPE_MISMATCH')]:
        changed = {**base,caller:base[caller].replace(original,replacement)}
        outcome = review(changed)
        print(case, [c['assessment']['status'] for c in observe(changed)], outcome)
        assert outcome[0]==expected

    # Isolate the planner's output identity using a minimal two-file contract.
    a,b='api.py','client.py'
    old={a:b'def price(value=5): return value',b:b'from api import price\nprice(5)'}
    new={a:b'def price(value): return value',b:b'from api import price\nprice(6)'}
    from sensemaking_skills.semantic_architecture.prospective_source import build_unchanged_call_reference_context
    invariant=build_unchanged_call_reference_context(dict(direct_references=[],counts=dict(direct_references=0,parse_failures=0),star_import_observed=False),{},set(old))
    contract=build_overlay_call_contract_set(old,new,[(a,'price')],allow_single=True,
            invariant_reference_contexts={(a,'price'):invariant})
    def plan(x,y):
        return plan_call_migration(contract,x,y,{}, {a:b'',b:b''})['status']
    assert plan(old,new)=='ORDER_FOUND'
    try:
        plan(new,old)
    except ValueError as exc:
        assert 'fingerprint' in str(exc)
        print('planner control ORDER_FOUND, reversed arguments rejected:',exc)
    else:
        raise AssertionError('expected mismatch')
