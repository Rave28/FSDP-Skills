"""Construct a source-bound conditional model from the five carried historical receipts.
No original producer is rerun. Counterfactual source/language revisions are declared, not observed.
"""
import argparse, copy, hashlib, json, zipfile
from pathlib import Path
from workbench import ROOT,read,restore,project,operation_request

def sha(b):return hashlib.sha256(b).hexdigest()
def build(archive):
    lib=read(ROOT/'references/workbench-operations.json');plan=read(ROOT/'references/workbench-review.json')
    with zipfile.ZipFile(archive) as z:
        packet=json.loads(z.read('real_case/checkpoint.json'));base=restore(lib,plan,packet)['snapshot']; receipts=base['receipts']
        checks={k:sha(z.read(v['evidence_ref']))==v['artifact_sha256'] for k,v in receipts.items()}
    if not all(checks.values()):raise ValueError('receipt bytes mismatch')
    cases={'unchanged':{},'language-only':{'report_language':'fr'},'source-only':{'source_revision':'hypothetical-source-r2'},'both':{'report_language':'fr','source_revision':'hypothetical-source-r2'}}
    questions=[{'id':'source_changed','cost':1,'prompt':'Does the source revision differ from the recorded revision?'},{'id':'language_changed','cost':1,'prompt':'Does the report language differ?'},{'id':'exact_case','cost':3,'prompt':'Which of the four stipulated revision cases applies?'}]
    # Targets are independent questions, not a jointly executable portfolio.
    m=dict(schema=1,scope=dict(project='AID-FDL-04-local',branch='source-bound-hypothetical-revision',goal='Retain or refresh the five carried receipts under the four declared revision cases',model_id='AID-FDL-04-actual-receipts-v1'),basis='Five original receipt artifacts byte-checked from the supplied evidence ZIP. The four revision alternatives and question costs are hypothetical. Eligibility is derived from the existing V2.8 project() output. No live project or source change is asserted.',complete=True,targets=list(receipts),actions=[],questions=questions,worlds=[],effects=[])
    definitions={}; views={}
    for name,delta in cases.items():
        s=copy.deepcopy(base);s['parameters'].update(delta);v=project(lib,plan,s);views[name]={n['id']:n['status'] for n in v['nodes']}
        eligible=[]
        for n in v['nodes']:
            k=n['id'];r=receipts.get(k)
            if not r:continue
            st=n['status'];inputs={'historical_artifact':r['artifact_sha256']}
            if st=='VERIFIED_DECLARED':
                key='retain-'+k;request=f'Retain the admitted {k} receipt bound to SHA-256 {r["artifact_sha256"]}; do not repeat the producer.';kind='analysis';inputs['receipt_binding']=r['binding_sha256'];steps=[]
            elif st=='REFRESH_RECEIPT':
                # Exact current V2.8 binding and current operation contract: no generic stale action.
                key='refresh-'+k+'-'+n['binding_sha256'][:16];request=f'Request refresh of {k} only under current binding {n["binding_sha256"]}; validate retained inputs before any work.';kind='plan';inputs['current_binding']=n['binding_sha256'];steps=[dict(id='bind-current',requires=['historical_artifact','current_binding'],provides='bound-plan',contract_ref='V2.8:project/prepare-not-execution')]
            elif st=='WAIT_DEPENDENCY':
                key='hold-'+k;request=f'Hold {k}; independently verify its required predecessor receipts before refreshing this dependent result.';kind='read_check';steps=[]
            else:raise ValueError(f'unexpected status {k}: {st}')
            a=dict(id=key,target=k,kind=kind,request=request,inputs=inputs,steps=steps,blocked_by=[])
            if key in definitions and definitions[key]!=a:raise ValueError('different contracts share id')
            definitions[key]=a;eligible.append(key)
        m['worlds'].append(dict(id=name,eligible=eligible,answers=dict(source_changed='yes' if 'source_revision' in delta else 'no',language_changed='yes' if 'report_language' in delta else 'no',exact_case=name)))
    m['actions']=list(definitions.values())
    return {'model':m,'ordered_pairs':[['source_changed','language_changed'],['language_changed','source_changed']],'source_archive_sha256':sha(Path(archive).read_bytes()),'checkpoint_sha256':packet['sha256'],'receipt_checks':checks,'projections':views,'scope':'Source-bound real historical bytes and hypothetical revisions; not a live change or independent rerun of original work.'}

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('evidence_archive',type=Path);a.add_argument('output',type=Path);x=a.parse_args();x.output.write_text(json.dumps(build(x.evidence_archive),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
