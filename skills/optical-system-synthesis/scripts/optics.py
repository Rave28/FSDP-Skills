"""Exact centered first-order reduced-angle optics, no wave or device certification."""
from fractions import Fraction as F
from exact_io import q, arr, vec, keys, integer, obj, cli


def mul(a,b): return [[sum(a[i][k]*b[k][j] for k in range(2)) for j in range(2)] for i in range(2)]

def run_chain(d):
    keys(d,['mode','elements','ray_box'],['input_index','output_ray','angle_limit'])
    elements=arr(d['elements']);integer(len(elements),1,64)
    box=vec(d['ray_box'],2,True); n=q(d.get('input_index',1)); angle_limit=q(d.get('angle_limit','1/10'))
    if n<=0 or angle_limit<=0: raise ValueError('positive refractive index and angle limit required')
    M=[[F(1),F(0)],[F(0),F(1)]]; planes=[]; feasible=True; paraxial=box[1]/n<=angle_limit
    def bounds(row): return abs(row[0])*box[0]+abs(row[1])*box[1]
    def corner(row): return [(1 if v>=0 else -1)*b for v,b in zip(row,box)]
    for i,e in enumerate(elements):
        kind=obj(e).get('kind')
        if kind=='drift':
            keys(e,['kind','length'],['aperture']); l=q(e['length'])
            if l<0: raise ValueError('negative physical propagation distance')
            T=[[F(1),l/n],[F(0),F(1)]]
        elif kind=='lens':
            keys(e,['kind','power'],['aperture']); T=[[F(1),F(0)],[-q(e['power']),F(1)]]
        elif kind=='interface':
            keys(e,['kind','out_index','curvature'],['aperture']); n2=q(e['out_index'])
            if n2<=0: raise ValueError('positive index required')
            T=[[F(1),F(0)],[-(n2-n)*q(e['curvature']),F(1)]]; n=n2
        elif kind=='stop':
            keys(e,['kind','aperture']);T=[[F(1),F(0)],[F(0),F(1)]]
        else: raise ValueError('unsupported element')
        M=mul(T,M); a,b=M[0];c,dd=M[1];assert a*dd-b*c==1
        h=bounds(M[0]); ang=bounds(M[1])/n; paraxial=paraxial and ang<=angle_limit
        p={'index':i,'kind':kind,'matrix':M,'max_abs_height':h,'max_abs_physical_angle':ang,'height_witness':corner(M[0]),'angle_witness':corner(M[1])}
        if 'aperture' in e:
            ap=q(e['aperture'])
            if ap<0: raise ValueError('nonnegative half-aperture required')
            p.update({'half_aperture':ap,'passes_all_input_rays':h<=ap}); feasible=feasible and h<=ap
        planes.append(p)
    a,b=M[0];c,dd=M[1];t=-n*b/dd if dd!=0 else None
    r={'status':'EXACT_FIRST_ORDER','matrix':M,'determinant':a*dd-b*c,'is_imaging_plane':b==0,'magnification':a if b==0 else None,'ray_fourier_plane':a==0,'is_afocal':c==0,'additional_signed_image_distance':t,'real_downstream_image':t is not None and t>=0,'all_declared_stops_pass':feasible,'all_rays_within_declared_angle_limit':paraxial,'planes':planes,'output_index':n}
    if 'output_ray' in d:
        ray=vec(d['output_ray'],2); r['mapped_ray']=[sum(v*x for v,x in zip(row,ray)) for row in M]
        r['ray_in_declared_box']=all(abs(x)<=b for x,b in zip(ray,box))
    return r


def relay(d):
    keys(d,['mode','length','magnification','ray_box'],['lens_apertures','angle_limit'])
    length=q(d['length']); m=q(d['magnification'])
    if length<=0 or m>=0: raise ValueError('positive length and negative magnification for two positive lenses')
    f1=length/(2*(1-m));f2=-m*f1
    aps=vec(d.get('lens_apertures',[1000,1000]),2,True) if 'lens_apertures' in d else None
    l1={'kind':'lens','power':str(1/f1)};l2={'kind':'lens','power':str(1/f2)}
    if aps is not None: l1['aperture']=str(aps[0]);l2['aperture']=str(aps[1])
    elems=[{'kind':'drift','length':str(f1)},l1,{'kind':'drift','length':str(f1+f2)},l2,{'kind':'drift','length':str(f2)}]
    chain=run_chain({'mode':'chain','elements':elems,'ray_box':d['ray_box'],'angle_limit':d.get('angle_limit','1/10')})
    assert chain['matrix']==[[m,0],[0,1/m]] and 2*(f1+f2)==length
    return {'status':'EXACT_4F_RELAY','focal_lengths':[f1,f2],'elements':elems,'required_lens_half_apertures':[chain['planes'][1]['max_abs_height'],chain['planes'][3]['max_abs_height']],'chain':chain,'unique_in_declared_relay_family':True}


def run(d):
    if d.get('mode')=='chain': return run_chain(d)
    if d.get('mode')=='relay': return relay(d)
    raise ValueError('unknown mode')

if __name__=='__main__': cli(run)
