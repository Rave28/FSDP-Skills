"""Produce a revision-bound hard-error loading model from supplied field records.
Sharing is a declared physical premise, never inferred from a calibration name.
No authentication, measurement, device operation or field-performance claim.
"""
import json
import sys
from fractions import Fraction
from field_measurements import admit, sha, exact, idx, nonempty


def need(ok, message):
    if not ok:
        raise ValueError(message)


def shape(obj, keys, label):
    need(isinstance(obj, dict) and set(obj) == set(keys.split()), 'invalid '+label)


def build(d):
    shape(d, 'policy calibrations records cutoff selected_ids mappings factors', 'input')
    receipt = admit(d['policy'], d['calibrations'], d['records'], d['cutoff'])
    selected = d['selected_ids']
    need(isinstance(selected,list) and 1<=len(selected)<=24 and all(nonempty(x) for x in selected) and len(set(selected))==len(selected), 'unique ordered selected observations required')
    rr=idx(receipt['records'],'observation_id')
    cal=idx(d['calibrations'],'id'); mappings=idx(d['mappings'],'observation_id')
    need(set(mappings)==set(selected),'mapping must cover exact selected observations')
    factors=d['factors']
    need(isinstance(factors,dict) and len(factors)<=128 and all(nonempty(x) for x in factors),'invalid factor map')
    for f in factors.values():
        shape(f,'basis source','factor evidence')
        need(f['basis'] in ('SHARED_DECLARED','ROW_LOCAL_OUTER') and nonempty(f['source']),'explicit factor basis and evidence required')
    used={k:0 for k in factors}; columns={k:[] for k in factors}; rows=[]
    for oid in selected:
        need(oid in rr and rr[oid]['status']=='ADMITTED_CONDITIONAL','selected observation held or absent')
        r=rr[oid]; c=cal[r['calibration_id']]; m=mappings[oid]
        shape(m,'observation_id record_sha256 calibration_sha256 terms','row mapping')
        need(m['record_sha256']==r['record_sha256'] and m['calibration_sha256']==r['calibration_sha256'],'stale observation/calibration binding')
        terms=m['terms']; errors=c['hard_errors']
        need(isinstance(terms,dict) and set(terms)==set(errors),'every hard error term must be explicitly mapped')
        values={}; by_term={}
        for name,t in terms.items():
            shape(t,'factor_id sign','term mapping'); fid=t['factor_id']; sign=t['sign']
            need(isinstance(fid,str) and fid in factors and fid not in values,'unknown or repeated primitive in row')
            need(type(sign) is int and sign in (-1,1),'signed loading must be +1 or -1')
            value=exact(errors[name])*sign; values[fid]=value; used[fid]+=1
            by_term[name]={'factor_id':fid,'loading':str(value)}
        need(sum(map(abs,values.values()),Fraction(0))==exact(r['hard_radius']),'marginal hard bound changed')
        for fid in factors: columns[fid].append(str(values.get(fid,Fraction(0))))
        rows.append({k:r[k] for k in ('observation_id','event_id','record_sha256','calibration_sha256','configuration_id','calibration_id','quantity','unit','evidence_kind','corrected_value','hard_radius','observed_at') } | {'terms':by_term})
    need(len({(r['quantity'],r['unit'],r['evidence_kind']) for r in rows})==1,'mixed quantity, unit or evidence kind not supported')
    for fid,count in used.items():
        need(count>0,'unused primitive')
        need(factors[fid]['basis']=='SHARED_DECLARED' or count==1,'row-local primitive cannot be shared')
    body={'schema':'joint-hard-field/v1','receipt_sha256':sha(receipt),
          **{k:receipt[k] for k in ('policy_sha256','calibration_set_sha256','record_set_sha256','cutoff')},
          'rows':rows,'factors':[{'id':fid,**factors[fid],'loadings':columns[fid]} for fid in sorted(factors)],
          'scope':'Declared additive normalized box; physical sharing and adequacy require independent evidence; no stochastic independence inferred.'}
    return {'body':body,'sha256':sha(body)}


def load(path):
    def unique(pairs):
        d=dict(pairs);need(len(d)==len(pairs),'duplicate JSON member');return d
    with open(path,'rb') as f: raw=f.read(2000001)
    need(len(raw)<=2000000,'input too large')
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON')))


if __name__=='__main__':
    try: print(json.dumps(build(load(sys.argv[1])),indent=2,sort_keys=True))
    except (ValueError,KeyError,TypeError,AttributeError,IndexError,OSError,ZeroDivisionError,OverflowError) as e:
        print(json.dumps({'status':'INVALID_OR_HELD','reason':str(e)}));sys.exit(2)
