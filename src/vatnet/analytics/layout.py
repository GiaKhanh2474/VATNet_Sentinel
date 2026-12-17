"""A stable clustered 3-D layout. Only used for drawing. No geography."""
from math import cos,sin,pi,sqrt
from random import Random
from ..core import CONFIG

def layout(nodes,groups):
    rng=Random(CONFIG['layout_seed'])
    # A central community, an elliptical ring and (for sparse dates) outer rings.
    ordered=sorted(groups,key=lambda g:(not g['candidate'],-len(g['members']),g['number']))
    assigned=set()
    clouds=[]
    for g in ordered:
        clouds.append(g['members']); assigned.update(g['members'])
    isolated=sorted(set(nodes)-assigned)
    result={}
    if len(clouds)==1 and not isolated:
        for i,k in enumerate(clouds[0]):
            a=i*2.39996; d=sqrt((i+.3)/len(nodes))*.83
            result[k]=[round(d*cos(a),5),round(d*sin(a),5),round(rng.uniform(-.5,.5),5)]
        return result
    def put(k,x,y,z): result[k]=[round(x,5),round(y,5),round(z,5)]
    for j,cloud in enumerate(clouds):
        if j==0:
            cx=cy=cz=0; radius=.29 if len(clouds)<=13 else .18
        else:
            pos=j-1; ring=1
            while pos>=ring*8:
                pos-=ring*8; ring+=1
            count=min(8*ring,len(clouds)-1-4*ring*(ring-1))
            angle=2*pi*pos/count-.36+ring*.47
            spread=(.65 if len(clouds)<=9 else .8*ring/max(2,int((len(clouds)-1)**.5/2+.48)))
            if 10<=len(clouds)<=13: spread=.57 if ring==1 else .95
            cx=spread*cos(angle); cy=spread*sin(angle); cz=.32*sin(2*angle+.1)+rng.uniform(-.15,.15)
            radius=min(.28,1.45*spread/count+.09)*min(1,.49+len(cloud)/55)
            if len(clouds)>13: radius=min(radius,.5/sqrt(len(clouds)))
        phase=rng.random()*pi
        for i,k in enumerate(cloud):
            a=phase+i*2.399963; d=radius*sqrt((i+.35)/len(cloud))*rng.uniform(.86,1.15)
            put(k,cx+d*cos(a),cy+d*sin(a),cz+radius*rng.uniform(-1,1))
    for i,k in enumerate(isolated):
        a=2*pi*i/len(isolated); put(k,cos(a)*.99,sin(a)*.99,0)
    return result
