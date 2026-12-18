"""Session-scoped streaming input and per-job staging with atomic UI publication."""
import csv,hashlib,json,os,shutil,tempfile,time,threading,math
from pathlib import Path
from ..core import uid,now,require,Guard
from .ingest import CITY,upload_limit,ingest,header,file_hash,connect,closing,manifest
from .analytics import Window
from .review import Review
from .briefing import next_action
from ..evidence.retrieval import catalog

def safe_error(exc):
    if isinstance(exc,Guard):return str(exc)
    if isinstance(exc,(csv.Error,UnicodeError)):return 'CSV parsing failed. Use UTF-8 with a single header and consistent quoting.'
    if isinstance(exc,OSError):return 'Local file operation failed. Check free storage and folder access.'
    return 'Analysis stopped before publishing. Verify the file format, storage and installation.'

class Desk:
    def __init__(self,directory):
        self.root=directory;directory.mkdir(mode=0o700,parents=True)
        self.lock=threading.RLock();self.revision=uid();self.win=None;self.active=None
        self.packet=directory/'review.zip';self.case=None;self.pending=None;self.job=None;self.last=time.monotonic()
        self.closed=False;self.uploads=0;self.task=None;self.results={};self.choices={}
    def busy(self):
        return bool((self.job and self.job['status']=='running') or self.uploads)
    def bump(self):
        self.revision=uid()
    def token(self,rev):
        require(not self.closed and self.revision==rev,'The session changed. Reload to see the latest result.')
        require(not self.busy(),'Another task is active. Wait for it to finish.')
    def forget_pending(self):
        if self.pending:shutil.rmtree(self.pending,ignore_errors=True)
        self.pending=None
    def reset(self):
        self.win=None;self.case=None;self.results={};self.choices={}
        self.forget_pending()
        self.packet.unlink(missing_ok=True)
        if self.active:shutil.rmtree(self.active,ignore_errors=True)
        self.active=None;self.job=None;self.bump()
    def upload(self,rev,part,source,size):
        with self.lock:
            self.token(rev)
            require(part in ('invoices','companies') and size>0,'Select a non-empty CSV file.')
            limit=upload_limit(part)
            if limit is not None and size>limit:raise Guard(f'This copy accepts files up to {limit/1e6:.1f} MB. Run VATNet Sentinel on your computer for larger files.')
            if part=='invoices':
                self.forget_pending();self.pending=self.root/uid();self.pending.mkdir(mode=0o700)
            require(self.pending is not None,'Stage invoices first.')
            self.uploads=1;dest=self.pending/(part+'.csv')
        try:
            require(shutil.disk_usage(self.root).free>size+128*1024**2,'Free additional disk space before staging this file.')
            with dest.open('wb') as f:
                left=size
                while left:
                    data=source.read(min(1048576,left))
                    require(data,'The upload ended early. Select your file again.')
                    f.write(data);left-=len(data)
            info=header(dest)
            if part=='companies':
                from .ingest import normalize
                require('company_id' in [normalize(k) for k in info['names']],'The registry header must contain company_id.')
            with self.lock:
                self.bump()
                return dict(revision=self.revision,info=info)
        except Exception as e:
            with self.lock:self.forget_pending()
            raise Guard(safe_error(e)) from None
        finally:
            with self.lock:self.uploads=0
    def progress(self,step,pct):
        with self.lock:
            require(not self.closed,'The local session has closed.')
            self.job.update(step=step,pct=pct)
    def start(self,op,params):
        require(op in ('demo','metro','import','window','export'))
        if op=='import':
            require(self.pending and (self.pending/'invoices.csv').is_file(),'Stage a CSV file before import.')
            require(params.get('confirm') is True and isinstance(params.get('mapping'),dict),'Confirm use of de-identified or synthetic records.')
        if op in ('window','export'):require(self.win is not None,'Select a dataset first.')
        if op=='export':require(self.case and self.case.eligible(),'A closed, current review is required.')
        self.job=dict(id=uid(),step='Starting',pct=0,status='running',op=op)
        self.bump()
        self.task=threading.Thread(target=self._work,args=(op,params),daemon=True);self.task.start()
        return dict(job=self.job.copy(),revision=self.revision)
    def _work(self,op,args):
        candidate=None;new_window=None;fresh=(op in ('demo','metro','import'))
        start=time.perf_counter()
        try:
            if op=='export':
                self.case.package(self.win,self.packet,self.progress)
            else:
                if fresh:
                    if op=='import':
                        candidate=self.pending;self.pending=None
                        src=candidate/'invoices.csv';reg=candidate/'companies.csv'
                        if not reg.exists():reg=None
                    else:
                        candidate=self.root/uid();candidate.mkdir(mode=0o700)
                        if op=='demo':
                            src=CITY.parent/'walkthrough/invoices.csv';reg=src.parent/'companies.csv'
                        else:
                            src=CITY/'invoices.csv.xz';reg=CITY/'companies.csv'
                    db=candidate/'ledger.sqlite'
                    require(shutil.disk_usage(candidate).free>(700*1024**2 if op=='metro' else min(2300*1024**2,src.stat().st_size*3+32*1024**2)),
                            'Insufficient temporary disk space for staging and indexing.')
                    meta=ingest(db,src,reg,args.get('mapping') if op=='import' else None,
                            args.get('fmt','ISO') if op=='import' else 'ISO',args.get('currency','CNY') if op=='import' else 'CNY',
                            self.progress,op=='metro',demo=op=='demo')
                    if op=='import':
                        src.unlink()
                        if reg:reg.unlink()
                    lo=hi=None
                else:
                    db=self.win.dbpath;meta=self.win.meta
                    self.win.guard();lo=args.get('start');hi=args.get('end')
                    require(lo and hi,'Choose a start and end date.')
                checked=now();intake=round((time.perf_counter()-start)*1000,3)
                new_window=db.parent/(uid()+'.sqlite')
                w=Window(db,meta,new_window,lo,hi,self.progress)
                w.events.insert(0,dict(seq=1,run=w.id,utc=checked,tool='validate_dataset' if fresh else 'reuse_ledger',
                    result=f"{meta['accepted']:,} accepted of {meta['count']:,} source rows",ms=intake,references=[meta['identity']]))
                for i,event in enumerate(w.events,1):event['seq']=i
                self.progress('Checking record references',96)
                c=Review(w);w.graph()
                with self.lock:
                    if self.win:
                        if fresh:shutil.rmtree(self.active,ignore_errors=True)
                        else:self.win.path.unlink(missing_ok=True)
                    self.active=db.parent;self.win=w;self.case=c;self.results={(w.selected,c.key):c};self.choices={w.selected:c.key}
                    self.packet.unlink(missing_ok=True)
                    candidate=None;new_window=None
            with self.lock:
                self.job.update(status='done',pct=100,step='Complete',seconds=round(time.perf_counter()-start,3));self.bump()
        except Exception as e:
            if candidate:shutil.rmtree(candidate,ignore_errors=True)
            if new_window:new_window.unlink(missing_ok=True)
            with self.lock:
                self.job.update(status='error',step=safe_error(e));self.bump()
    def state(self):
        with self.lock:return self._state()
    def _state(self):
        ans=dict(revision=self.revision,job=self.job.copy() if self.job else None,run=None)
        if self.win and not self.busy():
            w=self.win;c=self.case
            ans['run']=dict(id=w.id,meta=w.meta,stats=w.stats,selected=w.selected,summary=c.finding,
                guide_info=w.patterns.info,focus=c.key,checks=c.checks,next_action=next_action(c.finding.get('guide') if c.finding else None,c.checks),
                graph=w.graph(c.finding['guide']['trace'] if c.key else None),history=c.history,challenges=c.challenges,eligible=c.eligible(),
                ready=bool(c.packet),events=w.events[-100:],snapshot=c.snapshot(),decisions=[
                    dict(group=k[0],key=k[1],action=x.history[-1]['action'] if x.history[-1]['snapshot']==x.snapshot() else 'REVISED',version=len(x.history))
                    for k,x in self.results.items() if x.history])
        return ans
    def request(self,op,args,rev):
        with self.lock:
            self.last=time.monotonic()
            if op=='state':return self.state()
            if op=='poll':return dict(job=self.job.copy() if self.job else None,revision=self.revision)
            self.token(rev)
            if op=='discard':
                self.forget_pending();self.bump();return dict(revision=self.revision)
            if op=='clear':self.reset();return self.state()
            if op=='catalog':return dict(items=catalog())
            if op in ('demo','import','metro','window','export'):return self.start(op,args)
            w=self.win;c=self.case
            require(w,'No active analysis.')
            w.guard()
            if op=='groups':return w.groups_page(**args)
            if op=='page':
                page=w.page(**args)
                for row in page['rows']:row['signal_count']=w.patterns.by_seq[row['row']]
                return page
            if op=='links':return w.links_page(**args)
            if op=='firms':return w.firms(**args)
            if op=='firm':return w.firm(**args)
            if op=='invoice':return w.inspect(**args)
            if op=='signals':return w.patterns.search(**args)
            if op=='overview':return w.overview_graph()
            if op=='select':
                before=w.selected
                try:
                    w.select(args['group'])
                    key=args.get('key') or self.choices.get(w.selected) or w.patterns.default(w.selected)
                    if key is not None:require(isinstance(key,str) and key in w.patterns.cards and w.selected in w.patterns.cards[key]['groups'],'This example is outside the group.')
                    self.case=self.results.get((w.selected,key)) or Review(w,key)
                except Exception:
                    w.selected=before;raise
                self.choices[w.selected]=key;self.results[(w.selected,key)]=self.case
                c.packet=None;self.case.packet=None;self.packet.unlink(missing_ok=True)
            elif op=='checklist':
                c.update_checks(w,args['values'])
                if not c.packet:self.packet.unlink(missing_ok=True)
            elif op=='challenge':c.challenge(w,args['question'])
            elif op=='review':
                c.save(w,**args);self.packet.unlink(missing_ok=True)
            else:raise Guard('Unknown workspace action.')
            self.bump()
            return self.state()

class Pool:
    def __init__(self):
        self.directory=tempfile.TemporaryDirectory(prefix='vatnet_local_')
        self.items={};self.lock=threading.RLock()
    def get(self,key):
        with self.lock:
            for k,d in list(self.items.items()):
                if time.monotonic()-d.last>1800 and not d.busy():
                    shutil.rmtree(d.root,ignore_errors=True);del self.items[k]
            if key not in self.items:
                require(len(self.items)<6,'Close unused local sessions and restart the app.')
                self.items[key]=Desk(Path(self.directory.name)/uid())
            d=self.items[key];d.last=time.monotonic()
            return d
    def close(self):
        for d in self.items.values():d.closed=True
        for d in self.items.values():
            if d.task and d.task.is_alive():d.task.join(30)
        self.directory.cleanup()

