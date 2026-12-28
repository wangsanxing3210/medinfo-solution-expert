#!/usr/bin/env python3
"""Input-only traceability checker; never determines compliance or completeness of reality."""
import argparse
import json
from pathlib import Path

STAGES=('design','budget','contract','acceptance')
KINDS={'REQ','DES','WBS','BUD','ACC','CON','EVD','POL','PRICE','PKG','CHG','RISK','ADR'}


def check_trace(data):
    stage=data.get('stage')
    if stage not in STAGES: raise ValueError('stage must be design/budget/contract/acceptance')
    if not isinstance(data.get('scope'),str) or not data['scope'].strip(): raise ValueError('scope required')
    if not isinstance(data.get('version'),str) or not data['version'].strip(): raise ValueError('version required')
    if not isinstance(data.get('investment_applicable'),bool): raise ValueError('investment_applicable must be explicit boolean')
    items=data.get('items'); edges=data.get('links')
    if not isinstance(items,list) or not items or not isinstance(edges,list): raise ValueError('nonempty items list and links list required')
    nodes={}; issues=[]; adj={}
    def issue(code,i,detail): issues.append({'code':code,'id':i,'detail':detail})
    for x in items:
        i=x.get('id'); k=x.get('kind')
        if not isinstance(i,str) or not i.strip() or i in nodes or k not in KINDS or not i.startswith(k+'-'): raise ValueError('Invalid or duplicate typed id: '+str(i))
        if x.get('state') not in ('active','excluded'): raise ValueError('state must be active or excluded: '+i)
        nodes[i]=x; adj[i]=set()
        for f in ('owner','source'):
            if not isinstance(x.get(f),str) or not x[f].strip(): issue('MISSING_'+f.upper(),i,'Provide '+f+' locator or responsibility.')
        if x['state']=='excluded' and (not isinstance(x.get('reason'),str) or not x['reason'].strip()): issue('UNEXPLAINED_EXCLUSION',i,'Exclusion needs rationale and approval if applicable.')
        if k=='REQ' and not isinstance(x.get('required'),bool): raise ValueError('REQ required boolean missing: '+i)
        if k=='REQ' and x['state']=='excluded' and x['required']: issue('REQUIRED_EXCLUDED',i,'Required scope excluded; need authorized re-baseline and safety review.')
        if k=='EVD' and x.get('evidence_state') not in ('planned','actual'): raise ValueError('EVD evidence_state must be planned/actual: '+i)
        if k=='REQ' and stage in ('contract','acceptance'):
            if not isinstance(x.get('contract_required'),bool): raise ValueError('REQ contract_required must be explicit: '+i)
            if x['contract_required'] is False and (not isinstance(x.get('contract_exclusion_reason'),str) or not x['contract_exclusion_reason'].strip()): issue('UNEXPLAINED_CONTRACT_EXCLUSION',i,'Document in-house/no-contract scope.')
        if k=='REQ' and data['investment_applicable'] and not isinstance(x.get('budget_required'),bool): raise ValueError('REQ budget_required must be explicit: '+i)
        if k=='REQ' and data['investment_applicable'] and x.get('budget_required') is False and (not isinstance(x.get('budget_exclusion_reason'),str) or not x['budget_exclusion_reason'].strip()): issue('UNEXPLAINED_BUDGET_EXCLUSION',i,'No-cost/reused/shared scope needs a documented reason.')
    seen=set()
    for e in edges:
        if not isinstance(e,list) or len(e)!=2 or not all(isinstance(v,str) for v in e) or e[0]==e[1]: raise ValueError('links must be pairs of different IDs')
        a,b=e; pair=tuple(sorted(e))
        if pair in seen: issue('DUPLICATE_LINK',a,b); continue
        seen.add(pair)
        if a not in nodes or b not in nodes: issue('DANGLING_LINK',a,b); continue
        if nodes[a]['state']!='active' or nodes[b]['state']!='active': issue('EXCLUDED_LINK',a,b); continue
        adj[a].add(b); adj[b].add(a)
    def related(i,k): return {j for j in adj[i] if nodes[j]['kind']==k}
    def need(i,k):
        if not related(i,k): issue('MISSING_LINK',i,'Direct active '+k+' link required at this stage.')
    active_req=[i for i,x in nodes.items() if x['kind']=='REQ' and x['state']=='active']
    if not active_req: issue('EMPTY_REQUIREMENTS',None,'No active requirements supplied.')
    for i,x in nodes.items():
        if x['state']!='active': continue
        k=x['kind']; pos=STAGES.index(stage)
        if k=='REQ':
            for t in ('DES','WBS','ACC'): need(i,t)
            if pos>=1 and data['investment_applicable'] and x['budget_required']: need(i,'BUD')
            if pos>=2 and x['contract_required']: need(i,'CON')
        elif k in ('DES','WBS','ACC','CON'):
            need(i,'REQ')
            if k=='CON' and pos>=2: need(i,'ACC')
            if k=='ACC' and pos>=3 and not any(nodes[j]['evidence_state']=='actual' for j in related(i,'EVD')): issue('MISSING_ACTUAL_EVIDENCE',i,'Actual acceptance evidence required; plan is not actual.')
        elif k=='BUD':
            for t in ('REQ','WBS','ACC'): need(i,t)
            if not (related(i,'PRICE') or related(i,'POL')): issue('MISSING_PRICE_BASIS',i,'Link price evidence or applicable policy.')
            if pos>=2 and any(nodes[j].get('contract_required') for j in related(i,'REQ')): need(i,'CON')
    return {'status':'REVIEW_REQUIRED' if issues else 'NO_STRUCTURAL_ISSUE_FOUND','stage':stage,'version':data['version'],'scope':data['scope'],'counts':{'items':len(nodes),'active_requirements':len(active_req),'links':len(seen)},'issues':issues,'limitation':'Only supplied active IDs and direct links; no evidence authentication, scope completeness, safety, procurement, or final gate approval.'}


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('input',type=Path); p.add_argument('-o','--output',type=Path); a=p.parse_args()
    try:
        r=check_trace(json.loads(a.input.read_text(encoding='utf-8'))); text=json.dumps(r,ensure_ascii=False,indent=2)+'\n'
        if a.output:
            if a.input.resolve()==a.output.resolve(): raise ValueError('Do not overwrite input')
            with a.output.open('x',encoding='utf-8') as f: f.write(text)
        else: print(text,end='')
    except (OSError,ValueError,KeyError,TypeError,AttributeError) as e: p.exit(2,f'Error: {e}\n')
    return int(bool(r['issues']))

if __name__=='__main__': raise SystemExit(main())
