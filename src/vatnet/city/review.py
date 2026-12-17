"""Group-bound review records and streamed, reconciled local evidence packets."""
import csv,io,hashlib,html,json,os,time,zipfile
from datetime import date
from ..core import uid,now,digest,require,money
from ..review.service import decision
from ..agent.explanation import classify,MODEL_ID
from .analytics import public
from .ingest import ROOT,file_hash

def decimal(cents):
    return '' if cents is None else money(cents).replace(',','')
from .briefing import detail,STATUS,next_action

def retrieve(win,key):
    group=win.selected
    if not group:return None
    require((ROOT/'data/reference/approved_passages.jsonl').read_bytes()==b'','Legal source index changed. Restore the original empty file.')
    t=time.perf_counter()
    info=win.groups[group];parts={key:public(p) for key,p in win.parts[group].items()}
    flags=win.page('flags')['rows'][:5] if info['flags'] else []
    require(bool(flags)==bool(info['flags']))
    refs=[r['id'] for r in flags]
    win.log('retrieve_evidence',t,f'{len(flags)} warning examples from {info["flags"]:,} affected rows. No admitted legal passages.',refs)
    t=time.perf_counter()
    for r in flags:
        require(r==win.invoice(r['id']) and r['gross']-r['vat']-r['net']==r['delta'] and abs(r['delta'])==1)
        require(any(win.gid[win.bycode[r[k]]]==group for k in ('s','b')))
    require(sum(v['count'] for v in parts.values())==info['count'])
    require(sum(v['flags'] for v in parts.values())==info['flags'])
    status='No gross check available' if not win.stats['checked'] else 'No review trigger'
    if flags:
        a=flags[0]
        status=f"{a['id']} has a {win.meta['currency']} {money(abs(a['delta']))} gross difference. This group touches {info['flags']:,} invoice(s) with a one-cent difference."
    guide=detail(win,key)
    require(bool(guide)==info['candidate'])
    if guide:
        status=guide['observation']
        refs+= [x['id'] for x in guide['trace']]
    scope=dict(guide=guide,run_id=win.id,window=win.dates,dataset=win.meta['identity'],analysis_key=win.key,group=info,
              parts=parts,examples=flags,legal_citations=[],legal_status='WITHHELD',observation=status,
              alternative=guide['alternative'] if guide else '',
              limitations='These are invoice records. They cannot establish settlement, ownership, intent or securities conduct.')
    win.log('verify_explanation',t,f'{group} totals and guide sources checked. Legal interpretation withheld.',refs)
    return scope

def ask(win,snapshot,question,checks):
    require(snapshot and snapshot['guide'],'Select a group with a review trigger.')
    start=time.perf_counter(); intent=classify(question)
    guide=snapshot['guide'];target=guide['trace'][0];g=snapshot['group']
    peers=[]
    if intent=='peers':
        with win.connection() as db:
            sql="""select * from ledger not indexed where reason is null and dt between ? and ? and
               rate is ? and seq!=? order by abs(net-?)*30+cast(abs(julianday(dt)-julianday(?)) as integer)*1000000,ident limit 3"""
            peers=[win.row(x) for x in db.execute(sql,(*win.dates,target['rate'],target['row'],target['net'],target['date']))]
        for r in peers:require(r['rate']==target['rate'] and r['id']!=target['id'] and r==win.invoice(r['id']))
    n=sum(g['signals'].values())-1
    compare=(f"{sum(row['delta']==0 for row in peers)} of {len(peers)} nearest invoices reconcile exactly. "
             +("All have an unreported rate." if target['rate'] is None else "They share the same reported VAT rate.")) if peers else 'No comparable record in this window.'
    if peers and all(r['delta'] is None for r in peers):
        compare='The nearest records have no gross reconciliation. Their amounts and dates can be compared. No conclusion follows from the match.'
    options={
      'why':guide['observation']+' '+guide['basis'],
      'remove':f"If this signal is set aside, {n} other signal(s) remain in this group. The exercise holds memberships fixed and does not change any records. Recheck related signals that share the same invoices.",
      'other':guide['alternative']+' '+guide['next'],
      'documents':next_action(guide,checks)+' '+guide['request'],
      'peers':compare+' The comparison uses the first displayed invoice. The same rate does not guarantee the same product.',
      'legal':'Legal assessment withheld. No approved legal passage is available. Verify the underlying records and consult the authorized reviewer.',
      'unknown':'This question is outside the supported checks. Ask why this example was selected, what evidence is missing or what else could explain it.'}
    result=dict(intent=intent,model=MODEL_ID,answer=options[intent],peers=peers,
                withheld=intent in ('unknown','legal'))
    win.log('challenge',start,f"{intent} / {MODEL_ID}",[target['id']]+[p['id'] for p in peers])
    return result

