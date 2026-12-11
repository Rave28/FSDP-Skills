"""Exact rational independent-bin divisible-width-chain allocation.
All widths positive, strictly increasing, each divides the next in exact integer ratio.
No kerf, no compatibility restriction, no shared constraint or physical conformance claim.
"""
from fractions import Fraction as F
import json,argparse

def _inputs(R,W):
 try:R,W=list(map(F,R)),list(map(F,W))
 except (ValueError,TypeError,ZeroDivisionError) as exc:raise ValueError('invalid rational quantities') from exc
 if not W or min(W)<=0 or any(x<0 for x in R) or any(b<=a or (b/a).denominator!=1 for a,b in zip(W,W[1:])):raise ValueError('nonnegative bins and positive strictly divisible chain required')
 return R,W

def slots(R,W):
 R,W=_inputs(R,W);return [sum(r//w for r in R) for w in W]

def feasible(R,W,counts):
 R,W=_inputs(R,W)
 if len(counts)!=len(W) or any(type(x)!=int or x<0 for x in counts):raise ValueError('invalid integer demand')
 C=slots(R,W);return all(sum(counts[i]*(W[i]/W[j]) for i in range(j,len(W)))<=C[j] for j in range(len(W)))

def select(R,W,arrival):
 R,W=_inputs(R,W);a=F(arrival)
 if a not in W:raise ValueError('arrival outside width chain')
 before=slots(R,W);j=W.index(a);candidates=[]
 for i,r in enumerate(R):
  if r>=a:
   loss=[r//w-(r-a)//w for w in W]
   assert loss[:j+1]==[a/w for w in W[:j+1]]
   assert all(x in (0,1) for x in loss[j+1:]) and loss[j+1:]==sorted(loss[j+1:],reverse=True)
   candidates.append((sum(loss[j+1:]),i,loss))
 if not candidates:return {'index':None,'residual':list(map(str,R)),'status':'NO_FEASIBLE_PLACEMENT','slot_counts_before':before}
 _,i,loss=min(candidates);R[i]-=a
 after=slots(R,W);assert after==[x-y for x,y in zip(before,loss)]
 assert all(all(x<=y for x,y in zip(loss,l)) for _,_,l in candidates)
 return {'status':'PRESERVING','index':i,'residual':list(map(str,R)),'slot_counts_before':before,'slot_counts_after':after,'chosen_loss':loss,'candidate_losses':[{'index':i,'loss':l} for _,i,l in candidates]}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('fixture');a=p.parse_args();x=json.load(open(a.fixture));print(json.dumps(select(**x),indent=2))
