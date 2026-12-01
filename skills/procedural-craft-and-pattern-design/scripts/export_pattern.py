"""Export achieved patterns without overwriting or mixing prior packets."""
import argparse,hashlib,json
from pathlib import Path
from pattern import solve,svg
from wave019_io import loads,jsonable

def digest(b):return hashlib.sha256(b).hexdigest()

def export(input_path, output):
    source=Path(input_path).read_bytes();d=loads(source.decode('utf-8'));r=solve(d)
    files={f'ribbon-{k}-loops.svg':svg(v['grid']).encode('utf-8') for k,v in r['variants'].items()}
    files['pattern-ledger.json']=(json.dumps(jsonable(r),ensure_ascii=False,indent=2,sort_keys=True)+'\n').encode('utf-8')
    output=Path(output)
    if output.is_symlink() or (output.exists() and (not output.is_dir() or any(output.iterdir()))):
        raise ValueError('Refuse a nonempty, non-directory or symlink output; choose a new or empty directory')
    output.mkdir(parents=True,exist_ok=True)
    manifest={'source_sha256':digest(source),'search_status':r['status'],'files':{k:digest(v) for k,v in sorted(files.items())},'scope':'Exact bytes of this input and generated packet only; not physical fabrication, print scale, or independent source validation.'}
    for k,b in files.items():
        with (output/k).open('xb') as f:f.write(b)
    # Commit the manifest last. An interrupted export without a matching
    # manifest is not a complete packet. Do not delete or overwrite old files.
    with (output/'export-manifest.json').open('x',encoding='utf-8') as f:f.write(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    return manifest

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    try:export(a.input,a.output)
    except (ValueError,OSError) as exc:p.exit(2,f'Export failed: {exc}\n')
