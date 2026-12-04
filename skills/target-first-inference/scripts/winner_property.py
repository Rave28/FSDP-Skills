"""Conditional possible-winner envelope for admitted score intervals.
Caller must establish nonempty joint set, sound bounds, stable identity and
property map. Exactness additionally requires attained extrema and Cartesian
independent candidate completions. This helper does not verify those premises.
"""
def possible_winner_property(bounds,properties,*,independent,attained,nonempty):
    if any(type(x) is not bool for x in (independent,attained,nonempty)) or not nonempty:raise ValueError('nonempty compatible set must be established independently')
    if not isinstance(bounds,dict) or not bounds or not isinstance(properties,dict) or set(bounds)!=set(properties):raise ValueError('complete candidate and property maps required')
    for p,b in bounds.items():
        if not isinstance(p,str) or not p or not isinstance(b,(list,tuple)) or len(b)!=2 or any(type(x) is not int for x in b) or b[0]>b[1] or not isinstance(properties[p],str) or not properties[p]:raise ValueError('invalid integer interval, ID or property')
    upper_key=min((v[1],p) for p,v in bounds.items())
    ids=sorted(p for p,v in bounds.items() if (v[0],p)<=upper_key)
    labels=sorted({properties[p] for p in ids})
    return {'status':'EXACT_POSSIBLE_SET' if independent and attained else 'OUTER_COVER','possible_winners':ids,'possible_properties':labels,'identified_property':labels[0] if len(labels)==1 else None,'upper_key':upper_key}
