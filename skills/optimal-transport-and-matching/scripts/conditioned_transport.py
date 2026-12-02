"""Sharp conditional linear target over a bounded rational transportation polytope."""
from itertools import combinations
from math import comb
from exact import F,q,need,arr,count,main
from transport import model,optimum

def unique_solution(A,b,cols):
    """Solve overdetermined equalities on one support; reject dependent/inconsistent systems."""
    k=len(cols);M=[[row[j] for j in cols]+[y] for row,y in zip(A,b)];r=0
    for j in range(k):
        p=next((i for i in range(r,len(M)) if M[i][j]),None)
        if p is None:return None
        M[r],M[p]=M[p],M[r];v=M[r][j];M[r]=[x/v for x in M[r]]
        for i in range(len(M)):
            if i!=r and M[i][j]:
                v=M[i][j];M[i]=[x-v*y for x,y in zip(M[i],M[r])]
        r+=1
    if any(row[-1] for row in M[r:]):return None
    v=[row[-1] for row in M[:k]]
    return v if all(x>=0 for x in v) else None

def solve(d):
    need(type(d) is dict and {'supply','demand','target','moment','band'}<=set(d)<= {'supply','demand','target','moment','band','max_supports'},'model fields')
    a,b,c=model({'supply':d['supply'],'demand':d['demand'],'cost':d['target']});m,n=len(a),len(b);need(m<=6 and n<=6,'at most six rows and columns')
    h=[[None if x is None else q(x) for x in arr(row,n,n,'moment row')] for row in arr(d['moment'],m,m,'moment')]
    need(all((c[i][j] is None)==(h[i][j] is None) for i in range(m) for j in range(n)),'target and moment must have identical allowed pairs')
    lo,hi=map(q,arr(d['band'],2,2,'band'));need(lo<=hi,'reversed band');limit=count(d.get('max_supports',100000),1,200000,'max_supports')
    low=optimum(a,b,h)
    if low['status']=='INFEASIBLE':return {'status':'INFEASIBLE_MARGINALS','mass_cut':low}
    if low['status']!='OPTIMAL':return {'status':'SEARCH_LIMIT','scope':'marginal extremum unresolved'}
    high=optimum(a,b,[[None if x is None else -x for x in r] for r in h]);
    if high['status']!='OPTIMAL':return {'status':'SEARCH_LIMIT','scope':'moment maximum unresolved'}
    moment_range=[low['objective'],-high['objective']]
    if hi<moment_range[0] or lo>moment_range[1]:return {'status':'INCONSISTENT_MOMENT_BAND','moment_range':moment_range,'moment_minimum':low,'negated_moment_maximum':high}
    pairs=[(i,j) for i in range(m) for j in range(n) if c[i][j] is not None];L=len(pairs);need(L<=18,'at most 18 allowed pairs')
    A=[[F(i==r) for i,j in pairs] for r in range(m)]+[[F(j==r) for i,j in pairs] for r in range(n)];rhs=a+b
    hv=[h[i][j] for i,j in pairs];cv=[c[i][j] for i,j in pairs]
    cases=[(A,rhs,min(L,m+n-1),'free')]
    for z in sorted(set([lo,hi])):
        if moment_range[0]<=z<=moment_range[1]:cases.append((A+[hv],rhs+[z],min(L,m+n),'boundary'))
    work=sum(sum(comb(L,k) for k in range(1,r+1)) for _,_,r,_ in cases)
    if work>limit:return {'status':'SEARCH_LIMIT','required_supports':work,'limit':limit,'moment_range':moment_range}
    bestlo=besthi=None;visited=0;feasible=0
    for mat,bb,rank,kind in cases:
        for k in range(1,rank+1):
            for cols in combinations(range(L),k):
                visited+=1;v=unique_solution(mat,bb,cols)
                if v is None:continue
                mom=sum(hv[j]*x for j,x in zip(cols,v))
                if not lo<=mom<=hi:continue
                feasible+=1;value=sum(cv[j]*x for j,x in zip(cols,v));plan=[[F(0)]*n for _ in range(m)]
                for j,x in zip(cols,v):i,t=pairs[j];plan[i][t]=x
                assert [sum(r) for r in plan]==a and [sum(plan[i][j] for i in range(m)) for j in range(n)]==b
                rec={'value':value,'moment':mom,'plan':plan,'active_case':kind}
                if bestlo is None or value<bestlo['value']:bestlo=rec
                if besthi is None or value>besthi['value']:besthi=rec
    if bestlo is None:raise ArithmeticError('nonempty bounded polytope without enumerated vertex')
    return {'status':'SHARP_CONDITIONED_RANGE','range':[bestlo['value'],besthi['value']],'minimum':bestlo,'maximum':besthi,'moment_range':moment_range,'supports_examined':visited,'feasible_support_solutions':feasible,'scope':'One shared bounded rational moment; divisible mass, exact complete support enumeration, no causal pairing inference.'}

if __name__=='__main__':main(solve)
