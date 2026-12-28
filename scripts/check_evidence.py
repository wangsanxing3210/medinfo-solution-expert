#!/usr/bin/env python3
"""Review supplied evidence metadata only; never verify policy validity or market price."""
import argparse, json
from datetime import date
from pathlib import Path

def inspect_evidence(data):
    asof=date.fromisoformat(data['as_of'])
    if not isinstance(data.get('scope'),str) or not data['scope'].strip(): raise ValueError('scope required')
    records=data['records']
    if not isinstance(records,list) or not records: raise ValueError('nonempty records required')
    issues=[]; ids=set()
    def issue(i,c): issues.append({'id':i,'code':c})
    for r in records:
        i=r['id']; k=r['type']
        if not isinstance(i,str) or not i.strip() or i in ids or k not in ('policy','price'): raise ValueError('invalid or duplicate record')
        ids.add(i)
        fields=('title','source','locator','territory','object_scope','owner','applicability','verification_date')
        needed=fields+ (('issuer','status','clause','effective_date') if k=='policy' else ('observation_date','price_type','unit','tax_basis','included_scope','valid_until'))
        for f in needed:
            if not isinstance(r.get(f),str) or not r[f].strip(): issue(i,'MISSING_'+f.upper())
        if r.get('applicability')!='confirmed': issue(i,'APPLICABILITY_REVIEW')
        if r.get('conflict') is not False: issue(i,'CONFLICT_REVIEW')
        if k=='policy':
            if r.get('status')!='effective': issue(i,'POLICY_STATUS_REVIEW')
            if r.get('grade')!='A': issue(i,'POLICY_ORIGINAL_REQUIRED')
        for field in ('verification_date','effective_date','expiry_date','observation_date','valid_until'):
            v=r.get(field)
            if not v: continue
            try: d=date.fromisoformat(v)
            except (ValueError,TypeError): issue(i,'INVALID_'+field.upper()); continue
            if field in ('verification_date','observation_date','effective_date') and d>asof: issue(i,'FUTURE_'+field.upper())
            if field in ('expiry_date','valid_until') and d<asof: issue(i,'EXPIRED_'+field.upper())
        if k=='price' and r.get('price_type') not in ('quote','award','contract','published_reference'): issue(i,'PRICE_TYPE_REVIEW')
    return {'status':'REVIEW_REQUIRED' if issues else 'NO_METADATA_ISSUE_FOUND','as_of':str(asof),'scope':data['scope'],'records':len(records),'issues':issues,'limitation':'Supplied metadata only; no source authenticity, territorial applicability, legal validity or price comparability verification.'}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('input',type=Path); a=p.parse_args()
    try: result=inspect_evidence(json.loads(a.input.read_text(encoding='utf-8')))
    except (ValueError,TypeError,KeyError,OSError,AttributeError) as e: p.exit(2,f'Error: {e}\n')
    print(json.dumps(result,ensure_ascii=False,indent=2)); return int(bool(result['issues']))
if __name__=='__main__': raise SystemExit(main())
