"""Export an original synthetic cue scene; no autoplay or physical acoustic claim."""
import argparse,json
from pathlib import Path
from soundscape import solve,render
from wave019_io import loads,jsonable,q
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args();d=loads(a.input.read_text(encoding='utf-8'));r=solve(d);a.output.mkdir(parents=True,exist_ok=True);exports={}
 if max(r['first_offered']['audit']['peak_bounds'])<=q(d['peak_limit']):exports['overlap-or-first-offered']=render(d,r['first_offered']['assignment'],a.output/'first-offered.wav')
 if r['selected']:exports['selected']=render(d,r['selected']['assignment'],a.output/'selected.wav')
 (a.output/'soundscape-ledger.json').write_text(json.dumps(jsonable({'result':r,'exports':exports}),ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
