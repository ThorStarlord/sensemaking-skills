// Scoped offline exercise: real objective tools, Agent Loop, approval and JSON ledger.
// The model, approval answerer, Session-controller transport/read and Workspace lookup are fixtures.
import assert from 'node:assert/strict';
import {randomUUID,createHash} from 'node:crypto';
import {mkdir,readdir,readFile,writeFile} from 'node:fs/promises';
import {join,resolve} from 'node:path';
import {Context} from '@deepseek-ai/cordis';
import LlmRuntime,{LlmAdapter,createUserMessage,ToolCallId} from '@deepseek-ai/dsh-llm';
import SessionStore,{SessionId} from '@deepseek-ai/dsh-session';
import SessionProjectionRegistry from '@deepseek-ai/dsh-session-projection';
import SystemPrompt from '@deepseek-ai/dsh-system-prompt';
import ToolRuntime from '@deepseek-ai/dsh-tools';
import * as NativeToolExecutor from '@deepseek-ai/dsh-tool-executor-native';
import AgentRegistry from '@deepseek-ai/dsh-agent';
import AgentLoop from '@deepseek-ai/dsh-agent-loop';
import ApprovalService from '@deepseek-ai/dsh-user-approval';
import {WorkspaceId} from '@deepseek-ai/dsh-workspace';
import Storage from '@deepseek-ai/dsh-storage';
import * as StorageJson from '@deepseek-ai/dsh-storage-json';
import * as StorageDomain from '@deepseek-ai/dsh-storage-domain';
import HomeActivityService from '@deepseek-ai/dsh-home-activity';
import AssociationService from '@deepseek-ai/dsh-home-activity/associations';
import ResponsibilityService,{activityResponsibilityRequestId} from '@deepseek-ai/dsh-home-activity/responsibilities';
import {registerActivityCoordinationResponsibilitiesTool as candidate} from './candidate.mjs';
import {registerActivityObjectiveTools} from './objective.mjs';
// Never consult a real user's trusted deployment marker in this disposable test.
process.env.DSH_SUPERAGENT_AUTONOMY='ask';
const root=resolve(process.argv[2]??'');assert(process.argv[2]);await mkdir(root,{recursive:true});assert.equal((await readdir(root)).length,0,'requires empty scratch root');
const ctx=new Context();
for(const mod of [LlmRuntime,SessionStore,SessionProjectionRegistry,SystemPrompt,ToolRuntime,NativeToolExecutor,AgentRegistry,ApprovalService])await ctx.plugin(mod);
await ctx.plugin(AgentLoop,{agents:[]});
const [caller,a,b,outsider]=['coordinator','consumer-a','consumer-b','outsider'].map(SessionId);const ids=[caller,a,b,outsider];
const workspaces=ids.map((id,i)=>({id:WorkspaceId(`30000000-0000-4000-8000-00000000000${i+1}`),title:['Coordinator','Consumer A','Consumer B','Outsider'][i],path:join(root,id),sessionIds:[id]}));
const activityName='Decision-ready recovery';
const reports=new Map([[a,'REPORT_A: source check completed.'],[b,'REPORT_B: required evidence incomplete.']]);
const drafts=[{path:workspaces[1].path,task:'Check original source',expectedOutcome:'Source-linked evidence',inScope:['Read nominated source'],outOfScope:['No writes']},{path:workspaces[2].path,task:'Check missing evidence',expectedOutcome:'Identify remaining limitation',inScope:['Read evidence record'],outOfScope:['No writes']}];
const objective={activityName,objective:'Recover two distinct target results',targets:drafts};
const calls={denied:['pursue_activity_objective',objective],pursue:['pursue_activity_objective',objective],collect:['collect_activity_objective_results',{sessionIds:[a,b]}],again:['collect_activity_objective_results',{sessionIds:[a,b]}],unrelated:['collect_activity_objective_results',{sessionIds:[outsider]}],recover:['list_activity_responsibilities',{activityName,limit:12}]};
class Script extends LlmAdapter {
 requests=[]; mode='denied';
 providerInfo(id){return {id,name:id}}
 listModels(provider){return Promise.resolve([{provider,id:'mock',name:'mock',inputModalities:['text']}])}
 resolveModel(provider,id){return Promise.resolve({provider,id,name:id,inputModalities:['text'],context:{contextWindow:100000}})}
 async *stream(options){
  const request={sessionId:options.sessionId,mode:this.mode,messages:structuredClone(options.messages),tools:structuredClone(options.tools??[])};this.requests.push(request);
  const same=this.requests.filter(x=>x.sessionId===options.sessionId&&x.mode===this.mode);
  if(options.sessionId===caller&&same.length===1){const [name,args]=calls[this.mode];yield {type:'block-start',index:0,blockType:'tool-call'};yield {type:'block-end',index:0,block:{type:'tool-call',id:ToolCallId('call-'+this.mode),name,arguments:JSON.stringify(args)}};yield {type:'finish',reason:{kind:'tool-calls'}};return}
  const text=reports.get(options.sessionId)??'Scripted completion; no independent judgment claimed.';
  yield {type:'block-start',index:0,blockType:'text'};yield {type:'text-delta',index:0,text};yield {type:'block-end',index:0,block:{type:'text',text}};yield {type:'finish',reason:{kind:'stop'}};
 }
}
const adapter=new Script();ctx.llm.registerAdapter(['mock'],adapter);
const agents=new Map();for(const id of ids){const cwd=workspaces.find(w=>w.sessionIds.includes(id)).path;await mkdir(cwd);agents.set(id,await ctx.agentLoop.create(id,{provider:'mock',model:'mock'},{cwd}));}
await ctx.plugin(Storage);const dir=join(root,'storage');await ctx.plugin(StorageJson,{root:dir});await ctx.plugin(StorageDomain,{backend:'json'});await ctx.plugin(HomeActivityService);
ctx.provide('workspaceRegistry',{list:()=>workspaces,get:id=>workspaces.find(w=>w.id===id)});
const readCalls=[];
ctx.provide('sessionPersistence',{stat:async id=>{const s=ctx.sessions.get(id);return s===undefined?undefined:{header:s.header}},open:async(id,mode)=>{assert.equal(mode,'read');readCalls.push(id);const session=ctx.sessions.get(id);assert(session);return {header:session.header,read:async(start,limit)=>({events:session.snapshotEvents().filter(e=>e.seq>=start).slice(0,limit)}),close:async()=>{}}}});
await ctx.plugin(AssociationService);await ctx.plugin(ResponsibilityService);
const service=ctx.homeActivityResponsibilities,req=()=>activityResponsibilityRequestId(randomUUID());const principal={kind:'owner'};
const activity=await ctx.homeActivities.create({name:activityName,objective:'Recover reports of two scoped tasks.',boundaries:{inScope:['Read nominated source and evidence.'],outOfScope:['No repository writes.']}});
const prompts=[];const approvals=[];let answer='rejected';
ctx.on('approval/request',async request=>{assert.equal(request.agent,agents.get(caller));assert.equal(request.toolName,'pursue_activity_objective');approvals.push({reason:request.reason,answer});return answer});
async function turn(id,text,source={kind:'user'}){const agent=agents.get(id);const idle=new Promise((ok,fail)=>{const timeout=setTimeout(()=>fail(Error('Timed out: '+id)),10000);const off=ctx.on('agent/status',({agent:a,status})=>{if(a===agent&&status==='idle'){clearTimeout(timeout);off();ok()}})});agent.followup(createUserMessage({content:[{type:'text',text}],source}));await idle;const events=agent.session.snapshotEvents();assert.equal(events.at(-1).type,'turn/end');assert.equal(events.at(-1).data.reason.kind,'completed');return events;}
// Explicit fixture boundary: no authenticated Client or API SessionController is mounted.
// Carry the real admitted request identity into the real Agent Loop and read actual events.
ctx.provide('sessionController',{
 state:async({sessionId})=>({cursor:agents.get(sessionId).session.snapshotEvents().at(-1)?.seq??-1,active:true,running:false,queue:[],pendingInput:[]}),
 prompt:async({requestId,sessionId,mode,content})=>{assert.equal(mode,'queue');assert([a,b].includes(sessionId));assert(!prompts.some(p=>p.requestId===requestId));prompts.push({requestId,sessionId,content});await turn(sessionId,content.map(x=>x.text).join('\n'),{kind:'user',rpcId:requestId});return {accepted:true}},
 wait:async({sessionId})=>{assert([a,b].includes(sessionId));return {reason:'idle'}}
});
const disposeObjective=registerActivityObjectiveTools(ctx);const disposeRecovery=candidate(ctx);
function getResult(events,mode,expectedError=false){const e=events.filter(e=>e.type==='tool/result').at(-1);assert(e);assert.equal(e.data.message.toolCallId,'call-'+mode);assert.equal(e.data.message.isError,expectedError,JSON.stringify(e));return e.data.message.content.map(c=>c.text).join('')}
async function call(mode,error=false){adapter.mode=mode;const t=getResult(await turn(caller,'Exercise '+mode),mode,error);const rs=adapter.requests.filter(x=>x.sessionId===caller&&x.mode===mode);assert.equal(rs.length,2);const msg=rs[1].messages.find(m=>m.role==='tool'&&m.toolCallId==='call-'+mode);assert(msg);assert.equal(msg.content.map(c=>c.text).join(''),t);return t}
const denied=await call('denied');assert(denied.includes('Coordination was not authorized'));assert.equal(prompts.length,0);assert.equal(service.list(activity.id).length,0);assert.deepEqual(ctx.homeActivityAssociations.get(activity.id).sessionIds,[]);
answer='allowed-once';const pursued=await call('pursue');assert(pursued.includes('Objective authorization (owner-approval)'),pursued);assert.equal(prompts.length,2);assert.equal(approvals.length,2);for(const v of drafts){assert(approvals[1].reason.includes(v.task));assert(approvals[1].reason.includes(v.expectedOutcome))}
const receipt=JSON.parse(pursued.split('\n').at(-1).replace('Accepted objective prompt receipt: ',''));assert.equal(receipt.targets.length,2);assert.deepEqual(receipt.targets.map(t=>t.requestId),prompts.map(t=>t.requestId));assert.equal(service.list(activity.id).length,2);
for(const h of service.list(activity.id)){assert.deepEqual(h.facts.map(f=>f.kind),['proposed','confirmed','dispatch-attempted','dispatch-settled']);assert.equal(h.facts.at(-1).outcome,'accepted')}
const collected=await call('collect');for(const report of reports.values())assert(collected.includes(report),collected);assert.equal(readCalls.length,2);
for(const h of service.list(activity.id)){const target=h.proposal.proposal.target.sessionId;const r=h.facts.find(f=>f.kind==='reported');assert(r,JSON.stringify(h));const events=agents.get(target).session.snapshotEvents();const refs=r.sourceEventSeqs.map(seq=>events.find(e=>e.seq===seq));assert.deepEqual(refs.map(e=>e.type),['user/message','assistant/message','turn/end']);assert.equal(refs[0].data.source.rpcId,r.promptRequestId);assert.equal(refs[1].data.message.content[0].text,reports.get(target));assert.equal(refs[2].data.reason.kind,'completed');const first=target===a;await service.recordVerification({activityId:activity.id,responsibilityId:h.id,requestId:req(),reportFactId:r.id,actor:{kind:'dsh-session',sessionId:caller},evidence:{source:'fixture assessment',result:first?'passed':'failed',summary:'Controlled check'}});await service.recordAcceptance({activityId:activity.id,responsibilityId:h.id,requestId:req(),reportFactId:r.id,principal,disposition:first?'accepted':'requires-follow-up'});}
const collectedAgain=await call('again');for(const report of reports.values())assert(collectedAgain.includes(report));for(const h of service.list(activity.id))assert.equal(h.facts.filter(f=>f.kind==='reported').length,1);assert.equal(prompts.length,2);
const beforeRejectedRead=readCalls.length;const rejectedRead=await call('unrelated',true);assert(rejectedRead.includes('No receipt'),rejectedRead);assert.equal(readCalls.length,beforeRejectedRead);
const snapshot=async()=>Object.fromEntries(await Promise.all((await readdir(dir,{recursive:true,withFileTypes:true})).filter(x=>x.isFile()).map(async x=>{const p=join(x.parentPath??x.path,x.name);return [p,createHash('sha256').update(await readFile(p)).digest('hex')]})));
const before=await snapshot();const recovered=await call('recover');for(const s of ['Check original source','Check missing evidence','latest owner disposition: accepted','latest owner disposition: requires-follow-up','passed=1','failed=1','not establish goal achievement or authority'])assert(recovered.includes(s),s);for(const s of reports.values())assert(!recovered.includes(s));assert.deepEqual(await snapshot(),before);assert.equal(prompts.length,2);
const events=Object.fromEntries(ids.map(id=>[id,agents.get(id).session.snapshotEvents()]));const asked=events[caller].filter(e=>e.type==='approval/asked');const decided=events[caller].filter(e=>e.type==='approval/decided');assert.equal(asked.length,2);assert.deepEqual(decided.map(e=>e.data.outcome),['rejected','allowed-once']);assert.deepEqual(asked.map(e=>e.data.id),decided.map(e=>e.data.id));
await writeFile(join(root,'observed-events.json'),JSON.stringify(events,null,2));await writeFile(join(root,'observed-model-requests.json'),JSON.stringify(adapter.requests,null,2));
console.log(JSON.stringify({actualSessions:ids.length,modelRequests:adapter.requests.length,approvalPairs:asked.length,approvedPrompts:prompts.length,historyCount:service.list(activity.id).length,reportCounts:service.list(activity.id).map(h=>h.facts.filter(f=>f.kind==='reported').length),reportReadCalls:readCalls.length,unrelatedReadRefused:true,ledgerFiles:Object.keys(before).length,recoveryReadOnly:true,allAssertions:'PASS'}));disposeRecovery();disposeObjective();
