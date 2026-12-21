#!/usr/bin/env python3
"""Deterministic evidence-aware pre-score. Not a compliance decision."""
import argparse
import json
from pathlib import Path
from collections import Counter

WEIGHTS = {"policy":20,"security":20,"technical":15,"data_flow":15,"logic":12,"delivery":10,"risk":8}
STATES = {"PASS", "PARTIAL", "FAIL", "UNKNOWN", "NA"}

def score(items):
    if not isinstance(items, list) or not items:
        raise ValueError("items must be a nonempty list")
    seen=set(); by={k:[] for k in WEIGHTS}; blockers=[]
    for x in items:
        if not isinstance(x,dict): raise ValueError("item must be object")
        i=x.get("id"); d=x.get("dimension"); st=x.get("status")
        if not isinstance(i,str) or not i.strip() or i in seen: raise ValueError("missing/duplicate id")
        seen.add(i)
        if d not in WEIGHTS or st not in STATES or not isinstance(x.get("critical"),bool): raise ValueError(f"invalid dimension/status/critical: {i}")
        if not isinstance(x.get("reason"),str) or not x["reason"].strip(): raise ValueError(f"reason required: {i}")
        if st in {"PASS","PARTIAL","FAIL"} and (not isinstance(x.get("evidence"),str) or not x["evidence"].strip()): raise ValueError(f"evidence required: {i}")
        if x["critical"] and st in {"PARTIAL","FAIL","UNKNOWN"}: blockers.append(i)
        by[d].append(st)
    rows={}; qsum=csum=fsum=0.0; qw=aw=0
    for d,w in WEIGHTS.items():
        c=Counter(by[d]); a=sum(c[s] for s in STATES if s!="NA"); n=sum(c[s] for s in ("PASS","PARTIAL","FAIL")); points=c["PASS"]+0.5*c["PARTIAL"]
        q=points/n*100 if n else None; low=points/a*100 if a else None; cov=n/a*100 if a else None
        if n: qw+=w; qsum+=w*q
        if a: aw+=w; csum+=w*low; fsum+=w*cov
        rows[d]={"weight":w,"counts":{s:c[s] for s in sorted(STATES)},"applicable":a,"evaluated":n,"quality":round(q,2) if q is not None else None,"conservative":round(low,2) if low is not None else None,"coverage":round(cov,2) if cov is not None else None}
    return {"quality":round(qsum/qw,2) if qw else None,"conservative":round(csum/aw,2) if aw else None,"coverage":round(fsum/aw,2) if aw else None,"evaluated_weight":qw,"applicable_weight":aw,"critical_blockers":blockers,"unresolved_items":[x["id"] for x in items if x["status"] in {"UNKNOWN","FAIL","PARTIAL"}],"dimensions":rows,"scope_note":"Only supplied checklist items; completeness, evidence truth and final gates require human review."}

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("input",type=Path); p.add_argument("-o","--output",type=Path); a=p.parse_args()
    try:
        data=json.loads(a.input.read_text(encoding="utf-8")); result=score(data["items"]); text=json.dumps(result,ensure_ascii=False,indent=2)
        if a.output: a.output.write_text(text+"\n",encoding="utf-8")
        else: print(text)
    except (OSError,ValueError,KeyError,TypeError) as e: p.exit(2,f"Error: {e}\n")
