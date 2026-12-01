"""Exact scoped left-enrichment audit; no source mutation or fuzzy identities."""
import json, sys
from collections import defaultdict

def integrate(cfg):
    keys=cfg['keys']; compare=cfg.get('compare_fields',[])
    card=cfg.get('cardinality','n:1'); lu=cfg.get('left_unmatched','retain'); ru=cfg.get('right_unmatched','report')
    if not isinstance(keys,list) or not keys or any(not isinstance(k,str) or not k for k in keys) or len(set(keys))!=len(keys): raise ValueError('invalid key list')
    if not isinstance(compare,list) or any(not isinstance(k,str) or not k for k in compare) or len(set(compare))!=len(compare): raise ValueError('invalid compare_fields')
    if card not in ('1:1','n:1') or lu not in ('retain','block') or ru not in ('report','block'): raise ValueError('invalid policy')
    left,right=cfg['left'],cfg['right']; errors=[]
    def index(rows,side):
        if not isinstance(rows,list): raise ValueError('table must be a list')
        idx=defaultdict(list)
        for i,row in enumerate(rows,1):
            if not isinstance(row,dict) or any(not isinstance(k,str) or not isinstance(v,str) for k,v in row.items()): raise ValueError('only string-valued row objects')
            if any(row.get(k,'')=='' for k in keys): errors.append({'kind':'missing_key','side':side,'row':i}); continue
            idx[tuple(row[k] for k in keys)].append(i)
        return idx
    li,ri=index(left,'left'),index(right,'right')
    for side,idx in [('left',li),('right',ri)]:
        if side=='right' or card=='1:1':
            for k,rows in idx.items():
                if len(rows)>1: errors.append({'kind':'cardinality','side':side,'key':list(k),'rows':rows})
    lmiss=[i for k,rows in li.items() if k not in ri for i in rows]; rmiss=[i for k,rows in ri.items() if k not in li for i in rows]
    if lu=='block' and lmiss: errors.append({'kind':'unmatched_block','side':'left','rows':lmiss})
    if ru=='block' and rmiss: errors.append({'kind':'unmatched_block','side':'right','rows':rmiss})
    for k,lrows in li.items():
        for a in lrows:
            for b in ri.get(k,[]):
                for f in compare:
                    lv,rv=left[a-1].get(f),right[b-1].get(f)
                    if lv is None or rv is None or lv!=rv: errors.append({'kind':'field_conflict','left_row':a,'right_row':b,'field':f,'left':lv,'right':rv})
    preview=None
    if not errors:
        preview=[]
        for a,row in enumerate(left,1):
            matches=ri.get(tuple(row[k] for k in keys),[]); b=matches[0] if matches else None
            preview.append({'left_row':a,'right_row':b,'left':row,'right':right[b-1] if b is not None else None})
    return {'status':'JOIN_PREVIEW' if preview is not None else 'WITHHELD','left_count':len(left),'right_count':len(right),'left_unmatched_rows':sorted(lmiss),'right_unmatched_rows':sorted(rmiss),'exceptions':errors,'output_rows':preview}

def main():
    if len(sys.argv)!=2: raise SystemExit('usage: integrate.py CONFIG.json')
    with open(sys.argv[1],encoding='utf-8') as f: cfg=json.load(f)
    print(json.dumps(integrate(cfg),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
