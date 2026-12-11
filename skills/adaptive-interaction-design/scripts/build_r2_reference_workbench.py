"""Build an owner-scoped offline view from the original verified R2 resolver.
No archive execution, network calls, registry mutation or native provider claims.
"""
import json
from pathlib import Path
from prompt_library import menu
from r2_reference_navigation import preview


def model(packet_sha256, resolve, routes, selected):
    ri=json.loads(resolve('INDEX/DEVELOPMENT_ROUTE_INDEX.json'))
    ki=json.loads(resolve('INDEX/KNOWLEDGE_LOCATORS.json'))
    registry=json.loads(resolve('REGISTRY/AID_SKILL_CAPABILITY_PROMPTS_CANDIDATE_V9.json'))
    v=preview(packet_sha256,ri,ki,routes,selected)
    # Scope is admitted here only for local owner-scoped reference preview.
    # This is not the live personal registry or permission to execute entries.
    pm=menu(registry,[registry['scope']],'ar')
    return {'packet_sha256':packet_sha256,'initial_routes':v['routes'],
            'initial_selection':v['retained_selection'],
            'routes':ri['routes'],
            'records':[{k:r[k] for k in ('id','title','evidence_status','primary','related','disposition') if k in r}
                       for r in ki['records']],
            'candidate_registry':{'registry_id':registry['registry_id'],'revision':registry['revision'],
                                  'scope':registry['scope'],'items':pm['items']},
            'mode':'REFERENCE_PREVIEW_ONLY'}


def build(packet_sha256,resolve,routes,selected):
    m=model(packet_sha256,resolve,routes,selected)
    assets=Path(__file__).resolve().parents[1]/'assets'
    template=(assets/'r2-reference-workbench.html').read_text(encoding='utf-8')
    js=(assets/'r2-reference-workbench.js').read_text(encoding='utf-8')
    # Keep arbitrary source strings inert even if an original includes markup.
    data=json.dumps(m,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    return template.replace('/* WORKBENCH_JS */',js).replace('/* MODEL_JSON */',data)
