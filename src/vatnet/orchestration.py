from time import perf_counter_ns,monotonic
from .core import uid,digest,require,CONFIG,now,check_window,Guard
from .data.validation import validate_dataset
from .analytics.graph import build_graph
from .analytics.candidates import summarize_group
from .agent.explanation import classify,explain,validate_question
from .agent.verification import verify_explanation
from .evidence.retrieval import retrieve_evidence
from .persistence.events import Trace
from .review.service import decision
from .export.dossier import export_dossier

class Run:
    def __init__(self,fixture,profile,start,end):
        require(profile in ('local','records'),"Unsupported profile.")
        check_window(start,end)
        self.options=dict(fixture=fixture,profile=profile,start=start,end=end)
        self.trace=Trace('LOCAL_ML' if profile=='local' else 'DEGRADED')
        self.data=self.trace.call('VALIDATING',validate_dataset,fixture)
        self.graph=None; self.group=None; self.summary=None
        self.history=[]; self.snapshot=None; self.snapshot_hash=None; self.packet=None
        self.challenged=False; self.created=now(); self.analysis_ms=None
        self.trace.stage='READY'
    def analyze(self,selected=None):
        t=self.trace; o=self.options
        require(self.graph is None and t.stage=='READY')
        self.graph=t.call('ANALYZING',build_graph,self.data,o['start'],o['end'])
        g=self.graph
        if selected is None:
            selected=g['candidates'][0] if g['candidates'] else next((x['id'] for x in g['groups']),None)
        self.group=next((x for x in g['groups'] if x['id']==selected),None)
        require(self.group or (selected is None and not g['groups']),"Unknown group for this date range.")
        if self.group:
            self.summary=t.call('ANALYZING',summarize_group,g,self.group)
        if self.group and self.group['candidate']:
            self.find('Why was this group selected?')
        else:
            t.stage='COMPLETE'; t.record('No review trigger','SUCCEEDED','STATE')
        self.analysis_ms=round((monotonic()-t.start)*1000)
    def find(self,question):
        t=self.trace; profile=self.options['profile']
        evidence=t.call('RETRIEVING',retrieve_evidence,self.data,self.summary,profile)
        tick=perf_counter_ns()
        try:
            intent=classify(question) if evidence['available'] else 'why'
            draft=explain(self.graph,self.summary,evidence,intent)
        except (ArithmeticError,LookupError,RuntimeError,ImportError,OSError):
            if not evidence['available']: raise
            t.record('Local model unavailable','FAILED','MODEL',(perf_counter_ns()-tick)//1000)
            t.mode='DEGRADED'; profile='records'
            evidence=t.call('DEGRADED',retrieve_evidence,self.data,self.summary,profile)
            tick=perf_counter_ns(); intent='why'
            draft=explain(self.graph,self.summary,evidence,intent)
        t.stage='EXPLAINING' if evidence['available'] else 'DEGRADED'
        t.record('Local intent model / '+intent if evidence['available'] else 'Record fallback',
                'SUCCEEDED','MODEL' if evidence['available'] else 'STATE', (perf_counter_ns()-tick)//1000)
        snap=t.call('VERIFYING' if evidence['available'] else 'DEGRADED',verify_explanation,self.data,self.graph,
                    self.summary,evidence,draft,profile,t.id)
        self.snapshot_hash=digest(snap); self.snapshot=snap; self.packet=None
        t.stage='REVIEW_PENDING'
    def challenge(self,question):
        require(self.snapshot and not self.challenged and not self.history and self.trace.mode=='LOCAL_ML',
                "Start a new analysis for another challenge. Reviewed findings are locked.")
        validate_question(question)  # input guard before consuming a tool call
        self.trace.op=uid(); self.find(question); self.challenged=True
    def review(self,action,text,ack):
        t=self.trace; t.guard()
        require(self.snapshot and t.stage in ('REVIEW_PENDING','REVIEWED','EXPORTED'),"Select a review candidate.")
        require(digest(self.snapshot)==self.snapshot_hash)
        row=decision(action,text,ack,self.snapshot_hash,self.history)
        self.history.append(row); self.packet=None
        t.op=uid(); t.stage='REVIEWED'; t.record(action,'SUCCEEDED','HUMAN')
    def eligible(self):
        return bool(self.trace.mode=='LOCAL_ML' and self.trace.stage in ('REVIEWED','EXPORTED')
               and self.snapshot and self.snapshot['evidence']['available'] and self.history
               and self.history[-1]['action']=='CLOSE_REVIEW' and self.history[-1]['snapshot']==self.snapshot_hash)
    def package(self):
        t=self.trace; t.guard()
        require(self.eligible(),"A current closed review with verified record evidence is required.")
        snap=self.snapshot
        data=validate_dataset(self.options['fixture'])
        g=build_graph(data,self.options['start'],self.options['end'])
        require(self.graph==g and data==self.data)
        verified=verify_explanation(data,g,self.summary,snap['evidence'],snap['claim'],self.options['profile'],t.id)
        require(self.snapshot_hash==digest(snap)==digest(verified))
        if self.packet:
            require(self.packet['review_id']==self.history[-1]['id'])
            return self.packet
        t.op=uid()
        support=set(self.summary['records'])
        payload=dict(scope="LOCAL_SYNTHETIC_RECORD_REVIEW_ONLY",created=now(),dataset=data['manifest'],config=CONFIG,
                window=[g['start'],g['end']],snapshot_hash=self.snapshot_hash,snapshot=snap,
                records=[r for r in g['rows'] if r['id'] in support],amount_unit="CNY cents",rate_unit="percent",
                comparison_records=[r for r in g['rows'] if r['id'] in snap['claim']['peers']],
                reviews=list(self.history),events=list(t.events),cutoff="Before export_dossier started",
                external_legal_citations=[],formal_release_allowed=False)
        packet=t.call('REVIEWED',export_dossier,payload)
        packet['review_id']=self.history[-1]['id']
        self.packet=packet; t.stage='EXPORTED'
        return packet
    def view(self):
        t=self.trace; d=self.data
        return dict(id=t.id,created=self.created,mode=t.mode,stage=t.stage,options=self.options,
                manifest=d['manifest'],registry=d['registry'],accepted=len(d['records']),total=d['total'],
                rejected=d['rejected'],warnings=d['warnings'],events=t.events,graph=self.graph,group=self.group,
                summary=self.summary,snapshot=self.snapshot,snapshot_hash=self.snapshot_hash,history=self.history,
                eligible=self.eligible(),challenged=self.challenged,config=CONFIG,calls=t.calls,ms=self.analysis_ms,
                remaining=max(0,int(CONFIG['ttl_seconds']-(monotonic()-t.start))))
