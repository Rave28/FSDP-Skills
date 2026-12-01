from exact_io import *
def run(d):
    parties=d['parties']; guards=d['protected_conditions']; options=d['options'];
    require(isinstance(parties,list) and 2<=len(parties)<=30 and len(set(parties))==len(parties) and all(isinstance(p,str) and p for p in parties),'parties')
    require(isinstance(guards,list) and 1<=len(guards)<=30 and len(set(guards))==len(guards) and all(isinstance(g,str) and g for g in guards),'protected conditions')
    require(isinstance(options,list) and 1<=len(options)<=50,'options'); ids=set(); out=[]
    for o in options:
        i=o['id']; require(isinstance(i,str) and i and i not in ids,'option id');ids.add(i)
        g=o['guards']; r=o['responses']; authority=o['authority']; participation=o['participation'];
        require(isinstance(g,dict) and set(g)==set(guards) and all(v in ('pass','fail','unknown') for v in g.values()),'protected guard coverage')
        require(isinstance(r,dict) and set(r)<=set(parties) and all(v in ('accept_proposal','reject','unknown','withdrawn') for v in r.values()),'response')
        require(isinstance(participation,dict) and set(participation)==set(parties) and all(v in ('voluntary','unknown','withdrawn') for v in participation.values()),'participation')
        require(authority in ('declared_for_pilot','pending','denied'),'authority')
        require(all(isinstance(o[k],str) and o[k].strip() for k in ('proposal','review','exit')),'proposal/review/exit')
        failed=[k for k in guards if g[k]=='fail']; unknown_guards=[k for k in guards if g[k]=='unknown']; withdrawn=[p for p in parties if r.get(p)=='withdrawn' or participation[p]=='withdrawn']; dissent=[p for p in parties if r.get(p)=='reject']; unconfirmed=[p for p in parties if r.get(p)!='accept_proposal' or participation[p]!='voluntary']
        if failed: status='REJECT_PROTECTED_CONDITION'
        elif dissent or withdrawn: status='NO_UNANIMOUS_ASSENT'
        elif authority=='denied': status='AUTHORITY_DENIED'
        elif unknown_guards or unconfirmed: status='UNRESOLVED'
        elif authority=='pending': status='EXPRESSED_ACCEPTABILITY_AUTHORITY_PENDING'
        else: status='PROVISIONALLY_ELIGIBLE_IN_DECLARED_MODEL'
        out.append({'id':i,'status':status,'failed_guards':failed,'unknown_guards':unknown_guards,'dissent':dissent,'withdrawn':withdrawn,'unconfirmed_participation_or_response':unconfirmed,'authority':authority,'proposal':o['proposal'],'review':o['review'],'exit':o['exit']})
    return {'options':out,'scope':'Supplied statements and guard values only; no inferred consent, legal ruling, actual agreement or authorization.'}
if __name__=='__main__':cli(run)
