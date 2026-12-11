/* Read a Python-produced fixture, compare actual browser-core functions in Node. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const core=require('../assets/workbench-core.js');
const f=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),data=f.data;let compileCases=0,recoverCases=0,adverse=0;
for(const c of f.compositions){let actual=null;try{actual=core.compile(data.library,c.order,c.parameters,c.locale)}catch(e){if(c.expected!==null)throw e;}
 if(c.expected===null)assert.equal(actual,null);else{assert.deepEqual(actual.stages,c.expected);assert.equal(actual.locale,c.locale);assert.equal(actual.order.length,c.order.length);assert.ok(actual.preview.includes(c.expected[0].body));}compileCases++;}
for(const [key,v] of Object.entries(data.cases)){let sample={schema:1,kind:'aid-demo-workspace',case_key:key,checkpoint:v.packet,composer:{locale:'ar',order:['scan'],parameters:structuredClone(data.parameters)}};assert.deepEqual(core.recover(data,sample),{case_key:key,composer:sample.composer});recoverCases++;
 let bad=structuredClone(sample);bad.checkpoint.payload.snapshot.branch='tamper';assert.throws(()=>core.recover(data,bad),/CHECKPOINT_MISMATCH/);adverse++;
 bad=structuredClone(sample);bad.composer.parameters.focus='';bad.composer.parameters.max_cases=null;assert.equal(core.recover(data,bad).composer.parameters.max_cases,null);recoverCases++;
 bad=structuredClone(sample);bad.composer.order=['scan','scan'];assert.throws(()=>core.recover(data,bad),/INVALID_DRAFT/);adverse++;
 bad=structuredClone(sample);bad.case_key='__proto__';assert.throws(()=>core.recover(data,bad),/CHECKPOINT_MISMATCH/);adverse++;
}
console.log(JSON.stringify({compileCases,recoverCases,adverse,scope:'Node execution of shared browser logic, not DOM or native client rendering'}));
