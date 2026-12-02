"""Exact surviving meridional ray domain for the declared centered optics model."""
from fractions import Fraction as F
from exact_io import q, vec, cli
import optics


def dot(row, point):
    return sum(a*b for a,b in zip(row,point))


def unique(points):
    return list(dict.fromkeys(points))


def clip(poly, row, limit):
    """Closed half-plane clipping, also valid for a point or segment."""
    if not poly:
        return []
    out = []
    for a,b in zip(poly,poly[1:]+poly[:1]):
        da,db = dot(row,a)-limit,dot(row,b)-limit
        if da <= 0:
            out.append(a)
        if (da < 0 < db) or (db < 0 < da):
            t = da/(da-db)
            out.append(tuple(x+t*(y-x) for x,y in zip(a,b)))
    return unique(out)


def area(poly):
    return abs(sum((a[0]*b[1]-a[1]*b[0] for a,b in
                    zip(poly,poly[1:]+poly[:1])),F(0)))/2


def projection(poly,row):
    lo=min(poly,key=lambda p:dot(row,p));hi=max(poly,key=lambda p:dot(row,p))
    return {'range':[dot(row,lo),dot(row,hi)],'input_witnesses':[list(lo),list(hi)]}


def run(d):
    original=optics.run(d)  # Retain the original strict input contract.
    if d['mode']=='relay':
        chain=original['chain'];elements=original['elements'];n=F(1)
    else:
        chain=original;elements=d['elements'];n=q(d.get('input_index',1))
    Y,U=vec(d['ray_box'],2,True)
    poly=unique([(-Y,-U),(Y,-U),(Y,U),(-Y,U)])
    angle_rows=[(F(0),1/n)]
    for e,p in zip(elements,chain['planes']):
        if e['kind']=='interface':
            n=q(e['out_index'])
        angle_rows.append(tuple(v/n for v in p['matrix'][1]))
        if 'half_aperture' in p:
            row=p['matrix'][0];ap=p['half_aperture']
            poly=clip(clip(poly,row,ap),[-v for v in row],ap)
    # All centered nonnegative apertures and boxes contain the origin.
    assert poly
    a=area(poly);box_area=4*Y*U
    dimension=2 if a>0 else (1 if len(poly)>1 else 0)
    M=chain['matrix'];angle_limit=q(d.get('angle_limit','1/10'))
    max_angle=max(abs(dot(row,p)) for row in angle_rows for p in poly)
    return {'status':'EXACT_APERTURE_RAY_SUPPORT','matrix':M,
            'input_polygon':[list(p) for p in poly],'dimension':dimension,
            'input_area':a,'input_box_area':box_area,
            'geometric_area_fraction':a/box_area if box_area else None,
            'all_declared_stops_pass':chain['all_declared_stops_pass'],
            'output_height':projection(poly,M[0]),
            'output_reduced_angle':projection(poly,M[1]),
            'output_physical_angle':projection(poly,[v/n for v in M[1]]),
            'max_abs_physical_angle_among_admitted':max_angle,
            'all_aperture_admitted_rays_within_declared_angle_limit':max_angle<=angle_limit,
            'scope':'Declared geometric ray support only; not transmitted energy, diffraction or measured detector response.'}


if __name__=='__main__':
    cli(run)
