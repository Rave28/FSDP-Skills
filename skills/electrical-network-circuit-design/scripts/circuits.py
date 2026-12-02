"""Rational-complex RMS phasor nodal analysis and one-port equivalent."""
import sys,json
import sympy as s

def q(x):
    if type(x) not in (str,int):raise ValueError('integer or rational string required')
    return s.Rational(x)
def z(x):
    if isinstance(x,list):
        if len(x)!=2:raise ValueError('complex value requires [real,imag]')
        return q(x[0])+s.I*q(x[1])
    return q(x)
def pair(v):
    a,b=s.expand_complex(v).as_real_imag();return [str(s.simplify(a)),str(s.simplify(b))]
def exact(v):return s.simplify(s.expand_complex(v))

def run(d):
    nodes=d['nodes'];n=len(nodes)
    if not isinstance(nodes,list) or not 2<=n<=12 or any(type(a)!=str or not a for a in nodes) or len(set(nodes))!=n:raise ValueError('2..12 distinct named nodes')
    idx={v:i for i,v in enumerate(nodes)};fixed=d['fixed'];injs=d.get('injections',{})
    if not isinstance(fixed,dict) or not fixed or not set(fixed)<=set(nodes) or not isinstance(injs,dict) or not set(injs)<=set(nodes):raise ValueError('fixed and injection nodes')
    V={idx[k]:z(v) for k,v in fixed.items()};J=s.Matrix([z(injs.get(k,0)) for k in nodes]);Y=s.zeros(n);edges=[]
    omega=q(d.get('omega',0))
    if omega<0:raise ValueError('nonnegative angular frequency')
    if omega==0 and any(s.im(a)!=0 for a in list(V.values())+list(J)):raise ValueError('DC sources must be real')
    if len(d['branches'])>64:raise ValueError('branch limit')
    names=set()
    for e in d['branches']:
        a,b=idx[e['a']],idx[e['b']];name=e['id'];typ=e['type'];v=q(e['value'])
        if a==b or v<=0 or name in names:raise ValueError('distinct endpoints, unique IDs and positive component values required')
        names.add(name)
        if typ=='R':ad=1/v
        elif typ=='C':ad=s.I*omega*v # open at DC
        elif typ=='L' and omega>0:ad=1/(s.I*omega*v)
        else:raise ValueError('ideal DC short inductors unsupported; merge justified nodes first')
        Y[a,a]+=ad;Y[b,b]+=ad;Y[a,b]-=ad;Y[b,a]-=ad;edges.append((name,a,b,ad))
    unknown=[i for i in range(n) if i not in V];known=list(V)
    def solve(inj,fv):
        v=s.zeros(n,1)
        for i in known:v[i]=fv[i]
        if unknown:
            A=Y.extract(unknown,unknown);rhs=inj.extract(unknown,[0])-Y.extract(unknown,known)*v.extract(known,[0])
            if A.det()==0:raise ValueError('singular network: floating/resonant or nonunique; no arbitrary reference regularization')
            t=A.inv()*rhs
            for i,a in enumerate(unknown):v[a]=exact(t[i])
        return v
    v=solve(J,V);tot=Y*v;reactions=tot-J
    branches=[];S=0
    for name,a,b,ad in edges:
        dv=v[a]-v[b];cur=exact(ad*dv);p=exact(dv*s.conjugate(cur));S+=p
        branches.append({'id':name,'current_a_to_b':pair(cur),'complex_power_absorbed':pair(p)})
    supplied=exact(sum(v[i]*s.conjugate(J[i]+(reactions[i] if i in V else 0)) for i in range(n)))
    if exact(S-supplied)!=0 or any(exact(reactions[i])!=0 for i in unknown):raise ArithmeticError('network certificate failed')
    out={'voltage':{k:pair(v[i]) for i,k in enumerate(nodes)},'fixed_source_additional_injection':{nodes[i]:pair(reactions[i]) for i in known},'branches':branches,'complex_power_supplied':pair(supplied),'complex_power_absorbed':pair(S),'power_balance_verified':True}
    if 'port' in d:
        a,b=[idx[k] for k in d['port']]
        if a==b:raise ValueError('distinct port nodes')
        j=s.zeros(n,1);j[a]=1;j[b]=-1;vv=solve(j,{i:0 for i in known});Z=exact(vv[a]-vv[b]);Voc=exact(v[a]-v[b]);R,X=Z.as_real_imag()
        p={'open_circuit_voltage':pair(Voc),'thevenin_impedance':pair(Z)}
        if R>0:
            load=s.conjugate(Z);I=exact(Voc/(Z+load));P=exact(R*I*s.conjugate(I));parts=[{'type':'R','value':str(R)}]
            if X>0:
                if omega<=0:raise ArithmeticError('nonzero DC reactance')
                parts.append({'type':'C','value':str(1/(omega*X))})
            elif X<0:parts.append({'type':'L','value':str(-X/omega)})
            p.update({'conjugate_load':pair(load),'max_average_load_power':str(P),'series_load_at_frequency':parts})
        else:p['matching_status']='NO_POSITIVE_RESISTANCE_MAXIMUM_CERTIFICATE'
        if 'load' in d:
            zl=z(d['load']);rr=s.re(zl)
            if rr<0 or zl==0 or (omega==0 and s.im(zl)!=0):raise ValueError('nonzero passive load impedance required; DC load must be real')
            if exact(Z+zl)==0:raise ValueError('singular loaded port')
            il=exact(Voc/(Z+zl));p['specified_load']={'voltage':pair(zl*il),'current':pair(il),'average_power':str(exact(rr*il*s.conjugate(il)))}
        out['port']=p
    return out

def main():
    try:
        print(json.dumps(run(json.load(open(sys.argv[1]))),indent=2))
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,ArithmeticError) as e:print(json.dumps({'error':str(e)}));sys.exit(2)
if __name__=='__main__':main()
