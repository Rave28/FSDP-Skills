"""Conservative catalog/interpretation projection under explicit preview scopes."""
from input_util import *
from functools import lru_cache

KINDS={'object','specimen','document','digitization','reconstruction','model_output','derived_record'}
SCOPES={'preview_metadata','preview_media'}

def solve(d):
    need(d['mode']=='exhibit_preview','unknown mode')
    context=d['context'];need(context in ('synthetic','supplied_catalog'),'unknown context')
    R=distinct(d['records'],lo=1,hi=300);parents={};rights={}
    for k,r in R.items():
        need(r['kind'] in KINDS,'unknown record kind');text(r['title']);text(r['locator'])
        parents[k]=unique_text(r['parents'],0,64);need(set(parents[k])<=set(R),'unknown parent')
        rights[k]=set(unique_text(r['preview_scopes'],0,2));need(rights[k]<=SCOPES,'unknown scope')
    visiting=set()
    @lru_cache(None)
    def lineage(k):
        need(k not in visiting,'cyclic lineage');visiting.add(k);out={k}
        for p in parents[k]:out|=lineage(p)
        visiting.remove(k);return out
    for k in R:lineage(k)
    def permitted(k,scope):return all(scope in rights[p] for p in lineage(k))
    A={}
    for aid,a in distinct(d['assertions'],lo=0,hi=1000).items():
        subj=text(a['subject']);src=text(a['source']);need(subj in R and src in R,'unknown assertion identity');field=text(a['field']);value=text(a['value']);kind=a['kind'];need(kind in ('observed','reported','hypothesis'),'invalid assertion class')
        A.setdefault((subj,field),[]).append((aid,src,value,kind))
    labels=[];review=[]
    for e in items(d['exhibit'],1,300):
        k=text(e['record']);need(k in R,'unknown exhibit object');fields=unique_text(e['fields'],0,64)
        if not permitted(k,'preview_metadata'):
            review.append({'record':k,'status':'HOLD_METADATA_SCOPE'});continue
        lines=[]
        for field in fields:
            allrows=A.get((k,field),[]);visible=[r for r in allrows if permitted(r[1],'preview_metadata')]
            claims=[r for r in allrows if r[3]!='hypothesis'];allvalues={r[2] for r in claims}
            visible_claims=[r for r in visible if r[3]!='hypothesis'];visible_values=sorted({r[2] for r in visible_claims})
            if len(visible_values)>1:
                state='DISPUTED';body='Conflicting display-eligible records: '+' / '.join(visible_values)+'. Attribution unresolved.'
            elif visible_values:
                state='RECORDED';body='Display-eligible source records '+visible_values[0]+'. Attribution is not resolved by this preview.'
            elif visible:
                state='HYPOTHESIS_ONLY';body='Possible interpretation: '+' / '.join(sorted({r[2] for r in visible})) +'. Not established.'
            else:state='NOT_ESTABLISHED';body='Not established in the admitted display record.'
            # Source IDs only in internal review. Display source locators only from visible records actually expressed.
            expressed=visible_claims if state in ('DISPUTED','RECORDED') else (visible if state=='HYPOTHESIS_ONLY' else [])
            lines.append({'field':field,'status':state,'text':body,'source_locators':sorted({R[r[1]]['locator'] for r in expressed})})
            review.append({'record':k,'field':field,'assertions_total':len(allrows),'display_eligible_assertions':len(visible),'status':state,'internal_conflicting_record_values':len(allvalues)>1})
        media=e.get('media');display=None
        if media is not None:
            need(media in R and k in lineage(media),'media unrelated to object')
            if permitted(media,'preview_media') and permitted(media,'preview_metadata'):
                kind=R[media]['kind'];display={'record':media,'kind':kind,'locator':R[media]['locator'],'label':{'reconstruction':'Reconstruction, not original object','model_output':'Model output, not measured evidence','digitization':'Digital representation, not original object','derived_record':'Derived record'}.get(kind,'Declared collection item')}
            else:review.append({'record':k,'status':'HOLD_MEDIA_SCOPE','media':media})
        category={'reconstruction':'Reconstruction','model_output':'Model output','digitization':'Digital representation','derived_record':'Derived record'}.get(R[k]['kind'],R[k]['kind'].capitalize())
        labels.append({'record':k,'title':R[k]['title'],'category':category,'fields':lines,'media':display})
    return {'status':'DECLARED_PREVIEW_CONSTRUCTED','context':context,'display_preview':labels,'internal_review':review,'records_kept_distinct':len(R),'scope':'Supplied catalog graph and conservative inherited preview scopes; not authentication, legal title, actual public release or community consent verification.'}

if __name__=='__main__':cli(solve)
