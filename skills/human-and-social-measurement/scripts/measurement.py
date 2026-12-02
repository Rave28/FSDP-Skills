"""Exact nonclinical group-measurement comparisons under declared calibration bounds.
No personal diagnosis, latent-person scoring, or sampling inference.
"""
from exact import F,q,need,arr,count,main

def interval(x,lo=F(0),hi=F(1)):
    a,b=(q(y) for y in arr(x,2,2,'interval'));need(lo<=a<=b<=hi,'invalid bounded interval');return a,b

def fields(d,required):
    need(type(d) is dict and set(d)==set(required),'missing or unsupported measurement model fields')

def calibration(d):
    s=interval(d['sensitivity']);f=interval(d['false_positive']);need(s[0]>f[1],'strict positive discrimination across calibration box required');return s,f

def observed(y):
    y=q(y);need(0<=y<=1,'invalid observed proportion');return y

def prevalence(y,s,f):
    lo=max(F(0),(y-f[1])/(s[1]-f[1]));hi=min(F(1),(y-f[0])/(s[0]-f[0]))
    return None if lo>hi else (lo,hi)

def witness(y,p,s,f):
    low=f[0]+(s[0]-f[0])*p;high=f[1]+(s[1]-f[1])*p
    t=(y-low)/(high-low) if high!=low else F(0);assert 0<=t<=1
    se=s[0]+t*(s[1]-s[0]);fp=f[0]+t*(f[1]-f[0]);assert y==fp+(se-fp)*p
    return {'prevalence':p,'sensitivity':se,'false_positive':fp}

def compare(d):
    y1,y2=[observed(x) for x in arr(d['observed'],2,2,'observed groups')]
    if d['mode']=='shared_calibration':
        s,f=calibration(d);s=(max(s[0],y1,y2),s[1]);f=(f[0],min(f[1],y1,y2))
        if s[0]>s[1] or f[0]>f[1]:return {'status':'INCONSISTENT'}
        cand=[]
        for se in s:
            for fp in f:
                p1,p2=(y1-fp)/(se-fp),(y2-fp)/(se-fp);assert 0<=p1<=1 and 0<=p2<=1
                cand.append((p2-p1,{'prevalences':[p1,p2],'sensitivity':se,'false_positive':fp}))
        low=min(cand,key=lambda z:z[0]);high=max(cand,key=lambda z:z[0])
    else:
        fields(d['group_a'],('sensitivity','false_positive'));fields(d['group_b'],('sensitivity','false_positive'))
        s1,f1=calibration(d['group_a']);s2,f2=calibration(d['group_b']);a=prevalence(y1,s1,f1);b=prevalence(y2,s2,f2)
        if a is None or b is None:return {'status':'INCONSISTENT'}
        low=(b[0]-a[1],[witness(y1,a[1],s1,f1),witness(y2,b[0],s2,f2)])
        high=(b[1]-a[0],[witness(y1,a[0],s1,f1),witness(y2,b[1],s2,f2)])
    l,h=low[0],high[0]
    return {'status':'SHARP_CONTRAST','observed_b_minus_a':y2-y1,'latent_prevalence_b_minus_a':[l,h],'lower_witness':low[1],'upper_witness':high[1],'direction':'POSITIVE' if l>0 else 'NEGATIVE' if h<0 else 'ZERO' if l==h==0 else 'NOT_STRICTLY_DETERMINED'}

def odds(p):
    x=observed(p);need(0<x<1,'odds require interior proportions');return x/(1-x)

def anchors(d):
    # Group-level logit contrast model: R_j = T*D_j. At least k supplied item
    # bounds are valid; other item-specific multipliers unrestricted positive.
    z=[]
    for item in arr(d['items'],1,32,'items'):
        fields(item,('a','b','dif_multiplier'))
        R=odds(item['b'])/odds(item['a']);a,b=(q(x) for x in arr(item['dif_multiplier'],2,2,'DIF bound'));need(0<a<=b,'positive ordered DIF bounds');z.append((R/b,R/a))
    k=count(d['at_least_valid'],1,len(z),'at_least_valid');points=sorted({x for a,b in z for x in (a,b)})
    def valid(t):return [i for i,(a,b) in enumerate(z) if a<=t<=b]
    pieces=[]
    for x in points:
        if len(valid(x))>=k:pieces.append((x,x))
    for a,b in zip(points,points[1:]):
        if len(valid((a+b)/2))>=k:pieces.append((a,b))
    merged=[]
    for a,b in sorted(pieces):
        if merged and a<=merged[-1][1]:merged[-1]=(merged[-1][0],max(b,merged[-1][1]))
        else:merged.append((a,b))
    return {'status':'SHARP_FACTOR_SET' if merged else 'INCONSISTENT','common_odds_factor_set':merged,'item_intervals':z,'endpoint_valid_items':[{ 'factor':x,'valid_items':valid(x)} for x in sorted({v for a,b in merged for v in (a,b)})]}

def solve(d):
    need(type(d) is dict,'expected object')
    mode=d.get('mode')
    if mode=='shared_calibration':fields(d,('mode','observed','sensitivity','false_positive'));return compare(d)
    if mode=='separate_calibration':fields(d,('mode','observed','group_a','group_b'));return compare(d)
    if mode=='anchor_ambiguity':fields(d,('mode','items','at_least_valid'));return anchors(d)
    raise ValueError('unknown mode')
if __name__=='__main__':main(solve)
