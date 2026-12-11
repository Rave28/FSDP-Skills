"""Build a source-bound AID case from exact local archives and a recorded request.
No browser, remote access, new authority or field performance claim.
"""
import argparse
import copy
import hashlib
import io
import itertools
import json
import pathlib
import zipfile
from aid_outcome_compiler import compile_outcomes
from cognitive_workspace import (digest,fact_ref,claim_ref,project,fork,compare,return_candidates,radar,plan,prepare,recheck)


def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
    if not x:raise ValueError(m)
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
def archive(data):
    z=zipfile.ZipFile(io.BytesIO(data)); names=z.namelist();need(len(names)==len(set(names)) and z.testzip() is None,'invalid archive');return z
def manifest(z):
    m=json.loads(z.read('MANIFEST.json'))['files'];need(set(m)|{'MANIFEST.json'}==set(z.namelist()),'manifest file set')
    for n,v in m.items():
        b=z.read(n);need(len(b)==v['bytes'] and sha(b)==v['sha256'],'manifest: '+n)
    return m


def direct(model,goals,retained=()):
    """Independent exhaustive subsets, including exact minimum of individual-optimal route unions."""
    ops=tuple(model['costs']); panels=list(map(set,model['panels'])); routes={g:list(map(set,rs)) for g,rs in model['routes'].items()}
    def cost(s):return sum(model['costs'][k] for k in s-set(retained))
    def allowed(s):return any(s<=p for p in panels)
    subsets=[{k for k,b in zip(ops,bits) if b} for bits in itertools.product((0,1),repeat=len(ops))]; subsets=[s for s in subsets if allowed(s)]
    min_full=min((cost(s) for s in subsets if all(any(r<=s for r in routes[g]) for g in goals)),default=None)
    per={g:min((cost(r) for r in routes[g] if allowed(r)),default=None) for g in goals}
    tied={g:[r for r in routes[g] if allowed(r) and cost(r)==per[g]] for g in goals}
    dedup=min((cost(s) for s in subsets if all(any(r<=s for r in tied[g]) for g in goals)),default=None)
    return {'minimum_full_cost':min_full,'separate_cost':sum(per.values()) if all(v is not None for v in per.values()) else None,'best_union_of_individual_minima':dedup}


def fact(value,source,revision,kind='local_observation',status='admitted'):
    return {'value':value,'source':source,'revision':revision,'kind':kind,'status':status}
def claim(contract,value,supports,level='reviewed'):
    return {'contract':contract,'value':value,'supports':supports,'level':level}


