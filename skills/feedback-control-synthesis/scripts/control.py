"""Exact discrete SISO pole assignment and robust output-feedback bounds."""
import json, sys
import sympy as s

def q(x):
    if isinstance(x,bool) or not isinstance(x,(str,int)): raise ValueError('use integers or rational strings')
    a=s.Rational(x)
    if not a.is_Rational: raise ValueError('rational required')
    return a

def mat(x,r,c):
    if not isinstance(x,list) or len(x)!=r or any(not isinstance(v,list) or len(v)!=c for v in x): raise ValueError('matrix shape')
    return s.Matrix([[q(a) for a in row] for row in x])

def vec(x,n):
    if not isinstance(x,list) or len(x)!=n: raise ValueError('vector shape')
    return s.Matrix([q(a) for a in x])

def pole_gain(A,B,p):
    n=A.rows; W=s.Matrix.hstack(*[A**i*B for i in range(n)])
    if W.det()==0: raise ValueError('full controllability required by this constructor')
    z=s.Symbol('z'); poly=s.Poly(s.prod(z-r for r in p),z)
    P=sum((poly.nth(i)*A**i for i in range(n+1)),s.zeros(n))
    e=s.zeros(1,n);e[0,n-1]=1
    K=e*W.inv()*P
    if (A-B*K).charpoly(z).as_poly().as_expr()!=poly.as_expr(): raise ArithmeticError('pole certificate failed')
    return K

def abs_mat(M):return M.applyfunc(abs)
def norm_inf(M):return max(sum(abs(x) for x in M.row(i)) for i in range(M.rows))

def fields(d, required, optional):
    if not isinstance(d,dict) or not set(required)<=d.keys():raise ValueError('missing model fields')
    extra=set(d)-set(required)-set(optional)
    if extra:raise ValueError('unsupported model fields: '+', '.join(sorted(extra)))

def run(d):
    fields(d,('A','B','C','poles','observer_poles'),('reference','tube'))
    if 'tube' in d:fields(d['tube'],('initial_radius','noise_radius'),('max_block','input_limit'))
    A0=d['A'];n=len(A0)
    if not 1<=n<=4:raise ValueError('1..4 states')
    A=mat(A0,n,n);B=vec(d['B'],n);C=mat([d['C']],1,n)
    p=vec(d['poles'],n);o=vec(d['observer_poles'],n)
    if any(abs(x)>=1 for x in list(p)+list(o)):raise ValueError('stable real target poles required')
    K=pole_gain(A,B,p);L=pole_gain(A.T,C.T,o).T
    F=A-B*K;E=A-L*C
    z=s.Symbol('z');M=F.row_join(B*K).col_join(s.zeros(n).row_join(E))
    G=s.eye(n).row_join(s.zeros(n,1)).col_join(s.eye(n).row_join(-L))
    U=(-K).row_join(K) # deviations of actual input
    out={'state_feedback':K.tolist()[0],'observer_gain':list(L),'controller_polynomial':str(F.charpoly(z).as_expr()),'observer_polynomial':str(E.charpoly(z).as_expr()),'augmented':M.tolist()}
    if 'reference' in d:
        # (I-A)x*-Bu*=0, Cx*=r
        R=(s.eye(n)-A).row_join(-B).col_join(C.row_join(s.zeros(1,1)))
        if R.det()==0:raise ValueError('unique reference equilibrium not supported')
        x=R.inv()*s.Matrix([0]*n+[q(d['reference'])]);out['equilibrium_state']=list(x[:n]);out['equilibrium_input']=x[n]
    if 'tube' in d:
        b=d['tube'];initial=vec(b['initial_radius'],2*n);noise=vec(b['noise_radius'],n+1)
        if any(v<0 for v in list(initial)+list(noise)):raise ValueError('nonnegative radii required')
        lim=b.get('max_block',32)
        if type(lim)!=int or not 1<=lim<=64:raise ValueError('block limit 1..64')
        power=s.eye(2*n);acc=s.zeros(2*n,1);powers=[power];sums=[acc]
        for k in range(1,lim+1):
            acc=acc+abs_mat(power*G)*noise;power=power*M;powers.append(power);sums.append(acc)
            h=norm_inf(power)
            if h<1:break
        else:
            out['tube']={'status':'NO_CERTIFICATE_WITHIN_BLOCK_LIMIT'};return out
        alpha=max(max(initial),max(acc)/(1-h));ones=s.ones(2*n,1)
        # At block boundaries the uniform box is invariant. Intra-block retain shared primitive noise maps.
        state=[abs_mat(powers[j])*ones*alpha+sums[j] for j in range(k)]
        us=[(abs_mat(U*powers[j])*ones)[0]*alpha+sum((abs_mat(U*powers[i]*G)*noise)[0] for i in range(j)) for j in range(k)]
        udev=max(us);u0=out.get('equilibrium_input',s.Rational(0));umax=abs(u0)+udev
        t={'status':'CERTIFIED_UNSATURATED_LINEAR_TUBE','block':k,'block_contraction':h,'block_radius':alpha,'coordinate_bounds':[max(v[i] for v in state) for i in range(2*n)],'input_deviation_bound':udev,'absolute_input_bound':umax}
        if 'input_limit' in b:
            cap=q(b['input_limit'])
            if cap<0:raise ValueError('nonnegative input limit')
            t['status']='CERTIFIED_INPUT_LIMIT' if umax<=cap else 'BOUND_EXCEEDS_LIMIT_NOT_INFEASIBILITY'
        out['tube']=t
    return out

def main():
    try:
        with open(sys.argv[1]) as f:d=json.load(f)
        print(json.dumps(run(d),default=str,indent=2))
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,ArithmeticError) as e:print(json.dumps({'error':str(e)}));sys.exit(2)
if __name__=='__main__':main()
