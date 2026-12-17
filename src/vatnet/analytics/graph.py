from .candidates import partition
from .layout import layout
from ..core import CONFIG,digest,require,check_window

def build_graph(dataset, start, end):
    check_window(start,end)
    key=digest(dict(dataset=dataset['manifest']['dataset_hash'],config=CONFIG,start=start,end=end))
    rows=[r for r in dataset['records'] if start<=r['date']<=end]
    firms=dataset['registry']
    bins={}
    for r in rows:
        pair=r['s'],r['b']
        require(pair[0]!=pair[1] and all(k in firms for k in pair))
        bins.setdefault(pair,[]).append(r)
    edges=[]
    for (s,b),rs in sorted(bins.items()):
        edges.append(dict(s=s,b=b,id='edge_'+digest([key,s,b]),count=len(rs),
                          net=sum(r['net'] for r in rs),ids=sorted(r['id'] for r in rs)))
    lineage=sorted(i for e in edges for i in e['ids'])
    require(lineage==sorted(r['id'] for r in rows) and len(set(lineage))==len(rows))
    net=sum(r['net'] for r in rows)
    require(net==sum(e['net'] for e in edges) and len(rows)==sum(e['count'] for e in edges))
    communities=partition(edges)
    groups=[]
    for i,members in enumerate(communities,1):
        m=set(members)
        incident=[r for r in rows if r['s'] in m or r['b'] in m]
        warnings=sorted(r['id'] for r in incident if r['delta'])
        candidate=len(m)>=CONFIG['min_members'] and len(warnings)>=CONFIG['min_incident_warnings']
        gid=('cand_' if candidate else 'group_')+digest([key,CONFIG['grouping'],members])
        groups.append(dict(number=i,id=gid,members=members,candidate=candidate,warnings=warnings,
                           count=len(incident),net=sum(r['net'] for r in incident)))
    candidates=sorted([g['id'] for g in groups if g['candidate']])
    positions=layout(firms,groups)
    # Move the two highlighted endpoints into separate visible positions in their own
    # community. This is a permutation of display coordinates only.
    for r in rows:
        if not r['delta']: continue
        contained=next((g for g in groups if {r['s'],r['b']}<=set(g['members'])),None)
        if not contained: continue
        cloud=contained['members']
        for i,k in enumerate([r['s'],r['b']]):
            options=[v for v in cloud if not i or v!=r['s']]
            v=max(options,key=lambda j:(positions[j][0]*(2*i-1)+.24*positions[j][2]-.45*abs(positions[j][1]),j))
            positions[k],positions[v]=positions[v],positions[k]
    return dict(key=key,start=start,end=end,rows=rows,edges=edges,net=net,groups=groups,
                candidates=candidates,active=sum(len(g['members']) for g in groups),
                positions=positions,warnings=[r['id'] for r in rows if r['delta']])
