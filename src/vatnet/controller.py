"""A per-session serialized controller. Revisions separate stale browser actions."""
import threading
from .core import require,Guard,sha,uid
from .orchestration import Run

class Controller:
    def __init__(self):
        self.lock=threading.RLock(); self.run=None; self.revision=uid()
    def view(self):
        return dict(revision=self.revision,run=self.run.view() if self.run else None)
    def dispatch(self,action,payload,revision):
        with self.lock:
            require(revision==self.revision,"This view changed. Refresh to see the current run.")
            expected={'load':{'fixture','start','end','profile'},'analyze':set(),'select':{'id'},
                      'challenge':{'question'},'review':{'action','text','ack'},'export':set(),'clear':set()}
            require(isinstance(action,str) and action in expected and isinstance(payload,dict) and
                    set(payload)==expected[action],"Unknown action or unexpected fields.")
            r=self.run
            require(r or action in ('load','clear'),"Load packaged data first.")
            if action=='clear': self.run=None
            elif action=='load':
                self.run=Run(**payload)
            elif action=='select':
                require(r.graph and any(g['id']==payload['id'] for g in r.graph['groups']),"Select a current group.")
                if not r.group or payload['id']!=r.group['id']:
                    replacement=Run(**r.options)
                    replacement.analyze(payload['id'])
                    self.run=replacement
                else:return self.view()
            elif action=='analyze': r.analyze()
            elif action=='challenge': r.challenge(**payload)
            elif action=='review': r.review(**payload)
            elif action=='export': r.package()
            self.revision=uid()
            return self.view()
    def download(self,revision):
        with self.lock:
            require(revision==self.revision and self.run and self.run.packet,"No current review packet.")
            pack=self.run.package()
            require(sha(pack['content'])==pack['sha256'])
            return 'VATNet_'+self.run.trace.id[:8]+'_v'+str(len(self.run.history))+'.zip',pack['content']
