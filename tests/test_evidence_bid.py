import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts'))
from check_evidence import inspect_evidence
from check_bid import check_bid
def sample(name): return json.loads((ROOT/'assets'/name).read_text(encoding='utf-8'))
def codes(r): return {x['code'] for x in r['issues']}
class EvidenceTests(unittest.TestCase):
    def setUp(self): self.d=sample('evidence-check-example.json')
    def test_sample(self): self.assertEqual(inspect_evidence(self.d)['issues'],[])
    def test_expired(self):
        self.d['records'][1]['valid_until']='2026-12-01'; self.assertIn('EXPIRED_VALID_UNTIL',codes(inspect_evidence(self.d)))
    def test_future(self):
        self.d['records'][0]['effective_date']='2027-01-01'; self.assertIn('FUTURE_EFFECTIVE_DATE',codes(inspect_evidence(self.d)))
    def test_conflict(self):
        self.d['records'][0]['conflict']=True; self.assertIn('CONFLICT_REVIEW',codes(inspect_evidence(self.d)))
    def test_grade(self):
        self.d['records'][0]['grade']='B'; self.assertIn('POLICY_ORIGINAL_REQUIRED',codes(inspect_evidence(self.d)))
    def test_duplicate(self):
        self.d['records'].append(self.d['records'][0])
        with self.assertRaises(ValueError): inspect_evidence(self.d)
class BidTests(unittest.TestCase):
    def setUp(self): self.d=sample('bid-check-example.json')
    def test_sample(self): self.assertEqual(check_bid(self.d)['issues'],[])
    def test_mandatory(self):
        self.d['rows'][0]['state']='UNKNOWN'; self.assertIn('MANDATORY_REVIEW',codes(check_bid(self.d)))
    def test_evidence(self):
        self.d['rows'][0]['evidence']=''; self.assertIn('MISSING_EVIDENCE',codes(check_bid(self.d)))
    def test_scope(self):
        self.d['coverage_complete']=False; self.assertIn('UNREAD_OR_UNPARSED_SCOPE',codes(check_bid(self.d)))
    def test_unresolved(self):
        self.d['rows'][2]['state']='UNKNOWN'; self.assertIn('UNRESOLVED_RESPONSE',codes(check_bid(self.d)))
    def test_points(self):
        self.d['rows'][2]['max_score']='5'; self.assertIn('CHILD_SCORE_REVIEW',codes(check_bid(self.d)))
    def test_mismatch(self):
        self.d['declared_score_max']='20'; self.assertIn('SCORE_MAX_MISMATCH',codes(check_bid(self.d)))
if __name__=='__main__': unittest.main()
