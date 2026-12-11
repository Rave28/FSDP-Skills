/* Reference projection only. No fetch, execution, persistence or authorization. */
function sourceView(m, routes, selected, related) {
  const index=new Map(m.records.map(r=>[r.id,r]));
  const routeIndex=new Map(m.routes.map(r=>[r.id,r]));
  const allowed=new Set();
  for(const id of routes){if(!routeIndex.has(id))throw Error('Unknown route');for(const k of routeIndex.get(id).record_ids)allowed.add(k);}
  for(const id of selected)if(!index.has(id))throw Error('Unknown record');
  const active=[...new Set(selected)].filter(k=>allowed.has(k)).sort();
  const outside=[...new Set(selected)].filter(k=>!allowed.has(k)).sort();
  const sources=new Map();let logical=0,logicalBytes=0;
  for(const id of active){const row=index.get(id);for(const ref of [row.primary,...(related?(row.related||[]):[])]){
    logical++;logicalBytes+=ref.bytes;
    if(!sources.has(ref.locator))sources.set(ref.locator,{...ref,record_ids:[]});
    const g=sources.get(ref.locator);if(g.sha256!==ref.sha256||g.bytes!==ref.bytes)throw Error('Conflicting source pins');
    if(!g.record_ids.includes(id))g.record_ids.push(id);
  }}
  const unique=[...sources.values()].sort((a,b)=>a.locator<b.locator?-1:a.locator>b.locator?1:0);
  return {active_records:active,outside_records:outside,logical_refs:logical,logical_payload_bytes:logicalBytes,
    selected_payload_bytes:unique.reduce((n,s)=>n+s.bytes,0),sources:unique,allowed:[...allowed].sort()};
}
if(typeof module!=='undefined'&&module.exports)module.exports={sourceView};
if(typeof document!=='undefined'){
  const m=JSON.parse(document.getElementById('model').textContent),$=id=>document.getElementById(id);
  const labels=['إعادة ربط الأدلة بالمستهلك','تركيب الأدلة غير المحسومة','تغيير السؤال والشواهد','اكتشاف القدرات والبرومبتات','الاستمرارية والاسترجاع','أدوار الأدلة والفرص','الاكتشاف وشرط التوقف'];
  const routes=new Set(m.initial_routes),selected=new Set(m.initial_selection);let related=false;
  function el(tag,text,cls){const node=document.createElement(tag);if(text!==undefined)node.textContent=text;if(cls)node.className=cls;return node;}
  function labelText(x){return typeof x==='string'?x:(x?.ar||x?.en||JSON.stringify(x));}
  function choice(parent,title,checked,change){const l=el('label',undefined,'choice'),i=el('input');i.type='checkbox';i.checked=checked;i.addEventListener('change',()=>change(i.checked));l.append(i,el('span',title));parent.append(l);}
  $('packet').textContent='SHA-256: '+m.packet_sha256;
  m.routes.forEach((r,i)=>choice($('routes'),r.id+' — '+labels[i],routes.has(r.id),checked=>{if(checked)routes.add(r.id);else routes.delete(r.id);render(true);}));
  $('related').addEventListener('change',()=>{related=$('related').checked;render(false);});
  $('all').addEventListener('click',()=>{for(const k of sourceView(m,[...routes],[...selected],related).allowed)selected.add(k);render(true);});
  $('clear').addEventListener('click',()=>{for(const k of sourceView(m,[...routes],[...selected],related).allowed)selected.delete(k);render(true);});
  function render(rebuild){
    let v;try{v=sourceView(m,[...routes],[...selected],related);}catch(e){for(const id of ['outside','activeCount','logicalCount','uniqueCount','bytes','request','bypass']){if(id==='request')$(id).value='';else $(id).textContent='';}$('records').replaceChildren();$('sources').replaceChildren();$('status').textContent='تعذر إعداد المعاينة. تحقق من الفهرس.';$('copyRequest').disabled=true;return;}
    const byId=new Map(m.records.map(r=>[r.id,r]));
    if(rebuild){$('records').replaceChildren();for(const id of v.allowed){const row=byId.get(id);choice($('records'),id+' — '+labelText(row.title)+' ['+(row.evidence_status||'reference')+']',selected.has(id),checked=>{if(checked)selected.add(id);else selected.delete(id);render(false);});}}
    $('bypass').replaceChildren();for(const r of m.routes.filter(r=>routes.has(r.id)))$('bypass').append(el('p',r.id+': '+r.direct_bypass));
    $('status').textContent=v.active_records.length?'معاينة فقط؛ لم يُنفذ استرجاع جديد.':'لا توجد سجلات نشطة. اختر ما يحتاجه الهدف.';
    $('outside').textContent=v.outside_records.length?'اختيارات محفوظة خارج النطاق الحالي (لا تُدرج في طلب القراءة): '+v.outside_records.join(', '):'لا اختيارات معلقة خارج النطاق.';
    $('activeCount').textContent=v.active_records.length;$('logicalCount').textContent=v.logical_refs;$('uniqueCount').textContent=v.sources.length;
    $('bytes').textContent='حمولة المراجع المنطقية: '+v.logical_payload_bytes.toLocaleString()+' بايت؛ بعد تجميع المواضع: '+v.selected_payload_bytes.toLocaleString()+' بايت.';
    $('sources').replaceChildren();for(const s of v.sources){const d=el('div',undefined,'source');d.append(el('strong',s.record_ids.join(' · ')),el('div',s.locator,'mono'),el('div',s.sha256+' | '+s.bytes+' bytes','mono'));$('sources').append(d);}
    $('request').value=v.active_records.length?JSON.stringify({purpose:'REFERENCE_REVIEW_ONLY',packet_sha256:m.packet_sha256,current_routes:[...routes].sort(),selected_records:[...selected].sort(),active_records:v.active_records,include_related:related,sources:v.sources,scientific_sufficiency:'NOT_ESTABLISHED',instruction:'Recheck independently current goal, scope and packet; use original reader; prefer direct when sufficient; do not execute source code or modify registries.'},null,2):'';
    $('copyRequest').disabled=!v.active_records.length;
  }
  $('copyRequest').addEventListener('click',()=>{$('request').focus();$('request').select();});
  const prompts=m.candidate_registry.items;
  prompts.forEach((p,i)=>{const o=el('option',p.title);o.value=String(i);$('promptSelect').append(o);});
  function promptView(){const p=prompts[Number($('promptSelect').value)];$('promptText').value=p?p.prompt:'';$('promptIdentity').textContent=p?JSON.stringify({...p.binding,revision:m.candidate_registry.revision}):'';}
  $('promptSelect').addEventListener('change',promptView);$('copyPrompt').addEventListener('click',()=>{$('promptText').focus();$('promptText').select();});
  render(true);promptView();
}
