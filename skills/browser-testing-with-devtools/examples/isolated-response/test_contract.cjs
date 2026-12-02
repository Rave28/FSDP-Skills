const {test} = require('node:test');
const assert = require('node:assert/strict');
const {begin, reference, settle, keyForCache, rollbackLayer} = require('./contract.js');
const a = {build:'fixture-v1', scope:'alpha', record:'001', revision:2, generation:1};
const b = {...a, record:'002', generation:2};
const ok = (identity, value=0) => ({identity, kind:'ok', value});
const pending = begin(b);

test('legitimate zero is a completed result', () => {
  assert.deepEqual(settle(pending,b,ok(b)), {...pending,status:'READY',value:0});
});
test('late old selection preserves current completed state', () => {
  const current=settle(pending,b,ok(b));
  assert.strictEqual(settle(current,a,ok(a,99)),current);
});
test('old attempt for same entity and revision cannot complete current request', () => {
  const old={...b,generation:1};
  assert.strictEqual(settle(pending,old,ok(old,99)),pending);
});
test('current request with wrong response identity is error, not ready', () => {
  for(const field of Object.keys(b)) {
    const wrong={...b,[field]:typeof b[field]==='number'?b[field]+1:'wrong'};
    assert.equal(settle(pending,b,ok(wrong)).status,'ERROR');
  }
});
test('unknown, malformed and transport failure are not zero', () => {
  assert.equal(settle(pending,b,{identity:b,kind:'unknown',value:null}).status,'UNKNOWN');
  for(const x of [null,{},ok(b,null),ok(b,'0'),ok(b,-1),ok(b,NaN),{identity:b,kind:'error',value:null}]) {
    assert.equal(settle(pending,b,x).status,'ERROR');
  }
});
test('duplicate completion cannot overwrite first terminal result', () => {
  const done=settle(pending,b,ok(b,3));
  assert.strictEqual(settle(done,b,ok(b,4)),done);
});
test('identity uses exact typed values without coercion or missing fields', () => {
  assert.throws(()=>begin({...a,revision:'2'}));
  assert.throws(()=>begin({...a,generation:0}));
  const missing={...a}; delete missing.scope;
  assert.throws(()=>begin(missing));
  assert.equal(settle(pending,b,ok({...b,revision:'2'})).status,'ERROR');
});
test('cache identity retains scope revision build but not request generation', () => {
  assert.equal(keyForCache(b),keyForCache({...b,generation:19}));
  for(const k of ['build','scope','record','revision']) {
    assert.notEqual(keyForCache(b),keyForCache({...b,[k]:typeof b[k]==='number'?99:'different'}));
  }
  assert.notEqual(keyForCache({...b,scope:'a:b',record:'c'}),keyForCache({...b,scope:'a',record:'b:c'}));
});
test('failure of older optimistic layer does not erase independent later layer or confirmed base', () => {
  const state={base:{title:'new confirmed',flag:false},layers:[{id:'p1',patch:{title:'tentative'}},{id:'p2',patch:{flag:true}}]};
  assert.deepEqual(rollbackLayer(state,'p1'),{base:state.base,layers:[state.layers[1]],visible:{title:'new confirmed',flag:true}});
  assert.equal(state.layers.length,2);
});
test('exhaustive finite reference/candidate transition contrast', () => {
  const states=[begin(a),begin(b),{...begin(b),status:'READY',value:0},{...begin(a),status:'ERROR',value:null}];
  const ids=[a,b,...Object.keys(a).map(k=>({...a,[k]:typeof a[k]==='number'?9:'changed'})),null,{}];
  let count=0;
  for(const s of states) for(const issued of ids) for(const id of ids) {
    for(const envelope of [ok(id,0),ok(id,9),ok(id,null),{identity:id,kind:'unknown',value:null},null]) {
      assert.deepEqual(settle(s,issued,envelope),reference(s,issued,envelope));
      count++;
    }
  }
  assert.equal(count,1620);
});
