"""Small, reproducible regression tests for the city workspace."""
import io,json,tempfile,unittest,zipfile,contextlib
from pathlib import Path
from unittest.mock import patch
from src.vatnet.core import ROOT,Guard
from src.vatnet.city.desk import Desk
from src.vatnet.city.ingest import header,rate,amount,manifest,as_day
from tools.check_packet import verify

EX=ROOT/'data/examples'
BILLS=(EX/'invoices.csv').read_bytes()
FIRMS=(EX/'companies.csv').read_bytes()
MINI=b'seller_id,buyer_id,issue_date,net_amount\nAA,BB,2025-12-01,1.29\n'

class City(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d=Desk(Path(t.name)/'desk')
    def send(self,op,**args):
        return self.d.request(op,args,self.d.revision)
    def put(self,raw=BILLS,part='invoices'):
        return self.d.upload(self.d.revision,part,io.BytesIO(raw),len(raw))['info']['mapping']
    def job(self,op,ok=True,**args):
        self.send(op,**args)
        self.d.task.join(10)
        state=self.d.state()
        self.assertEqual(state['job']['status'],'done' if ok else 'error',state['job'])
        return state['run']
    def load(self,b=BILLS,reg=None,ok=True,**params):
        mp=self.put(b)
        if reg:self.put(reg,'companies')
        params.setdefault('mapping',mp)
        return self.job('import',ok,confirm=True,**params)
    def close(self):
        return self.send('review',action='CLOSE_REVIEW',text='Reviewed the rounding issue and requested support.',ack=True)['run']
    def test_totals_and_registry(self):
        r=self.load(reg=FIRMS);s=r['stats']
        self.assertEqual((s['count'],s['net'],s['difference'],s['isolates'],s['candidates']),(6,'12,880.00','0.01',1,1))
        self.assertEqual(r['meta']['reasons'],{'GROSS_MISMATCH':1,'STATUS_EXCLUDED':1})
        self.assertEqual(self.send('firms',query='FOXT')['rows'][0]['sent'],0)
        self.assertEqual(self.send('firm',code='ALPHA')['issued_net'],'2,980.00')
        self.assertEqual(self.send('firm',code='ALPHA')['received_net'],'1,230.00')
        self.assertEqual(self.send('invoice',ident='ROW-101')['delta'],1)
    def test_minimum(self):
        r=self.load(MINI)
        self.assertEqual(r['stats']['active'],2)
        self.assertEqual(r['stats']['checked'],0)
        self.assertIsNone(r['stats']['vat'])
        self.assertIsNone(r['stats']['difference'])
        self.assertEqual(self.send('page')['rows'][0]['id'],'ROW-0000001')
        with self.assertRaises(Guard):self.close()
    def test_alternate_delimiter(self):
        r=self.load((EX/'alternate_headers.csv').read_bytes(),fmt='DMY')
        self.assertEqual(r['stats']['net'],'580.00')
        self.assertEqual(r['stats']['warnings'],1)
    def test_manual_mapping_bom(self):
        r=self.load('\ufeffA|B|C|D|ignore\n11|22|2025-11-02|36|abcd\n'.encode(),
            mapping={'seller_id':0,'buyer_id':1,'issue_date':2,'net_amount':3},currency='VND')
        self.assertEqual(r['stats']['net'],'36.00')
        self.assertEqual(r['meta']['currency'],'VND')
    def test_vietnamese(self):
        r=self.load('Người bán\tNgười mua\tNgày lập\tTiền trước thuế\nA11\tB22\t2026-06-12\t50\n'.encode())
        self.assertEqual(r['stats']['net'],'50.00')
    def test_bad_map(self):
        self.assertIsNone(self.load(MINI,ok=False,mapping={'seller_id':0,'buyer_id':0,'issue_date':2,'net_amount':3}))
        with self.assertRaises(Guard):self.put(b'one,one\n1,2\n')
    def test_reject_duplicate_without_losing_previous(self):
        prev=self.load()
        r=self.load(BILLS+BILLS.splitlines()[1]+b'\n',ok=False)
        self.assertEqual(r['id'],prev['id'])
        self.assertIn('Duplicate',self.d.job['step'])
    def test_bad_data(self):
        self.load(MINI+b'A,C,2026-01-02\n',ok=False)
        r=self.load(MINI+b'ZZ,ZZ,2025-12-01,9\nAA,BB,2025-02-29,42\nBB,AA,2025-12-01,-9\n')
        self.assertEqual(r['meta']['reasons'],{'SELF_INVOICE':1,'INVALID_DATE':1,'INVALID_AMOUNT':1})
    def test_unknown_party(self):
        r=self.load(reg=FIRMS.replace(b'BRAVO',b'MISSING'))
        self.assertEqual(r['meta']['reasons']['UNKNOWN_PARTY'],3)
        self.load(reg=FIRMS+b'ALPHA,SVC\n',ok=False)
    def test_tax_currency_and_rounding(self):
        r=self.load(BILLS.replace(b'1420,142,',b'1420,143,').replace(b'CNY,5%',b'EUR,5%'))
        self.assertEqual(r['meta']['reasons']['VAT_MISMATCH'],1)
        self.assertEqual(r['meta']['reasons']['OTHER_CURRENCY'],1)
        self.assertEqual([rate(x) for x in ['10%','0.10','10','100.01%']],[1000,1000,1000,None])
        self.assertEqual(amount('9999999999.99'),999999999999)
        self.assertIsNone(amount('123.345'))
        self.assertIsNone(as_day('2025-02-29','ISO'))
    def test_half_up(self):
        r=self.load(BILLS.splitlines()[0]+b'\na,A,B,2024-02-29,0.05,0.01,0.06,CNY,10%,ACTIVE\n')
        self.assertEqual(r['stats']['vat'],'0.01')
    def test_limit_and_deactivated_session(self):
        with patch('src.vatnet.city.ingest.MAX_ROWS',1):self.load(ok=False)
        with patch('src.vatnet.city.ingest.MAX_FIRMS',2):self.load(ok=False)
        prev=self.d.revision
        self.put()
        with self.assertRaises(Guard):self.d.request('clear',{},prev)
        with self.assertRaises(Guard):self.send('import',mapping={},confirm=False)
        self.send('discard');self.assertFalse(list(self.d.root.iterdir()))
    def test_paged_lookup(self):
        r=self.load(MINI+b'AA,BB,2026-01-01,3.00\n'*52)
        self.assertEqual(r['stats']['net'],'157.29')
        self.assertTrue(self.send('page',scope='all',page=1)['more'])
        self.assertEqual(len(self.send('page',scope='edge',edge=['AA','BB'],page=2)['rows']),3)
        self.assertEqual(len(self.send('page',scope='all',query='ROW-0000053')['rows']),1)
    def test_grouping_limit_preserves_totals(self):
        # Connect every recipient elsewhere too, so some high-degree seller links are omitted from the projection.
        raw=MINI+''.join(f'XX,C{i},2026-01-01,1\nC{i},AA,2026-01-01,2\n' for i in range(50)).encode()
        r=self.load(raw);s=r['stats']
        self.assertLess(s['projected'],s['links'])
        self.assertEqual((s['active'],s['count'],s['net']),(53,101,'151.29'))
    def test_window_resets_decisions(self):
        self.load();self.close()
        r=self.job('window',start='2026-01-14',end='2026-01-14')
        self.assertFalse(r['history']);self.assertEqual(r['stats']['count'],1)
        r=self.job('window',start='2026-06-01',end='2026-07-01')
        self.assertIsNone(r['selected']);self.assertEqual(self.send('overview')['nodes'],0)
    def test_legal_and_history(self):
        self.load()
        r=self.send('challenge',question='Does this prove fraud?')['run']
        self.assertTrue(r['challenges'][0]['withheld'])
        r=self.send('review',action='REQUEST_MORE_EVIDENCE',text='Request an itemized invoice.',ack=True)['run']
        self.assertFalse(r['eligible'])
        with self.assertRaises(Guard):self.send('export')
        with self.assertRaises(Guard):self.send('challenge',question='What evidence?')
        self.assertEqual(len(self.close()['history']),2)
    def test_revision_and_group(self):
        r=self.load();g=r['selected'];self.close()
        other=next(x for x in self.send('groups')['items'] if x['id']!=g)
        self.assertFalse(self.send('select',group=other['id'])['run']['eligible'])
        self.assertTrue(self.send('select',group=g)['run']['eligible'])
        self.send('clear');self.assertIsNone(self.d.state()['run'])
    def test_packet_and_guard(self):
        self.load();self.close();self.job('export')
        with contextlib.redirect_stdout(io.StringIO()):verify(self.d.packet)
        with zipfile.ZipFile(self.d.packet,'a') as z:z.writestr('other','test')
        with self.assertRaises(ValueError):verify(self.d.packet)
        self.job('export',ok=False)
        self.d.win.dbpath.touch()
        with self.assertRaises(Guard):self.send('groups')
    def test_generator_manifest(self):
        m=manifest()
        self.assertEqual((m['companies'],m['input_rows'],m['excluded']),(20000,3000000,426))

