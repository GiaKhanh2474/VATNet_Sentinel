"""An in-memory, paired record-review bundle. No external or legal publication."""
import io
import json
import html
from zipfile import ZipFile,ZIP_DEFLATED
from ..core import digest,sha,money,require

def render_html(p,raw):
    esc=lambda x:html.escape(str(x))
    def table(head,rows):
        return '<table><thead><tr>'+''.join('<th>'+esc(h)+'</th>' for h in head)+'</tr></thead><tbody>'+''.join(
            '<tr>'+''.join('<td>'+esc(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table>'
    def para(s): return '<p>'+esc(s)+'</p>'
    snap=p['snapshot']; g=snap['summary']['group']; a=snap['claim']
    page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>VATNet Sentinel — Synthetic review</title><style>
body{color:#112e38;font:15px/1.55 system-ui,sans-serif;max-width:1160px;margin:34px auto;padding:0 4%;overflow-wrap:anywhere}
h1,h2{line-height:1.2}h2{margin-top:28px;color:#006657} aside{background:#e4f6f1;padding:14px;font-weight:bold}
table{border-collapse:collapse;width:100%;font:12px/1.5 system-ui; font-variant-numeric:tabular-nums}
td,th{padding:7px;border-bottom:1px solid #d8e2e8;text-align:left}th{background:#edf3f6}tr{break-inside:avoid}
pre{white-space:pre-wrap;font-size:11px} @media print{details{display:none}table{font-size:8pt}td,th{padding:3px}h2{break-after:avoid}}
</style><body><b>VATNET SENTINEL &nbsp; / &nbsp; LOCAL LAB</b><h1>Synthetic invoice review</h1>
<aside>Fictional data only. This worksheet records a human review. Legal conclusions are withheld. No external action was taken.</aside>"""
    page+=para(f"Run {snap['run_id']} · Group {g['number']:02d} · {p['window'][0]} to {p['window'][1]} · {p['created']}")
    page+=para(f"Snapshot {p['snapshot_hash']}")+para(f"Dataset {p['dataset']['dataset_hash']}")
    page+=para(f"{len(g['members'])} firms and {g['count']} incident invoices. Total invoiced net CNY {money(g['net'])}.")
    page+='<h2>Checked observation</h2>'+para(a['observation'])+para(a['answer'])
    page+='<h2>Record evidence</h2>'+''.join(para(x['source']+' / '+x['locator']+' / '+x['excerpt']) for x in snap['evidence']['records'])
    page+=para('Comparison records (same rate, nearest amount and date) — '+(', '.join(a['peers']) or 'None'))
    page+='<h2>Alternative and limitations</h2>'+para(a['alternative'])+para(a['gap'])+para(a['legal']+' Market conduct is not assessed.')
    page+='<h2>Human decisions</h2>'+table(['Version','Time (UTC)','Action','Rationale'],[(r['version'],r['at'],r['action'],r['rationale']) for r in p['reviews']])
    page+='<h2>Group scope</h2>'+table(['Direction','Relationships','Invoices','Net CNY'],[(k,x['edges'],x['count'],money(x['net'])) for k,x in snap['summary']['parts'].items()])
    page+='<h2>Agent activity before packaging</h2>'+table(['#','Time (UTC)','Step','Status','µs'],[(e['seq'],e['timestamp'],e['name'],e['status'],e['elapsed_us']) for e in p['events']])
    page+='<h2>Incident invoices</h2>'+table(['Invoice','Date','Seller','Buyer','Net CNY','VAT CNY','Gross CNY','Δ CNY'],
      [(r['id'],r['date'],r['s'],r['b'],money(r['net']),money(r['vat']),money(r['gross']),money(r['delta'])) for r in p['records']])
    return (page+'<details><summary>Full machine-readable copy</summary><pre id="payload">'+html.escape(raw.decode())+'</pre></details></body></html>').encode()

def export_dossier(payload):
    snap=payload['snapshot']; review=payload['reviews'][-1]
    require(snap['status']=='VERIFIED_WITH_ABSTENTIONS' and snap['evidence']['available'])
    require(digest(snap)==payload['snapshot_hash']==review['snapshot'] and review['action']=='CLOSE_REVIEW')
    require(all(e['run_id']==snap['run_id'] for e in payload['events']))
    require(sorted(r['id'] for r in payload['records'])==snap['summary']['records'])
    raw=json.dumps(payload,ensure_ascii=False,indent=2,allow_nan=False).encode()
    report=render_html(payload,raw)
    require(html.unescape(report.decode().split('<pre id="payload">',1)[1].split('</pre>')[0]).encode()==raw)
    files={'review.html':report,'review.json':raw}
    hashes={k:sha(v) for k,v in files.items()}
    files['SHA256SUMS.txt']=''.join(f'{v}  {k}\n' for k,v in hashes.items()).encode()
    stream=io.BytesIO()
    with ZipFile(stream,'w',ZIP_DEFLATED) as z:
        for name,blob in files.items():z.writestr(name,blob)
    with ZipFile(stream) as z:
        require(all(sha(z.read(k))==v for k,v in hashes.items()) and z.testzip() is None)
    return dict(content=stream.getvalue(),hashes=hashes,sha256=sha(stream.getvalue()))
