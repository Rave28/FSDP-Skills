/* Offline projection of a pinned, Python-generated finite case; no live execution. */
(function(root){
'use strict';
const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
function initial(data){return {schema:1,bundle:data.bundle,caseId:'main',workspace:data.cases.main.workspace,mask:7,budget:11,claim:'compiler_result',planIndex:0};}
function validate(data,v){
 if(!v||v.schema!==1||v.bundle!==data.bundle||!own(data.cases,v.caseId))throw Error('Draft identity mismatch');
 const c=data.cases[v.caseId];
 if(v.workspace!==c.workspace||!Number.isInteger(v.mask)||v.mask<0||v.mask>7||!Number.isInteger(v.budget)||v.budget<0||v.budget>20)throw Error('Draft selection mismatch');
 if(v.claim!==null&&!own(c.claims,v.claim))throw Error('Unknown claim');
 const n=c.plans[String(v.mask)].previews.length;
 if(!Number.isInteger(v.planIndex)||v.planIndex<0||v.planIndex>=Math.max(1,n))throw Error('Unknown plan');
 return {schema:1,bundle:v.bundle,caseId:v.caseId,workspace:v.workspace,mask:v.mask,budget:v.budget,claim:v.claim,planIndex:v.planIndex};
}
function change(data,v,patch){
 const old=validate(data,v);const next={...old,...patch};
 if(own(patch,'caseId')&&patch.caseId!==old.caseId){if(!own(data.cases,next.caseId))throw Error('Unknown scenario');const c=data.cases[next.caseId];next.workspace=c.workspace;next.claim=own(c.claims,old.claim)?old.claim:Object.keys(c.claims)[0]||null;next.planIndex=0;}
 if(own(patch,'mask')&&patch.mask!==old.mask)next.planIndex=0;
 return validate(data,next);
}
function view(data,v){
 v=validate(data,v);const c=data.cases[v.caseId],p=c.plans[String(v.mask)];
 const fits=m=>c.plans[String(m)].cost!==null&&c.plans[String(m)].cost<=v.budget;
 const feasible=Array.from({length:8},(_,m)=>m).filter(m=>(m&v.mask)===m&&fits(m));
 const maximal=feasible.filter(m=>!feasible.some(n=>n!==m&&(m&n)===m));
 const full=v.mask!==0&&fits(v.mask);
 const goals=data.goals.filter((_,i)=>v.mask&(1<<i));
 const preview=full?p.previews[v.planIndex]:null;
 if(preview&&preview.budget>v.budget)throw Error('Preview budget exceeds selection');
 return {case:c,plan:p,full,maximal,goals,preview,claim:v.claim===null?null:c.claims[v.claim],radar:c.radar.filter(r=>goals.includes(r.goal))};
}
function request(data,v){const x=view(data,v);if(!x.preview)throw Error('No full feasible preview');return {schema:1,workspace:x.case.workspace,bundle:data.bundle,selection:validate(data,v),preview:x.preview,scope:'LOCAL_REVIEW_ONLY_NO_EFFECTS'};}
const api={initial,validate,change,view,request};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.AIDStudio=api;
})(typeof globalThis!=='undefined'?globalThis:this);
