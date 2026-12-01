"""Exact public development examples; not model or empirical experiments."""
from fractions import Fraction as Q
import json

def main():
    for m in [Q(0), Q(1,4), Q(1,2), Q(1)]:
        for t in [Q(0), Q(1,3), Q(1)]:
            distribution=[(m,1-t),(Q(1),t*m),(Q(0),t*(1-m))]
            assert sum(p for x,p in distribution)==1
            assert sum(x*p for x,p in distribution)==m
            second=sum(x*x*p for x,p in distribution)
            assert second==(1-t)*m*m+t*m and m*m<=second<=m
    eps=Q(1,5)
    for theta in [Q(-2),Q(0),Q(3)]:
        for b in [Q(-3),Q(4)]:
            for e1 in [-eps,Q(0),eps]:
                for e2 in [-eps,Q(0),eps]:
                    y1,y2=theta+b+e1,-theta+b+e2
                    estimate=(y1-y2)/2
                    assert estimate-theta==(e1-e2)/2
                    assert abs(estimate-theta)<=eps
    worlds=[(eps,-eps,eps),(-eps,eps,-eps)]
    assert all(theta+e1==0 and -theta+e2==0 for theta,e1,e2 in worlds)
    for z in [Q(-2),Q(-1,5),Q(0),Q(1,5),Q(2)]:
        assert max(abs(z-eps),abs(z+eps))>=eps
    # An unshared offset defeats the original guarantee.
    theta=Q(0); y1,y2=Q(2),Q(0)
    assert abs((y1-y2)/2-theta)>eps
    grid=[Q(-1),Q(-1,2),Q(0),Q(1,2),Q(1)]
    for x in grid:
        for y in grid:
            f=lambda a,b:a*a+(b-1)**2
            assert f(-x,y)==f(x,y) and f(0,y)<=f(x,y)
    # Each of the three theorem assumptions matters in its own example.
    assert -(Q(0)**2)>-(Q(1)**2)  # nonconvex minimization
    assert Q(0)>Q(-1)             # noninvariant linear objective
    assert Q(0) not in {Q(-1),Q(1)} # nonconvex feasible set
    print(json.dumps({"moment_endpoints_and_mixtures":"PASS",
      "contrast_upper_bound_and_matching_worlds":"PASS",
      "changed_offset_counterexample":"PASS",
      "symmetry_reduction_example":"PASS",
      "three_assumption_counterexamples":"PASS",
      "scope":"Exact finite development checks; universal claims use accompanying derivations; no model trial."},indent=2))

if __name__=='__main__':
    main()
