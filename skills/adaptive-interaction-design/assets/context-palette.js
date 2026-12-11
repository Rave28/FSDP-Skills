/* AID FDL-04: finite declared model, contextual request admission, no external effects. */
(function(root){'use strict';
const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
const plain=o=>o!==null&&typeof o==='object'&&!Array.isArray(o)&&(Object.getPrototypeOf(o)===Object.prototype||Object.getPrototypeOf(o)===null);
const need=(x,m)=>{if(!x)throw Error(m)};
const txt=x=>typeof x==='string'&&x.trim().length>0&&x.length<=20000;
const id=x=>typeof x==='string'&&/^[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,95}$/.test(x)&&!['constructor','prototype','__proto__'].includes(x);
const keys=(x,k,m)=>need(plain(x)&&Object.keys(x).length===k.length&&k.every(a=>own(x,a)),m);
const unique=(a,fn,m)=>need(Array.isArray(a)&&a.every(fn)&&new Set(a).size===a.length,m);
const cp=x=>JSON.parse(JSON.stringify(x));
const canonical=x=>{
  if(x===null||typeof x==='boolean'||typeof x==='string'||(typeof x==='number'&&Number.isSafeInteger(x)))return JSON.stringify(x);
  if(Array.isArray(x))return '['+x.map(canonical).join(',')+']';
  need(plain(x),'NON_JSON_VALUE');return '{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}';
};
const same=(a,b)=>canonical(a)===canonical(b);
const profiles=['actions','evidence','exploration'];
const kinds=['read_check','analysis','draft','reconcile','plan'];
const mapId=(xs)=>new Map(xs.map(x=>[x.id,x]));
function chain(a){
  need(plain(a.inputs)&&Object.keys(a.inputs).every(k=>id(k)&&txt(a.inputs[k])),'INPUT_BINDINGS');
  need(Array.isArray(a.steps)&&a.steps.length<=40,'STEPS');
  const artifacts=new Set(Object.keys(a.inputs)), seen=new Set();
  for(const s of a.steps){keys(s,['id','requires','provides','contract_ref'],'STEP_FIELDS');need(id(s.id)&&!seen.has(s.id)&&id(s.provides)&&txt(s.contract_ref),'STEP_ID');
    unique(s.requires,id,'STEP_REQUIRES');need(s.requires.every(k=>artifacts.has(k)),'MISSING_PREDECESSOR');need(!artifacts.has(s.provides),'AMBIGUOUS_PRODUCER');seen.add(s.id);artifacts.add(s.provides);}
}
function validate(m){
  keys(m,['schema','scope','basis','complete','targets','actions','questions','worlds','effects'],'MODEL_FIELDS');need(m.schema===1&&typeof m.complete==='boolean'&&txt(m.basis),'MODEL_HEADER');
  keys(m.scope,['project','branch','goal','model_id'],'SCOPE_FIELDS');need(Object.values(m.scope).every(txt),'SCOPE_ID');
  unique(m.targets,id,'TARGETS');need(m.targets.length>0&&m.targets.length<=30,'TARGET_COUNT');
  need(Array.isArray(m.actions)&&m.actions.length<=100,'ACTIONS');unique(m.actions.map(a=>a.id),id,'ACTION_IDS');
  need(Array.isArray(m.effects)&&m.effects.length<=100,'EFFECTS');unique(m.effects.map(e=>e.id),id,'EFFECT_IDS');
  const es=mapId(m.effects);
  for(const e of m.effects){keys(e,['id','state','ref'],'EFFECT_FIELDS');need(['unknown','pending','reconciled'].includes(e.state)&&txt(e.ref),'EFFECT_STATE');}
  for(const a of m.actions){keys(a,['id','target','kind','request','inputs','steps','blocked_by'],'ACTION_FIELDS');need(m.targets.includes(a.target)&&kinds.includes(a.kind)&&txt(a.request),'ACTION_CONTRACT');unique(a.blocked_by,k=>es.has(k),'EFFECT_BINDING');chain(a);}
  need(Array.isArray(m.questions)&&m.questions.length<=50,'QUESTIONS');unique(m.questions.map(q=>q.id),id,'QUESTION_IDS');
  for(const q of m.questions){keys(q,['id','cost','prompt'],'QUESTION_FIELDS');need(Number.isSafeInteger(q.cost)&&q.cost>=0&&txt(q.prompt),'QUESTION_CONTRACT');}
  need(Array.isArray(m.worlds)&&m.worlds.length<=512,'WORLDS');unique(m.worlds.map(w=>w.id),id,'WORLD_IDS');
  const as=mapId(m.actions);
  for(const w of m.worlds){keys(w,['id','eligible','answers'],'WORLD_FIELDS');unique(w.eligible,k=>as.has(k),'WORLD_ACTION');keys(w.answers,m.questions.map(q=>q.id),'WORLD_ANSWERS');need(Object.values(w.answers).every(txt),'ANSWER');}
  return m;
}
function validateObserved(m,o){need(plain(o),'OBSERVATIONS');for(const [k,v] of Object.entries(o)){need(m.questions.some(q=>q.id===k)&&txt(v),'OBSERVATION_FIELD');}}
function compatible(m,o){return m.worlds.filter(w=>Object.entries(o).every(([k,v])=>w.answers[k]===v));}
function eligible(m,w,target){const effects=mapId(m.effects);return new Set(m.actions.filter(a=>a.target===target&&w.eligible.includes(a.id)&&a.blocked_by.every(k=>effects.get(k).state==='reconciled')).map(a=>a.id));}
function common(m,ws,target){if(!ws.length)return [];const sets=ws.map(w=>eligible(m,w,target));return [...sets[0]].filter(k=>sets.every(s=>s.has(k))).sort();}
function project(m,o={}){
  validate(m);validateObserved(m,o);const ws=compatible(m,o);const unresolved=m.effects.filter(e=>e.state!=='reconciled').map(cp);
  const state=!m.complete?'INCOMPLETE_MODEL':!ws.length?'INCONSISTENT_OBSERVATIONS':'DECLARED_MODEL_ONLY';
  const targets=m.targets.map(target=>{
    const cs=state==='DECLARED_MODEL_ONLY'?common(m,ws,target):[];
    const questions=[];
    if(!cs.length&&state==='DECLARED_MODEL_ONLY')for(const q of m.questions.filter(q=>!own(o,q.id))){const cells=new Map();for(const w of ws){const a=w.answers[q.id];if(!cells.has(a))cells.set(a,[]);cells.get(a).push(w);}const outcomes=[...cells].map(([answer,group])=>({answer,worlds:group.map(w=>w.id),actions:common(m,group,target)}));
      questions.push({id:q.id,cost:q.cost,prompt:q.prompt,decisive:outcomes.length>1&&outcomes.every(x=>x.actions.length>0),outcomes});}
    questions.sort((a,b)=>a.cost-b.cost||(a.id<b.id?-1:a.id>b.id?1:0));const good=questions.filter(q=>q.decisive);const best=good.length?good.filter(q=>q.cost===good[0].cost).map(q=>q.id):[];
    return {target,common:cs,questions,min_cost_questions:best,status:state!=='DECLARED_MODEL_ONLY'?state:cs.length?'COMMON_REQUEST_AVAILABLE':best.length?'DISTINCTION_AVAILABLE':'NO_OFFERED_ONE_STEP_SOLUTION'};
  });
  const question_coverage=m.questions.map(q=>({id:q.id,cost:q.cost,targets:targets.filter(t=>t.questions.some(x=>x.id===q.id&&x.decisive)).map(t=>t.target)})).filter(q=>q.targets.length);
  return {state,worlds:ws.map(w=>w.id),targets,question_coverage,unresolved,authority_granted:false,execution_performed:false};
}
function preview(m,o,action){const p=project(m,o);const a=m.actions.find(x=>x.id===action);need(a&&p.targets.some(t=>t.common.includes(action)),'ACTION_NOT_COMMON');
  // Exact contract, not whole-workspace version; presentation and irrelevant knowledge may change.
  return {schema:1,kind:'aid-contextual-request',scope:cp(m.scope),action:cp(a),effect_bindings:a.blocked_by.map(k=>cp(m.effects.find(e=>e.id===k))),request:a.request};
}
function receive(m,o,submitted,shown){
  // Pure local receiver. No effect, identity authentication, authorization or native delivery implied.
  try{need(same(submitted,shown),'PREVIEW_REQUEST_MISMATCH');const current=preview(m,o,submitted.action.id);need(same(current,submitted),'STALE_MATERIAL_CONTRACT');
    return {status:'REQUEST_ADMITTED_LOCALLY',request:cp(current),current_worlds:compatible(m,o).map(w=>w.id),execution_performed:false,authority_granted:false};
  }catch(e){return {status:'REQUEST_REFUSED',reason:String(e.message),execution_performed:false,authority_granted:false};}
}
function exportView(m,observed,profile,draft){validate(m);validateObserved(m,observed);need(Object.entries(observed).every(([k,v])=>m.worlds.some(w=>w.answers[k]===v)),'VIEW_UNOFFERED_ANSWER');need(profiles.includes(profile)&&typeof draft==='string'&&draft.length<=20000,'VIEW_DRAFT');return {schema:1,kind:'aid-context-view',model:cp(m),observed:cp(observed),profile,draft};}
function restoreView(m,packet){
  // Import a view, never authority, effect ledger, or external execution; exact model only.
  keys(packet,['schema','kind','model','observed','profile','draft'],'VIEW_FIELDS');need(packet.schema===1&&packet.kind==='aid-context-view','VIEW_HEADER');validate(m);validate(packet.model);need(same(m,packet.model),'VIEW_MODEL_MISMATCH');
  const result=exportView(m,packet.observed,packet.profile,packet.draft);return {observed:result.observed,profile:result.profile,draft:result.draft,execution_performed:false};
}
function compareModels(before,after){validate(before);validate(after);need(same(before.scope,after.scope),'SCOPE_MISMATCH');const b=mapId(before.effects),a=mapId(after.effects);
  // No silent dropping or changing unresolved effects on model/view revisions. The domain owner must reconcile them first.
  for(const [k,e] of b)if(e.state!=='reconciled')need(a.has(k)&&same(e,a.get(k)),'UNRESOLVED_EFFECT_CHANGED:'+k);
  return {retained_contracts:before.actions.filter(x=>after.actions.some(y=>same(x,y))).map(x=>x.id),unresolved:after.effects.filter(e=>e.state!=='reconciled').map(cp)};
}
// Optional bounded observation policy: fixed worlds, passive exact queries, explicitly offered ordered pairs.
function planTwoStep(m,o,target,pairs){
  validate(m);validateObserved(m,o);need(m.targets.includes(target),'UNKNOWN_TARGET');
  need(m.questions.length<=12&&m.worlds.length<=128,'TWO_STEP_SEARCH_LIMIT');
  need(Array.isArray(pairs)&&pairs.length<=132,'PAIR_MENU');const qids=m.questions.map(q=>q.id);const allowed=new Set();
  for(const pair of pairs){need(Array.isArray(pair)&&pair.length===2&&pair.every(k=>qids.includes(k))&&pair[0]!==pair[1],'PAIR_CONTRACT');const k=canonical(pair);need(!allowed.has(k),'DUPLICATE_PAIR');allowed.add(k);}
  const p=project(m,o);const base={target,scope:'AT_MOST_TWO_PASSIVE_QUERIES_DECLARED_ORDERED_MENU',execution_performed:false,authority_granted:false};
  if(p.state!=='DECLARED_MODEL_ONLY')return {...base,status:p.state,best_cost:null,policies:[]};
  const ws=compatible(m,o),root=common(m,ws,target);if(root.length)return {...base,status:'COMMON_REQUEST_AVAILABLE',best_cost:0,policies:[{actions:root,worst_cost:0}]};
  const offered=m.questions.filter(q=>!own(o,q.id)),part=(W,q)=>{const a=new Map();for(const w of W){const k=w.answers[q.id];if(!a.has(k))a.set(k,[]);a.get(k).push(w);}return [...a.entries()];};
  const leaf=W=>({worlds:W.map(w=>w.id),actions:common(m,W,target),worst_cost:0});
  const firsts=[];
  for(const q of offered){const cells=part(ws,q);if(cells.length<2)continue;const branches=[];let feasible=true;
    for(const [answer,W] of cells){const l=leaf(W);if(l.actions.length){branches.push({answer,...l});continue;}
      const alternatives=[];
      for(const r of offered){if(!allowed.has(canonical([q.id,r.id])))continue;const cs=part(W,r);if(cs.length<2)continue;const leaves=cs.map(([answer,V])=>({answer,...leaf(V)}));if(leaves.every(z=>z.actions.length))alternatives.push({question:r.id,worst_cost:r.cost,branches:leaves});}
      alternatives.sort((a,b)=>a.worst_cost-b.worst_cost||(a.question<b.question?-1:1));if(!alternatives.length){feasible=false;break;}
      branches.push({answer,worlds:W.map(w=>w.id),...alternatives[0],tied_second_questions:alternatives.filter(z=>z.worst_cost===alternatives[0].worst_cost).map(z=>z.question)});
    }
    if(feasible){const cost=q.cost+Math.max(...branches.map(b=>b.worst_cost));need(Number.isSafeInteger(cost),'COST_OVERFLOW');firsts.push({question:q.id,worst_cost:cost,branches});}
  }
  firsts.sort((a,b)=>a.worst_cost-b.worst_cost||(a.question<b.question?-1:1));const best=firsts.length?firsts[0].worst_cost:null;
  return {...base,status:best===null?'NO_OFFERED_TWO_STEP_SOLUTION':'CONDITIONAL_POLICY_AVAILABLE',best_cost:best,policies:firsts.filter(x=>x.worst_cost===best)};
}
const api={canonical,validate,project,preview,receive,exportView,restoreView,compareModels,planTwoStep};if(typeof module==='object'&&module.exports)module.exports=api;else root.AIDContextPalette=api;
})(typeof globalThis==='object'?globalThis:this);
