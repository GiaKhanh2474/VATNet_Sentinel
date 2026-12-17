"""Run against one extracted, unmodified synthetic City or National pair in a temporary workspace."""
from pathlib import Path
import time,json,io,sys,tempfile,threading,http.client,platform,zipfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from app import Server
from tools.extract_city import extract
from tools.check_packet import verify

def test(server,tmp):
    def raw(method,route,body=None,headers=None):
        conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=240)
        try:
            conn.request(method,route,body,headers or {})
            reply=conn.getresponse()
            blob=reply.read()
            if reply.status!=200:raise ValueError((route,reply.status,blob[:260]))
            return blob,reply.getheader('Set-Cookie')
        finally:conn.close()
    for url in ['/','/city.js','/city.css','/graph.js','/ui.css','/preview.json','/classic','/health','/examples/invoices.csv','/walkthrough/invoices.csv','/walkthrough/companies.csv']:
        assert raw('GET',url)[0]
    state,cookie=raw('GET','/city/bootstrap')
    state=json.loads(state)
    headers={'Cookie':cookie.split(';')[0],'Origin':server.url,'X-Sentinel':state['csrf']}
    rev=state['revision']
    def call(op,**args):
        nonlocal rev
        msg=json.dumps(dict(action=op,payload=args,revision=rev)).encode()
        blob=raw('POST','/city/action',msg,{**headers,'Content-Type':'application/json'})[0]
        if op=='download':return blob
        ans=json.loads(blob)
        rev=ans.get('revision',rev)
        return ans
    def put(part,path):
        nonlocal rev
        with path.open('rb') as inp:
            a=json.loads(raw('POST','/city/upload/'+part,inp,{**headers,'Content-Type':'application/octet-stream',
              'X-Deidentified':'yes','X-Revision':rev,'Content-Length':str(path.stat().st_size)})[0])
        rev=a['revision']
        return a['info']['mapping']
    def job(op,**args):
        call(op,**args)
        t=time.monotonic()
        while time.monotonic()-t<1800:
            j=call('poll')['job']
            if j['status']=='error':raise AssertionError(j)
            if j['status']=='done':
                print(op,j['seconds'],'seconds',flush=True)
                return call('state')['run'],j['seconds']
            time.sleep(.4)
        raise TimeoutError(op)

    mode=sys.argv[1]
    spec=json.loads((ROOT/'docs/scale_check.json').read_text())['scenarios'][mode]
    folder=Path(sys.argv[2])
    from src.vatnet.city.ingest import file_hash
    for table,tag in [('invoices','invoice_sha256'),('companies','registry_sha256')]:
        if file_hash(folder/(table+'.csv'))!=spec['inputs'][tag]:
            raise ValueError('Use the original unmodified pair for this test. Unexpected source file: '+table)
    st=time.time()
    mapping=put('invoices',folder/'invoices.csv')
    put('companies',folder/'companies.csv')
    assert len(mapping)==15 and mapping['invoice_id']==0 and mapping['seller_id']==2
    print("HTTP staging",mode,round(time.time()-st,2),mapping,flush=True)
    run,seconds=job('import',mapping=mapping,fmt='ISO',currency='CNY',confirm=True)
    s=run['stats'];m=run['meta']
    print('Window summary',s,'initial',run['selected'],flush=True)
    assert m['kind']=='Imported CSV' and all(m[k]==v for k,v in spec['inputs'].items())
    assert s==spec['stats'],s
    assert run['guide_info']['counts']==spec['checks']
    assert run['guide_info']['coverage']==spec['coverage']
    assert call('groups',only=True)['total']==s['candidates']
    assert call('overview')['edges'] and call('links')['rows']
    assert call('page',scope='warnings')['rows']
    print('Starting trace checks',flush=True)
    heads=[spec['example']]
    assert call('signals',kind='repeat',query=spec['repeat'])['total']>0
    for kind in run['guide_info']['order']:
        tab=call('signals',kind=kind)
        found=tab['items'][0]
        assert tab['total']==run['guide_info']['counts'][kind]
        state=call('select',group=found['group'],key=found['key'])['run']
        assert state['summary']['guide']['kind']==kind
    print('Patterns',run['guide_info']['counts'],flush=True)
    match=call('signals',kind='loop',query=heads[0]['id'])['items'][0]
    g=match['group']
    trial=call('select',group=g,key=match['key'])['run']
    print('Guide',trial['summary']['guide']['observation'])
    assert trial['summary']['guide']['trace'][0]['lot']==heads[0]['lot_ref']
    call('checklist',values=['matched','missing','conflict'])
    print('Opening circuit',g,'members',trial['summary']['group'],'example',heads[0],flush=True)
    assert trial['summary']['group']['candidate'] and trial['graph']['edges']
    assert call('page',scope='all',query=heads[0]['id'])['rows'][0]['s']==heads[0]['seller']
    assert call('groups',only=True,query=heads[0]['seller'])['items'][0]['id']==g
    response=call('challenge',question='Compare similar invoices')['run']['challenges'][0]
    assert response['intent']=='peers' and len(response['peers'])==3
    result=call('review',action='CLOSE_REVIEW',text='Synthetic test of the selected invoice and network trace.',ack=True)
    assert result['run']['eligible']
    job('export')
    packet=tmp/'review.zip'
    packet.write_bytes(call('download'))
    verify(packet)
    filterrun,sec=job('window',start='2026-01-01',end='2026-03-31')
    assert 0<filterrun['stats']['count']<s['count'] and not filterrun['history']
    assert call('clear')['run'] is None
    assert filterrun['stats']['count']==spec['quarter']
    print('PASS',mode,flush=True)
if __name__=='__main__':
    if len(sys.argv)!=3 or sys.argv[1] not in ('city','national') or not __debug__:
        raise SystemExit('Usage: python3 tools/test_scenarios.py city|national /folder/with/extracted/csv/files')
    with tempfile.TemporaryDirectory() as temp, Server(0) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:test(server,Path(temp))
        finally:server.shutdown();thread.join()

