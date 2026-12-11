"""Optional source-selection projection for a reviewed R2 reference catalogue.

Consume the existing verified bundle reader and prompt library; do not read
archives, run research code, infer scientific adequacy, or grant authority here.
The packet pin and the catalogue contents must be admitted by the caller.
"""
import hashlib
from cognitive_workspace import digest, need, pin, is_text


def _ids(values):
    need(isinstance(values,list) and all(map(is_text,values)) and len(set(values))==len(values),
         'distinct explicit identifiers')
    return set(values)


def _index(obj,key):
    need(isinstance(obj,dict) and isinstance(obj.get(key),list) and len(obj[key])<=4096,
         'bounded reviewed index')
    out={}
    for row in obj[key]:
        need(isinstance(row,dict) and is_text(row.get('id')) and row['id'] not in out,
             'unique record identity')
        out[row['id']]=row
    return out


def _ref(ref):
    need(isinstance(ref,dict) and set(ref)=={'locator','sha256','bytes'} and
         is_text(ref['locator']) and pin(ref['sha256']) and type(ref['bytes']) is int and ref['bytes']>=0,
         'exact source reference')
    # No normalization of distinct provenance locators. The actual archive
    # reader, not this projection, owns path validation and byte admission.
    return dict(ref)


def preview(packet_sha256, route_index, knowledge_index, routes, selected, include_related=False):
    """Keep selection history, activate only records offered by current routes.

    Group identical exact locators once; equal bytes at other locators are not
    identical logical sources. Primary/related records are navigation handles,
    never a claim that the returned files suffice for the domain task.
    """
    need(pin(packet_sha256) and type(include_related) is bool,'source pin or related flag')
    r,k=_index(route_index,'routes'),_index(knowledge_index,'records')
    rr,ss=_ids(routes),_ids(selected)
    need(rr<=set(r) and ss<=set(k),'unknown route or record')
    allowed=set()
    for i in rr:
        q=_ids(r[i].get('record_ids'));need(q<=set(k),'unresolved route record')
        allowed.update(q)
    active=ss&allowed; outside=ss-active
    grouped={}; logical=0; logical_bytes=0
    for i in sorted(active):
        row=k[i]; related=row.get('related',[])
        need(isinstance(related,list),'related source list')
        refs=[row.get('primary')]+(related if include_related else [])
        for ref in refs:
            p=_ref(ref);loc=p['locator'];logical+=1;logical_bytes+=p['bytes']
            if loc in grouped:
                need(all(grouped[loc][key]==p[key] for key in p),'conflicting source pins')
            else:grouped[loc]={**p,'record_ids':[]}
            if i not in grouped[loc]['record_ids']:grouped[loc]['record_ids'].append(i)
    sources=[grouped[i] for i in sorted(grouped)]
    body={'schema':1,'packet_sha256':packet_sha256,'routes':sorted(rr),
          'retained_selection':sorted(ss),'active_records':sorted(active),'outside_records':sorted(outside),
          'include_related':include_related,'logical_refs':logical,'logical_payload_bytes':logical_bytes,
          'selected_payload_bytes':sum(x['bytes'] for x in sources),'sources':sources,
          'route_and_record_pin':digest({'routes':[r[i] for i in sorted(rr)],'active':[k[i] for i in sorted(active)]}),
          'effect':'PREVIEW_ONLY','sufficiency':'NOT_ESTABLISHED','authority_granted':False}
    return {**body,'view_sha256':digest(body)}


def consume(expected,packet_sha256,route_index,knowledge_index,routes,selected,include_related,resolve):
    """Check the independently current selection before any read-only resolver call.

    Resolver must already be admitted by the caller (e.g. R2 verified resolver).
    The returned verified bytes are local evidence, not permission or scientific
    validity. Partial verified reads survive only as explicitly retained bytes.
    """
    base={'authority_granted':False,'scientific_admission':False,'external_effects':'NONE_BY_ADAPTER'}
    try:
        fresh=preview(packet_sha256,route_index,knowledge_index,routes,selected,include_related)
    except (ValueError,KeyError,TypeError,AttributeError,OverflowError) as e:
        return dict(base,status='HOLD_INVALID_SELECTION',detail=str(e))
    if fresh!=expected:return dict(base,status='HOLD_STALE_VIEW')
    if not fresh['sources']:return dict(base,status='NO_SELECTION')
    payloads={}
    for item in fresh['sources']:
        loc=item['locator']
        try:data=resolve(loc)
        except (OSError,ValueError,KeyError,TypeError,RuntimeError) as e:
            return dict(base,status='HOLD_SOURCE_UNAVAILABLE',locator=loc,detail=str(e),retained_payloads=payloads)
        if not isinstance(data,bytes) or len(data)!=item['bytes'] or hashlib.sha256(data).hexdigest()!=item['sha256']:
            return dict(base,status='HOLD_SOURCE_PIN',locator=loc,retained_payloads=payloads)
        payloads[loc]=data
    return dict(base,status='LOCAL_BYTES_CHECKED',payloads=payloads,view_sha256=fresh['view_sha256'])
