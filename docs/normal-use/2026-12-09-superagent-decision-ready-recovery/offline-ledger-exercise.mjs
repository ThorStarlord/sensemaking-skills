// Historical scoped offline exercise only; use a disposable scratch directory.
// Not a shipped DSH snapshot, provider transcript, or pre-push gate.
import assert from 'node:assert/strict';
import {randomUUID, createHash} from 'node:crypto';
import {mkdir, readFile, readdir, writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {Context} from '@deepseek-ai/cordis';
import {SessionId} from '@deepseek-ai/dsh-session';
import {WorkspaceId} from '@deepseek-ai/dsh-workspace';
import Storage from '@deepseek-ai/dsh-storage';
import * as StorageJson from '@deepseek-ai/dsh-storage-json';
import * as StorageDomain from '@deepseek-ai/dsh-storage-domain';
import HomeActivityService from '@deepseek-ai/dsh-home-activity';
import HomeActivityAssociationService from '@deepseek-ai/dsh-home-activity/associations';
import HomeActivityResponsibilityService,{activityResponsibilityRequestId} from '@deepseek-ai/dsh-home-activity/responsibilities';
import {registerActivityCoordinationResponsibilitiesTool} from './candidate.mjs';
import {registerActivityCoordinationResponsibilitiesTool as registerBaseline} from './baseline.mjs';
const root=process.argv[2],mode=process.argv[3];
assert(root && ['seed','reopen'].includes(mode));
const dir=join(root,'storage');
if(mode==='seed'){await mkdir(root,{recursive:true});assert.equal((await readdir(root)).length,0,'seed requires an empty disposable directory');}
else await readFile(join(root,'fixture.json'),'utf8');
await mkdir(dir,{recursive:true});
const ctx=new Context();
await ctx.plugin(Storage);
await ctx.plugin(StorageJson,{root:dir});
await ctx.plugin(StorageDomain,{backend:'json'});
await ctx.plugin(HomeActivityService);
const ids=['caller','target-a','target-b','other'].map(SessionId);
const [caller,a,b,other]=ids;
const workspaces=ids.map((id,i)=>({id:WorkspaceId(`30000000-0000-4000-8000-00000000000${i+1}`),title:['Coordinator','Consumer A','Consumer B','Other coordinator'][i],path:`/tmp/dsh-test/${id}`,sessionIds:[id]}));
const agents=new Map(ids.map((id,i)=>[id,{id,session:{id,header:{id,cwd:workspaces[i].path}}}]));
ctx.provide('workspaceRegistry',{list:()=>workspaces,get:id=>workspaces.find(w=>w.id===id)});
ctx.provide('agents',{get:id=>agents.get(id)});
ctx.provide('sessionPersistence',{stat:async id=>({header:{id,cwd:workspaces[ids.indexOf(id)]?.path}}),open:async()=>{throw new Error('Recovery must not read Session logs')}});
await ctx.plugin(HomeActivityAssociationService);
await ctx.plugin(HomeActivityResponsibilityService);
let tool,activation;
ctx.provide('tools',{register(def,opts){tool=def;activation=opts;return ()=>{}}});
registerActivityCoordinationResponsibilitiesTool(ctx);
assert.equal(tool.name,'list_activity_responsibilities');
const service=ctx.homeActivityResponsibilities;
const req=()=>activityResponsibilityRequestId(randomUUID());
const principal={kind:'owner'};const actor={kind:'dsh-session',sessionId:caller};
let activity,fixture;
async function propose(task,idx=1,coord=caller,extra={}){
 return service.createProposal({activityId:activity.id,requestId:req(),coordinatingSessionId:coord,target:{workspaceId:workspaces[idx].id,sessionId:ids[idx]},task,inScope:['Inspect the nominated source.'],outOfScope:['No new dispatch.'],expectedOutcome:'A source-linked result.',prerequisites:[],conflictingWork:[],...extra});
}
async function confirm(p){return service.confirm({activityId:activity.id,responsibilityId:p.responsibilityId,requestId:req(),proposalFactId:p.id,proposal:p.proposal,principal})}
async function attempt(p,outcome){const promptRequestId=req();await confirm(p);await service.beginDispatch({activityId:activity.id,responsibilityId:p.responsibilityId,promptRequestId});if(outcome)await service.settleDispatch({activityId:activity.id,responsibilityId:p.responsibilityId,promptRequestId,outcome});return promptRequestId;}
async function record(p,promptRequestId,events,summary){return service.recordReport({activityId:activity.id,responsibilityId:p.responsibilityId,requestId:req(),promptRequestId,sourceEventSeqs:events,summary,reportedAt:new Date().toISOString()})}
async function verification(p,report,result){return service.recordVerification({activityId:activity.id,responsibilityId:p.responsibilityId,requestId:req(),reportFactId:report.id,actor,evidence:{source:'bounded fixture verification',result,summary:'Separate evidence fact'}})}
async function disposition(p,report,d){return service.recordAcceptance({activityId:activity.id,responsibilityId:p.responsibilityId,requestId:req(),reportFactId:report.id,principal,disposition:d})}
if(mode==='seed'){
 activity=await ctx.homeActivities.create({name:'Decision-ready recovery',objective:'Recover the next warranted work from the actual durable ledger.',boundaries:{inScope:['Inspect recorded responsibilities.'],outOfScope:['Do not send any new work.']}});
 for(const w of workspaces){await ctx.homeActivityAssociations.linkWorkspace(activity.id,w.id);for(const id of w.sessionIds)await ctx.homeActivityAssociations.linkSession(activity.id,id);}
 const proposed=await propose('Unapproved task');
 const authorized=await propose('Approved but unsent');await confirm(authorized);
 const uncertain=await propose('Uncertain dispatch');await attempt(uncertain,'uncertain');
 const refused=await propose('Refused dispatch');await attempt(refused,'not-admitted');
 const awaiting=await propose('Awaiting report');const awaitingPrompt=await attempt(awaiting,'accepted');
 await service.recordTargetStatusReport({activityId:activity.id,responsibilityId:awaiting.responsibilityId,callerSessionId:a,sourceEventSeq:1,status:'progress',summary:'PROGRESS_BODY_NOT_VISIBLE'});
 const foreign=await propose('FOREIGN_TASK_NOT_VISIBLE',2,other);
 const first=await propose('First report',1);const firstPrompt=await attempt(first,'accepted');const firstReport=await record(first,firstPrompt,[10,12,13],'FIRST_REPORT_BODY_NOT_VISIBLE');await verification(first,firstReport,'failed');await disposition(first,firstReport,'requires-follow-up');
 const latest=await propose('Newest decision-bearing responsibility',2,caller,{task:'Newest decision-bearing responsibility '+ 'x'.repeat(1000),inScope:['a'.repeat(450),'b'.repeat(450),'c'.repeat(450)],outOfScope:['d'.repeat(450),'e'.repeat(450),'f'.repeat(450)],expectedOutcome:'o'.repeat(2000),prerequisites:['p'.repeat(450),'q'.repeat(450),'r'.repeat(450)],conflictingWork:['s'.repeat(450),'t'.repeat(450),'u'.repeat(450)]});
 const latestPrompt=await attempt(latest,'accepted');const latestReport=await record(latest,latestPrompt,Array.from({length:25},(_,i)=>100+i),'LATEST_REPORT_BODY_NOT_VISIBLE');
 for(let i=0;i<24;i++)await verification(latest,latestReport,i===2?'failed':'passed');
 await disposition(latest,latestReport,'accepted');
 fixture={activityId:activity.id,ids:Object.fromEntries(Object.entries({proposed,authorized,uncertain,refused,awaiting,first,latest,foreign}).map(([k,v])=>[k,String(v.responsibilityId)])),latestFacts:service.get(activity.id,latest.responsibilityId)?.facts?.length};
 await writeFile(join(root,'fixture.json'),JSON.stringify(fixture,null,2));
}else{
 fixture=JSON.parse(await readFile(join(root,'fixture.json'),'utf8'));activity=ctx.homeActivities.list().find(v=>v.id===fixture.activityId);assert(activity);
}
const snapshot=async()=>{
 const entries=(await readdir(dir,{recursive:true,withFileTypes:true})).filter(d=>d.isFile()).map(d=>join(d.parentPath??d.path,d.name)).sort();
 return Object.fromEntries(await Promise.all(entries.map(async file=>[file,createHash('sha256').update(await readFile(file)).digest('hex')])));
};
const before=await snapshot();assert(Object.keys(before).length>0);
registerBaseline(ctx);
const baselineText=await tool.execute({activityName:activity.name,limit:12},{agent:agents.get(caller),signal:new AbortController().signal});
assert(baselineText.includes('Newest decision-bearing responsibility'));
assert(!baselineText.includes('latest owner disposition:') && !baselineText.includes('verification evidence (recorded, not independently assessed)'));
assert(!baselineText.includes('expected outcome (preview)')&&!baselineText.includes('in scope (preview)')&&!baselineText.includes('(+17 omitted)'));
assert(baselineText.includes('report: recorded from source events '+Array.from({length:25},(_,i)=>100+i).join(', ')));
registerActivityCoordinationResponsibilitiesTool(ctx);
const run=async (limit=12,agent=agents.get(caller))=>tool.execute({activityName:activity.name,limit},{agent,signal:new AbortController().signal});
const text=await run();const has=(s)=>assert(text.includes(s),`missing ${s}`);const not=(s)=>assert(!text.includes(s),`unexpected ${s}`);
has('expected outcome (preview):');has('in scope (preview):');has('(+14 omitted)');has('7 recorded by this Session');has('1 responsibility recorded by another coordinator');has('Newest decision-bearing responsibility');has('First report');has('verification evidence (recorded, not independently assessed): passed=23, failed=1');has('latest owner disposition: accepted');has('verification evidence (recorded, not independently assessed): failed=1');has('latest owner disposition: requires-follow-up');has('(+17 omitted)');has('recorded from source events 100, 101, 102, 103, (+17 omitted), 121, 122, 123, 124');has('target progress reports: 1');has('dispatch-uncertain');has('admission-refused');has('admitted-awaiting-report');has('authorized-not-dispatched');has('proposed-not-authorized');has('Do not dispatch again');has('not establish goal achievement or authority');
for(const [k,state] of Object.entries({latest:'reported',first:'reported',awaiting:'admitted-awaiting-report',refused:'admission-refused',uncertain:'dispatch-uncertain',authorized:'authorized-not-dispatched',proposed:'proposed-not-authorized'})){assert(text.split('\n').some(line=>line.startsWith('- '+fixture.ids[k].slice(0,8)+' ')&&line.endsWith(state)),k+' state mismatch');}
for(const s of ['FIRST_REPORT_BODY_NOT_VISIBLE','LATEST_REPORT_BODY_NOT_VISIBLE','PROGRESS_BODY_NOT_VISIBLE','FOREIGN_TASK_NOT_VISIBLE'])not(s);
assert(text.indexOf('Newest decision-bearing responsibility')<text.indexOf('First report'));
assert(text.length<9000,`text length ${text.length}`);
const narrow=await run(1);assert(narrow.includes('Newest decision-bearing responsibility')&&!narrow.includes('First report')&&narrow.includes('6 older recorded responsibilities are not shown'));
assert.equal(activation.when({agent:agents.get(caller)}),true);
assert.equal(activation.when({agent:{...agents.get(caller)}}),false);
const wrongAgentResult = await tool.execute({activityName:activity.name,limit:12},{agent:{...agents.get(caller)},signal:new AbortController().signal}).then(value=>({value}),error=>({error:String(error)}));
assert(JSON.stringify(wrongAgentResult).includes('live coordinating root'), JSON.stringify(wrongAgentResult));
assert.deepEqual(await snapshot(),before,'read-only recovery changed persisted bytes');
if(mode==='seed')await writeFile(join(root,'output.txt'),text);else assert.equal(text,await readFile(join(root,'output.txt'),'utf8'));
console.log(JSON.stringify({mode,activity:activity.id,histories:service.list(activity.id).length,latestFactCount:service.list(activity.id).find(x=>x.id===fixture.ids.latest).facts.length,ledgerFiles:Object.keys(before).length,outputChars:text.length,readOnly:true,allAssertions:'PASS',sameAfterReopen:mode==='reopen',baselineShowsAssessment:baselineText.includes('latest owner disposition:'),candidateShowsAssessment:text.includes('latest owner disposition:'),baselineChars:baselineText.length}));
