"""Build a self-contained offline view from reviewed receipt projections.
The HTML selects already computed views. It is not a domain verifier or a
provider, and must not be used to admit data or execute a request.
"""
import argparse
import itertools
import json
import re
from pathlib import Path


def require(ok, message):
    if not ok:raise ValueError(message)


def validate(data):
    require(isinstance(data,dict) and data.get('schema')==1,'workbench schema')
    require(data.get('unit')=='seconds','Arabic duration workbench expects seconds')
    for k in ('title','subtitle','scope'):
        require(isinstance(data[k],str) and bool(data[k].strip()),k)
    selectors=data['selectors'];require(isinstance(selectors,list) and len(selectors)==3,'three explicit selectors')
    domains=[];ids=[]
    for s in selectors:
        require(re.fullmatch(r'[a-zA-Z0-9_-]+',s['id']) is not None,'selector id')
        ids.append(s['id']);values=[o['value'] for o in s['options']]
        require(0<len(values)<=32 and len(set(values))==len(values) and all(isinstance(x,str) and x and '|' not in x for x in values) and s['default'] in values,'selector domain')
        require(all(isinstance(o['label'],str) for o in s['options']) and isinstance(s['label'],str),'labels')
        domains.append(values)
    require(len(set(ids))==len(ids),'duplicate selector')
    keys={'|'.join(x) for x in itertools.product(*domains)};require(len(keys)<=1024 and set(data['views'])==keys,'complete offered view menu')
    for key,v in data['views'].items():
        rows=v['rows'];require(isinstance(rows,list) and len(rows)<=4096 and len({r['id'] for r in rows})==len(rows),'row identity')
        require(all(type(r['in_scope']) is bool and all(x is None or (type(x) is int and 0<=x<=2**53-1) for x in (r['old_value'],r['current_value'],r['direct_value'])) for r in rows),'exact integer seconds')
        states=[r['decision'] for r in rows if r['in_scope']]
        require(all(x in ('PROVED_TRUE','PROVED_FALSE','UNKNOWN') for x in states),'in-scope decision')
        require(v['summary']=={'proved_true':states.count('PROVED_TRUE'),'proved_false':states.count('PROVED_FALSE'),'unknown':states.count('UNKNOWN')},'decision counts')
        require(v['remaining']==sum(r['current_value'] is None for r in rows if r['in_scope']) and v['direct_count']==len(states),'current exact counts')
        require(v['captured']==sum(r['status']!='NOT_RETURNED' for r in rows),'capture counts')
        require(v['retained']==sum(r['status'] in ('ADMITTED_CURRENT','REBOUND_CURRENT','ALREADY_CURRENT') for r in rows),'retention counts')
        require(v['changed']==sum(r['status']=='HISTORICAL_ONLY_CHANGED_SEMANTICS' for r in rows) and v['outside']==sum(r['status']=='HISTORICAL_ONLY_OUT_OF_SCOPE' for r in rows),'historical counts')
        require(v['unreturned']==len(rows)-v['captured'],'unreturned counts')
        require(v['direct_summary']['unknown']==0 and v['direct_summary']['proved_true']+v['direct_summary']['proved_false']==len(states),'direct comparison')
    return len(keys)


def build(data, template):
    validate(data)
    require(template.count('__AID_DATA__')==1,'template data slot')
    # Do not permit data containing a script terminator to escape JSON context.
    payload=json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    return template.replace('__AID_DATA__',payload)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('data',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    t=Path(__file__).resolve().parents[1]/'assets/consumer-receipt-workbench-template.html'
    data=json.loads(a.data.read_text(encoding='utf-8'));html=build(data,t.read_text(encoding='utf-8'))
    with a.output.open('x',encoding='utf-8') as f:f.write(html)
    print(json.dumps({'views':len(data['views']),'output':str(a.output),'status':'BUILT_OFFLINE_PREVIEW'}))
