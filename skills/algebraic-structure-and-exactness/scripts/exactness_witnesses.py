"""Exact witnesses for cyclic permutation augmentations and rank-one Z base change."""
from fractions import Fraction
from math import gcd,isqrt

def cyclic_section(n,p):
    if type(n) is not int or n<1 or type(p) is not int or p<0 or p==1 or (p>1 and any(p%d==0 for d in range(2,isqrt(p)+1))):
        raise ValueError('positive dimension; characteristic 0 or prime')
    if p==0: return Fraction(1,n)
    return pow(n,-1,p) if n%p else None

def tensor_cyclic(n,m):
    if type(n) is not int or type(m) is not int or n<1 or m<2: raise ValueError('n>=1, m>=2 integers')
    g=gcd(n,m)
    return {'H1_order':g,'H0_order':g,'H1_generator':(m//g)%m,'image_generator':g%m,'H0_quotient_modulus':g}

if __name__=='__main__':
    import json
    print(json.dumps({'F2_C2_section':cyclic_section(2,2),'Q_C2_section':str(cyclic_section(2,0)),'F3_C2_section':cyclic_section(2,3),'Z2_base_change':tensor_cyclic(2,2),'Z3_base_change':tensor_cyclic(2,3)},indent=2))
