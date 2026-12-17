"""Transient browser sessions with bounded retention. Restart clears everything."""
import secrets
import threading
from time import monotonic
from ..controller import Controller
from ..core import require

class Sessions:
    def __init__(self):
        self.items={}; self.lock=threading.Lock()
    def open(self,sid,create=False):
        with self.lock:
            t=monotonic()
            self.items={k:v for k,v in self.items.items() if t-v[0]<1800}
            if sid not in self.items:
                require(create,"Session expired. Refresh this page.")
                require(len(self.items)<24,"Local session limit reached. Close the lab and restart.")
                sid=secrets.token_hex(32)
                self.items[sid]=(t,Controller(),secrets.token_hex(24))
            _,ctl,csrf=self.items[sid]
            self.items[sid]=(t,ctl,csrf)
            return sid,ctl,csrf
