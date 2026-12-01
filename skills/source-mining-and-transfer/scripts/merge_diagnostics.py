"""Shared structural diagnostics; no assertion of statistical independence."""
from collections import defaultdict

def diagnose(edges):
    groups=defaultdict(list);counts=defaultdict(int)
    for e in edges:
        c,n,p=e['consumer'],e['provider'],e['property']
        groups[c,n].append(e);counts[c,n,p]+=1
    merges=[]
    for (c,n),rows in sorted(groups.items()):
        old=sorted({e['old_provider'] for e in rows})
        if len(old)>1:merges.append(dict(consumer=c,provider=n,original_providers=old,properties=sorted({e['property'] for e in rows})))
    coalesced=[dict(consumer=c,provider=n,property=p,occurrences=k) for (c,n,p),k in sorted(counts.items()) if k>1]
    return {'provider_merges':merges,'coalesced_edges':coalesced}


def evidence_dependencies(edges, nodes, reached):
    """Describe sharing in the declared effective target closure, not independence.

    Different evidence_unit labels are not a certificate of independence.
    Keep source-document sharing separate from evidence-generating-unit sharing.
    """
    providers=defaultdict(list)
    for e in edges:
        providers[e['provider']].append(e)
    shared=[]
    for provider,rows in sorted(providers.items()):
        cp=sorted({(e['consumer'],e['property']) for e in rows})
        if len(cp)>1:
            shared.append(dict(provider=provider,consumer_properties=[dict(consumer=c,property=k) for c,k in cp],original_providers=sorted({e['old_provider'] for e in rows})))
    units=defaultdict(list);sources=defaultdict(list);unknown=[]
    for i in sorted(reached):
        s=nodes[i]['source'];u=s['evidence_unit']
        if u is not None:units[u].append(i)
        if u is None or s['access'] in ('unknown','hypothesis'):unknown.append(i)
        sources[s['id'],s['revision']].append(i)
    return dict(shared_providers=shared,
                shared_evidence_units={u:v for u,v in sorted(units.items()) if len(v)>1},
                shared_source_revisions=[dict(source=i,revision=r,nodes=v) for (i,r),v in sorted(sources.items()) if len(v)>1],
                unknown_evidence_nodes=unknown,independence='NOT_ESTABLISHED')


def evidence_issues(diag):
    return [issue for key,issue in [('shared_providers','SHARED_PROVIDER_REVIEW'),('shared_evidence_units','SHARED_EVIDENCE_UNIT_REVIEW'),('shared_source_revisions','SHARED_SOURCE_REVISION_REVIEW')] if diag[key]]
