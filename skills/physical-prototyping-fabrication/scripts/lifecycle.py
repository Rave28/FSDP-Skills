"""Material flow across the same declared service sequence; not a full LCA."""
from wave019_io import *

def prepare(d):
    parts=distinct(d['parts'],lo=1,hi=24);mass={p:q(v['mass']) for p,v in parts.items()};need(all(v>0 for v in mass.values()),'positive masses')
    events=[text(v) for v in items(d['failures'],0,200)];need(set(events)<=set(parts),'unknown failed part')
    designs=distinct(d['designs'],lo=1,hi=12);out={}
    for name,a in designs.items():
        rules=mapping(a['rules']);need(set(rules)==set(parts),'rules required for every part type');R={}
        for fail,r in rules.items():
            remove=unique_text(r['replace'],1,len(parts));need(fail in remove and set(remove)<=set(parts),'replacement must include failure')
            recovery=mapping(r['recovery']);need(set(recovery)==set(remove),'one recovery per removed part');rec={}
            for p,v in recovery.items():
                intact_reuse=boolean(v['reuse']);recycle=q(v['recycle_fraction']);need(0<=recycle<=1,'recycle fraction');need(not intact_reuse or (p!=fail and recycle==0),'failed part or double recovery');rec[p]=(intact_reuse,recycle)
            R[fail]=(remove,rec)
        out[name]=R
    return mass,events,out

def trace(mass,events,rules):
    inventory={p:0 for p in mass};virgin=sum(mass.values());recycle=Fraction(0);waste=Fraction(0);reused=Fraction(0);rows=[]
    def balance():
        active=sum(mass.values());stock=sum(mass[p]*n for p,n in inventory.items());need(virgin==active+stock+recycle+waste,'mass balance');return {'new_input':virgin,'in_use':active,'reuse_stock':stock,'recycling_output':recycle,'disposal':waste,'reuse_throughput':reused}
    rows.append({'event':0,**balance()})
    for k,fail in enumerate(events,1):
        remove,rec=rules[fail];used=[];new=[]
        # Replacement first draws only previously inspected inventory. Newly recovered items become available afterwards.
        for p in remove:
            if inventory[p]>0:inventory[p]-=1;reused+=mass[p];used.append(p)
            else:virgin+=mass[p];new.append(p)
        for p in remove:
            reuse,r=rec[p]
            if reuse:inventory[p]+=1
            else:recycle+=mass[p]*r;waste+=mass[p]*(1-r)
        rows.append({'event':k,'failure':fail,'replaced':remove,'from_reuse_stock':used,'new_parts':new,'stock_counts':dict(inventory),**balance()})
    return {'ledger':rows,'terminal':balance(),'service_opportunities':len(events)+1}

def solve(d):
    mass,events,designs=prepare(d);out={name:trace(mass,events,r) for name,r in designs.items()}
    return {'status':'DECLARED_LIFECYCLE_ACCOUNTED','designs':out,'mass_unit':text(d['mass_unit']),'functional_unit':text(d['functional_unit']),'scope':'Same admitted failure/service sequence, conditionally restored function. New input, intact reuse stock, recycling output and disposal are distinct. Recycling is not credited as virgin avoidance; no carbon, durability or field recovery claim.'}

if __name__=='__main__':cli(solve)
