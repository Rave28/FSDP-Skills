import re
from collections import Counter
from exact_io import *
TOKEN=re.compile(r'\{(term|var):([A-Za-z][A-Za-z0-9_]{0,39})\}')
BIDI=set('\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069')
def clean(s):
    require(isinstance(s,str) and len(s)<=3000 and not any(c in BIDI for c in s),'invalid string or raw bidi control')
def tokens(s):
    clean(s); rest=TOKEN.sub('',s); require('{' not in rest and '}' not in rest,'unrecognized token'); return Counter(TOKEN.findall(s))
def run(d):
    locales=d['locales']; termbank=d['terms']; variables=d['variables']; segs=d['segments']
    require(isinstance(locales,list) and len(locales)<=12 and len(locales)>0 and all(isinstance(l,str) and l for l in locales) and len(set(locales))==len(locales),'locales')
    require(isinstance(termbank,dict) and isinstance(variables,dict) and 1<=len(segs)<=500,'input size')
    for k,v in termbank.items():
        clean(v['meaning']); require(set(v['forms'])==set(locales),'term locale coverage')
        for form in v['forms'].values(): clean(form); require(form.strip() and not any(c in form for c in '{}'),'literal term form')
    for k,v in variables.items(): clean(v['meaning']); require(v['type'] in ['identifier','date','quantity','text'],'variable type')
    ids=set(); out=[]
    for s in segs:
        require(isinstance(s['id'],str) and s['id'] not in ids and s['id'],'segment identity'); ids.add(s['id']); clean(s['state_contract'])
        src=s['source']; base=tokens(src); require(set(s['translations'])==set(locales),'segment locale coverage')
        for kind,k in base: require(k in (termbank if kind=='term' else variables),'unknown token '+k)
        rendered={}
        for l,txt in s['translations'].items():
            require(tokens(txt)==base,'token mismatch: '+s['id']+'/'+l)
            rendered[l]=TOKEN.sub(lambda m: termbank[m[2]]['forms'][l] if m[1]=='term' else '{'+m[2]+'}',txt)
        out.append({'id':s['id'],'state_contract':s['state_contract'],'rendered':rendered,'protected_tokens':{k+':'+v:c for (k,v),c in sorted(base.items())},'semantic_review':'REQUIRED_NOT_AUTOMATIC'})
    return {'segments':out,'status':'TOKEN_AND_TERMBANK_CONTRACT_PASSED','limitations':'No semantic, pluralization, layout, runtime interpolation or reader validation.'}
if __name__=='__main__': cli(run)
