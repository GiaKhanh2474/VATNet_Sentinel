"""First-party record evidence. The reference catalog is for manual browsing only."""
from ..core import ROOT,sha,digest,require,money
import json

BASE=ROOT/'data'/'reference'
def catalog():
    raw=(BASE/'catalog.json').read_bytes()
    require(sha(raw)=='8e4d4462b9113a936c88f1ca14791b82e31e2462f99afc9cc3fbf92dcf134d8a',
            "The reference catalog does not match this build.")
    return json.loads(raw)

def retrieve_evidence(data,summary,profile):
    # This build pins the supplied legal file at zero admitted passages.
    require((BASE/'approved_passages.jsonl').read_bytes()==b'',
            "External evidence has changed. This lab cannot admit new legal material.")
    docs=[]
    if profile=='local':
        for r in data['records']:
            if r['id'] not in summary['group']['warnings']: continue
            docs.append(dict(id=r['id'],source='invoices.csv',locator=f"Data row {r['row']} (header excluded)",
                             sha256=data['manifest']['files']['invoices.csv']['sha256'],
                             record_hash=digest(r),type='Synthetic invoice',jurisdiction='Fictional',
                             excerpt=f"{r['date']} · {r['s']} → {r['b']} · Net CNY {money(r['net'])} · VAT CNY {money(r['vat'])} · Gross CNY {money(r['gross'])}"))
    return dict(records=docs,legal_status='UNAVAILABLE',legal_citations=[],
                scope='Record arithmetic only',available=bool(docs))
