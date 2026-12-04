"""Authored, non-production synthetic scanner for a declared inventory rule.
Exit zero means the scan ran; findings are in the report. Uses stdin/stdout only.
"""
import hashlib,json,sys

def main():
    try:
        if len(sys.argv)!=2 or not sys.argv[1]:raise ValueError('attempt required')
        raw=sys.stdin.buffer.read()
        rows=json.loads(raw)
        if not isinstance(rows,list) or not rows:raise ValueError('nonempty rows required')
        if len(rows)>1000:raise ValueError('fixture bound')
        out=[];seen=set()
        for r in rows:
            if not isinstance(r,dict) or set(r)!={'id','quantity'} or not isinstance(r['id'],str) or not r['id'] or type(r['quantity']) is not int or r['id'] in seen:raise ValueError('invalid row')
            seen.add(r['id']);out.append({'id':r['id'],'severity':'HIGH' if r['quantity']<0 else 'NONE'})
        print(json.dumps({'schema':1,'scanner':'inventory-fixture-v1','rule':'negative-stock-v1','input_sha256':hashlib.sha256(raw).hexdigest(),'attempt':sys.argv[1],'rows':out,'complete':True},sort_keys=True))
        return 0
    except (ValueError,TypeError,KeyError) as e:
        print(str(e),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
