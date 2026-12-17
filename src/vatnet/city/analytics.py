"""Exact ledger aggregation with a bounded grouping projection and display."""
from contextlib import closing,contextmanager
from collections import Counter,defaultdict
import heapq,json,math,sqlite3,time
from .patterns import Patterns,explainable_rows
from .ingest import connect,quiet,as_day
from ..core import require,digest,money,uid,now
from ..analytics.candidates import partition
from ..analytics.layout import layout

def counter():
    return dict(count=0,links=0,net=0,flags=0)
def count_into(item,n,v,w):
    item['count']+=n;item['links']+=1;item['net']+=v;item['flags']+=w
def public(item):
    return {**item,'net':money(item['net'])}
def groupnum(n):return f'G{n:03d}'
def projection(db,limit):
    edges=[];touched=set();source=0;current=[]
    def flush():
        for n,neg in heapq.nlargest(limit,current):
            edges.append(dict(s=source,b=-neg,count=n)); touched.update((source,-neg))
    for s,b,n in db.execute('select s,b,n from pairs order by s,b'):
        if s!=source:flush();current=[];source=s
        current.append((n,-b))
    flush()
    for s,b,n in db.execute('select s,b,n from pairs order by s,b'):
        if b not in touched:
            edges.append(dict(s=s,b=b,count=n));touched.add(b)
    return edges

