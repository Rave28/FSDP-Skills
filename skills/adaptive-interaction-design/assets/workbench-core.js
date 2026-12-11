/* Pure offline prototype logic. No storage, network, authority or execution. */
(function(root){
'use strict';
const own=(o,k)=>o!==null&&typeof o==='object'&&Object.hasOwn(o,k);
const localeList=['ar','en','fr'];
const labels={ar:['هذه خطة طلب مرتبة، وليست نتائج منجزة. تحقق من المدخلات والأدلة والصلاحية قبل كل عملية؛ لا تستنتج أن اختيار الخطة يثبت تنفيذها.','المدخلات','المخرج'],en:['This is an ordered request plan, not completed results. Verify inputs, evidence and authority before each operation; selection is not execution.','Inputs','Output'],fr:['Ce plan de requêtes ordonnées ne constitue pas des résultats. Vérifier les entrées, les preuves et les autorisations avant chaque opération; la sélection ne vaut pas exécution.','Entrées','Sortie']};
function validValue(lib,k,v){if(!own(lib.fields,k))return false;const f=lib.fields[k];return f.type==='text'?typeof v==='string'&&!!v.trim()&&[...v].length<=f.max_length:f.type==='choice'?f.choices.includes(v):f.type==='integer'?Number.isSafeInteger(v)&&v>=f.min&&v<=f.max:f.type==='boolean'&&typeof v==='boolean';}
function validDraftValue(lib,k,v){if(!own(lib.fields,k))return false;const f=lib.fields[k];return f.type==='text'?typeof v==='string'&&[...v].length<=f.max_length:f.type==='integer'?v===null||Number.isSafeInteger(v):validValue(lib,k,v);}
function validOrder(lib,order){return Array.isArray(order)&&order.every(k=>typeof k==='string'&&own(lib.operations,k))&&new Set(order).size===order.length;}
function compile(lib,order,parameters,locale){
 if(!validOrder(lib,order)||!order.length)throw Error('INVALID_ORDER');if(!localeList.includes(locale))throw Error('INVALID_LOCALE');
 const required=new Set(order.flatMap(k=>lib.operations[k].fields));for(const k of required)if(!own(parameters,k)||!validValue(lib,k,parameters[k]))throw Error('INVALID_PARAMETER:'+k);
 const producers=Object.create(null),stages=[];for(const k of order){const op=lib.operations[k];if(op.requires.some(a=>!own(producers,a)))throw Error('MISSING_PREDECESSOR:'+k);if(own(producers,op.provides))throw Error('AMBIGUOUS_PRODUCER:'+op.provides);const body=op.variants[locale].body.replace(/\{\{([a-z][a-z0-9_]*)\}\}/g,(_,name)=>JSON.stringify(parameters[name]));stages.push({operation:k,body,inputs:Object.fromEntries(op.requires.map(a=>[a,producers[a]])),provides:op.provides});producers[op.provides]=k;}
 const plan={locale,order:[...order],parameters:Object.fromEntries([...required].map(k=>[k,parameters[k]])),stages};const ll=labels[locale];plan.preview=ll[0]+'\n\n'+stages.map((s,i)=>`${i+1}. ${s.body}\n${ll[1]}: ${JSON.stringify(s.inputs)} | ${ll[2]}: ${s.provides}`).join('\n\n');return plan;
}
const canonical=o=>Array.isArray(o)?o.map(canonical):o&&typeof o==='object'?Object.fromEntries(Object.keys(o).sort().map(k=>[k,canonical(o[k])])):o;
function recover(data,x){if(!x||x.schema!==1||x.kind!=='aid-demo-workspace'||typeof x.case_key!=='string'||!own(data.cases,x.case_key))throw Error('CHECKPOINT_MISMATCH');const c=data.cases[x.case_key];if(JSON.stringify(canonical(x.checkpoint))!==JSON.stringify(canonical(c.packet)))throw Error('CHECKPOINT_MISMATCH');const v=x.composer,lib=data.library;if(!v||!localeList.includes(v.locale)||!validOrder(lib,v.order)||!v.parameters||Object.keys(v.parameters).length!==Object.keys(lib.fields).length||Object.keys(lib.fields).some(k=>!own(v.parameters,k)||!validDraftValue(lib,k,v.parameters[k])))throw Error('INVALID_DRAFT');return structuredClone({case_key:x.case_key,composer:v});}
const api={compile,recover,validValue,validDraftValue};if(typeof module==='object'&&module.exports)module.exports=api;else root.AIDWorkbenchCore=api;
})(typeof globalThis==='object'?globalThis:this);
