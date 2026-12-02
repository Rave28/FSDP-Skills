"""Cyclic heat/work balances and exact direct isothermal heat integration."""
from exact import F,q,need,arr,main

def reservoirs(x):
    z=[(q(t),q(h)) for t,h in (arr(v,2,2,'reservoir') for v in arr(x,1,32,'reservoirs'))]
    need(all(t>0 for t,h in z),'positive absolute temperature required');return z

def cycle(d):
    z=reservoirs(d['reservoirs']);T0=q(d['ambient']);need(T0>0,'positive ambient temperature')
    # All heat is signed into the cyclic device, work positive out.
    W=sum(h for t,h in z);S=-sum(h/t for t,h in z);E=sum((1-T0/t)*h for t,h in z);declared=q(d['work']) if 'work' in d else W
    assert E-W==T0*S
    return {'status':'FIRST_LAW_MISMATCH' if declared!=W else 'SECOND_LAW_VIOLATION' if S<0 else 'BALANCES_ADMISSIBLE','work_out_from_energy':W,'declared_work':declared,'entropy_generation':S,'net_heat_exergy_in':E,'exergy_destruction':T0*S,'reversible':S==0}

def reversible(d):
    z=reservoirs(d['reservoirs']);T0=q(d['ambient']);need(T0>0,'positive ambient temperature')
    components=[]
    for t,h in z:
        a=-T0*h/t;w=h+a;components.append({'reservoir_temperature':t,'heat_in':h,'ambient_heat_in':a,'work_out':w})
    W=sum(r['work_out'] for r in components);Q0=sum(r['ambient_heat_in'] for r in components)
    assert W==sum(h for t,h in z)+Q0 and sum(h/t for t,h in z)+Q0/T0==0
    return {'status':'IDEAL_REVERSIBLE_BOUND','max_net_work_out':W,'ambient_heat_in':Q0,'components':components,'requires_work_input':W<0}

def integration(d):
    hot=reservoirs(d['hot']);cold=reservoirs(d['cold']);delta=q(d['minimum_approach']);T0=q(d['ambient'])
    need(delta>=0 and T0>0 and min(h for _,h in hot+cold)>=0,'invalid duty/approach/ambient')
    hrem=[h for t,h in hot];crem=[h for t,h in cold];X=[[F(0) for _ in cold] for _ in hot]
    # Highest required temperatures first; least-hot eligible supplier first.
    for j in sorted(range(len(cold)),key=lambda j:(-cold[j][0],j)):
        for i in sorted(range(len(hot)),key=lambda i:(hot[i][0],i)):
            if hot[i][0]<cold[j][0]+delta:continue
            v=min(hrem[i],crem[j]);X[i][j]+=v;hrem[i]-=v;crem[j]-=v
    # Nested eligible sets imply a sharp Hall prefix deficit.
    cert=[]
    for c in sorted({t for t,h in cold},reverse=True):
        demand=sum(h for t,h in cold if t>=c);supply=sum(h for t,h in hot if t>=c+delta)
        cert.append({'cold_threshold':c,'demand_at_or_above':demand,'eligible_hot_supply':supply,'deficit':demand-supply})
    deficit=max([F(0)]+[r['deficit'] for r in cert]);assert deficit==sum(crem)
    Q=sum(sum(row) for row in X);S=sum(X[i][j]*(1/cold[j][0]-1/hot[i][0]) for i in range(len(hot)) for j in range(len(cold)))
    assert S>=0 and Q+sum(hrem)==sum(h for t,h in hot) and Q+sum(crem)==sum(h for t,h in cold)
    return {'status':'MAX_DIRECT_RECOVERY','plan':X,'recovered_heat':Q,'external_heating_required':deficit,'external_cooling_required':sum(hrem),'hot_unmatched':hrem,'cold_unmatched':crem,'temperature_cut_certificate':cert,'matched_transfer_entropy_generation':S,'matched_transfer_exergy_destruction':T0*S}

def solve(d):
    mode=d['mode']
    if mode=='cycle':return cycle(d)
    if mode=='reversible':return reversible(d)
    if mode=='integration':return integration(d)
    raise ValueError('unknown mode')
if __name__=='__main__':main(solve)
