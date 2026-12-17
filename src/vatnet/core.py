"""Common identities and safe user errors for the local lab."""
import hashlib
import json
import uuid
from datetime import datetime, timezone, date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERSION = "1.0.0-lab"
CONFIG = {"version":VERSION, "money":"integer cents / half up", "gross_tolerance_cents":1,
          "grouping":"Louvain-count-local-v1", "resolution":"1.0", "seed":42,
          "min_members":2, "min_incident_warnings":1, "layout_seed":43,
          "intent":"MNB-v1", "peers":"KNN-v1", "external_provider":False,
          "max_calls":16, "ttl_seconds":600, "max_challenges":1, "retries":0}
class Guard(ValueError):
    """A safe message, never constructed from a user submission."""

def require(condition, message="Integrity check failed. Start a fresh analysis."):
    if not condition:
        raise Guard(message)

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',',':'), allow_nan=False).encode()

def sha(data):
    return hashlib.sha256(data).hexdigest()

def digest(value):
    return sha(canonical(value))

def uid():
    return str(uuid.uuid4())

def now():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')

def money(cents):
    q,r=divmod(abs(cents),100)
    return ('-' if cents<0 else '')+f'{q:,}.{r:02d}'

def check_window(start,end):
    try:
        for v in (start, end):
            require(isinstance(v,str) and date.fromisoformat(v).isoformat()==v)
        require("2026-01-01"<=start<=end<="2026-12-31")
    except (TypeError, ValueError):
        raise Guard("Choose an ordered pair of dates within 2026.") from None
