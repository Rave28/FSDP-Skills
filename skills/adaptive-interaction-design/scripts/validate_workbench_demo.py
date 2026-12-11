"""Optional cross-runtime parity, needs an already available Node executable."""
import itertools,json,re,subprocess,tempfile
from pathlib import Path
from workbench import ROOT,compose
from build_workbench_demo import build_data

def main():
    data=build_data();lib=data['library'];values=data['parameters'];cases=[]
    for locale,order in itertools.product(('ar','en','fr'),itertools.permutations(['scan','review','verify','report','notes'])):
        try:r=compose(lib,list(order),values,locale);expected=[dict(operation=s['request']['operation'],body=s['request']['body'],inputs=s['inputs'],provides=s['request']['provides']) for s in r['stages']]
        except ValueError:expected=None
        cases.append(dict(order=list(order),parameters=values,locale=locale,expected=expected))
    for locale in ('ar','en','fr'):
        for focus,depth,limit in itertools.product(('literal {{depth}} "quoted" <tag>','مرحبا 👋'),('brief','comprehensive'),(1,20)):
            v=dict(values,focus=focus,depth=depth,max_cases=limit);order=['scan','review','verify','report']
            r=compose(lib,order,v,locale);expected=[dict(operation=s['request']['operation'],body=s['request']['body'],inputs=s['inputs'],provides=s['request']['provides']) for s in r['stages']]
            cases.append(dict(order=order,parameters=v,locale=locale,expected=expected))
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/'fixture.json';p.write_text(json.dumps(dict(data=data,compositions=cases),ensure_ascii=False),encoding='utf-8')
        r=subprocess.run(['node',str(ROOT/'scripts/workbench_demo_check.cjs'),str(p)],check=True,text=True,capture_output=True)
        print(r.stdout.strip())
if __name__=='__main__':main()
