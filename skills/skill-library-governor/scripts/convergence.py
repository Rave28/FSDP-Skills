"""Compare declared complete content manifests; no live lookup or installation."""
import json,re,sys
from pathlib import Path,PurePosixPath
UI={'agents/openai.yaml','assets/icon.svg'}
def validate(tree):
    if not isinstance(tree,dict) or not 1<=len(tree)<=10000 or 'SKILL.md' not in tree:raise ValueError('complete tree with SKILL.md required')
    for path,h in tree.items():
        if not isinstance(path,str) or not path or '\\' in path or '\x00' in path or path.startswith('/') or any(x in ('','.','..') for x in path.split('/')) or not isinstance(h,str) or not re.fullmatch('[0-9a-f]{64}',h):raise ValueError('invalid relative path or SHA256')
    return tree

def classify(current,candidate,base):
    c=validate(current);n=validate(candidate);b=validate(base) if base is not None else None
    changed=sorted(k for k in c.keys()&n.keys() if c[k]!=n[k]);added=sorted(n.keys()-c.keys());removed=sorted(c.keys()-n.keys());diff=set(changed+added+removed)
    if not diff:s='EXACT'
    elif diff<=UI:s='METADATA_REVIEW' if 'agents/openai.yaml' in diff else 'ICON_PATH_REVIEW'
    elif b is None:s='BASE_UNKNOWN'
    elif c==b:s='UPDATE_FROM_EXACT_BASE'
    elif n==b:s='KEEP_CURRENT_REVIEW'
    else:s='DIVERGED_REVIEW'
    return {'state':s,'changed':changed,'added':added,'removed':removed,'scope':'Declared complete file digests only; Metadata/icon path classification requires content inspection. No automatic adoption.'}

def main():
    try:
        p=Path(sys.argv[1]);x=json.loads(p.read_text());print(json.dumps(classify(x['current'],x['candidate'],x.get('base')),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OSError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
    return 0
if __name__=='__main__':sys.exit(main())
