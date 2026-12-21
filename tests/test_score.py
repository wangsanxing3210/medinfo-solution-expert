import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from score_audit import score

def item(i,d,s,critical=False):
    return {'id':i,'dimension':d,'status':s,'critical':critical,'reason':'example','evidence':'example evidence' if s in ('PASS','PARTIAL','FAIL') else ''}
class ScoreTests(unittest.TestCase):
    def test_unknown_gate(self):
        r=score([item('a','policy','PASS'),item('b','policy','UNKNOWN',True)])
        self.assertEqual((r['quality'],r['conservative'],r['coverage']),(100,50,50)); self.assertEqual(r['critical_blockers'],['b'])
    def test_all_na(self):
        r=score([item('a','policy','NA')]); self.assertIsNone(r['quality']); self.assertIsNone(r['conservative'])
    def test_all_unknown(self):
        r=score([item('a','policy','UNKNOWN')]); self.assertIsNone(r['quality']); self.assertEqual(r['coverage'],0)
    def test_weight(self):
        r=score([item('a','policy','PASS'),item('b','technical','PARTIAL')]); self.assertEqual(r['quality'],78.57); self.assertEqual(r['coverage'],100)
    def test_duplicate(self):
        with self.assertRaises(ValueError): score([item('a','policy','PASS'),item('a','risk','FAIL')])
    def test_missing_evidence(self):
        x=item('a','policy','PASS'); x['evidence']='';
        with self.assertRaises(ValueError): score([x])
    def test_partial_critical(self): self.assertEqual(score([item('a','policy','PARTIAL',True)])['critical_blockers'],['a'])
if __name__=='__main__': unittest.main()
