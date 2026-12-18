import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import Handler
from src.vatnet.core import require, uid
from src.vatnet.city import ingest
from src.vatnet.city.desk import Desk, Pool
from src.vatnet.persistence.repository import Sessions


class HostedDesk(Desk):
    def start(self, op, params):
        require(op != 'metro', 'Metro 2026 needs the downloadable local app because it uses about 2 GB of temporary storage. Use the guided demo or a small CSV on this hosted copy.')
        return super().start(op, params)


class HostedPool(Pool):
    def get(self, key):
        with self.lock:
            for k, d in list(self.items.items()):
                if time.monotonic() - d.last > 1800 and not d.busy():
                    shutil.rmtree(d.root, ignore_errors=True)
                    del self.items[k]
            if key not in self.items:
                idle = sorted((d.last, k) for k, d in self.items.items() if not d.busy())
                while len(self.items) >= 6 and idle:
                    _, old = idle.pop(0)
                    shutil.rmtree(self.items[old].root, ignore_errors=True)
                    del self.items[old]
                require(len(self.items) < 6, 'The hosted demo is busy. Try again in a minute.')
                self.items[key] = HostedDesk(Path(self.directory.name) / uid())
            d = self.items[key]
            d.last = time.monotonic()
            return d


HOSTED_BYTES = 4_000_000
ingest.MAX_BYTES = HOSTED_BYTES
ingest.REGISTRY_BYTES = HOSTED_BYTES
LIMITS = dict(
    bytes=HOSTED_BYTES,
    download='https://github.com/GiaKhanh2474/VATNet_Sentinel/archive/refs/heads/main.zip',
    repo='https://github.com/GiaKhanh2474/VATNet_Sentinel',
)
SESSIONS = Sessions()
POOL = HostedPool()


class Facade:
    def __init__(self):
        self.sessions = SESSIONS
        self.pool = POOL
        self.limits = LIMITS
        self.host = ''
        self.url = ''


class handler(Handler):
    def __init__(self, request, client_address, server):
        super().__init__(request, client_address, Facade())

    def route(self):
        host = self.headers.get('X-Forwarded-Host') or self.headers.get('Host', '')
        proto = (self.headers.get('X-Forwarded-Proto') or 'https').split(',')[0].strip()
        self.server.host = self.headers.get('Host', '')
        self.server.url = proto + '://' + host
        return super().route()
