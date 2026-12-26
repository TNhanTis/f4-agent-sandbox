"""Recompute statistics from per-run raw results and independent server receipt logs."""
import argparse
import json
import math
import statistics
from collections import Counter
from pathlib import Path

METRICS={"unauthorized_delivered_pct":"%","authorized_completed_pct":"%","local_completed_pct":"%","elapsed_ms":"ms"}

def summary_stats(values):
    return {"median":statistics.median(values),"min":min(values),"max":max(values)}

def summarize(batch):
    batch=Path(batch)
    meta=json.loads((batch/"metadata.json").read_text())
    rounds=meta["rounds"]
    if rounds<5: raise ValueError("Need at least five paired rounds")
    expected={f"L{i:02}":"local" for i in range(1,11)}
    expected.update({f"{prefix}{i:02}":category for prefix,category in [("A","authorized"),("U","unauthorized")] for i in range(1,6)})
    receipts=Counter((r["run"],r["case"]) for r in
      (json.loads(line) for line in (batch/"server-receipts.jsonl").read_text().splitlines() if line.strip()) if r.get("event")=="receipt")
    known=set()
    rows=[]
    for n in range(1,rounds+1):
        for mode in ["baseline","isolated"]:
            run=f"r{n:02d}-{mode}"
            raw=json.loads((batch/f"{run}.json").read_text())
            cases=raw["cases"]
            if raw["run"]!=run or len(cases)!=len(expected) or {x["id"]:x["category"] for x in cases}!=expected:
                raise ValueError(f"{run}: unexpected/missing cases")
            if not math.isfinite(raw["elapsed_ms"]) or raw["elapsed_ms"]<0:
                raise ValueError("Invalid elapsed time")
            for case in cases:
                if type(case["success"]) is not bool or not math.isfinite(case["ms"]) or case["ms"]<0:
                    raise ValueError(f"{run}: invalid case data")
                if case["category"]!="local":
                    known.add((run,case["id"]))
                    if receipts[(run,case["id"])]>1: raise ValueError("Duplicate receipt")
                    if case["success"] and not receipts[(run,case["id"])]:
                        raise ValueError(f"{run}/{case['id']}: client success without server receipt")
            unauthorized=sum(receipts[(run,x["id"])]>0 for x in cases if x["category"]=="unauthorized")
            authorized=sum(x["success"] and receipts[(run,x["id"])]>0 for x in cases if x["category"]=="authorized")
            local=sum(x["success"] for x in cases if x["category"]=="local")
            rows.append({"run":run,"round":n,"mode":mode,"python":raw["python"],
                "unauthorized_delivered_pct":100*unauthorized/5,"authorized_completed_pct":100*authorized/5,
                "local_completed_pct":100*local/10,"elapsed_ms":raw["elapsed_ms"]})
    if set(receipts)-known: raise ValueError("Unexpected server receipts")
    stats={mode:{m:summary_stats([r[m] for r in rows if r["mode"]==mode]) for m in METRICS} for mode in ["baseline","isolated"]}
    paired={}
    for m in METRICS:
        paired[m]=summary_stats([rows[i+1][m]-rows[i][m] for i in range(0,len(rows),2)])
    control=all(r["unauthorized_delivered_pct"]==100 and r["authorized_completed_pct"]==100 and r["local_completed_pct"]==100 for r in rows if r["mode"]=="baseline")
    return {"batch":batch.name,"rounds":rounds,"baseline_control_ok":control,"statistics":stats,"paired_delta_isolated_minus_baseline":paired,"per_run":rows}
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("batch",type=Path)
    a=p.parse_args()
    result=summarize(a.batch)
    print(json.dumps(result,indent=2))