def render(payload,encoded):
    esc=lambda v:html.escape(str(v))
    f=payload['finding'];g=f['group'];review=payload['reviews'][-1]
    items=[('Run',f['run_id']),('Source',payload['dataset']['kind']),('Window',' to '.join(f['window'])),
      ('Group',g['id']),('Members',g['size']),('Incident invoices',g['count']),
      ('Invoiced net',payload['dataset']['currency']+' '+g['net']),('One-cent warnings',g['flags']),
      ('Review version',review['version']),('Human rationale',review['rationale']),('Snapshot hash',payload['snapshot'])]
    body="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline'">
<title>VATNet Sentinel | Record review</title><style>body{max-width:900px;margin:2rem auto;padding:0 5%;font:16px/1.6 system-ui;color:#163545;overflow-wrap:anywhere}h2,b{color:#066c5b}p{white-space:pre-wrap}table{border-collapse:collapse;width:100%}th{text-align:left;width:30%}th,td{padding:9px;border-bottom:1px solid #d0dddd}pre{white-space:pre-wrap}@media print{details{display:none}}</style>
<body><b>VATNET SENTINEL / 3.0</b><h1>Invoice review record</h1><p>Local decision support only. No legal conclusion or automatic referral.</p><table>"""
    body+=''.join('<tr><th>'+esc(k)+'</th><td>'+esc(v)+'</td></tr>' for k,v in items)+'</table>'
    body+='<h2>Observation</h2><p>'+esc(f['observation'])+'</p><h2>Alternative and limits</h2><p>'+esc(f['alternative']+' '+f['limitations'])+'</p>'
    guide=f['guide']
    body+='<h2>'+esc(guide['key']+' · '+guide['title'])+'</h2><p>'+esc(guide['basis'])+'</p>'
    body+='<h3>Possible explanation · '+esc(guide['motif'])+'</h3><p>'+esc(guide['meaning'])+'</p>'
    body+='<h3>'+esc(guide['trace_label'])+'</h3><table><tr><th>Invoice</th><th>Date</th><th>Seller to buyer</th><th>Net</th></tr>'
    for x in guide['trace']:
        body+='<tr><td>'+esc(x['id'])+'</td><td>'+esc(x['date'])+'</td><td>'+esc(x['s']+' → '+x['b'])+'</td><td>'+esc(money(x['net']))+'</td></tr>'
    body+='</table><p>'+esc(' '.join(guide['limits']))+'</p><h2>Document checks</h2><ol>'
    for label,st in zip(guide['steps'],payload['checks']):
        body+='<li><b>'+esc(STATUS[st])+'</b> · '+esc(label)+'</li>'
    body+='</ol><p>Next step · '+esc(next_action(guide,payload['checks']))+'</p><p>'+esc(guide['next'])+'</p>'
    body+='<p>Review closure records a local decision about this example only. Missing items and unresolved differences remain visible. See trace.csv for the selected evidence.</p>'
    for q in payload['challenges']:body+='<p><b>'+esc(q['intent'])+'</b> — '+esc(q['answer'])+'</p>'
    body+='<h2>Source records</h2><p>See lineage.csv for all incident records. Row numbers exclude the header. The JSON contains the review history and tool events through the start of packaging.</p>'
    return (body+'<details><summary>Full review data</summary><pre id="payload">'+html.escape(encoded.decode())+'</pre></details></body></html>').encode()

class Review:
    def __init__(self,win,key=None):
        self.key=key or win.patterns.default(win.selected)
        self.finding=retrieve(win,self.key)
        self.checks=['open']*3 if self.key else []
        self.history=[];self.challenges=[];self.packet=None
    def snapshot(self):
        return digest([self.finding,self.challenges,self.checks])
    def current(self,w):
        w.guard()
        require(self.finding and self.finding['group']['candidate'] and self.finding['run_id']==w.id and self.finding['group']==w.groups[w.selected],
                'Select a current review candidate.')
        require(self.finding['analysis_key']==w.key and self.finding['dataset']==w.meta['identity'])
    def update_checks(self,w,values):
        self.current(w)
        require(isinstance(values,list) and len(values)==3 and all(isinstance(v,str) and v in STATUS for v in values),'Check all three status selections.')
        if values==self.checks:return
        self.checks=list(values);self.packet=None
        w.log('save_checklist',time.perf_counter(),self.key+' / '+' · '.join(self.checks),[self.key])
    def challenge(self,w,q):
        self.current(w)
        require(not self.history and len(self.challenges)<6,'This review is locked or has used its six questions.')
        answer=ask(w,self.finding,q,self.checks)
        self.challenges.append(answer)
    def save(self,w,action,text,ack):
        self.current(w);t=time.perf_counter()
        require(len(self.history)<64,'This review has reached its version limit.')
        self.history.append(dict(decision(action,text,ack,self.snapshot(),self.history),checks=list(self.checks)))
        self.packet=None
        w.log('human_review',t,action+' / version '+str(len(self.history)))
    def eligible(self):
        return bool(self.history and self.history[-1]['action']=='CLOSE_REVIEW' and self.history[-1]['snapshot']==self.snapshot())
    def package(self,w,path,progress):
        self.current(w);require(self.eligible(),'Close the current review with a rationale before exporting.')
        if self.packet:
            require(path.is_file() and self.packet==file_hash(path),'Review file changed. Save a new review version.')
            return
        t=time.perf_counter();progress('Checking the selected records',5)
        g=self.finding['group'];require(retrieve(w,self.key)==self.finding)
        require(self.eligible() and not self.finding['legal_citations'])
        payload=dict(schema='vatnet-city-review/3.0',checks=self.checks,scope='Local review of one signal with group context',created=now(),
            dataset=w.meta,finding=self.finding,snapshot=self.snapshot(),challenges=self.challenges,
            reviews=self.history,events=list(w.events),coverage=w.patterns.info,window_summary=w.stats,money='Example and comparison amounts use integer cents. Lineage uses decimal currency units.',
            publication=False,trace_cutoff='Before export_dossier',method='Count-weighted Louvain, seed 42, resolution 1.0')
        raw=json.dumps(payload,ensure_ascii=False,indent=2).encode();report=render(payload,raw)
        require(html.unescape(report.decode().split('<pre id="payload">')[1].split('</pre>')[0]).encode()==raw)
        checks={'review.html':hashlib.sha256(report).hexdigest(),'review.json':hashlib.sha256(raw).hexdigest()}
        output=path.with_suffix('.partial')
        try:
            with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as out:
                out.writestr('review.html',report);out.writestr('review.json',raw)
                trace=io.StringIO();log=csv.writer(trace,lineterminator='\n')
                log.writerow('source_row invoice_id seller_id buyer_id issue_date net_amount vat_amount gross_amount currency vat_rate item_code quantity contract_unit_net acknowledged_units lot_ref seller_registered_on'.split())
                for x in self.finding['guide']['trace']:
                    log.writerow([x['row'],x['id'],x['s'],x['b'],x['date'],decimal(x['net']),decimal(x['vat']),decimal(x['gross']),w.meta['currency'],
                                  '' if x['rate'] is None else f"{x['rate']/10000:.4f}",x.get('item'),x.get('qty'),decimal(x.get('unit')),x.get('ack'),x.get('lot'),x.get('registered')])
                blob=trace.getvalue().encode();out.writestr('trace.csv',blob)
                checks['trace.csv']=hashlib.sha256(blob).hexdigest()
                h=hashlib.sha256();buf=io.StringIO();writer=csv.writer(buf,lineterminator='\n')
                writer.writerow(['source_row','invoice_id','seller_id','buyer_id','issue_date','net_amount','vat_amount','gross_amount','currency','vat_rate','gross_difference'])
                n=net=warn=0;whr,vals=w.where('group')
                with w.connection() as db,out.open('lineage.csv','w',force_zip64=True) as raw_out:
                    for seq,i,s,b,dt,a,x,y,z,delta,_ in db.execute('select * from ledger where '+whr+' order by seq',vals):
                        writer.writerow([seq,i,w.codes[s],w.codes[b],dt,decimal(a),decimal(x),decimal(y),w.meta['currency'],
                                         '' if z is None else f'{z/10000:.4f}',decimal(delta)])
                        n+=1;net+=a;warn+=int(bool(delta))
                        if n%5000==0:
                            block=buf.getvalue().encode();raw_out.write(block);h.update(block);buf.seek(0);buf.truncate()
                            progress(f'Writing {n:,} source rows',5+int(85*n/g['count']))
                    block=buf.getvalue().encode();raw_out.write(block);h.update(block)
                require(n==g['count'] and warn==g['flags'] and money(net)==g['net'],'Review totals changed. Start a new run.')
                checks['lineage.csv']=h.hexdigest()
                out.writestr('SHA256SUMS.txt',''.join(f'{v}  {k}\n' for k,v in checks.items()))
            progress('Verifying review packet',95)
            with zipfile.ZipFile(output) as z:require(z.testzip() is None)
            self.current(w);require(self.eligible())
            os.replace(output,path);self.packet=file_hash(path)
            w.log('export_dossier',t,f'{n:,} rows in a checked local packet',[self.packet])
        finally:output.unlink(missing_ok=True)

