'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const P=require('../assets/context-palette.js'), C=JSON.parse(fs.readFileSync(path.join(__dirname,'../references/context-palette-example.json'),'utf8'));
const clone=x=>JSON.parse(JSON.stringify(x));const t=(r,k)=>r.targets.find(x=>x.target===k);
let enumerations=0,questionComparisons=0;
test('nonempty common, cheapest discriminating questions and independent unknown effect',()=>{
  const p=P.project(C);assert.deepEqual(t(p,'independent').common,['retain-notes']);assert.deepEqual(t(p,'dependent').min_cost_questions,['source_changed']);
  assert.deepEqual(t(p,'joint-conflict').common,[]);assert.deepEqual(t(p,'joint-conflict').min_cost_questions,['language_changed','source_changed']);
  assert.deepEqual(p.question_coverage.find(q=>q.id==='source_changed').targets,['dependent','joint-conflict']);assert.equal(t(p,'blocked').status,'NO_OFFERED_ONE_STEP_SOLUTION');assert.equal(p.unresolved[0].id,'prior-run');assert.equal(p.execution_performed,false);
  assert.equal(t(P.project(C,{source_changed:'yes'}),'dependent').common[0],'refresh-source');
});
test('pairwise common does not imply one common joint request',()=>{
  for(const [a,b] of [[0,1],[0,2],[1,2]]){const m=clone(C);m.worlds=[m.worlds[a],m.worlds[b]];assert.equal(t(P.project(m),'joint-conflict').common.length,1);}
  assert.equal(t(P.project(C),'joint-conflict').common.length,0);
});
test('empty or incomplete models fail closed, no vacuous universal request',()=>{
  assert.equal(P.project(C,{source_changed:'impossible'}).state,'INCONSISTENT_OBSERVATIONS');assert.throws(()=>P.preview(C,{source_changed:'impossible'},'retain-notes'));
  const m=clone(C);m.complete=false;assert.ok(P.project(m).targets.every(x=>!x.common.length&&!x.questions.length));assert.throws(()=>P.preview(m,{},'retain-notes'));
  m.complete=true;m.worlds=[];assert.equal(P.project(m).state,'INCONSISTENT_OBSERVATIONS');
});
test('local receiver exact request: no effect from preview, no implicit authority',()=>{
  const p=P.preview(C,{},'retain-notes');const r=P.receive(C,{},clone(p),p);assert.equal(r.status,'REQUEST_ADMITTED_LOCALLY');assert.equal(r.execution_performed,false);assert.equal(r.authority_granted,false);
  const q=clone(p);q.request+=' X';assert.equal(P.receive(C,{},q,p).status,'REQUEST_REFUSED');
  const q2=clone(p);q2.action.request+=' X';assert.equal(P.receive(C,{},q2,q2).status,'REQUEST_REFUSED');
});
test('nonmaterial change and narrowing retain; material source/scope changes and expanded incompatible world reject',()=>{
  const p=P.preview(C,{},'retain-notes');assert.equal(P.receive(C,{source_changed:'yes'},p,p).status,'REQUEST_ADMITTED_LOCALLY');
  const other=clone(C);other.actions.find(a=>a.id==='refresh-report').inputs.report='fixture:unrelated-r2';assert.equal(P.receive(other,{},p,p).status,'REQUEST_ADMITTED_LOCALLY');
  const changed=clone(C);changed.actions[0].inputs.notes='fixture:notes-r2';assert.equal(P.receive(changed,{},p,p).reason,'STALE_MATERIAL_CONTRACT');
  const branch=clone(C);branch.scope.branch='other';assert.equal(P.receive(branch,{},p,p).status,'REQUEST_REFUSED');
  const expand=clone(C);expand.worlds.push({...clone(C.worlds[0]),id:'new-world',eligible:['a']});assert.equal(P.receive(expand,{},p,p).status,'REQUEST_REFUSED');
  assert.equal(P.receive(C,{source_changed:'yes'},P.preview(C,{source_changed:'no'},'refresh-report'),P.preview(C,{source_changed:'no'},'refresh-report')).status,'REQUEST_REFUSED');
});
test('effect state is independent of selection, blocks only explicitly bound action, stale restoration refused',()=>{
  const p=P.project(C,{source_changed:'yes'});assert.equal(p.unresolved.length,1);assert.throws(()=>P.preview(C,{},'retry'));
  const after=clone(C);after.effects[0].state='reconciled';after.effects[0].ref='fixture:separate-domain-admission';assert.throws(()=>P.compareModels(C,after),/UNRESOLVED_EFFECT_CHANGED/);
  assert.deepEqual(t(P.project(after),'blocked').common,['retry']); // supplied separate declared state, not reconciliation by model
  const packet=P.exportView(C,{},'actions','draft');assert.throws(()=>P.restoreView(after,packet),/VIEW_MODEL_MISMATCH/);
  const removed=clone(C);removed.actions=removed.actions.filter(a=>a.id!=='retry');removed.worlds.forEach(w=>w.eligible=w.eligible.filter(x=>x!=='retry'));removed.effects=[];assert.throws(()=>P.compareModels(C,removed),/UNRESOLVED_EFFECT_CHANGED/);
});
test('view export/restoration preserves invalid unfinished drafts but no preview or effect',()=>{
  const pack=P.exportView(C,{source_changed:'yes'},'exploration','');assert.deepEqual(P.restoreView(C,pack),{observed:{source_changed:'yes'},profile:'exploration',draft:'',execution_performed:false});
  const tamper=clone(pack);tamper.model.scope.goal+=' X';assert.throws(()=>P.restoreView(C,tamper),/VIEW_MODEL_MISMATCH/);
  const invalid=clone(pack);invalid.profile='fake';assert.throws(()=>P.restoreView(C,invalid));
  const other=clone(C);other.actions[1].request+=' updated';assert.throws(()=>P.restoreView(other,pack));
});
test('composition requires exact input, correct order and unique artifact producers',()=>{
  const m=clone(C);m.actions[0].steps.reverse();assert.throws(()=>P.project(m),/MISSING_PREDECESSOR/);
  const n=clone(C);n.actions[0].steps[1].provides='support';assert.throws(()=>P.project(n),/AMBIGUOUS_PRODUCER/);
  const q=clone(C);q.actions[0].inputs={};assert.throws(()=>P.project(q),/MISSING_PREDECESSOR/);
});
test('selective retention distinguishes contract identity from current eligibility',()=>{
  const m=clone(C);m.actions[1].inputs.report='fixture:r2';m.worlds[0].eligible=m.worlds[0].eligible.filter(k=>k!=='retain-notes');
  const d=P.compareModels(C,m);assert.ok(d.retained_contracts.includes('retain-notes'));assert.ok(!d.retained_contracts.includes('refresh-report'));assert.equal(t(P.project(m),'independent').common.length,0);
});
test('strong direct oracle across every 3-world x 3-action eligibility matrix and three offered partitions',()=>{
  const m=clone(C);m.targets=['joint-conflict'];m.actions=m.actions.filter(a=>a.target==='joint-conflict');m.effects=[];m.questions=m.questions.filter(q=>q.id!=='irrelevant');
  const acts=['a','b','c'];
  // Independent oracle: brute enumerate each action in each explicit cell. Compare both universal request and all offered distinctions.
  const direct=(ws)=>acts.filter(a=>ws.length&&ws.every(w=>w.eligible.includes(a)));
  for(let bits=0;bits<512;bits++){
    m.worlds.forEach((w,i)=>{w.eligible=acts.filter((_,j)=>(bits>>(i*3+j))&1);delete w.answers.irrelevant;});
    const p=t(P.project(m),'joint-conflict'), expected=direct(m.worlds);assert.deepEqual(p.common,expected);enumerations++;
    if(expected.length){assert.equal(p.questions.length,0);continue;}
    const good=[];for(const q of m.questions){const values=[...new Set(m.worlds.map(w=>w.answers[q.id]))];const yes=values.length>1&&values.every(v=>direct(m.worlds.filter(w=>w.answers[q.id]===v)).length>0);assert.equal(p.questions.find(x=>x.id===q.id).decisive,yes);questionComparisons++;if(yes)good.push(q);}
    const best=good.filter(q=>q.cost===Math.min(...good.map(x=>x.cost))).map(q=>q.id).sort();assert.deepEqual(p.min_cost_questions,best);
  }
  console.log(JSON.stringify({eligibility_matrices:enumerations,question_comparisons:questionComparisons,scope:'finite synthetic declared model; direct mathematical oracle, not model/user performance'}));
});
test('all observation subsets and costs, including no discrimination and tie',()=>{
  const m=clone(C);const base=P.project(m);assert.equal(t(base,'dependent').questions.find(q=>q.id==='irrelevant').decisive,false);
  m.questions.find(q=>q.id==='exact_case').cost=0;assert.deepEqual(t(P.project(m),'dependent').min_cost_questions,['exact_case']);
  m.questions.find(q=>q.id==='source_changed').cost=0;assert.deepEqual(t(P.project(m),'dependent').min_cost_questions,['exact_case','source_changed']);
});
test('malformed models and data boundaries',()=>{
  for(const mutate of [m=>m.questions[0].cost=-1,m=>m.actions.push(clone(m.actions[0])),m=>m.worlds[0].eligible.push('invented'),m=>delete m.worlds[0].answers.exact_case,m=>m.actions[0].kind='external_mutation',m=>m.actions[0].blocked_by=['nonexistent'],m=>m.worlds[0].id='constructor']){
    const m=clone(C);mutate(m);assert.throws(()=>P.project(m));}
  assert.throws(()=>P.project(C,{unknown:'x'}));assert.throws(()=>P.canonical({bad:NaN}));
});
test('two-step policy: selective continuation with explicitly offered ordered pairs; no invented co-eligibility',()=>{
  // Three worlds with different acceptable actions. Exact query costs 3; cheap ordered queries cost 1 each.
  const m=clone(C);m.targets=['joint-conflict'];m.actions=m.actions.filter(a=>a.target==='joint-conflict');m.effects=[];m.worlds.forEach((w,i)=>w.eligible=[['a','b','c'][i]]);
  const ps=P.planTwoStep(m,{},'joint-conflict',[['source_changed','language_changed']]);assert.equal(ps.best_cost,2);assert.equal(ps.policies[0].question,'source_changed');assert.equal(ps.policies[0].branches.find(b=>b.answer==='no').actions[0],'a');assert.equal(ps.policies[0].branches.find(b=>b.answer==='yes').question,'language_changed');
  assert.equal(P.planTwoStep(m,{},'joint-conflict',[]).best_cost,3);
  assert.equal(P.planTwoStep(m,{exact_case:'both'},'joint-conflict',[]).best_cost,0);
  assert.throws(()=>P.planTwoStep(m,{},'joint-conflict',[['source_changed','source_changed']]));
  assert.throws(()=>P.exportView(C,{source_changed:'not-offered'},'actions',''));
});
test('exhaustive two-step policy costs against independent recursive enumerator',()=>{
  const m=clone(C);m.targets=['joint-conflict'];m.actions=m.actions.filter(a=>a.target==='joint-conflict');m.effects=[];m.questions=m.questions.filter(q=>q.id!=='irrelevant');m.worlds.forEach(w=>delete w.answers.irrelevant);
  const acts=['a','b','c'],menus=[[],[['source_changed','language_changed']],[['language_changed','source_changed']],[['source_changed','language_changed'],['language_changed','source_changed']]];
  let checks=0;for(let bits=0;bits<512;bits++){m.worlds.forEach((w,i)=>w.eligible=acts.filter((_,j)=>(bits>>(i*3+j))&1));for(const menu of menus){
    const solve=(worlds,first=null)=>{if(acts.some(a=>worlds.every(w=>w.eligible.includes(a))))return 0;let z=Infinity;
      for(const q of m.questions){if(first&&!menu.some(pair=>pair[0]===first&&pair[1]===q.id))continue;const cells=[...new Set(worlds.map(w=>w.answers[q.id]))].map(v=>worlds.filter(w=>w.answers[q.id]===v));if(cells.length<2)continue;
        const costs=cells.map(cell=>first?(acts.some(a=>cell.every(w=>w.eligible.includes(a)))?0:Infinity):solve(cell,q.id));z=Math.min(z,q.cost+Math.max(...costs));}return z;};
    const r=P.planTwoStep(m,{},'joint-conflict',menu);const v=solve(m.worlds);assert.equal(r.best_cost,Number.isFinite(v)?v:null);checks++;
  }}console.log(JSON.stringify({adaptive_cost_comparisons:checks,scope:'declared finite one-use ordered query menus, independent recursive oracle'}));
});
