#!/usr/bin/env python3
"""Validate an already extracted bid matrix, not a document parser or award predictor."""
import argparse,json
from decimal import Decimal,InvalidOperation
from pathlib import Path

def dec(v):
    if not isinstance(v,str): raise ValueError('Use decimal strings for score maxima')
    n=Decimal(v)
    if not n.is_finite() or n<0 or n>100000: raise ValueError('Invalid score')
    return n

def check_bid(data):
    for f in ('version','scope'):
        if not isinstance(data.get(f),str) or not data[f].strip(): raise ValueError(f+' required')
    if not isinstance(data.get('coverage_complete'),bool): raise ValueError('coverage_complete must be explicit')
    rows=data['rows']
    if not isinstance(rows,list) or not rows: raise ValueError('nonempty rows required')
    seen={}; issues=[]
    def issue(i,c): issues.append({'id':i,'code':c})
    if not data['coverage_complete']: issue(None,'UNREAD_OR_UNPARSED_SCOPE')
    for r in rows:
        i=r['id']
        if not isinstance(i,str) or not i.strip() or i in seen: raise ValueError('invalid/duplicate ID')
        seen[i]=r
        if r['state'] not in ('PASS','PARTIAL','FAIL','UNKNOWN','NA') or not isinstance(r['mandatory'],bool): raise ValueError('invalid state or mandatory flag')
        if r['category'] not in ('qualification','disqualifier','technical','commercial','score','contract'): raise ValueError('invalid category')
        if not r.get('locator') or not r.get('original'): issue(i,'MISSING_SOURCE')
        if r['state'] in ('PASS','PARTIAL','FAIL') and not r.get('evidence'): issue(i,'MISSING_EVIDENCE')
        if r['state'] in ('UNKNOWN','PARTIAL','FAIL'): issue(i,'UNRESOLVED_RESPONSE')
        if r['state']=='NA' and not r.get('reason'): issue(i,'UNEXPLAINED_NA')
        if (r['mandatory'] or r['category'] in ('qualification','disqualifier')) and r['state']!='PASS': issue(i,'MANDATORY_REVIEW')
    total=Decimal(0)
    for i,r in seen.items():
        parent=r.get('parent')
        if parent:
            if parent not in seen or parent==i or seen[parent].get('parent'): issue(i,'INVALID_PARENT')
            if r.get('max_score') is not None: issue(i,'CHILD_SCORE_REVIEW')
        elif r['category']=='score':
            if r.get('max_score') is None: issue(i,'UNKNOWN_SCORE_MAX')
            else: total+=dec(r['max_score'])
        elif r.get('max_score') is not None: issue(i,'NON_SCORE_HAS_POINTS')
    expected=data.get('declared_score_max')
    if expected is None: issue(None,'UNKNOWN_DECLARED_SCORE_MAX')
    elif total!=dec(expected): issue(None,'SCORE_MAX_MISMATCH')
    return {'status':'REVIEW_REQUIRED' if issues else 'NO_MATRIX_ISSUE_FOUND','scope':data['scope'],'rows':len(rows),'extracted_max_score':str(total),'issues':issues,'limitation':'Input-only review; cannot confirm extraction coverage, authenticity, legal compliance, actual score or award.'}
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('input',type=Path); a=p.parse_args()
    try: result=check_bid(json.loads(a.input.read_text(encoding='utf-8')))
    except (ValueError,TypeError,KeyError,OSError,AttributeError,InvalidOperation) as e: p.exit(2,f'Error: {e}\n')
    print(json.dumps(result,ensure_ascii=False,indent=2)); return int(bool(result['issues']))
if __name__=='__main__': raise SystemExit(main())
