"""Guided review acceptance tests, including negative and incomplete-data cases."""
import unittest,io,tempfile,contextlib,json,zipfile
from pathlib import Path
from src.vatnet.core import Guard,ROOT
from src.vatnet.city.desk import Desk
from tools.check_packet import verify

def simple(rows):
    return ('invoice_id,seller_id,buyer_id,issue_date,net_amount,item_code,quantity,contract_unit_net,acknowledged_units,lot_ref\n'+rows).encode()

class Guidance(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.d=Desk(Path(tmp.name)/'review')
    def call(self,op,**a):return self.d.request(op,a,self.d.revision)
    def job(self,op,**a):
        self.call(op,**a);self.d.task.join(10)
        state=self.d.state()
        self.assertEqual(state['job']['status'],'done',state['job'])
        return state['run']
    def csv(self,raw):
        m=self.d.upload(self.d.revision,'invoices',io.BytesIO(raw),len(raw))
        return self.job('import',mapping=m['info']['mapping'],confirm=True)
    def focus(self,k):
        row=self.call('signals',kind=k)['items'][0]
        return self.call('select',group=row['group'],key=row['key'])['run']
    def close(self):
        return self.call('review',action='CLOSE_REVIEW',text='Documented the simulated review and its limits.',ack=True)['run']
    def test_demo_checks(self):
        r=self.job('demo')
        self.assertEqual(r['guide_info']['counts'],{'cent':1,'loop':1,'repeat':1,'short':2,'new':1,'relay':1,'price':1})
        self.assertEqual((r['meta']['count'],r['meta']['companies'],r['stats']['candidates']),(52,24,7))
        self.assertEqual(r['summary']['guide']['kind'],'loop')
        self.assertEqual(r['summary']['group']['flags'],0)
        self.assertEqual(len(r['graph']['rows']),4)
    def test_all_examples_have_grounded_evidence(self):
        r=self.job('demo')
        for kind in r['guide_info']['order']:
            data=self.focus(kind)
            g=data['summary']['guide']
            self.assertEqual(g['kind'],kind)
            self.assertEqual(len(g['steps']),3)
            self.assertTrue(g['alternative'] and g['basis'] and g['request'] and g['meaning'])
            for ref in g['trace']:
                self.assertEqual(ref,self.call('invoice',ident=ref['id']))
            self.close();self.job('export')
            with contextlib.redirect_stdout(io.StringIO()):verify(self.d.packet)
    def test_relay(self):
        self.job('demo');f=self.focus('relay')['summary']['guide']
        self.assertEqual(f['context']['middles'],3);self.assertEqual(f['context']['counts'],[3]*3)
        self.assertEqual(len(f['trace']),6)
        q=self.job('window',start='2026-01-01',end='2026-02-01')
        self.assertFalse(q['guide_info']['counts'].get('relay'))
    def test_search_and_negative_control(self):
        self.job('demo')
        for query in ['KITE','LOT-104','INV-1003']:
            self.assertEqual(self.call('signals',query=query)['items'][0]['kind'],'loop')
        self.assertFalse(self.call('signals',query='LOT-550')['items'])
        self.assertEqual(self.call('page',scope='all',query='INV-1001')['rows'][0]['signal_count'],1)
        self.assertEqual(self.call('signals',kind='loop',group='G001')['total'],1)
    def test_nonconsecutive_evidence(self):
        r=self.csv(simple('A,AA,BB,2026-01-01,120,A1,4,30,4,B-22\nB,BB,CC,2026-01-02,120,A1,4,30,4,B-22\nC,CC,AA,2026-01-03,120,A1,4,30,,B-22\n'))
        self.assertEqual(r['stats']['checked'],0)
        self.assertTrue(r['summary']['group']['candidate'])
        self.assertIn('missing',r['summary']['guide']['limits'][0])
        self.close();self.job('export')
        with contextlib.redirect_stdout(io.StringIO()):verify(self.d.packet)
    def test_open_cycle_and_blank_receipt(self):
        r=self.csv(simple('A,AA,BB,2026-01-01,120,A1,4,30,,B-22\nB,BB,CC,2026-01-02,120,A1,4,30,,B-22\nC,CC,AA,2026-01-03,120,A1,4,30,,B-23\n'))
        self.assertFalse(r['focus']);self.assertFalse(r['guide_info']['coverage']['short'])
        with self.assertRaises(Guard):self.close()
    def test_cutoffs(self):
        r=self.csv(simple('A,AA,BB,2026-01-01,125,A1,4,25,2,B-22\nB,BB,CC,2026-01-02,124.99,A1,4,25,3,B-22\nC,CC,AA,2026-02-01,100,A1,4,25,4,B-22\n'))
        self.assertEqual(r['guide_info']['counts'],{'short':1,'price':1})
    def test_duplicate_within_30_days(self):
        t='X,AA,BB,2026-01-01,100,SKU,4,25,4,A\n'
        r=self.csv(simple(t+t.replace('X,','Y,').replace('01-01','01-31')))
        self.assertEqual(r['guide_info']['counts'],{'repeat':1})
        r=self.csv(simple(t+t.replace('X,','Y,').replace('01-01','02-01')))
        self.assertFalse(r['guide_info']['counts'])
    def test_no_signal_is_not_clearance(self):
        r=self.csv(simple('A,AA,BB,2026-03-02,1,XX,foo,1,bad,NOT VALID\n'))
        self.assertEqual(r['meta']['accepted'],1);self.assertEqual(len(r['meta']['unusable_fields']),3)
        self.assertIsNone(r['summary']['guide'])
        self.assertEqual(r['guide_info']['coverage']['price'],0)
    def test_decline_and_agent(self):
        r=self.job('demo')
        for phrase,key in [('What else could explain this?','other'),('What documents are missing?','documents'),('Does this prove fraud?','legal'),('Why was this selected?','why')]:
            ans=self.call('challenge',question=phrase)['run']['challenges'][-1]
            self.assertEqual(ans['intent'],key)
            if key=='legal':self.assertTrue(ans['withheld'])
            if key=='other':self.assertIn('buyback',ans['answer'])
            if key=='documents':self.assertIn('receipt',ans['answer'])
    def test_saved_checklist_reopens(self):
        r=self.job('demo');self.close();self.job('export')
        r=self.call('checklist',values=['matched','conflict','missing'])['run']
        self.assertFalse(r['eligible']);self.assertFalse(self.d.packet.exists())
        self.assertIn('second review',r['next_action'])
        with self.assertRaises(Guard):self.job('export')
        self.close();self.job('export')
        with contextlib.redirect_stdout(io.StringIO()):verify(self.d.packet)
        with zipfile.ZipFile(self.d.packet) as z:
            self.assertEqual(len(z.read('trace.csv').splitlines()),5)
            self.assertIn('Still inconsistent',z.read('review.html').decode())
            self.assertEqual(len(json.loads(z.read('review.json'))['reviews']),2)
    def test_separate_reviews(self):
        self.job('demo');a=self.focus('repeat')
        self.call('checklist',values=['matched','matched','matched']);self.close()
        b=self.focus('short')
        self.assertEqual(a['selected'],b['selected']);self.assertNotEqual(a['focus'],b['focus'])
        self.assertFalse(b['history']);self.assertEqual(b['checks'],['open']*3)
        self.assertTrue(self.focus('repeat')['eligible'])
    def test_wrong_group_and_bad_checklist(self):
        r=self.job('demo')
        with self.assertRaises(Guard):self.call('select',group='G005',key=r['focus'])
        with self.assertRaises(Guard):self.call('checklist',values=['matched','no','unknown'])
        self.assertEqual(self.d.state()['run']['selected'],r['selected'])
    def test_window_boundary(self):
        r=self.job('demo')
        self.call('checklist',values=['matched','matched','missing'])
        r=self.job('window',start='2026-03-12',end='2026-03-14')
        self.assertFalse(r['guide_info']['counts'].get('loop'))
        self.assertFalse(r['decisions'])