class Window:
    def __init__(self,dbpath,meta,dest,lo=None,hi=None,progress=quiet):
        self.dbpath=dbpath;self.path=dest;self.meta=meta
        lo=lo or meta['first'];hi=hi or meta['last']
        require(isinstance(lo,str) and isinstance(hi,str) and as_day(lo,'ISO') and as_day(hi,'ISO') and lo<=hi,
                'Choose two valid dates in order between 1900 and 2100.')
        self.dates=(lo,hi);self.id=uid()
        self.events=[];self.key=digest([meta['identity'],lo,hi,'city-louvain-guided-v3',42])
        start=time.perf_counter()
        self.limit=min(16,max(4,320000//max(1,meta['companies'])))
        progress('Aggregating directed invoice relationships',68)
        with self.connection(True) as db:
            require(json.loads(db.execute('select payload from meta').fetchone()[0])==meta,'Ledger metadata mismatch.')
            self.codes=dict(db.execute('select k,code from firms'))
            require(len(self.codes)==meta['companies'])
            self.log('check_ledger',start,'Matched ledger identity and registry count',refs=[meta['identity']])
            start=time.perf_counter()
            self.bycode={v:k for k,v in self.codes.items()}
            db.executescript("""
              CREATE TABLE pairs(s INTEGER,b INTEGER,n INTEGER,net INTEGER,w INTEGER,PRIMARY KEY(s,b)) WITHOUT ROWID;
              CREATE TABLE members(k INTEGER PRIMARY KEY,g INTEGER);
              CREATE INDEX gidx ON members(g);
            """)
            db.execute("""insert into pairs select s,b,count(*),sum(net),sum(case when delta!=0 then 1 else 0 end)
              from ledger where reason is null and +dt between ? and ? group by s,b""",self.dates)
            db.execute('create index incoming on pairs(b)')
            totals=db.execute("""select count(*),coalesce(sum(net),0),coalesce(sum(delta!=0),0),count(delta),
                coalesce(sum(vat),0),coalesce(sum(gross),0) from ledger not indexed where reason is null and dt between ? and ?""",self.dates).fetchone()
            link_totals=db.execute('select coalesce(sum(n),0),coalesce(sum(net),0),coalesce(sum(w),0),count(*) from pairs').fetchone()
            require(totals[:3]==link_totals[:3],'Invoice and graph totals differ. The result was withheld.')
            self.log('build_graph',start,f'{totals[0]:,} invoices and {link_totals[3]:,} distinct links reconciled')
            if self.dates==(meta['first'],meta['last']):
                require(totals[0]==meta['accepted'] and money(totals[1])==meta['net'] and totals[2]==meta['warnings'])
            progress('Finding count-weighted communities',79)
            t=time.perf_counter();projected=projection(db,self.limit)
            groups=partition(projected)
            self.members={groupnum(i):m for i,m in enumerate(groups,1)}
            self.gid={k:g for g,ids in self.members.items() for k in ids}
            require(len(self.gid)==sum(map(len,groups)))
            db.executemany('insert into members values(?,?)',self.gid.items())
            self.log('group_companies',t,f'{len(groups):,} communities from {len(projected):,} projected links')
            progress('Reconciling group totals',91)
            t=time.perf_counter();self.parts={g:{d:counter() for d in ('internal','inbound','outbound')} for g in self.members}
            self.volume=Counter()
            db.execute('create table corridors(a text,b text,n integer,net integer,w integer)')
            db.execute('''insert into corridors select x.g,y.g,sum(p.n),sum(p.net),sum(p.w)
                  from pairs p join members x on p.s=x.k join members y on p.b=y.k
                  where x.g<>y.g group by x.g,y.g''')
            for s,b,n,net,w in db.execute('select s,b,n,net,w from pairs'):
                gs=self.gid[s];gb=self.gid[b];self.volume[s]+=n;self.volume[b]+=n
                if gs==gb: count_into(self.parts[gs]['internal'],n,net,w)
                else:
                    count_into(self.parts[gs]['outbound'],n,net,w)
                    count_into(self.parts[gb]['inbound'],n,net,w)
            self.groups={}
            for key,members in self.members.items():
                parts=self.parts[key]
                agg={k:sum(p[k] for p in parts.values()) for k in counter()}
                self.groups[key]=dict(id=key,size=len(members),**public(agg),candidate=len(members)>1 and agg['flags']>0)
            self.queue=sorted(self.groups,key=lambda k:(not self.groups[k]['candidate'],-self.groups[k]['flags'],-self.groups[k]['count'],k))
            self.stats=dict(start=lo,end=hi,links=link_totals[3],count=totals[0],net=money(totals[1]),
              warnings=totals[2],checked=totals[3],vat=money(totals[4]) if 'vat_amount' in meta['mapping'] else None,
              gross=money(totals[5]) if 'gross_amount' in meta['mapping'] else None,
              difference=money(totals[5]-totals[4]-totals[1]) if totals[3] else None,
              active=len(self.gid),isolates=len(self.codes)-len(self.gid),groups=len(groups),candidates=sum(g['candidate'] for g in self.groups.values()),
              projected=len(projected),cap=self.limit)
            progress('Tracing lots and checking invoice patterns',94)
            self.patterns=Patterns(self,db)
            db.commit()
            self.log('summarize_groups',t,f"{self.stats['candidates']:,} groups meet the review rule")
        self.selected=self.queue[0] if self.queue else None
        self.started=time.monotonic();self.raw_identity=(dbpath.stat().st_size,dbpath.stat().st_mtime_ns)
        self.window_identity=(dest.stat().st_size,dest.stat().st_mtime_ns)
    def log(self,tool,t,result,refs=None):
        self.events.append(dict(seq=len(self.events)+1,run=self.id,utc=now(),tool=tool,ms=round((time.perf_counter()-t)*1000,3),
                                result=result,references=refs or []))
    def guard(self):
        for p,sig in [(self.path,self.window_identity),(self.dbpath,self.raw_identity)]:
            require(p.is_file() and (p.stat().st_size,p.stat().st_mtime_ns)==sig,'Local files changed. Rebuild the dataset.')
    @contextmanager
    def connection(self,create=False):
        if not create:self.guard()
        with closing(connect(self.path,create)) as db:
            db.execute('attach database ? as source',(self.dbpath.resolve().as_uri()+'?mode=ro',))
            db.execute('pragma source.cache_size=-49152')
            yield db
    def select(self,g):
        require(isinstance(g,str) and g in self.groups,'Choose a group from this analysis.')
        self.selected=g
    def row(self,r):
        seq,i,s,b,dt,n,v,g,rate,delta,reason=r
        return dict(row=seq,id=i,s=self.codes.get(s),b=self.codes.get(b),date=dt,net=n,vat=v,gross=g,rate=rate,delta=delta,reason=reason)
    def where(self,scope,group=None,query='',edge=None):
        g=group or self.selected
        require(scope in ('all','group','warnings','flags','excluded','internal','inbound','outbound','edge','firm'),'Invalid ledger scope.')
        require(isinstance(query,str) and len(query)<=65,'Use a short exact invoice or company ID.')
        if scope=='excluded':return 'reason is not null'+(' and ident=?' if query else ''),[query] if query else []
        args=list(self.dates)
        stmt='reason is null and +dt between ? and ?'
        if scope in ('warnings','flags'):stmt+=' and delta!=0'
        if scope=='edge':
            require(isinstance(edge,list) and len(edge)==2 and all(x in self.bycode for x in edge))
            stmt+=' and s=? and b=?';args.extend(self.bycode[x] for x in edge)
        if scope in ('group','flags','internal','inbound','outbound'):
            if not g:return '0',[]
            part='(select k from members where g=?)'
            a='s in '+part;b='b in '+part
            if scope=='inbound':a='s not in '+part
            if scope=='outbound':b='b not in '+part
            op=' or ' if scope in ('group','flags') else ' and '
            stmt+=' and ('+a+op+b+')';args.extend([g,g])
        if query:
            if query in self.bycode:
                stmt+=' and (s=? or b=?)';args.extend([self.bycode[query]]*2)
            else:stmt+=' and ident=?';args.append(query)
        return stmt,args
    def page(self,scope='group',query='',edge=None,page=0):
        require(type(page) is int and 0<=page<=250000)
        w,params=self.where(scope,query=query,edge=edge)
        with self.connection() as db:
            sql='select * from ledger where '+w+' order by seq limit 26 offset ?'
            values=list(db.execute(sql,params+[page*25]))
        return dict(rows=[self.row(v) for v in values[:25]],more=len(values)>25,page=page)
    def invoice(self,ident):
        require(isinstance(ident,str) and len(ident)<=64)
        with self.connection() as db:
            r=db.execute('select * from ledger where ident=? and reason is null and dt between ? and ?',(ident,*self.dates)).fetchone()
        require(r,'Invoice unavailable in this window.')
        return self.row(r)
    def inspect(self,ident):
        rec=self.invoice(ident)
        with self.connection() as db:return explainable_rows(self,db,[rec['row']])[0]
    def groups_page(self,query='',only=False,page=0):
        require(type(page)is int and page>=0 and isinstance(query,str))
        match=self.gid.get(self.bycode.get(query))
        keys=[k for k in self.queue if (not only or self.groups[k]['candidate']) and (query.upper() in k or k==match)]
        return dict(items=[self.groups[k] for k in keys[page*25:page*25+25]],total=len(keys))
    def firms(self,query='',page=0):
        require(type(page) is int and 0<=page<=2000 and isinstance(query,str) and len(query)<=64)
        with self.connection() as db:
            rows=db.execute("""select k,code,sector from firms where instr(code,?)>0 or instr(sector,?)>0
                order by code limit 26 offset ?""",(query,query,page*25)).fetchall()
            result=[]
            for k,code,sector in rows[:25]:
                s=db.execute('select coalesce(sum(n),0) from pairs where s=?',(k,)).fetchone()[0]
                b=db.execute('select coalesce(sum(n),0) from pairs where b=?',(k,)).fetchone()[0]
                result.append(dict(id=code,sector=sector,group=self.gid.get(k),sent=s,received=b))
        return dict(rows=result,more=len(rows)>25)
    def firm(self,code):
        require(isinstance(code,str) and code in self.bycode,'Company is outside the active registry.')
        k=self.bycode[code]
        with self.connection() as db:
            sec=db.execute('select sector from firms where k=?',(k,)).fetchone()[0]
            out=db.execute('select count(*),coalesce(sum(n),0),coalesce(sum(net),0) from pairs where s=?',(k,)).fetchone()
            inc=db.execute('select count(*),coalesce(sum(n),0),coalesce(sum(net),0) from pairs where b=?',(k,)).fetchone()
        return dict(id=code,group=self.gid.get(k),sector=sec,sent=out[1],received=inc[1],links=out[0]+inc[0],net=money(out[2]+inc[2]),issued_net=money(out[2]),received_net=money(inc[2]))
    def graph(self,trace=None):
        g=self.selected
        if not g:return dict(groups=[],edges=[],positions={},rows=[],nodes=0,total=0,links=0)
        m=self.members[g]
        warning=([dict(row,marked=True) for row in trace if any(self.gid[self.bycode[row[k]]]==g for k in ('s','b'))] if trace else
                 self.page('flags')['rows'][:1] if self.groups[g]['flags'] else [])
        marked=[self.bycode[v] for row in warning for v in (row['s'],row['b'])]
        focus=sorted(m,key=lambda k:(k not in marked,-self.volume[k],k))[:150]
        keys=','.join('?' for _ in focus)
        with self.connection() as db:
            adjacent=Counter()
            for k,n in db.execute(f'select b,n from pairs where s in ({keys}) union all select s,n from pairs where b in ({keys})',focus+focus):
                if self.gid[k]!=g:adjacent[k]+=n
            outside=sorted(adjacent,key=lambda k:(k not in marked,-adjacent[k],k))[:36]
            nodes=focus+outside
            holders=','.join('?' for _ in nodes)
            pairs=db.execute(f"""select s,b,n,net,w from pairs where s in ({holders}) and b in ({holders})
                order by w desc,n desc,net desc,s,b limit 1250""",nodes+nodes)
            edges=[dict(s=self.codes[s],b=self.codes[b],count=n,net=v,flag=w) for s,b,n,v,w in pairs if self.gid[s]==g or self.gid[b]==g]
            # Visible supporting links have priority over the purely illustrative edge limit.
            if trace:
                preferred={(r['s'],r['b']) for r in warning}
                extra=[]
                for s,b in sorted(preferred):
                    a=self.bycode[s];z=self.bycode[b]
                    if a in nodes and z in nodes:
                        n,v,w=db.execute('select n,net,w from pairs where s=? and b=?',(a,z)).fetchone()
                        extra.append(dict(s=s,b=b,count=n,net=v,flag=w))
                edges=(extra+[e for e in edges if (e['s'],e['b']) not in preferred])[:1250]
        # Place the chosen community in the center, grouped boundary firms on an outer ring.
        clusters=defaultdict(list)
        for k in nodes:clusters[self.gid[k]].append(self.codes[k])
        groups=[dict(number=key,members=v,candidate=key==g) for key,v in clusters.items()]
        if len(groups)>1:
            groups=[groups[0]]+[dict(number='outer'+str(i),members=[self.codes[k] for k in outside[i::6]],candidate=False)
                for i in range(min(6,len(outside)))]
        pos=layout([self.codes[k] for k in nodes],groups)
        if outside and len(focus)>20:
            for k in focus:
                pos[self.codes[k]][0]*=1.55;pos[self.codes[k]][1]*=1.55
        warning=[row for row in warning if row['s'] in pos and row['b'] in pos]
        # Keep a self-contained cycle readable. Never use coordinates as evidence.
        if (3<=len(warning)==len(pos) and len({row['s'] for row in warning})==len(pos)
            and all(prev['b']==row['s'] for prev,row in zip(warning[-1:]+warning[:-1],warning))):
            for i,row in enumerate(warning):
                theta=math.tau*i/len(pos)-math.pi/2-math.pi/len(pos)
                pos[row['s']]=[.80*math.cos(theta),.82*math.sin(theta),.085*math.cos(2*theta)]
        if len(warning)==1:
            a,b=warning[0]['s'],warning[0]['b']
            if a in pos and b in pos:
                for k,sign in [(a,-1),(b,1)]:
                    if self.gid[self.bycode[k]]==g:pos[k]=[sign*.25,-.16*sign,.22]
        shown=[dict(number=i+1,members=gr['members']) for i,gr in enumerate(groups)]
        return dict(positions=pos,groups=shown,edges=edges,rows=warning,nodes=len(pos),total=len(m),shownMembers=len(focus),links=self.groups[g]['links'])


    def overview_graph(self):
        if not self.queue:return self.graph()
        keys=[self.selected]+[k for k in self.queue if k!=self.selected][:219]
        ks=set(keys)
        with self.connection() as db:
            total=db.execute('select count(*) from corridors').fetchone()[0]
            holders=','.join('?' for _ in keys)
            rows=db.execute(f'''select a,b,n,net,w from corridors where a in ({holders}) and b in ({holders})
                 order by w desc,n desc,net desc,a,b limit 1400''',keys+keys)
            edges=[dict(s=a,b=b,count=n,net=net,flag=w) for a,b,n,net,w in rows]
        coords=layout(keys,[dict(members=keys,number=1,candidate=False)])
        return dict(positions=coords,groups=[dict(number=1,members=keys[:1]),dict(number=2,members=keys[1:])],
            edges=edges,rows=[],macro=True,nodes=len(keys),total=len(self.queue),links=total,
            metrics={k:self.groups[k] for k in keys},flags=[k for k in keys if self.groups[k]['candidate']])
    def links_page(self,page=0,query=''):
        require(type(page)is int and 0<=page<=200000 and isinstance(query,str) and len(query)<=64)
        params=[]
        sql='select * from pairs'
        if query:
            idx=self.bycode.get(query,-1)
            sql+=' where s=? or b=?';params.extend([idx,idx])
        sql+=' order by s,b limit 26 offset ?';params.append(page*25)
        with self.connection() as db:items=list(db.execute(sql,params))
        return dict(rows=[dict(s=self.codes[s],b=self.codes[b],count=n,net=money(v),warnings=w) for s,b,n,v,w in items[:25]],more=len(items)>25)

