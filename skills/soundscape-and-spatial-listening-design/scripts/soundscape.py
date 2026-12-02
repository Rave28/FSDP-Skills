"""Original stereo cue scenes; exact declared amplitude proxies, not hearing or acoustics certification."""
from wave019_io import *
from itertools import product
from math import prod,sin,pi
import wave,struct

def prepare(d):
    H=integer(d['ticks'],1,300);ms=integer(d['tick_ms'],20,1000);need(H*ms<=60000,'preview at most 60 seconds')
    cues=distinct(d['cues'],lo=1,hi=8);listeners=distinct(d['listeners'],lo=1,hi=8);peak=q(d['peak_limit']);ratio=q(d['minimum_ratio']);need(0<peak<=1 and ratio>0,'limits')
    C={};L={}
    for i,c in cues.items():
        duration=integer(c['duration'],1,H);freq=integer(c['frequency_hz'],100,1800);amp=q(c['amplitude']);need(0<amp<=1,'amplitude')
        options=[];pref=integer(c['preferred_start'],0,H-duration)
        for o in items(c['options'],1,16):
            start=integer(o['start'],0,H-duration);left,right=map(q,items(o['gains'],2,2));need(0<=left<=1 and 0<=right<=1 and left+right>0,'channel gains');options.append((start,left,right))
        need(len(set(options))==len(options),'duplicate cue options')
        C[i]={'duration':duration,'freq':freq,'amplitude':amp,'options':options,'protected':boolean(c['protected']),'caption':text(c['caption']),'preferred':pref}
    need(any(c['protected'] for c in C.values()),'at least one protected cue')
    for i,l in listeners.items():
        a,b=map(q,items(l['mix'],2,2));need(a>=0 and b>=0 and a+b==1,'nonnegative normalized receiver mix');L[i]=(a,b)
    need(prod(len(c['options']) for c in C.values())<=200000,'too many combinations')
    need(prod(len(c["options"]) for c in C.values())*H*len(C)*len(L)<=2000000,"declared enumeration workload exceeds cap")
    return H,ms,C,L,peak,ratio

def evaluate(H,C,L,peak,ratio,assignment):
    peaks=[Fraction(0),Fraction(0)];worst=None;violations=[]
    for t in range(H):
        active={i:(C[i]['amplitude']*l,C[i]['amplitude']*r) for i,(s,l,r) in assignment.items() if s<=t<s+C[i]['duration']}
        for k in (0,1):
            level=sum((a[k] for a in active.values()),Fraction(0));peaks[k]=max(peaks[k],level)
            if level>peak:violations.append({'tick':t,'type':'DIGITAL_PEAK_BOUND','channel':k,'bound':level})
        for i,a in active.items():
            if not C[i]['protected']:continue
            for name,(l,r) in L.items():
                signal=l*a[0]+r*a[1];interference=sum((l*b[0]+r*b[1] for j,b in active.items() if j!=i),Fraction(0))
                if interference:
                    v=signal/interference;worst=v if worst is None else min(worst,v)
                if signal<=0 or signal<ratio*interference:
                    violations.append({'tick':t,'type':'CUE_PROXY','cue':i,'receiver':name,'signal':signal,'interference':interference})
    return {'feasible':not violations,'peak_bounds':peaks,'worst_finite_nominal_ratio':worst,'violation_count':len(violations),'first_violation':violations[0] if violations else None}

def solve(d):
    H,ms,C,L,peak,ratio=prepare(d);ids=list(C);best=None;total=0;feasible=0;first=None
    for opts in product(*(C[i]['options'] for i in ids)):
        total+=1;ass=dict(zip(ids,opts));ev=evaluate(H,C,L,peak,ratio,ass)
        if first is None:first={'assignment':ass,'audit':ev}
        if not ev['feasible']:continue
        feasible+=1;shift=sum(abs(ass[i][0]-C[i]['preferred']) for i in ids)
        if best is None or shift<best['total_tick_shift']:
            best={'total_tick_shift':shift,'assignment':ass,'audit':ev,'cue_sheet':[{'id':i,'start_ms':ass[i][0]*ms,'end_ms':(ass[i][0]+C[i]['duration'])*ms,'caption':C[i]['caption']} for i in sorted(ids,key=lambda i:(ass[i][0],i))]}
    return {'status':'FEASIBLE_OFFERED_SCENE' if best else 'NO_FEASIBLE_OFFERED_SCENE','tested':total,'feasible_count':feasible,'first_offered':first,'selected':best,'scope':'Nominal receiver mixing and rectangular amplitude upper-bound model. Ratio is not intelligibility, masking, SPL or safe listening evidence.'}

def render(d,assignment,path):
    H,ms,C,L,peak,ratio=prepare(d);assignment=mapping(jsonable(assignment));need(set(assignment)==set(C),'assignment cue identities');ass={i:tuple([integer(o[0],0,H-C[i]['duration']),q(o[1]),q(o[2])]) for i,o in assignment.items() if len(items(o,3,3))==3};need(all(ass[i] in C[i]['options'] for i in C),'unoffered assignment')
    # Only render arrangements under digital peak budget; failed cue-ratio comparison is permitted.
    ev=evaluate(H,C,L,peak,ratio,ass);need(max(ev['peak_bounds'])<=peak,'digital peak limit')
    rate=16000;unit=ms*rate//1000;frames=H*unit;need(frames<=960000,'too many frames');buf=bytearray();max_sample=0
    for f in range(frames):
        vals=[0.,0.]
        for i,(s,l,r) in ass.items():
            j=f-s*unit;length=C[i]['duration']*unit
            if 0<=j<length:
                fade=max(1,min(160,length//4));env=min(1.,j/fade,(length-1-j)/fade);v=float(C[i]['amplitude'])*env*sin(2*pi*C[i]['freq']*j/rate)
                vals[0]+=float(l)*v;vals[1]+=float(r)*v
        pcm=[round(32767*v) for v in vals];need(all(abs(v)<=32767 for v in pcm),'PCM clipping');max_sample=max(max_sample,*map(abs,pcm));buf.extend(struct.pack('<hh',*pcm))
    with wave.open(str(path),'wb') as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(rate);f.writeframes(buf)
    return {'frames':frames,'sample_rate':rate,'channels':2,'maximum_absolute_pcm':max_sample,'audibility_or_listener_test':'NOT_PERFORMED'}

if __name__=='__main__':cli(solve)
