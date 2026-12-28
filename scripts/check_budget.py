#!/usr/bin/env python3
"""Offline arithmetic check for standardized budget rows; no pricing or audit opinion."""
import argparse
import json
from collections import defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, localcontext
from pathlib import Path

CENT = Decimal('0.01')


def number(value):
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip() or len(value) > 40:
        raise ValueError('Use decimal strings (or null for unknown), not floats')
    try:
        n = Decimal(value)
    except InvalidOperation as e:
        raise ValueError('Invalid decimal: ' + value) from e
    if not n.is_finite() or n < 0 or n > Decimal('1e18') or n.as_tuple().exponent < -12:
        raise ValueError('Nonnegative finite decimal, <=1e18, <=12 fractional places required')
    return n


def money(n):
    with localcontext() as ctx:
        ctx.prec = 80
        return n.quantize(CENT, rounding=ROUND_HALF_UP)


def required(obj, key):
    v = obj.get(key)
    if not isinstance(v, str) or not v.strip():
        raise ValueError('Missing ' + key)
    return v


def check_budget(data):
    if data.get('currency') != 'CNY' or data.get('amount_unit') != 'yuan' or data.get('tax_basis') not in ('inclusive', 'exclusive'):
        raise ValueError('Use one CNY/yuan/tax_basis per input; normalize externally with evidence')
    required(data, 'version'); required(data, 'scope')
    rows = data.get('rows')
    if not isinstance(rows, list) or not rows:
        raise ValueError('rows must be nonempty list')
    issues = []; seen = set(); cost_scopes = {}; results = []; known = Decimal(0); unknown = []; groups = {k: defaultdict(lambda: [Decimal(0), 0]) for k in ('year','category','package')}
    def issue(code, row, detail):
        issues.append({'code':code,'row':row,'detail':detail})
    with localcontext() as ctx:
        ctx.prec = 80
        for r in rows:
            if not isinstance(r,dict): raise ValueError('Each row must be object')
            rid=required(r,'id')
            if rid in seen: raise ValueError('Duplicate row: '+rid)
            seen.add(rid)
            for key in ('year','category','package','description','unit','calculation_basis'):
                required(r,key)
            scope_key=required(r,'cost_scope_key')
            key=(r['year'],scope_key)
            if key in cost_scopes: issue('POSSIBLE_DUPLICATE_COST',rid,'Same year and cost_scope_key as '+cost_scopes[key]+'; verify allocation/overlap.')
            else: cost_scopes[key]=rid
            method=r.get('method'); amount=None
            if method == 'quantity':
                vals=[number(r.get(k)) for k in ('quantity','unit_price','periods')]
                if all(v is not None for v in vals): amount=money(vals[0]*vals[1]*vals[2])
            elif method == 'rate':
                base, rate=number(r.get('base')),number(r.get('rate_fraction'))
                if rate is not None and rate>1: raise ValueError('rate_fraction must be 0..1: '+rid)
                if base is not None and rate is not None: amount=money(base*rate)
            elif method == 'manual':
                n=number(r.get('manual_amount'))
                if n is not None: amount=money(n)
                issue('MANUAL_FORMULA_REVIEW',rid,'Special formula must be independently recalculated; amount is supplied, not verified.')
            else: raise ValueError('Unknown method: '+rid)
            evidence=r.get('evidence'); evidence_ok=isinstance(evidence,list) and bool(evidence) and all(isinstance(e,str) and e.strip() for e in evidence)
            if not evidence_ok: issue('MISSING_EVIDENCE',rid,'Provide actual source locators; script does not authenticate them.')
            claimed=number(r.get('declared_amount'))
            if amount is not None and amount > Decimal('1e18'):
                raise ValueError('Calculated amount exceeds supported range: '+rid)
            if amount is None:
                unknown.append(rid); issue('UNKNOWN_AMOUNT',rid,'Unknown is not zero.')
                if claimed is not None: issue('UNVERIFIABLE_DECLARATION',rid,'Declared amount cannot be recalculated.')
            else:
                known+=amount
                if claimed is None: issue('MISSING_DECLARATION',rid,'No submitted amount to compare.')
                elif claimed!=amount: issue('ROW_MISMATCH',rid,f'Declared {claimed}, calculated {amount}')
            for k, g in groups.items():
                if amount is None: g[r[k]][1]+=1
                else: g[r[k]][0]+=amount
            results.append({'id':rid,'calculated_amount':str(amount) if amount is not None else None,'method':method})
        declared=number(data.get('declared_total'))
        if unknown:
            if declared is not None: issue('INCOMPLETE_TOTAL',None,'Declared full total cannot be verified while inputs are unknown.')
        elif declared is None: issue('MISSING_TOTAL',None,'No submitted total to compare.')
        elif declared!=known: issue('TOTAL_MISMATCH',None,f'Declared {declared}, calculated {known}')
        bridge=None
        if 'previous' in data:
            prev=data['previous']; required(prev,'version')
            if any(prev.get(k)!=data[k] for k in ('currency','amount_unit','tax_basis')): raise ValueError('Previous and current monetary basis must match')
            if not isinstance(prev.get('rows'),list): raise ValueError('Previous rows must be list')
            if prev['version']==data['version']: raise ValueError('Previous version must differ')
            old={}
            for r in prev['rows']:
                i=required(r,'id')
                if i in old: raise ValueError('Duplicate previous row: '+i)
                old[i]=number(r.get('amount'))
                if old[i] is not None and old[i]!=money(old[i]): raise ValueError('Previous amount must be rounded to fen: '+i)
            if not old: raise ValueError('Previous rows cannot be empty')
            cur={r['id']:number(r['calculated_amount']) for r in results}
            changes=[]; delta=Decimal(0); incomplete=False
            explanations=data.get('change_reasons',{})
            if not isinstance(explanations,dict): raise ValueError('change_reasons must be object')
            for i in sorted(old.keys()|cur.keys()):
                a=old.get(i,Decimal(0)); b=cur.get(i,Decimal(0))
                d=None if a is None or b is None else a-b
                if d is None: incomplete=True
                else: delta+=d
                if d!=0 or i not in old or i not in cur:
                    reason=explanations.get(i)
                    if not isinstance(reason,str) or not reason.strip(): issue('UNEXPLAINED_CHANGE',i,'Document scope/quantity/price/tax change and affected acceptance.')
                changes.append({'id':i,'kind':'added' if i not in old else 'removed' if i not in cur else 'retained','previous':str(a) if a is not None else None,'current':str(b) if b is not None else None,'reduction':str(d) if d is not None else None})
            bridge={'previous_version':prev['version'],'rows':changes,'total_reduction':None if incomplete else str(money(delta)),'known_reduction':str(money(delta))}
            if incomplete: issue('INCOMPLETE_BRIDGE',None,'Some old or new amounts unknown.')
    return {'status':'REVIEW_REQUIRED' if issues else 'NO_ARITHMETIC_ISSUE_FOUND','version':data['version'],'scope':data['scope'],'known_subtotal':str(money(known)),'complete_total':None if unknown else str(money(known)),'unknown_rows':unknown,'groups':{k:{name:{'known_subtotal':str(money(v[0])),'unknown_count':v[1]} for name,v in sorted(g.items())} for k,g in groups.items()},'rows':results,'bridge':bridge,'issues':issues,'limitation':'Input-only arithmetic, line rounding HALF_UP to fen; not evidence authentication, local pricing, fiscal review, contract settlement, or gate approval. Other rounding rules require manual review.'}


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('input',type=Path); p.add_argument('-o','--output',type=Path); a=p.parse_args()
    try:
        result=check_budget(json.loads(a.input.read_text(encoding='utf-8')))
        text=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
        if a.output:
            if a.input.resolve()==a.output.resolve(): raise ValueError('Do not overwrite input')
            with a.output.open('x',encoding='utf-8') as f: f.write(text)
        else: print(text,end='')
    except (OSError,ValueError,KeyError,TypeError,AttributeError,InvalidOperation) as e: p.exit(2,f'Error: {e}\n')
    return int(bool(result['issues']))

if __name__=='__main__': raise SystemExit(main())
