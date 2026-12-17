from time import perf_counter_ns,monotonic
from ..core import uid,now,digest,CONFIG,require,Guard

TOOLS=('validate_dataset','build_graph','summarize_group','retrieve_evidence','verify_explanation','export_dossier')
class Trace:
    def __init__(self,mode):
        self.id=uid(); self.op=uid(); self.events=[]; self.mode=mode
        self.start=monotonic(); self.calls=0; self.stage='READY'
    def record(self,name,status,kind='TOOL',elapsed=0,refs=(),out=None):
        self.events.append(dict(seq=len(self.events)+1,event_id=uid(),run_id=self.id,operation_id=self.op,
           timestamp=now(),stage=self.stage,mode=self.mode,kind=kind,name=name,status=status,
           elapsed_us=elapsed,source_ids=list(refs),version=CONFIG['version'],output_hash=out))
    def guard(self):
        require(monotonic()-self.start<CONFIG['ttl_seconds'],"The ten-minute run expired. Start a new analysis.")
    def call(self,stage,fn,*args):
        self.guard()
        name=fn.__name__
        require(name in TOOLS and self.calls<CONFIG['max_calls'],"Tool budget exhausted or action unavailable.")
        self.stage=stage; self.calls+=1; self.record(name,'STARTED')
        tick=perf_counter_ns()
        try:
            val=fn(*args)
            h=digest(val if name!='export_dossier' else val['hashes'])
            self.guard()
            require(perf_counter_ns()-tick<15000000000,"The local tool timed out.")
        except Exception:
            self.record(name,'FAILED',elapsed=(perf_counter_ns()-tick)//1000)
            self.stage='FAILED'
            raise
        refs=[r['id'] for r in val['records']] if name=='retrieve_evidence' else []
        self.record(name,'SUCCEEDED',elapsed=(perf_counter_ns()-tick)//1000,refs=refs,out=h)
        return val
