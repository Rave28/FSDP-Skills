#!/usr/bin/env python3
"""Exact finite rational residual-coordinate calculation; not physical admission."""
from fractions import Fraction as Q
import json,sys
from pathlib import Path
REGIME='exact_unit_targets_residual_euclidean_ball'

def rational(v):
 if isinstance(v,bool) or not isinstance(v,(str,int)):
  raise ValueError('use exact rational strings or integers')
 try:return Q(v)
 except (ValueError,ZeroDivisionError) as e:raise ValueError('invalid rational') from e

def vector(v):
 if not isinstance(v,list) or not v:raise ValueError('nonempty vector required')
 return tuple(rational(x) for x in v)

def dot(a,b):
 if len(a)!=len(b):raise ValueError('dimension mismatch')
 return sum((x*y for x,y in zip(a,b)),Q(0))

def solve(d):
 if d.get('regime')!=REGIME:raise ValueError('unsupported regime')
 r,s=rational(d['r_squared']),rational(d.get('s_squared','0'))
 if r<0 or s<0 or s>r:raise ValueError('incompatible squared radii/outcome')
 g,h=vector(d['g1']),vector(d['g2']); c=dot(g,h)
 if dot(g,g)!=1 or dot(h,h)!=1:raise ValueError('unit targets required')
 sign=1 if c>=0 else -1
 a=vector(d['direction']) if 'direction' in d else tuple(x+sign*y for x,y in zip(g,h))
 aa=dot(a,a)
 if aa==0:raise ValueError('zero measurement direction')
 radii=[(r-s)*(1-dot(t,a)**2/aa) for t in (g,h)]
 return {'regime':REGIME,'rho':str(abs(c)),'optimum_worst_squared':str(r*(1-abs(c))/2), 'selected_worst_squared':str(max(radii)),'selected_marginal_squared':[str(v) for v in radii]}

if __name__=='__main__':
 p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'examples/two-target-reference.json'
 print(json.dumps(solve(json.loads(p.read_text())),indent=2))
