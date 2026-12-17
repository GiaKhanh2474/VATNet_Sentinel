"""Full integration check over loopback HTTP. Requires temporary storage for two ledgers and one source CSV."""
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
    for url in ['/','/city.js','/city.css','/graph.js','/ui.css','/preview.json','/classic','/health','/examples/invoices.csv']:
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
    print('Testing bundled data',flush=True)
    run,seconds=job('metro')
    st=run['stats']
    print(st,run['selected'],flush=True)
    assert run['meta']['companies']==20000 and run['meta']['count']==3000000
    assert st['count']==2999574 and st['links']==st['projected']==200000
    assert st['warnings']==30 and st['groups']==200 and st['candidates']==33
    assert st['net']=='146,785,782,481.01'
    assert run['selected']=='G079' and run['summary']['group']['count']==16772
    assert len(call('page',scope='warnings')['rows'])==25
    assert call('groups',only=True)['total']==33 and call('overview')['edges']
    assert call('invoice',ident='INV-2925930')['delta']==-1
    assert call('firm',code='FIRM-10542')['links']>0
    assert call('links')['rows']
    assert call('firms',query='FIRM-10542')['rows'][0]['id']=='FIRM-10542'
    response=call('challenge',question='Compare similar invoices')['run']['challenges'][0]
    assert response['intent']=='peers' and len(response['peers'])==3
    for act in ['REQUEST_MORE_EVIDENCE','CLOSE_REVIEW']:
        result=call('review',action=act,text='Checked the synthetic rounding difference and the available records.',ack=True)
        assert result['run']['eligible']==(act=='CLOSE_REVIEW')
    job('export')
    packet=tmp/'review.zip'
    packet.write_bytes(call('download'))
    with zipfile.ZipFile(packet) as z:
        assert len(z.read('lineage.csv').splitlines())==16773 and z.testzip() is None
    new,window_seconds=job('window',start='2026-03-01',end='2026-03-31')
    assert 0<new['stats']['count']<st['count'] and not new['eligible'] and not new['history']
    print('Testing CSV through upload endpoint',flush=True)
    file=extract(tmp/'metro.csv')
    before=time.perf_counter()
    mp=put('invoices',file)
    put('companies',ROOT/'data/city/companies.csv')
    staged=round(time.perf_counter()-before,3)
    rerun,other=job('import',mapping=mp,fmt='ISO',currency='CNY',confirm=True)
    assert rerun['stats']==st and rerun['selected']==run['selected']
    assert rerun['summary']['group']==run['summary']['group']
    assert rerun['meta']['kind']=='Imported CSV'
    print('All full-window summary fields matched.',flush=True)
    sample=ROOT/'data/examples'
    for name,fmt,count in [('invoices.csv','ISO',6),('alternate_headers.csv','DMY',3)]:
        mp=put('invoices',sample/name)
        small,_=job('import',mapping=mp,fmt=fmt,currency='CNY',confirm=True)
        assert small['stats']['count']==count
    assert call('clear')['run'] is None
    verify(packet)
    print(json.dumps(dict(platform=platform.system(),python=platform.python_version(),metro_seconds=seconds,
        march_seconds=window_seconds,march_count=new['stats']['count'],upload_bytes=file.stat().st_size,stage_seconds=staged,
        csv_job_seconds=other,summary=st,group=run['summary']['group'],source_rows=run['meta']['count'],
        tests='Two full runs, all summary fields equal. Packet checked. Examples imported. Session cleared.'),indent=2))
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as temp, Server(0) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:test(server,Path(temp))
        finally:server.shutdown();thread.join()

