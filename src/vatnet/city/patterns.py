"""Reproducible signals over accepted invoice records. No scenario IDs, labels or model-generated allegations."""
import time
from collections import Counter,defaultdict
from datetime import date
from itertools import groupby,islice
from ..core import require,money

TITLES={'loop':'A lot returns to its first seller','repeat':'The same sale appears twice',
        'price':'The billed price differs from the contract','relay':'The middle company changes',
        'new':'A new seller issues many invoices','short':'Receipt quantities fall short',
        'cent':'The total differs by one cent'}
ORDER=list(TITLES)
NEEDS={'loop':'Lot, item and quantity','repeat':'Lot, item and quantity',
       'relay':'Lot, item and quantity','price':'Quantity and contract unit price',
       'short':'Quantity and acknowledged units','new':'Registration date and dates in scope',
       'cent':'VAT and recorded gross'}
LIMIT=5000

def day(d):return date.fromisoformat(d).toordinal()
def explainable_rows(w,db,seqs):
    rows=[]
    for n in seqs:
        rec=db.execute('select * from ledger where seq=? and reason is null and dt between ? and ?', (n,*w.dates)).fetchone()
        require(rec,'A referenced invoice is missing. Rebuild this analysis.')
        r=w.row(rec)
        info=db.execute('select item,q,unit,ack,lot from detail where seq=?',(n,)).fetchone()
        if info:r.update(zip(('item','qty','unit','ack','lot'),info))
        p=db.execute('select registered,site,area from profile where k=?',(rec[2],)).fetchone()
        if p:r.update(zip(('registered','site','area'),p))
        rows.append(r)
    return rows

