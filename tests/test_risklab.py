import unittest, math, json, threading, urllib.request, urllib.error
from pathlib import Path
from risklab.numerics import regression,taylor_exp,trapezoid,simpson,phi,survival
from risklab.model import analyze
from risklab.data import parse_csv,parse_period
from main import Handler,ThreadingHTTPServer
DEMO=(Path(__file__).resolve().parents[1]/'data/demo_sintetico.csv').read_text()
class NumericsTests(unittest.TestCase):
    def test_regression_exact(self):
        a,b,s,r=regression([1,2,3,4],[3,5,7,9]); self.assertAlmostEqual(a,1); self.assertAlmostEqual(b,2); self.assertAlmostEqual(s,0); self.assertAlmostEqual(r,1)
    def test_regression_constant(self):
        with self.assertRaises(ValueError): regression([1,1,1],[1,2,3])
    def test_taylor_zero(self): self.assertEqual(taylor_exp(0,8),1)
    def test_taylor_convergence(self): self.assertLess(abs(taylor_exp(.2,6)-math.exp(.2)),abs(taylor_exp(.2,2)-math.exp(.2)))
    def test_trapezoid_linear(self): self.assertAlmostEqual(trapezoid(lambda x:2*x+1,0,2,10),6)
    def test_simpson_cubic(self): self.assertAlmostEqual(simpson(lambda x:x**3,0,2,8),4)
    def test_simpson_odd(self):
        with self.assertRaises(ValueError): simpson(phi,0,5,7)
    def test_normal(self): self.assertAlmostEqual(simpson(phi,0,10,512),.5,places=10)
    def test_period(self): self.assertEqual(parse_period('03Ago26'),'2026-08-03')
    def test_csv_invalid(self):
        with self.assertRaises(ValueError): parse_csv('wrong,columns\n1,2')
    def test_csv_duplicate(self):
        with self.assertRaises(ValueError): parse_csv(DEMO+'2024-01-01,3.5\n')
    def test_csv_skip(self): self.assertEqual(parse_csv(DEMO+'bad,NaN\n')[1],1)
    def test_pipeline(self):
        d=analyze(DEMO,budget=80000); self.assertGreater(d['count'],500); self.assertGreaterEqual(d['prob'],0); self.assertLessEqual(d['prob'],1+1e-8); self.assertAlmostEqual(d['prob'],d['prob_ref'],places=6); self.assertEqual(len(d['test']),d['test_count'])
    def test_budget_monotonic(self):
        d=analyze(DEMO); base=d['base']; a=analyze(DEMO,budget=base*.99); b=analyze(DEMO,budget=base*1.01); self.assertGreater(a['prob'],b['prob']); self.assertGreater(a['loss'],b['loss'])
    def test_taylor_loss(self):
        d=analyze(DEMO); a=analyze(DEMO,budget=d['base'],order=2,n=512); b=analyze(DEMO,budget=d['base'],order=6,n=512); self.assertLess(abs(b['loss']-b['loss_ref']),abs(a['loss']-a['loss_ref']))
    def test_bad_amount(self):
        with self.assertRaises(ValueError): analyze(DEMO,amount=-1)
    def test_bad_n(self):
        with self.assertRaises(ValueError): analyze(DEMO,n=11)
    def test_tail(self):
        d=analyze(DEMO,budget=1e8); self.assertEqual(d['prob'],0); self.assertEqual(d['loss'],0)
    def test_http(self):
        srv=ThreadingHTTPServer(('127.0.0.1',0),Handler); th=threading.Thread(target=srv.serve_forever,daemon=True);th.start();url=f'http://127.0.0.1:{srv.server_port}'
        try:
            with urllib.request.urlopen(url) as r:self.assertIn(b'RiskLab',r.read())
            req=urllib.request.Request(url+'/api/analyze',data=json.dumps({'csv':DEMO,'budget':80000}).encode(),headers={'Content-Type':'application/json'})
            with urllib.request.urlopen(req) as r:self.assertGreater(json.load(r)['count'],500)
            req=urllib.request.Request(url+'/api/analyze',data=b'{"csv":"bad"}',headers={'Content-Type':'application/json'})
            with self.assertRaises(urllib.error.HTTPError) as ctx:urllib.request.urlopen(req)
            self.assertEqual(ctx.exception.code,400)
        finally:srv.shutdown();srv.server_close();th.join()
if __name__=='__main__':unittest.main()
