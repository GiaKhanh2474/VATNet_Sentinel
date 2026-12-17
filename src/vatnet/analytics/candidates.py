"""Count-weighted multilevel modularity optimization, independent Python implementation."""
from collections import defaultdict
from random import Random
from ..core import CONFIG,digest,require

def partition(edges):
    # Symmetric adjacency. Each loop contributes twice to its diagonal degree.
    weights=defaultdict(int)
    nodes=sorted({i for e in edges for i in (e['s'],e['b'])})
    if not nodes: return []
    idx={k:i for i,k in enumerate(nodes)}
    for edge in edges:
        a,b=sorted((idx[edge['s']],idx[edge['b']]))
        weights[a,b]+=edge['count']
    members=[[k] for k in nodes]
    rng=Random(CONFIG['seed'])
    while True:
        size=len(members)
        adj=[{} for _ in members]
        for (a,b),w in sorted(weights.items()):
            adj[a][b]=adj[a].get(b,0)+w
            adj[b][a]=adj[b].get(a,0)+w
        degrees=[sum(a.values()) for a in adj]
        total=sum(degrees)
        order=list(range(size)); rng.shuffle(order)
        assignment=list(range(size)); volume=list(degrees); improvement=0
        for _ in range(300):
            moved=False
            for v in order:
                scores=defaultdict(int)
                for other,w in adj[v].items():
                    if other!=v: scores[assignment[other]]+=w
                old=assignment[v]; k=degrees[v]
                volume[old]-=k
                # Compare exact scaled modularity gains at unit resolution.
                initial=scores[old]*total-volume[old]*k
                best=initial; chosen=old
                for c,w in scores.items():
                    score=w*total-volume[c]*k
                    if score>best: chosen=c; best=score
                assignment[v]=chosen
                volume[chosen]+=k
                if chosen!=old: improvement+=best-initial; moved=True
            if not moved: break
        else: raise ValueError("Partition iteration limit")
        communities=sorted(set(assignment))
        if len(communities)==size: break
        rename={v:i for i,v in enumerate(communities)}
        ids=[rename[v] for v in assignment]
        joined=[[] for _ in communities]
        for i,j in enumerate(ids): joined[j].extend(members[i])
        members=joined
        if 2*improvement*10000000<=total*total: break
        reduced=defaultdict(int)
        for (a,b),w in weights.items():
            reduced[tuple(sorted((ids[a],ids[b])))]+=w
        weights=reduced
    require(sorted(k for m in members for k in m)==nodes)
    return sorted(sorted(m) for m in members)

def summarize_group(graph,group):
    members=set(group['members'])
    relevant=[r for r in graph['rows'] if r['s'] in members or r['b'] in members]
    edges=[e for e in graph['edges'] if e['s'] in members or e['b'] in members]
    def category(r):
        return 'inbound' if r['s'] not in members else ('outbound' if r['b'] not in members else 'internal')
    parts={}
    for key in ('internal','inbound','outbound'):
        rows=[r for r in relevant if category(r)==key]
        parts[key]=dict(count=len(rows),net=sum(r['net'] for r in rows),
                        edges=sum(category(e)==key for e in edges),warnings=sum(bool(r['delta']) for r in rows))
    require(sum(p['count'] for p in parts.values())==len(relevant)==group['count'])
    require(sum(p['net'] for p in parts.values())==group['net'])
    require(sorted(r['id'] for r in relevant if r['delta'])==group['warnings'])
    n=len(members); den=n*(n-1)
    density=((parts['internal']['edges']*2000000+den)//(2*den)) if den else None
    return dict(group=group,parts=parts,density_ppm=density,records=sorted(r['id'] for r in relevant))