class Patterns:
    def __init__(self,w,db):
        self.w=w;self.counts=Counter();self.samples=Counter();self.hits=defaultdict(Counter)
        self.cards={};self.first={};self.skipped=0;self.relay_limit=False
        self.coverage=dict(cent=w.stats['checked'],new=0,loop=0,repeat=0,relay=0,price=0,short=0)
        self.scan(db)
        self.by_seq=Counter(n for card in self.cards.values() for n in card['seqs'])
        self.info=dict(counts=dict(self.counts),titles=TITLES,coverage=self.coverage,needs=NEEDS,
                       stored=dict(self.samples),skipped=self.skipped,relay_limit=self.relay_limit,limit=LIMIT,order=ORDER)
        for gid,g in w.groups.items():
            g['signals']=dict(self.hits[gid])
            g['candidate']=bool(g['signals'])
            g['lead']=min(g['signals'],key=ORDER.index) if g['candidate'] else None
        w.queue.sort(key=lambda g:(ORDER.index(w.groups[g]['lead']) if w.groups[g]['lead'] else len(ORDER),
            -sum(self.hits[g].values()),-w.groups[g]['count'],g))
        w.stats['candidates']=sum(bool(g['candidate']) for g in w.groups.values())

    def add(self,kind,refs,seller,buyer,lot=None,context=None):
        w=self.w
        gid=w.gid[seller]
        targets=[gid]
        if kind=='cent' and w.gid[buyer]!=gid:targets.append(w.gid[buyer])
        self.counts[kind]+=1
        need=False
        for g in targets:
            self.hits[g][kind]+=1
            if (g,kind) not in self.first:need=True
        if not need and self.samples[kind]>=LIMIT:return
        key=f'E{len(self.cards)+1:06}'
        self.cards[key]=dict(key=key,kind=kind,group=gid,groups=targets,seqs=tuple(refs),lot=lot,context=context or {})
        for g in targets:self.first.setdefault((g,kind),key)
        self.samples[kind]+=1

    def default(self,g):
        if g:return self.first.get((g,self.w.groups[g]['lead']))

    def scan(self,db):
        w=self.w;t=time.perf_counter()
        for seq,a,b in db.execute('select seq,s,b from ledger where reason is null and delta!=0 and +dt between ? and ? order by seq',w.dates):
            self.add('cent',[seq],a,b)
        mp=w.meta['mapping']
        aux=mp.keys() & {'lot_ref','item_code','quantity','contract_unit_net','acknowledged_units'}
        if aux:
            qty,price,lot=db.execute("""select count(case when q>0 and ack is not null then 1 end),
                count(case when q>0 and unit>0 then 1 end),
                count(case when q>0 and lot is not null and item is not null then 1 end)
                from detail join ledger using(seq) where +dt between ? and ?""",w.dates).fetchone()
            self.coverage.update(short=qty,price=price,loop=lot,repeat=lot,relay=lot)
            for seq,s,b,tag,ref in db.execute("""select x.seq,s,b,tag,lot from detail x indexed by tagged
                  join ledger using(seq) where tag>0 and +dt between ? and ? order by x.seq""",w.dates):
                if tag&1:self.add('price',[seq],s,b,ref)
                if tag&2:self.add('short',[seq],s,b,ref)
            if lot:self.lots(db)
        if w.meta['registered_count']:
            for k,reg in db.execute('select k,registered from profile where registered is not null and registered<=? order by k',(w.dates[1],)):
                if k not in w.gid:continue
                self.coverage['new']+=1
                if day(reg)+59<day(w.dates[0]):continue
                rows=db.execute("""select seq,b,dt,net from ledger indexed by sellers where s=? and reason is null
                  and dt between ? and ? and dt>=? and dt<=date(?, '+59 days') order by dt,seq""",
                  (k,*w.dates,reg,reg))
                cnt=total=0;parties=set();examples=[]
                for seq,b,dt,val in rows:
                    if cnt<3:examples.append(seq)
                    last=seq;total+=val;cnt+=1;parties.add(b)
                if cnt>=20 and len(parties)>=3:
                    self.add('new',examples+[last],k,b,context=dict(count=cnt,buyers=len(parties),net=money(total),registration=reg))
        w.log('scan_document_patterns',t,f"{sum(self.counts.values()):,} signals from {sum(x>0 for x in self.coverage.values())} available checks")

    def lots(self,db):
        w=self.w
        it=db.execute("""select lot,item,q,dt,l.seq,s,b,net from detail d indexed by lots join ledger l using(seq)
                where lot is not null and item is not null and q>0 and +dt between ? and ?
                order by lot,item,q,dt,l.seq""",w.dates)
        relays={};nrel=0
        for (lot,item,q),group in groupby(it,key=lambda a:a[:3]):
            items=list(islice(group,65))
            if len(items)>64:self.skipped+=1;continue
            if len(items)<2:continue
            chain=[(day(d),seq,a,b,net) for _,_,_,d,seq,a,b,net in items]
            prev={};matched=False
            for dt,seq,a,b,net in chain:
                key=(a,b,net)
                if key in prev and dt-prev[key][0]<=30:
                    self.add('repeat',[prev[key][1],seq],a,b,lot);matched=True;break
                prev[key]=(dt,seq)
            if matched:continue
            # A complete ordered cycle involving at least three different issuers.
            if 3<=len(chain)<=12 and chain[-1][0]-chain[0][0]<=30 and len({x[2] for x in chain})==len(chain) and all(
                x[3]==y[2] and x[0]<y[0] for x,y in zip(chain,chain[1:])) and chain[-1][3]==chain[0][2]:
                self.add('loop',[z[1] for z in chain],chain[0][2],chain[0][3],lot)
            x,y=chain[:2]
            if y[2]==x[3] and x[2]!=y[3] and 0<y[0]-x[0]<=7:
                pair=(x[2],y[3]);mid=x[3]
                if nrel>=150000 and mid not in relays.get(pair,{}):
                    self.relay_limit=True;continue
                by=relays.setdefault(pair,{})
                if mid not in by:by[mid]=[0,x[0],x[1],y[1]];nrel+=1
                a=by[mid];a[0]+=1
                if x[0]<a[1]:a[1:]=[x[0],x[1],y[1]]
        for (a,b),by in sorted(relays.items()):
            picks=sorted((v[1],k,v) for k,v in by.items() if v[0]>=3)
            if len(picks)<3 or picks[-1][0]-picks[0][0]<30:continue
            shown=[picks[0],picks[len(picks)//2],picks[-1]]
            self.add('relay',[seq for _,k,v in shown for seq in v[2:]],a,b,
                     context=dict(buyer=w.codes[b],middles=len(picks),span=picks[-1][0]-picks[0][0],counts=[v[0] for _,k,v in shown]))

    def search(self,kind='',query='',page=0,group=''):
        require(type(page) is int and 0<=page<=100000 and isinstance(query,str) and len(query)<=64
                and (not kind or kind in ORDER) and (not group or group in self.w.groups))
        result=[];count=0
        with self.w.connection() as db:
            match=set()
            if query:
                one=db.execute('select seq from ledger where ident=?',(query,)).fetchone()
                if one:match.add(one[0])
                if self.coverage['loop']:
                    match.update(z[0] for z in db.execute('select seq from detail where lot=? and lot is not null and item is not null and q>0',(query,)) if z[0] in self.by_seq)
                if query in self.w.bycode:
                    k=self.w.bycode[query]
                    match.update(z[0] for z in db.execute('select seq from ledger where reason is null and (s=? or b=?)',(k,k)) if z[0] in self.by_seq)
            for v in sorted(self.cards.values(),key=lambda h:ORDER.index(h["kind"])):
                if (kind and v['kind']!=kind) or (group and group not in v['groups']):continue
                if query and query!=v['lot'] and query!=v['key'] and match.isdisjoint(v['seqs']):continue
                if page*15<=count<page*15+15:
                    a=explainable_rows(self.w,db,[v['seqs'][0]])[0]
                    result.append(dict(key=v['key'],group=group or v['group'],kind=v['kind'],date=a['date'],
                                       ref=v['lot'] or a.get('lot') or a['id'],firm=a['s'],invoice=a['id']))
                count+=1
        return dict(total=count,items=result)

