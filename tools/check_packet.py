"""Check a local review packet without extracting or executing it."""
import argparse
import html
import hashlib
import json
import zipfile
def check(ok):
    if not ok:raise ValueError('Inconsistent review packet.')
def sha(data):return hashlib.sha256(data).hexdigest()
def verify_city(z):
    import io,csv
    from decimal import Decimal
    guided='trace.csv' in z.namelist()
    check(sorted(z.namelist())==['SHA256SUMS.txt','lineage.csv','review.html','review.json']+(['trace.csv'] if guided else []))
    check(all(i.file_size<=(2_000_000_000 if i.filename=='lineage.csv' else 32_000_000) for i in z.infolist()))
    raw=z.read('review.json')
    report=z.read('review.html')
    check(html.unescape(report.decode().split('<pre id="payload">')[1].split('</pre>')[0])==raw.decode())
    p=json.loads(raw)
    check(p['schema']==('vatnet-city-review/3.0' if guided else 'vatnet-city-review/2.0') and p['publication'] is False)
    f=p['finding'];g=f['group'];run=f['run_id']
    check(not f['legal_citations'] and f['dataset']==p['dataset']['identity'])
    def snapshot(r):
        obj=[f,p['challenges']]+([r['checks']] if guided else [])
        return sha(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
    check(p['snapshot']==snapshot(p) and p['reviews'][-1]['snapshot']==p['snapshot'])
    check(p['reviews'][-1]['action']=='CLOSE_REVIEW')
    for i,x in enumerate(p['reviews']):
        check(x['version']==i+1 and x['snapshot']==snapshot(x))
        check(x['prior']==(p['reviews'][i-1]['id'] if i else None))
    check(all(event['run']==run for event in p['events']))
    digest=hashlib.sha256()
    with z.open('lineage.csv') as lines:
        for chunk in iter(lambda:lines.read(1024**2),b''):digest.update(chunk)
    lines=[f"{sha(report)}  review.html",f"{sha(raw)}  review.json"]
    if guided:
        trace=z.read('trace.csv')
        lines.append(f"{sha(trace)}  trace.csv")
        data=list(csv.DictReader(io.StringIO(trace.decode('utf-8'))))
        check(len(data)==len(f['guide']['trace']) and data)
        for row,ref in zip(data,f['guide']['trace']):
            check(row['invoice_id']==ref['id'] and row['seller_id']==ref['s'] and row['buyer_id']==ref['b'])
            check(row['issue_date']==ref['date'] and int(row['source_row'])==ref['row'] and Decimal(row['net_amount'])*100==ref['net'])
            for key,field in [('qty','quantity'),('lot','lot_ref'),('item','item_code'),('ack','acknowledged_units')]:
                check(row[field]==('' if ref.get(key) is None else str(ref[key])))
    lines.append(f"{digest.hexdigest()}  lineage.csv")
    check(z.read('SHA256SUMS.txt')==('\n'.join(lines)+'\n').encode())
    examples={x['id']:x for x in f['examples']}
    n=net=warn=last=0
    with z.open('lineage.csv') as lines:
        for row in csv.DictReader(io.TextIOWrapper(lines,encoding='utf-8',newline='')):
            ident=row['invoice_id']
            seq=int(row['source_row'])
            check(last<seq<=p['dataset']['count'] and f['window'][0]<=row['issue_date']<=f['window'][1])
            check(row['currency']==p['dataset']['currency'])
            last=seq
            amount=Decimal(row['net_amount'])
            delta=None
            if row['gross_difference']!='':
                delta=Decimal(row['gross_difference'])
                check(Decimal(row['gross_amount'])-amount-Decimal(row['vat_amount'])==delta and abs(delta)<=Decimal('0.01'))
            else:check(not row['gross_amount'] or not row['vat_amount'])
            if ident in examples:
                x=examples.pop(ident)
                check([seq,row['seller_id'],row['buyer_id'],amount*100,delta*100]==[x['row'],x['s'],x['b'],x['net'],x['delta']])
            n+=1;net+=amount;warn+=int(bool(delta))
    check(not examples and n==g['count'] and warn==g['flags'] and net==Decimal(g['net'].replace(',','')))
    print('OK -',run,'group',g['id'],'version',len(p['reviews']),n,'records')


def verify(path):
    with zipfile.ZipFile(path) as z:
        if 'lineage.csv' in z.namelist():return verify_city(z)
        check(sorted(z.namelist())==['SHA256SUMS.txt','review.html','review.json'])
        check(sum(i.file_size for i in z.infolist())<16000000)
        raw=z.read('review.json')
        report=z.read('review.html')
        check(z.read('SHA256SUMS.txt')==f"{sha(report)}  review.html\n{sha(raw)}  review.json\n".encode())
    page=report.decode('utf-8')
    check(html.unescape(page.split('<pre id="payload">')[1].split('</pre>')[0])==raw.decode('utf-8'))
    p=json.loads(raw);s=p['snapshot'];g=s['summary']['group']
    check(p['snapshot_hash']==sha(json.dumps(s,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()))
    check(p['reviews'][-1]['snapshot']==p['snapshot_hash'] and p['reviews'][-1]['action']=='CLOSE_REVIEW')
    check(p['formal_release_allowed'] is False and not p['external_legal_citations'])
    check(all(e['run_id']==s['run_id'] for e in p['events']))
    check(sum(r['net'] for r in p['records'])==g['net'])
    check(sorted(r['id'] for r in p['records'])==s['summary']['records'])
    print('OK -',s['run_id'],'group',g['number'],'version',p['reviews'][-1]['version'],len(p['records']),'records')
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('packet')
    try:verify(cli.parse_args().packet)
    except (OSError,ValueError,KeyError,IndexError,TypeError,zipfile.BadZipFile,RuntimeError) as e:
        cli.error('Invalid or unreadable packet. '+str(e))
