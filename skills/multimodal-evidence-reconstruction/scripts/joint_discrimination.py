#!/usr/bin/env python3
"""Exact common-reading feasibility across rival difference-constraint histories."""
import argparse
from itertools import combinations, product
import json
from pathlib import Path
import sys

import reconstruct as base

F = base.F


def discriminate(p, group, query_ids, max_branches=256, max_pairs=1024):
    """All feasible cross-option pairs; independent hard errors, shared anchor per dimension."""
    if isinstance(max_pairs, bool) or not isinstance(max_pairs, int) or not 1 <= max_pairs <= 4096:
        raise ValueError('max_pairs must be an integer in [1,4096]')
    names,dims,origins,ix,common,groups,forbidden,queries=base.validate(p)
    if not isinstance(group,str) or group not in groups:
        raise ValueError('unknown target choice group')
    if (not isinstance(query_ids,list) or not query_ids or
        any(not isinstance(q,str) or q not in queries for q in query_ids) or
        len(set(query_ids))!=len(query_ids)):
        raise ValueError('select distinct declared query IDs')
    anchors={}
    for q in query_ids:
        a,b,e=queries[q]; dim=dims[names[a]]
        if dim in anchors and anchors[dim]!=a:
            raise ValueError('joint queries require a common reference anchor within each dimension')
        anchors[dim]=a
    r=base.reconstruct(p,max_branches=max_branches)
    coverage={'base':r['coverage'],'eligible_pairs':None,'checked_pairs':0,'disjoint_pairs':0,'overlap_pairs':0}
    out={'scope':p['scope'],'group':group,'query_ids':query_ids,
         'reference_anchors':{d:names[a] for d,a in anchors.items()},'coverage':coverage,
         'pairs':[], 'model':'finite declared rival histories, common-anchor coordinate readings and independent closed hard errors; no source validation'}
    if r['status']!='EXACT_MODEL_RESULT':
        out.update(status=r['status'],reason=r['reason']);return out
    feasible={o:[] for o in r['feasible_options'][group]}
    for row in r['branches']:
        if row['status']=='FEASIBLE':
            choices=row['choices']; edges=common+[e for g,o in choices.items() for e in groups[g][o]]
            feasible[choices[group]].append((choices,edges))
    out['feasible_options']=list(feasible)
    eligible=sum(len(feasible[a])*len(feasible[b]) for a,b in combinations(feasible,2))
    coverage['eligible_pairs']=eligible
    if len(feasible)==1:
        out.update(status='ALREADY_RESOLVED',reason='one feasible option in declared model');return out
    n=len(names);max_edges=max(len(edges) for rows in feasible.values() for _,edges in rows)
    work=eligible*2*n*(2*max_edges+2*len(anchors)+2*len(query_ids))
    if eligible>max_pairs or work>50_000_000:
        out.update(status='UNKNOWN_LIMIT',reason='pair or conservative work cap; no universal result',work_estimate=work);return out
    cross=[]
    for dim,a in anchors.items():
        cross.extend([(a,a+n,F(0),'@anchor:'+dim,'upper'),(a+n,a,F(0),'@anchor:'+dim,'lower')])
    for q in query_ids:
        _,b,e=queries[q]
        cross.extend([(b,b+n,2*e,'@reading:'+q,'upper'),(b+n,b,2*e,'@reading:'+q,'lower')])
    def tagged(edges,off,side):
        return [(a+off,b+off,w,side+':'+cid,kind) for a,b,w,cid,kind in edges]
    def vertex(i):return ('A:' if i<n else 'B:')+names[i%n]
    for oa,ob in combinations(feasible,2):
        for (ca,ea),(cb,eb) in product(feasible[oa],feasible[ob]):
            d,cy=base.potential(2*n,tagged(ea,0,'A')+tagged(eb,n,'B')+cross)
            row={'options':[oa,ob],'choices':[ca,cb]};coverage['checked_pairs']+=1
            if cy is not None:
                row.update(status='DISJOINT',negative_cycle=[{'from':vertex(a),'to':vertex(b),'weight':str(w),'constraint_id':cid,'side':kind} for a,b,w,cid,kind in cy],cycle_weight=str(sum(e[2] for e in cy)))
                coverage['disjoint_pairs']+=1
            else:
                worlds=[{'choices':c,'assignment':base.witness(d[off:off+n],names,dims,origins,ix)} for c,off in ((ca,0),(cb,n))]
                readings={}
                for q in query_ids:
                    a,b,e=queries[q];va=d[b]-d[a];vb=d[b+n]-d[a+n]
                    assert abs(va-vb)<=2*e
                    readings[q]=str((va+vb)/2)
                row.update(status='OVERLAP',worlds=worlds,common_readings=readings)
                coverage['overlap_pairs']+=1
            out['pairs'].append(row)
    assert coverage['checked_pairs']==eligible
    out['status']='OVERLAP' if coverage['overlap_pairs'] else 'DISJOINT'
    return out


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input',help='original reconstruction JSON or - for stdin')
    ap.add_argument('--group',required=True)
    ap.add_argument('--queries',nargs='+',required=True)
    ap.add_argument('--max-branches',type=int,default=256)
    ap.add_argument('--max-pairs',type=int,default=1024)
    a=ap.parse_args()
    try:
        if a.input=='-':raw=sys.stdin.read(2_000_001)
        else:
            with Path(a.input).open(encoding='utf-8') as f:raw=f.read(2_000_001)
        if len(raw)>2_000_000:raise ValueError('input exceeds character limit')
        result=discriminate(base.loads(raw),a.group,a.queries,a.max_branches,a.max_pairs)
        print(json.dumps(result,indent=2,ensure_ascii=False));return 0
    except (ValueError,OSError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','error':str(e)}));return 2


if __name__=='__main__':sys.exit(main())
