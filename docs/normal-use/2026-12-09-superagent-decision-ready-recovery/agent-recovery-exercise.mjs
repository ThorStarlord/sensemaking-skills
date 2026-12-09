// Offline scoped exercise: real Agent Loop, tools, sessions and Activity ledger.
// Scripted model and explicit workspace/session-stat fixture adapters; no shipped profile or live provider.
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
import {WorkspaceId} from '@deepseek-ai/dsh-workspace';
import Storage from '@deepseek-ai/dsh-storage';
import * as StorageJson from '@deepseek-ai/dsh-storage-json';
import * as StorageDomain from '@deepseek-ai/dsh-storage-domain';
import HomeActivityService from '@deepseek-ai/dsh-home-activity';
import AssociationService from '@deepseek-ai/dsh-home-activity/associations';
import ResponsibilityService,{activityResponsibilityRequestId} from '@deepseek-ai/dsh-home-activity/responsibilities';
import {registerActivityCoordinationResponsibilitiesTool as candidate} from './candidate.mjs';
import {registerActivityCoordinationResponsibilitiesTool as baseline} from './baseline.mjs';
const root=resolve(process.argv[2]??'');assert(process.argv[2]);await mkdir(root,{recursive:true});assert.equal((await readdir(root)).length,0,'requires an empty scratch root');
const ctx=new Context();
for(const mod of [LlmRuntime,SessionStore,SessionProjectionRegistry,SystemPrompt,ToolRuntime,NativeToolExecutor,AgentRegistry])await ctx.plugin(mod);
await ctx.plugin(AgentLoop,{agents:[]});
const [caller,a,b,outsider]=['coordinator','consumer-a','consumer-b','outsider'].map(SessionId);
const ids=[caller,a,b,outsider];
const workspaces=ids.map((id,i)=>({id:WorkspaceId(`30000000-0000-4000-8000-00000000000${i+1}`),title:['Coordinator','Consumer A','Consumer B','Outsider'][i],path:join(root,id),sessionIds:[id]}));
const toolName='list_activity_responsibilities',activityName='Decision-ready recovery';
const reports=new Map([[a,'REPORT_A_PRIVATE: source check complete.'],[b,'REPORT_B_PRIVATE: required evidence remains incomplete.']]);
class Script extends LlmAdapter {
 requests=[]; mode='targets';
 providerInfo(id){return {id,name:id}};
 listModels(provider){return Promise.resolve([{provider,id:'mock',name:'mock',inputModalities:['text']}])};
 resolveModel(provider,id){return Promise.resolve({provider,id,name:id,inputModalities:['text'],context:{contextWindow:100000}})};
 async *stream(options){
  const textOutput=reports.get(options.sessionId);const request={sessionId:options.sessionId,mode:this.mode,messages:structuredClone(options.messages),tools:structuredClone(options.tools??[])};this.requests.push(request);
  const same=this.requests.filter(x=>x.sessionId===options.sessionId&&x.mode===this.mode);
  if(options.sessionId===caller&&same.length===1){
   yield {type:'block-start',index:0,blockType:'tool-call'};
   yield {type:'block-end',index:0,block:{type:'tool-call',id:ToolCallId('recover-'+this.mode),name:toolName,arguments:JSON.stringify({activityName,limit:12})}};
   yield {type:'finish',reason:{kind:'tool-calls'}};return;
  }
  const text=textOutput??'Scripted receipt; no autonomous decision or dispatch claimed.';
  yield {type:'block-start',index:0,blockType:'text'};yield {type:'text-delta',index:0,text};yield {type:'block-end',index:0,block:{type:'text',text}};yield {type:'finish',reason:{kind:'stop'}};
 }
}
const adapter=new Script();ctx.llm.registerAdapter(['mock'],adapter);
const agents=new Map();for(const id of ids){const cwd=workspaces.find(w=>w.sessionIds.includes(id)).path;await mkdir(cwd);agents.set(id,await ctx.agentLoop.create(id,{provider:'mock',model:'mock'},{cwd}));}
assert.equal(ctx.agents.get(caller),agents.get(caller));
await ctx.plugin(Storage);const dir=join(root,'storage');await ctx.plugin(StorageJson,{root:dir});await ctx.plugin(StorageDomain,{backend:'json'});await ctx.plugin(HomeActivityService);
ctx.provide('workspaceRegistry',{list:()=>workspaces,get:id=>workspaces.find(w=>w.id===id)});
// Only the association lookup adapter: use actual live Session headers, not fabricated Session logs.
ctx.provide('sessionPersistence',{stat:async id=>{const s=ctx.sessions.get(id);return s===undefined?undefined:{header:s.header}},open:async()=>{throw Error('Recovery must not open Session logs')}});
await ctx.plugin(AssociationService);await ctx.plugin(ResponsibilityService);
const service=ctx.homeActivityResponsibilities,req=()=>activityResponsibilityRequestId(randomUUID());const principal={kind:'owner'};
const activity=await ctx.homeActivities.create({name:activityName,objective:'Recover the next decision from attributed target reports.',boundaries:{inScope:['Inspect saved responsibilities.'],outOfScope:['No new dispatch.']}});
for(const w of workspaces.slice(0,3)){await ctx.homeActivityAssociations.linkWorkspace(activity.id,w.id);await ctx.homeActivityAssociations.linkSession(activity.id,w.sessionIds[0]);}
async function turn(id,text){const agent=agents.get(id);const idle=new Promise((ok,fail)=>{const timeout=setTimeout(()=>fail(Error('Timed out: '+id)),10000);const off=ctx.on('agent/status',({agent:a,status})=>{if(a===agent&&status==='idle'){clearTimeout(timeout);off();ok()}})});agent.followup(createUserMessage({content:[{type:'text',text}],source:{kind:'user'}}));await idle;const events=agent.session.snapshotEvents();assert.equal(events.at(-1).type,'turn/end');assert.equal(events.at(-1).data.reason.kind,'completed');return events;}
async function proposal(target,task,coordinator=caller){return service.createProposal({activityId:activity.id,requestId:req(),coordinatingSessionId:coordinator,target:{workspaceId:workspaces.find(w=>w.sessionIds.includes(target)).id,sessionId:target},task,inScope:['Inspect the nominated source.'],outOfScope:['No new dispatch.'],expectedOutcome:'A source-linked result.',prerequisites:[],conflictingWork:[]})}
async function runTarget(target,task,result,disposition){
 const p=await proposal(target,task);const id=p.responsibilityId;await service.confirm({activityId:activity.id,responsibilityId:id,requestId:req(),proposalFactId:p.id,proposal:p.proposal,principal});const promptRequestId=req();await service.beginDispatch({activityId:activity.id,responsibilityId:id,promptRequestId});
 // The fixture drives the real Agent Loop; it does not exercise the authenticated dispatch tool.
 const events=await turn(target,task);await service.settleDispatch({activityId:activity.id,responsibilityId:id,promptRequestId,outcome:'accepted'});
 const message=events.find(e=>e.type==='assistant/message');assert(message);const body=message.data.message.content.filter(c=>c.type==='text').map(c=>c.text).join('');assert.equal(body,reports.get(target));assert(Number.isSafeInteger(message.seq));
 const r=await service.recordReport({activityId:activity.id,responsibilityId:id,requestId:req(),promptRequestId,sourceEventSeqs:[message.seq],summary:body,reportedAt:new Date().toISOString()});
 await service.recordVerification({activityId:activity.id,responsibilityId:id,requestId:req(),reportFactId:r.id,actor:{kind:'dsh-session',sessionId:caller},evidence:{source:'controlled fixture verification',result,summary:'Fixture assessment'}});
 await service.recordAcceptance({activityId:activity.id,responsibilityId:id,requestId:req(),reportFactId:r.id,principal,disposition});return {id,seq:message.seq};
}
const first=await runTarget(a,'Check original source','passed','accepted');const second=await runTarget(b,'Check missing evidence','failed','requires-follow-up');
await proposal(b,'FOREIGN_TASK_PRIVATE',outsider);
const uncertain=await proposal(a,'Uncertain dispatch');await service.confirm({activityId:activity.id,responsibilityId:uncertain.responsibilityId,requestId:req(),proposalFactId:uncertain.id,proposal:uncertain.proposal,principal});await service.beginDispatch({activityId:activity.id,responsibilityId:uncertain.responsibilityId,promptRequestId:req()});
const snapshot=async()=>Object.fromEntries(await Promise.all((await readdir(dir,{recursive:true,withFileTypes:true})).filter(x=>x.isFile()).map(async x=>{const file=join(x.parentPath??x.path,x.name);return [file,createHash('sha256').update(await readFile(file)).digest('hex')]})));
const before=await snapshot();assert(Object.keys(before).length>0);
function resultOf(events,mode){const e=events.filter(x=>x.type==='tool/result').at(-1);assert(e);assert.equal(e.data.message.toolCallId,'recover-'+mode);assert.equal(e.data.message.isError,false);return e.data.message.content.map(c=>c.text).join('');}
function verifyRequest(mode,result){const calls=adapter.requests.filter(x=>x.sessionId===caller&&x.mode===mode);assert.equal(calls.length,2);assert(calls[0].tools.some(t=>t.name===toolName),JSON.stringify(calls[0].tools));const msg=calls[1].messages.find(m=>m.role==='tool'&&m.toolCallId==='recover-'+mode);assert(msg);assert.equal(msg.content.map(c=>c.text).join(''),result);}
let dispose=baseline(ctx);adapter.mode='baseline';const beforeText=resultOf(await turn(caller,'Recover saved responsibilities.'),'baseline');verifyRequest('baseline',beforeText);dispose();
assert(!beforeText.includes('latest owner disposition:'));assert(!beforeText.includes('expected outcome (preview):'));
dispose=candidate(ctx);adapter.mode='candidate';const afterText=resultOf(await turn(caller,'Recover saved responsibilities again.'),'candidate');verifyRequest('candidate',afterText);
for(const s of ['Check original source','Check missing evidence','expected outcome (preview): A source-linked result.','verification evidence (recorded, not independently assessed): passed=1','verification evidence (recorded, not independently assessed): failed=1','latest owner disposition: accepted','latest owner disposition: requires-follow-up','dispatch-uncertain','Do not dispatch again','1 responsibility recorded by another coordinator','not establish goal achievement or authority'])assert(afterText.includes(s),s);
for(const s of [...reports.values(),'FOREIGN_TASK_PRIVATE'])assert(!afterText.includes(s),s);
for(const r of [first,second])assert(afterText.includes('recorded from source events '+r.seq));
adapter.mode='outsider';await turn(outsider,'Inspect tools available to this unrelated Session.');const outsiderReq=adapter.requests.find(x=>x.sessionId===outsider);assert(outsiderReq);assert(!outsiderReq.tools.some(t=>t.name===toolName));
assert.deepEqual(await snapshot(),before);assert.equal(service.list(activity.id).length,4);
const events=Object.fromEntries(ids.map(id=>[id,agents.get(id).session.snapshotEvents()]));
assert.equal(events[caller].filter(e=>e.type==='tool/result').length,2);
await writeFile(join(root,'observed-events.json'),JSON.stringify(events,null,2));await writeFile(join(root,'observed-model-requests.json'),JSON.stringify(adapter.requests,null,2));
console.log(JSON.stringify({modelRequests:adapter.requests.length,actualSessions:ids.length,targetReportSourceSeqs:[first.seq,second.seq],recoveryToolResults:2,beforeChars:beforeText.length,afterChars:afterText.length,ledgerFiles:Object.keys(before).length,readOnly:true,unlinkedToolHidden:true,assertions:'PASS'}));dispose();
