"""Warm matched benchmark of the existing, unchanged scientific certificate routes."""
import sys,time,statistics,json,platform,hashlib,importlib.metadata,argparse
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from goal_certificate import Model,prepare,prepare_fast,verify,query

def measure(n,repeats):
    m=Model([2+(i%3) for i in range(n)],[(i,i+1,1+(i%5)) for i in range(n-1)])
    c=[i%7-3 for i in range(n)];z=[(i%13-6)*17 for i in range(n)];scale=1000;sweeps=8
    def a():return prepare(m,c,z,scale,sweeps),'PYTHON_INTEGER'
    def b():
        v,mode=prepare_fast(m,c,z,scale,sweeps);return v.certificate,mode
    exact,mode=a(); other,method=b();assert other==exact
    assert query(verify(m,c,exact),{0:2,n-1:-3})==query(verify(m,c,other),{0:2,n-1:-3})
    data={'python':[],'accelerator':[]}; methods=[]
    for i in range(repeats):
        for name,fn in ([('python',a),('accelerator',b)] if i%2==0 else [('accelerator',b),('python',a)]):
            t=time.perf_counter_ns();cert,mode=fn();elapsed=time.perf_counter_ns()-t
            assert cert==exact
            data[name].append(elapsed);methods.append((name,mode))
    med={k:statistics.median(v) for k,v in data.items()}
    return {'n':n,'sweeps':sweeps,'paired_repetitions':repeats,'raw_ns':data,'median_ns':med,'baseline_over_candidate':med['python']/med['accelerator'],'accelerator_methods':sorted({x[1] for x in methods if x[0]=='accelerator'}),'certificate_and_target_equal':True,'model_goal_sha256':exact.fingerprint}
def version(name):
    try:return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:return None

parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
result={'scope':'Warm in-process timings; identical immutable model, goal, approximate z, scale and sweeps; sparse matrix construction included, process/import startup excluded. No new algorithm or field speed guarantee.','python':platform.python_version(),'platform':platform.platform(),'numpy':version('numpy'),'scipy':version('scipy'),'script_sha256':hashlib.sha256((root/'scripts/goal_certificate.py').read_bytes()).hexdigest(),'cases':[measure(2,15),measure(2048,15)]}
args.output.write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps({k:v for k,v in result.items() if k!='cases'},indent=2));print(json.dumps([{k:v for k,v in c.items() if k!='raw_ns'} for c in result['cases']],indent=2))
