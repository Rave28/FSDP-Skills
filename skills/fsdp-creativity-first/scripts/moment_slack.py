"""Exact third-moment endpoint and support-slack example on [0,1].

No estimator, experimental protocol, or method-efficacy judgment. Inputs are
exact rationals (integers, strings, or Fraction); the derivation is in
references/certificate-to-discriminator.md.
"""
from fractions import Fraction as Q


def rational(value):
    if isinstance(value,bool) or not isinstance(value,(int,str,Q)):
        raise TypeError('Use exact rational inputs, not floats or bools')
    return Q(value)


def validated(m,s):
    m,s=rational(m),rational(s)
    if not 0<=m<=1 or not m*m<=s<=m:
        raise ValueError('Require 0 <= m <= 1 and m^2 <= s <= m')
    return m,s


def bounds(m,s):
    m,s=validated(m,s)
    if m in (0,1):return m,m
    return s*s/m, s-(m-s)**2/(1-m)


def endpoint_laws(m,s):
    m,s=validated(m,s)
    if m in (0,1):return (((m,Q(1)),),)*2
    a=s/m;b=(m-s)/(1-m)
    p=m/a;q=(m-b)/(1-b)
    return ((Q(0),1-p),(a,p)),((b,1-q),(Q(1),q))


def nodes(x,m,s):
    m,s=validated(m,s);x=rational(x)
    if not 0<=x<=1 or m in (0,1):
        raise ValueError('Require x in [0,1], 0 < m < 1')
    return x,s/m,(m-s)/(1-m)


def slack(x,m,s):
    x,a,b=nodes(x,m,s)
    return x*(x-a)**2,(1-x)*(x-b)**2


def support_distance_sq(x,m,s):
    x,a,b=nodes(x,m,s)
    return min(x*x,(x-a)**2),min((1-x)**2,(x-b)**2)
