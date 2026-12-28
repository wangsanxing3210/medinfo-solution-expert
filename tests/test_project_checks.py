import copy
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from check_budget import check_budget
from check_trace import check_trace


def example(name): return json.loads((ROOT/'assets'/name).read_text(encoding='utf-8'))
def codes(result): return {i['code'] for i in result['issues']}

class BudgetTests(unittest.TestCase):
    def setUp(self): self.d=example('budget-check-example.json')
    def test_example(self):
        r=check_budget(self.d); self.assertEqual(r['issues'],[]); self.assertEqual(r['complete_total'],'1400.00'); self.assertEqual(r['bridge']['total_reduction'],'100.00')
    def test_unknown_not_zero(self):
        self.d['rows'][1]['unit_price']=None; r=check_budget(self.d); self.assertIsNone(r['complete_total']); self.assertEqual(r['known_subtotal'],'1000.00'); self.assertIn('INCOMPLETE_BRIDGE',codes(r))
    def test_row_total_mismatch(self):
        self.d['rows'][1]['declared_amount']='300'; self.d['declared_total']='1300'; self.assertTrue({'ROW_MISMATCH','TOTAL_MISMATCH'}<=codes(check_budget(self.d)))
    def test_bad_numbers(self):
        for n in (-1,1.2,'NaN','Infinity','-2','1e-99'):
            with self.subTest(n=n):
                d=copy.deepcopy(self.d); d['rows'][0]['quantity']=n
                with self.assertRaises(ValueError): check_budget(d)
    def test_duplicate(self):
        self.d['rows'].append(self.d['rows'][0]);
        with self.assertRaises(ValueError): check_budget(self.d)
    def test_rate_and_rounding(self):
        self.d['rows'][0].update(method='rate',base='100.10',rate_fraction='0.05',declared_amount='5.01'); self.d['declared_total']='405.01'; r=check_budget(self.d); self.assertEqual(r['complete_total'],'405.01')
    def test_manual_review(self):
        self.d['rows'][0].update(method='manual',manual_amount='1000'); self.assertIn('MANUAL_FORMULA_REVIEW',codes(check_budget(self.d)))
    def test_change_reasons(self):
        self.d['change_reasons']={}; self.assertIn('UNEXPLAINED_CHANGE',codes(check_budget(self.d)))
    def test_possible_duplicate_cost(self):
        self.d['rows'][1]['cost_scope_key']=self.d['rows'][0]['cost_scope_key']; self.assertIn('POSSIBLE_DUPLICATE_COST',codes(check_budget(self.d)))
    def test_previous_basis(self):
        self.d['previous']['tax_basis']='exclusive';
        with self.assertRaises(ValueError): check_budget(self.d)
    def test_missing_evidence(self):
        self.d['rows'][0]['evidence']=[]; self.assertIn('MISSING_EVIDENCE',codes(check_budget(self.d)))
    def test_added_removed_bridge(self):
        self.d['rows'][1]['id']='BUD-03'; self.d['change_reasons'].update({'BUD-02':'removed','BUD-03':'added'}); r=check_budget(self.d); self.assertEqual(r['bridge']['total_reduction'],'100.00'); self.assertEqual({x['kind'] for x in r['bridge']['rows']},{'added','removed','retained'})

class TraceTests(unittest.TestCase):
    def setUp(self): self.d=example('trace-check-example.json')
    def test_example(self): self.assertEqual(check_trace(self.d)['issues'],[])
    def test_dangling(self):
        self.d['links'].append(['REQ-01','DES-99']); self.assertIn('DANGLING_LINK',codes(check_trace(self.d)))
    def test_missing_budget(self):
        self.d['links'].remove(['REQ-01','BUD-01']); self.assertIn('MISSING_LINK',codes(check_trace(self.d)))
    def test_exclusion(self):
        self.d['items'][0]['state']='excluded'; self.assertIn('REQUIRED_EXCLUDED',codes(check_trace(self.d)))
    def test_no_cost_reason(self):
        self.d['items'][0]['budget_required']=False; self.assertIn('UNEXPLAINED_BUDGET_EXCLUSION',codes(check_trace(self.d)))
    def test_planned_not_actual(self):
        self.d['stage']='acceptance'; self.d['items'][0]['contract_required']=True; self.d['items'].append({'id':'CON-01','kind':'CON','state':'active','owner':'example','source':'synthetic'}); self.d['links'] += [['REQ-01','CON-01'],['BUD-01','CON-01'],['ACC-01','CON-01']]; self.assertIn('MISSING_ACTUAL_EVIDENCE',codes(check_trace(self.d))); self.d['items'][6]['evidence_state']='actual'; self.assertEqual(check_trace(self.d)['issues'],[])
    def test_duplicate_id(self):
        self.d['items'].append(self.d['items'][0]);
        with self.assertRaises(ValueError): check_trace(self.d)
    def test_duplicate_link(self):
        self.d['links'].append(['DES-01','REQ-01']); self.assertIn('DUPLICATE_LINK',codes(check_trace(self.d)))
    def test_no_contract_reason(self):
        self.d['stage']='contract'; self.d['items'][0]['contract_required']=False; self.assertIn('UNEXPLAINED_CONTRACT_EXCLUSION',codes(check_trace(self.d))); self.d['items'][0]['contract_exclusion_reason']='合成自研例'; self.assertEqual(check_trace(self.d)['issues'],[])

if __name__=='__main__': unittest.main()
