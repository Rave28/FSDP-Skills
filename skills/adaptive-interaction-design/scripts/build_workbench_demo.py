"""Generate a standalone, offline browser demo from the reference model.
The workflow scenarios are declared synthetic receipts, never real provider evidence.
"""
import argparse
import copy
import itertools
import json
from pathlib import Path
from workbench import ROOT, read, digest, project, checkpoint, compare

SCENARIOS=('initial','pending','unknown','failed','pass','fail','repair-pass','repair-fail','pass-complete')


def record(lib,plan,s,k,state='verified',outcome='complete'):
    n=next(v for v in project(lib,plan,s)['nodes'] if v['id']==k)
    if n['status']!='READY_TO_REQUEST': raise ValueError('fixture not ready: '+k)
    s['receipts'][k]=dict(binding_sha256=n['binding_sha256'],state=state,
        outcome=outcome if state=='verified' else None,evidence_ref='synthetic-demo:'+k,
        artifact_sha256=digest(['synthetic-demo',k,outcome]) if state=='verified' else None)


def scenario(lib,plan,s,name):
    s=copy.deepcopy(s)
    if name=='initial': return s
    for k in ('scan','review'):record(lib,plan,s,k)
    if name in ('pending','unknown','failed'):
        record(lib,plan,s,'verify',state=name);return s
    record(lib,plan,s,'verify',outcome='pass' if name.startswith('pass') else 'fail')
    if name=='pass-complete':record(lib,plan,s,'report');record(lib,plan,s,'notes')
    elif name in ('repair-pass','repair-fail'):
        record(lib,plan,s,'repair');record(lib,plan,s,'reverify',outcome='pass' if name=='repair-pass' else 'fail')
    return s


def build_data():
    lib=read(ROOT/'references/workbench-operations.json');plan=read(ROOT/'references/workbench-review.json');s=read(ROOT/'references/workbench-example.json')
    cases={}
    for name,rev,lang,notes in itertools.product(SCENARIOS,('r1','r2'),('ar','en','fr'),('original','changed')):
        base=scenario(lib,plan,s,name);current=copy.deepcopy(base)
        current['parameters'].update(source_revision=rev,report_language=lang)
        if notes=='changed':current['parameters']['notes_scope']='تحضير ملاحظات جديدة مستقلة'
        v=project(lib,plan,current);c=compare(lib,plan,base,current)
        key='|'.join((name,rev,lang,notes));cases[key]=dict(nodes=[dict(id=n['id'],status=n['status'],waiting_for=n['waiting_for'],unselected_by=n['unselected_by'],historical=n['historical_receipt'] is not None) for n in v['nodes']],ready=v['ready'],unresolved=v['unresolved'],retained=c['retained_verified'],not_current=c['not_currently_verified'],packet=checkpoint(lib,plan,current))
    return dict(schema=1,library=lib,plan=plan,parameters=s['parameters'],cases=cases)


def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--output',required=True,type=Path);p=a.parse_args()
    template=(ROOT/'assets/workbench-template.html').read_text(encoding='utf-8')
    marker='__AID_DEMO_DATA__';assert template.count(marker)==1
    # JSON is a non-executable data island; escape closing-script delimiters.
    data=json.dumps(build_data(),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    core=(ROOT/'assets/workbench-core.js').read_text(encoding='utf-8')
    assert template.count('__AID_DEMO_CORE__')==1 and '</script' not in core.lower()
    p.output.write_text(template.replace(marker,data).replace('__AID_DEMO_CORE__',core),encoding='utf-8')
    print(f'Generated {p.output} (108 synthetic workflow projections)')

if __name__=='__main__':main()
