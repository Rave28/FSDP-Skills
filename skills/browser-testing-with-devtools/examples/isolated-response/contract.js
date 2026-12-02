'use strict';
// Fictional read/display contract. Matching labels are not authentication.
const strings = ['build','scope','record'];
const integers = ['revision','generation'];
const fields = [...strings,...integers];
function valid(x) {
  return x !== null && typeof x === 'object' &&
    strings.every(k=>Object.hasOwn(x,k)&&typeof x[k]==='string'&&x[k].length>0) &&
    integers.every(k=>Object.hasOwn(x,k)&&Number.isSafeInteger(x[k])&&x[k]>0);
}
function same(a,b) {return valid(a)&&valid(b)&&fields.every(k=>a[k]===b[k]);}
function begin(identity) {
  if(!valid(identity)) throw new TypeError('invalid identity');
  return {identity:Object.freeze(Object.fromEntries(fields.map(k=>[k,identity[k]]))),status:'PENDING',value:null};
}
// Explicit baseline retains the error and legitimate continuation semantics.
function reference(s,issued,r) {
  if(same(s.identity,issued)) {
    if(s.status==='PENDING') {
      if(r && same(issued,r.identity)) {
        if(r.kind==='ok') {
          if(Number.isSafeInteger(r.value)&&r.value>=0) return {...s,status:'READY',value:r.value};
        } else if(r.kind==='unknown'&&r.value===null) {
          return {...s,status:'UNKNOWN',value:null};
        }
      }
      return {...s,status:'ERROR',value:null};
    }
  }
  return s;
}
// Flatten guards without deleting distinctions or changing precedence.
function settle(s,issued,r) {
  if(!same(s.identity,issued)||s.status!=='PENDING') return s;
  if(!r||!same(issued,r.identity)) return {...s,status:'ERROR',value:null};
  if(r.kind==='ok'&&Number.isSafeInteger(r.value)&&r.value>=0) return {...s,status:'READY',value:r.value};
  if(r.kind==='unknown'&&r.value===null) return {...s,status:'UNKNOWN',value:null};
  return {...s,status:'ERROR',value:null};
}
function keyForCache(x) {
  if(!valid(x)) throw new TypeError('invalid identity');
  // Immutable read snapshot key; only useful under an admitted source-freshness contract.
  return JSON.stringify([...strings,'revision'].map(k=>x[k]));
}
function rollbackLayer(s,id) {
  const layers=s.layers.filter(p=>p.id!==id);
  return {base:s.base,layers,visible:Object.assign({},s.base,...layers.map(p=>p.patch))};
}
const api={begin,reference,settle,keyForCache,rollbackLayer};
if(typeof module!=='undefined') module.exports=api;
else globalThis.Contract=api;