def build(parent,prototype,receipt,received_text):
    pbytes=parent.read_bytes(); prbytes=prototype.read_bytes(); rb=receipt.read_bytes(); text=received_text.read_bytes()
    with archive(pbytes) as p, archive(prbytes) as pr:
        pm=manifest(p); ps=json.loads(p.read('CURRENT_STATE.json')); v1=p.read(ps['parent_archive']);need(sha(v1)==ps['parent_sha256'],'parent anchor')
        with archive(v1) as old:
            manifest(old); skill=old.read('L1_CURRENT/skill.zip'); need(sha(skill)==ps['candidate_sha256'],'skill pin')
            with archive(skill) as sk: skill_count=len(sk.namelist())
        for line in pr.read('SHA256SUMS').decode().splitlines():
            h,n=line.split(maxsplit=1);need(sha(pr.read(n))==h,'prototype member '+n)
        model_bytes=pr.read('example.json'); model=json.loads(model_bytes); code_bytes=pr.read('compiler.py')
        need(code_bytes==pathlib.Path(__file__).with_name('aid_outcome_compiler.py').read_bytes(),'exact prototype code')
        computed=compile_outcomes(model,list(model['routes']),13); oracle=direct(model,list(model['routes']))
        need(all(computed[k]==v for k,v in oracle.items()),'oracle disagreement')
        old_result=json.loads(pr.read('result.json'))
        # Historical output may be a structured scenario collection. The new computed witness is independently checked.
        r=json.loads(rb); c=json.loads(p.read('NATIVE02_CONTRACT.json')); m=json.loads(p.read('MATRIX.json'))
        need(r['parent_sha256']==sha(pbytes) and r['candidate_sha256']==sha(skill),'receipt parent')
        v=c['previews'][r['target']+'|'+r['preview_case']]
        request=(f"AID-FDL-04-NATIVE-02 | baseline={c['candidate_sha256'][:16]} | target={r['target']} | preview_case={r['preview_case']} | recheck_case={r['recheck_case']} | action={v['action']} | preview_sha256={v['preview_sha256']} | route={r['route_marker']} | "+c['suffix']).encode()
        need(request==text and sha(text)==r['request_sha256'] and r['preview_sha256']==v['preview_sha256'],'observed request bytes')
        row=next(x for x in m['matrix'] if all(x[k]==r[k] for k in ('target','preview_case','recheck_case')))
        need(r['model_status']==row['status'] and r['origin']==r['rendering']=='UNVERIFIED','receipt scope')
        input_map={'base_archive':sha(pbytes),'baseline_skill':sha(skill),'baseline_members':skill_count,'historical_v1':sha(v1),'prototype':sha(prbytes),'prototype_model':sha(model_bytes),'prototype_code':sha(code_bytes),'native02_receipt':sha(rb),'native02_request':sha(text),'native02_contract':sha(p.read('NATIVE02_CONTRACT.json')),'native02_matrix':sha(p.read('MATRIX.json')),'native02_origin':'UNVERIFIED','native02_rendering':'UNVERIFIED','model_result':oracle,'model_result_scope':'exact finite offered routes; costs hypothetical; not performance measurement'}
    # All caller-supplied premise records below are deliberately distinguished from observed bytes.
    s={'schema':1,'scope':{'project':'AID Functional Discovery Lab','workspace':'FDL-05 integrated development','goal':'produce reviewable local development, receiver, and evidence deliverables'},'branch':'main','mode':'actual','parent':None,'facts':{},'claims':{},'effects':{},'planning':{},'rules':[]}
    F=s['facts']; C=s['claims']
    F['baseline']=fact({'archive':input_map['base_archive'],'candidate':input_map['baseline_skill']},parent.name+'!MANIFEST.json',input_map['base_archive'])
    F['compiler_model']=fact(input_map['prototype_model'],prototype.name+'!example.json',input_map['prototype_model'])
    F['compiler_run']=fact({k:computed[k] for k in oracle},'build_cognitive_case.py: reused compiler calculation',digest(computed))
    F['direct_oracle']=fact(oracle,'build_cognitive_case.py: independent subset enumeration',digest(oracle))
    F['native02']=fact({'receipt':input_map['native02_receipt'],'text':input_map['native02_request'],'origin':'UNVERIFIED','rendering':'UNVERIFIED','model_status':r['model_status']},receipt.name,input_map['native02_receipt'])
    F['native_contract']=fact({'contract':input_map['native02_contract'],'matrix':input_map['native02_matrix']},parent.name+'!NATIVE02_CONTRACT.json',input_map['native02_contract'])
    F['language']=fact('ar','owner conversation language and current delivery design','FDL05-language-ar','domain_premise')
    F['scope']=fact('local candidate only; no install, merge, external transfer or effects','user-approved FDL05 with inherited exclusions','FDL05-scope-v1','domain_premise')
    F['shared_route']=fact(True,'declared jointly offered documentation operation; exact map must actually be constructed','FDL05-offer-v1','domain_premise')
    F['render_observation']=fact('not observed','no current UI rendering evidence; previous browser denial retained','UNVERIFIED','domain_premise','unadmitted')
    f=lambda k:fact_ref(s,k); q=lambda k:claim_ref(s,k)
    C['inventory_done']=claim({'operation':'inventory','contract':'inventory:FDL04-v2','inputs':[f('baseline')]},'completed',[[f('baseline')]])
    C['compiler_result']=claim('exact minimum and comparators on prototype model; illustrative effort',oracle,[[f('compiler_model'),f('compiler_run')],[f('compiler_model'),f('direct_oracle')]])
    C['receipt_scope']=claim('recorded request text and local model decision, not a click/render observation',{'text_matched':True,'origin':'UNVERIFIED','rendering':'UNVERIFIED','local_model':r['model_status']},[[f('native02'),f('native_contract')]])
    C['report_language']=claim('current report language','ar',[[f('language')]])
    C['joint_operation_insight']=claim('within declared prototype, selecting individual minimum routes then combining need not minimize joint cost','13 < 16 on declared model',[[q('compiler_result')]])
    C['ui_success_hypothesis']=claim('client rendering quality','not yet established',[[f('render_observation')]],'hypothesis')
    ops={'inventory':2,'design_analysis':4,'handoff_analysis':4,'shared_map':5,'receipt_review':3,'write_design':1,'write_handoff':1,'write_review':1}
    routes={'design':[['inventory','design_analysis','write_design'],['inventory','shared_map','write_design']], 'handoff':[['inventory','handoff_analysis','write_handoff'],['inventory','shared_map','write_handoff']], 'evidence':[['inventory','receipt_review','write_review']]}
    op={k:{'contract':k+':FDL05-v1','requires':[],'effects':[]} for k in ops}
    op['inventory']={'contract':'inventory:FDL04-v2','requires':[f('baseline')],'effects':[],'retain':q('inventory_done')}
    for k in ('design_analysis','handoff_analysis'):op[k]['requires']=[q('compiler_result'),f('scope')]
    op['shared_map']['requires']=[q('compiler_result'),q('receipt_scope'),f('scope'),f('shared_route')]
    op['receipt_review']['requires']=[q('receipt_scope'),f('scope')]
    for k in ('write_design','write_handoff','write_review'):op[k]['requires']=[f('scope')]
    s['planning']={'model':{'costs':ops,'routes':routes,'panels':[list(ops)]},'operations':op,'target_contracts':{'design':'reviewable FDL05 technical design note','handoff':'receiver-ready local handoff note (archive transfer not implied)','evidence':'bounded native and model evidence review'}}
    s['rules']=[
      {'id':'shared-delivery-map','source':[q('joint_operation_insight')],'target_requires':[f('baseline'),f('scope'),f('shared_route')],'goal':'handoff','proposal':'Construct one exact source-and-contract map and consume it in design and handoff; verify actual outputs separately.','output_claim':'shared_map_consumed','output_contract':'shared map consumed by distinct checked local artifacts','effects':[]},
      {'id':'receipt-evidence-bridge','source':[q('receipt_scope')],'target_requires':[f('scope')],'goal':'evidence','proposal':'Carry request-content and model-admission evidence into the review note; keep physical origin and rendering unknown.','output_claim':'scope_note_consumed','output_contract':'bounded receipt scope used in reviewer artifact','effects':[]},
      {'id':'ui-assessment','source':[q('receipt_scope')],'target_requires':[f('render_observation')],'goal':'evidence','proposal':'Assess actual client visual/keyboard behavior only after a new authorized rendering observation. Do not retry denied browser route.','output_claim':'ui_observed','output_contract':'actual UI rendering observation','effects':[]},
      {'id':'already-known-minimum','source':[q('compiler_result')],'target_requires':[],'goal':'design','proposal':'Recalculate the same known finite result only if its support changes.','output_claim':'compiler_result','output_contract':C['compiler_result']['contract'],'effects':[]},
      {'id':'prototype-to-new-design','source':[q('joint_operation_insight')],'target_requires':[f('scope'),f('shared_route')],'goal':'design','proposal':'Use shared-operation optimization in the current three-deliverable route menu. Do not carry cost savings as measured performance.','output_claim':'joint_delivery_model','output_contract':'exact minimum on declared FDL05 delivery menu','effects':[]}
    ]
    goals=list(routes); baseline=plan(s,goals,11); need(baseline['minimum_full_cost']==11,'base plan')
    # Independent oracle for the new source-bound planning model; admission/cost fields remain declared.
    target_oracle=direct(s['planning']['model'],goals,baseline['retained']);need(all(baseline[k]==v for k,v in target_oracle.items()),'delivery oracle disagreement')
    F['delivery_calculation']=fact(target_oracle,'build_cognitive_case.py: exhaustive subset comparison on declared FDL05 menu',digest(target_oracle))
    C['joint_delivery_model']=claim('exact minimum on declared FDL05 delivery menu',target_oracle,[[q('joint_operation_insight'),q('inventory_done'),f('delivery_calculation'),f('shared_route'),q('receipt_scope')]])
    base_radar=radar(s,goals)
    changes={'language-only':{'language':'fr'},'compiler-revision':{'compiler_model':'hypothetical-different-model-pin'},'one-witness-lost':{'compiler_run':'hypothetical-observation-withdrawn'},'shared-unavailable':{'shared_route':False},'both-witnesses-lost':{'compiler_run':'hypothetical-observation-withdrawn','direct_oracle':'hypothetical-oracle-withdrawn'}}
    branches={k:fork(s,k,v) for k,v in changes.items()}
    branches['language-only']['claims']['portable_scope_note']=claim('portable negative boundary for receiver','origin and rendering cannot be inferred from received text',[[claim_ref(branches['language-only'],'receipt_scope')]])
    branches['language-only']['claims']['branch_language_note']=claim('scenario-specific report language','fr',[[fact_ref(branches['language-only'],'language')]])
    returns=return_candidates(s,s,branches['language-only'],['portable_scope_note','branch_language_note'])
    need([x['status'] for x in returns['candidates']]==['ELIGIBLE_FOR_REVIEW','TARGET_SUPPORT_MISSING'],'return contrast')
    all_cases={'main':s,**branches}; scenarios={}
    for key,x in all_cases.items():
        r=plan(x,goals,11); scenarios[key]={'workspace_sha256':digest(x),'projection':project(x),'plan':r,'radar':radar(x,goals),'impact':compare(s,x)}
    need(scenarios['one-witness-lost']['projection']['compiler_result']['status']=='SUPPORTED' and scenarios['both-witnesses-lost']['projection']['compiler_result']['status']=='HOLD','alternative support contrast')
    need(scenarios['compiler-revision']['plan']['minimum_full_cost'] is None and scenarios['compiler-revision']['plan']['maximal_within_budget'][0]['goals']==['evidence'],'independent branch')
    need(scenarios['shared-unavailable']['plan']['minimum_full_cost']==14,'shared route contrast')
    preview=prepare(s,goals,11); revised=copy.deepcopy(s);revised['facts']['language']=branches['language-only']['facts']['language'];revised['facts']['language']['kind']='domain_premise'
    check_language=recheck(preview,revised); need(check_language['valid'],'unrelated language should preserve this plan contract')
    changed=copy.deepcopy(s);changed['facts']['shared_route']['value']=False; check_shared=recheck(preview,changed);need(not check_shared['valid'],'relevant route withdrawn')
    return {'source_map':input_map,'workspace':s,'branches':branches,'scenarios':scenarios,'return_preview':returns,'preview':preview,
            'recheck':{'unrelated_language_change':check_language,'shared_route_withdrawn':check_shared},'prototype_oracle':oracle,
            'delivery_oracle':target_oracle,'opportunity_initial':base_radar,'scope':'local calculations and archive observations; branch scenarios and effort units hypothetical; no native rendering/field evidence'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('parent',type=pathlib.Path);p.add_argument('prototype',type=pathlib.Path);p.add_argument('receipt',type=pathlib.Path);p.add_argument('received_text',type=pathlib.Path);p.add_argument('outdir',type=pathlib.Path);a=p.parse_args()
    a.outdir.mkdir(parents=True,exist_ok=True);r=build(a.parent,a.prototype,a.receipt,a.received_text)
    for k,v in r.items():write(a.outdir/(k+'.json'),v)
    print(json.dumps({'case':'source_bound_verified','source_map_sha256':digest(r['source_map']),'base':r['delivery_oracle'],'scenarios':{k:{'minimum_full_cost':v['plan']['minimum_full_cost'],'supported':sum(x['status']=='SUPPORTED' for x in v['projection'].values()),'hold':sum(x['status']=='HOLD' for x in v['projection'].values())} for k,v in r['scenarios'].items()},'return':[x['status'] for x in r['return_preview']['candidates']]},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
