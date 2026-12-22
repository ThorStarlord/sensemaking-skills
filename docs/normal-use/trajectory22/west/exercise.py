from pathlib import Path
import json, subprocess
from sensemaking_skills.semantic_architecture.knowledge_sources import build_knowledge_snapshot
from sensemaking_skills.semantic_architecture.knowledge_store import query_knowledge,store_snapshot
from sensemaking_skills.semantic_architecture.owner_brief import render_owner_brief
home=Path(__file__).parent
root=Path.cwd()
repo='ThorStarlord/sensemaking-skills'
import sys
for ref in sys.argv[1:]:
 rev=subprocess.check_output(['git','rev-parse',ref],text=True).strip()
 db=home/(ref+'.sqlite')
 snap=build_knowledge_snapshot(root,repository=repo,target_ref=rev)
 store_snapshot(db,snap,source_root=root)
 p=query_knowledge(db,repository=repo,target_ref=rev,operation='continuity-context',limit=250,complete=True)
 baseline=render_owner_brief(p)
 assert baseline==subprocess.check_output(['git','show',rev+':docs/owner-decision-brief.md'],text=True)
 (home/(ref+'.json')).write_text(json.dumps(p))
 print(ref,len(p['claims']))
