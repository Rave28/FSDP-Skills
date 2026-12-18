"""Exact additive target bounds and counts over explicit finite join-tree relations."""
import argparse
import json
from pathlib import Path

MAX_BAGS = 128
MAX_ROWS = 20000

def require(ok, message):
    if not ok:
        raise ValueError(message)

def name(x):
    return isinstance(x, str) and bool(x)

def unique_object(pairs):
    d = {}
    for k, v in pairs:
        require(k not in d, 'duplicate JSON key')
        d[k] = v
    return d

def analyze(data):
    require(isinstance(data, dict) and set(data) == {'bags', 'weights'}, 'expected bags and weights')
    bags = data['bags']
    weights = data['weights']
    require(isinstance(bags, list) and bags and isinstance(weights, dict), 'invalid bags or weights')
    by = {}
    occurrences = {}
    for b in bags:
        require(isinstance(b, dict) and set(b) == {'id', 'parent', 'variables', 'rows'}, 'invalid bag fields')
        i, p, vs, rows = (b[k] for k in ('id','parent','variables','rows'))
        require(name(i) and i not in by and (p is None or name(p)), 'invalid bag identity')
        require(isinstance(vs,list) and all(name(v) for v in vs) and len(vs)==len(set(vs)), 'invalid variables')
        require(isinstance(rows,list) and all(isinstance(r,list) and len(r)==len(vs) and all(isinstance(x,str) for x in r) for r in rows), 'invalid relation rows')
        require(len({tuple(r) for r in rows})==len(rows), 'duplicate relation row')
        by[i] = b
        for v in vs:
            occurrences.setdefault(v,set()).add(i)
    require(set(weights)<=set(occurrences), 'unknown weighted variable')
    for v, w in weights.items():
        require(isinstance(w,dict) and all(type(x) is int for x in w.values()), 'weights must be integer maps')
        require(all(r[by[i]['variables'].index(v)] in w for i in occurrences[v] for r in by[i]['rows']), 'missing weight for relation value')
    roots = [i for i,b in by.items() if b['parent'] is None]
    require(len(roots)==1,'expected exactly one root')
    children = {i:[] for i in by}
    for i,b in by.items():
        p=b['parent']
        if p is not None:
            require(p in by and p!=i, 'unknown or self parent')
            children[p].append(i)
    order=[roots[0]]
    for i in order:
        order.extend(children[i])
    require(len(order)==len(by),'disconnected or cyclic parent graph')
    # On a tree the induced occurrence graph is connected iff it has |nodes|-1 edges.
    for v, ids in occurrences.items():
        require(sum(by[i]['parent'] in ids for i in ids)==len(ids)-1, 'running intersection violated: '+v)
    if len(bags)>MAX_BAGS or sum(len(b['rows']) for b in bags)>MAX_ROWS:
        return {'status':'SEARCH_LIMIT'}
    owner={}
    for i in order:
        for v in by[i]['variables']:
            owner.setdefault(v,i)
    separators={}
    for i in order:
        p=by[i]['parent']
        separators[i]=sorted(set(by[i]['variables']) & set(by[p]['variables'])) if p is not None else []
    messages={}
    for i in reversed(order):
        table={}
        for r in by[i]['rows']:
            row=dict(zip(by[i]['variables'],r))
            n=1
            lo=hi=sum(weights[v][row[v]] for v in row if v in weights and owner[v]==i)
            lw=dict(row);hw=dict(row)
            for j in children[i]:
                e=messages[j].get(tuple(row[v] for v in separators[j]))
                if e is None:
                    n=0
                    break
                count, a, b, aw, bw=e
                n*=count;lo+=a;hi+=b;lw.update(aw);hw.update(bw)
            if not n:
                continue
            k=tuple(row[v] for v in separators[i])
            old=table.get(k)
            if old:
                count,a,b,aw,bw=old
                n+=count
                if a<=lo:lo,lw=a,aw
                if b>=hi:hi,hw=b,bw
            table[k]=(n,lo,hi,lw,hw)
        messages[i]=table
    e=messages[roots[0]].get(())
    if e is None:
        return {'status':'INCONSISTENT_DATA','compatible_count':0}
    n,lo,hi,lw,hw=e
    return {'status':'IDENTIFIED' if lo==hi else 'BOUNDED','compatible_count':n,
            'minimum':lo,'maximum':hi,'minimum_witness':lw,'maximum_witness':hw}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',required=True,type=Path)
    args=p.parse_args()
    try:
        require(args.input.stat().st_size<=8_000_000,'input too large')
        print(json.dumps(analyze(json.loads(args.input.read_text(),object_pairs_hook=unique_object)),indent=2,sort_keys=True))
    except (ValueError, OSError, TypeError) as e:
        print(json.dumps({'status':'INPUT_ERROR','message':str(e)}))
        return 2
    return 0

if __name__=='__main__':
    raise SystemExit(main())
