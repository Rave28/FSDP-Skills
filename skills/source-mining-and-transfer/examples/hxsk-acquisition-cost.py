"""Actual local file payload accounting for two query regimes. No time/remote claim."""
import gzip,json,os,random,tempfile
from pathlib import Path
rng=random.Random(2405)
# Highly compressible telemetry archive; variable-length lines need a supplied index.
records=[{'id':i,'group':i%8,'status':'normal','reading':i%5,'note':'steady-'*32} for i in range(512)]
lines=[(json.dumps(r,separators=(',',':'))+'\n').encode() for r in records];raw=b''.join(lines)
with tempfile.TemporaryDirectory() as t:
    d=Path(t);p=d/'records';p.write_bytes(raw);z=d/'records.gz';z.write_bytes(gzip.compress(raw,mtime=0))
    pos=0;index=[]
    # Full-source preparation cost is separately measured and not hidden.
    prep=p.read_bytes();assert prep==raw
    for line in prep.splitlines(keepends=True):index.append((pos,len(line)));pos+=len(line)
    ip=d/'index.json';ip.write_bytes(json.dumps(index,separators=(',',':')).encode());results={}
    for mode,ids in [('all',list(range(len(records)))),('sparse',[11,310])]:
        truth=sum(records[i]['reading'] for i in ids)
        bulk=p.read_bytes();direct=sum(json.loads(x)['reading'] for i,x in enumerate(bulk.splitlines()) if i in set(ids));assert direct==truth
        compressed=z.read_bytes();directzip=sum(json.loads(x)['reading'] for i,x in enumerate(gzip.decompress(compressed).splitlines()) if i in set(ids));assert directzip==truth
        iraw=ip.read_bytes();idx=json.loads(iraw);fd=os.open(p,os.O_RDONLY);payload=0;value=0
        try:
            for i in ids:
                a,n=idx[i];b=os.pread(fd,n,a);assert len(b)==n;payload+=len(b);value+=json.loads(b)['reading']
        finally:os.close(fd)
        assert value==truth
        results[mode]={'answer':truth,'direct_raw':{'bytes':len(bulk),'calls':1},'direct_compressed':{'bytes':len(compressed),'calls':1},'indexed_cold':{'bytes':len(iraw)+payload,'calls':1+len(ids)},'indexed_prepaid_in_memory':{'bytes':payload,'calls':len(ids)},'index_preparation_raw_read_bytes':len(prep),'index_size':len(iraw),'compression_preparation_raw_bytes':len(raw)}
    assert results['all']['direct_compressed']['bytes']<results['all']['indexed_cold']['bytes'];assert results['sparse']['indexed_prepaid_in_memory']['bytes']<results['sparse']['direct_compressed']['bytes']
    print(json.dumps({'results':results,'cost_semantics':'bytes returned by high-level file/pread calls, not OS blocks, disk I/O or elapsed time; preparation separately counted; compression file pre-created for both policies; no optimal online claim'},indent=2))
