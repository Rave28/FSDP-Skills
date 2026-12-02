"""Synthetic conservative exchange, exact target closure and step/scale witness."""
from pathlib import Path
import sys,json
from fractions import Fraction as F
import sympy as s
HERE=Path(__file__).resolve();ROOT=HERE.parents[2]/'skills' if (HERE.parents[2]/'skills').is_dir() else HERE.parents[1]/'selected'
for n in ['multiscale-model-reduction','structure-preserving-scientific-learning','model-composition-and-co-simulation']:
    sys.path.insert(0,str(ROOT/n/'scripts'))
from network_map import solve as export
from linear_closure import solve as closure
from exact_fit_range import solve as identify

def network(n,edges,h=1,g=1):
    return dict(mode='network',capacities=[1]*n,stocks=[1]+[0]*(n-1),edges=[{'from':a,'to':b,'g':str(g)} for a,b in edges],step=str(h),method='implicit')

def composition():
    A=export(network(3,[(0,1)]));B=export(network(3,[(1,2)]))
    assert A['column_stochastic'] and B['column_stochastic']
    T=[[1,1,0],[1,1,1]];maps={'inside':A['matrix'],'cross':B['matrix']}
    original=closure({'targets':T,'maps':{'inside':A['matrix']}})
    changed=closure({'targets':T,'maps':maps})
    assert original['dimension']==2 and changed['dimension']==3 and changed['obstruction']['mode']=='cross'
    C=s.Matrix(changed['basis']);Q=s.Matrix(changed['target_map']);TM=s.Matrix(T)
    assert Q*C==TM
    for name,M in maps.items():assert s.Matrix(changed['reduced_maps'][name])*C==C*s.Matrix(M)
    # Uniform calibration cannot distinguish the two couplings.
    v=s.ones(3,1);x=s.Matrix([0,1,0]);c=s.Matrix([[1,1,0]])
    assert all(s.Matrix(M)*v==v for M in maps.values())
    prospective={k:str((c*s.Matrix(M)*x)[0]) for k,M in maps.items()}
    assert prospective=={'inside':'1','cross':'2/3'}
    cal=identify({'inputs':[[1,1,1]],'outputs':[[1,1,1]],'target_weights':[[0,1,0],[0,1,0],[0,0,0]]})
    assert cal['range']==[0,1] and not cal['unique_map']
    boundary=identify({'inputs':[[1,1]],'outputs':[[2,0]],'target_weights':[[1,0],[0,0]]})
    assert boundary['unique_map'] and boundary['range']==[1,1]
    # Equal-capacity fast exchange at r=h/epsilon=1. Fixed-ratio path.
    scale=[]
    for eps in (F(1),F(1,10),F(1,100),F(1,1000)):
        r=export(network(2,[(0,1)],eps,1/(2*eps)));M=s.Matrix(r['matrix']);assert r['column_stochastic']
        assert M*s.Matrix([1,-1])==s.Matrix([s.Rational(1,2),-s.Rational(1,2)])
        scale.append({'epsilon':str(eps),'h':str(eps),'difference_multiplier':'1/2'})
    # exp(1)>8/3 by positive Taylor terms, hence e^-1<3/8.
    assert F(1,2)-F(3,8)==F(1,8)
    return {'scope':'Synthetic exact discrete stock coupling, explicitly noiseless calibration, all externally selected fixed modes; continuous fast-exchange comparison assumes equal unit capacities and exact ODE. No field evidence.', 'mode_maps':maps,'original_closure_dimension':original['dimension'],'changed_closure_dimension':changed['dimension'],'closure_obstruction':changed['obstruction'],'same_calibration':True,'prospective_aggregate':prospective,'sharp_aggregate_range':list(map(str,cal['range'])),'rank_deficient_boundary_unique':boundary['unique_map'],'fixed_ratio_paths':scale,'strict_first_step_difference_error_lower':'1/8','uniform_sampled_error_bound':'min(1,h/epsilon)*abs(initial difference) (analytic, not inferred from finite cases)'}

if __name__=='__main__':print(json.dumps(composition(),indent=2,sort_keys=True))
