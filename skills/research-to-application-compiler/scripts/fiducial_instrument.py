"""Same-capture affine optical length comparator; exact conditional interval and version guard.
Reconstructed from reader-exposed v1.3 helper and its input contract.
"""
from wave019_io import *
from itertools import product

def _solve_exact_reference(d):
    version=text(d['configuration']);capture=text(d['capture']);L=q(d['reference_length']);need(L>0,'positive reference length')
    lo,hi=interval(d['target_band']);need(0<=lo<=hi<=L,'target in reference interval')
    rows=distinct(d['readings'],lo=3,hi=3);need(set(rows)=={'zero','reference','target'},'three required readings')
    bounds=[];nom=[];mismatch=[]
    for k in ('zero','reference','target'):
        row=rows[k];v=q(row['value']);err=q(row['error_radius']);need(err>=0,'nonnegative error radius');bounds.append((v-err,v+err));nom.append(v)
        if text(row['configuration'])!=version or text(row['capture'])!=capture:mismatch.append(k)
    base={'configuration':version,'capture':capture,'reference_length':L,'unit':text(d['unit']),'target_band':[lo,hi],'scope':'Exact conditional same-capture common affine gain and offset model with positive gain, exact reference length, independent rectangular residual errors and target bracketed by references; not actual calibration or field accuracy.'}
    if mismatch:return {**base,'status':'RECALIBRATE_REQUIRED','mismatched_readings':mismatch}
    den_min=bounds[1][0]-bounds[0][1]
    if den_min<=0:return {**base,'status':'UNRESOLVED_DENOMINATOR','minimum_span':den_min}
    verts=[]
    for a,b,c in product(*bounds):verts.append((L*(c-a)/(b-a),(a,b,c)))
    vmin,vmax=min(verts),max(verts);lower=max(Fraction(0),vmin[0]);upper=min(L,vmax[0])
    if lower>upper:return {**base,'status':'INCOMPATIBLE_BRACKET_MODEL','unrestricted_interval':[vmin[0],vmax[0]]}
    status='WITHIN_CONDITIONAL_BAND' if lo<=lower<=upper<=hi else ('OUTSIDE_CONDITIONAL_BAND' if upper<lo or lower>hi else 'UNRESOLVED_BAND')
    return {**base,'status':status,'interval':[lower,upper],'minimum_span':den_min,'nominal_estimate':L*(nom[2]-nom[0])/(nom[1]-nom[0]),'unrestricted_extrema':[{'value':v,'corrected_readings':r} for v,r in (vmin,vmax)],'operational_obligations':['verify same imaging plane and affine relation','validate reference length and residual error bounds','re-establish calibration after moving or replacing the reference module','use an independent check artifact before real acceptance']}
def solve(d):
    """Preserve the exact-length contract; opt into a revision-bound interval."""
    if not ({'expected_calibration_id','reference_calibration'} & d.keys()):
        return _solve_exact_reference(d)
    need({'expected_calibration_id','reference_calibration'}<=d.keys(),'both calibration fields are required')
    cal=mapping(d['reference_calibration'])
    need(set(cal)=={'id','configuration','unit','length_bounds'},'invalid calibration fields')
    expected=text(d['expected_calibration_id']);cid=text(cal['id']);version=text(d['configuration']);unit=text(d['unit'])
    length=q(d['reference_length']);lmin,lmax=interval(cal['length_bounds']);need(0<lmin<=length<=lmax,'positive reference interval must contain the nominal reference length')
    lo,hi=interval(d['target_band']);need(0<=lo<=hi<=lmax,'target band within maximum reference length')
    base={'configuration':version,'capture':text(d['capture']),'unit':unit,'reference_length':length,'reference_length_bounds':[lmin,lmax],'expected_calibration_id':expected,'calibration_id':cid,'target_band':[lo,hi],'scope':'Exact conditional same-capture affine ratio model with independent positive reference-length interval and rectangular residuals, bracketed target; IDs and bounds are declared evidence, not authenticated calibration or measured accuracy.'}
    mismatch=[name for name,a,b in [('id',cid,expected),('configuration',text(cal['configuration']),version),('unit',text(cal['unit']),unit)] if a!=b]
    if mismatch:return {**base,'status':'RECALIBRATE_REQUIRED','mismatched_calibration_fields':mismatch}
    # Solve in dimensionless ratio space first, preserving the shared zero error.
    # The physical bracket is x/L in [0,1], not merely x in [0,Lmax].
    ratio=_solve_exact_reference({**d,'reference_length':1,'target_band':[0,1],'unit':'dimensionless ratio'})
    if ratio['status'] in ('RECALIBRATE_REQUIRED','UNRESOLVED_DENOMINATOR','INCOMPATIBLE_BRACKET_MODEL'):
        diagnostics={k:ratio[k] for k in ('mismatched_readings','minimum_span') if k in ratio}
        if 'unrestricted_interval' in ratio:diagnostics['unrestricted_ratio_interval']=ratio['unrestricted_interval']
        return {**base,'status':ratio['status'],**diagnostics}
    rmin,rmax=ratio['interval'];lower=lmin*rmin;upper=lmax*rmax
    status='WITHIN_CONDITIONAL_BAND' if lo<=lower<=upper<=hi else ('OUTSIDE_CONDITIONAL_BAND' if upper<lo or lower>hi else 'UNRESOLVED_BAND')
    return {**base,'status':status,'ratio_interval':[rmin,rmax],'interval':[lower,upper],'minimum_span':ratio['minimum_span'],'nominal_estimate':length*ratio['nominal_estimate'],'unrestricted_ratio_extrema':ratio['unrestricted_extrema'],'length_interval_endpoint_factors':[{'reference_length':lmin,'ratio':rmin},{'reference_length':lmax,'ratio':rmax}],'operational_obligations':ratio['operational_obligations']+['verify the active calibration identity, length bound, common unit and independence from residuals; rederive if linked']}

if __name__=='__main__':cli(solve)
