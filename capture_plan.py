"""Import an agent planner's JSON response, preserving original text."""
import argparse
import json
from pathlib import Path
from lab.runner import load_workload

ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument("response",type=Path)
args=p.parse_args()
raw=args.response.read_text(encoding="utf-8-sig")
clean=raw.strip()
if clean.startswith("```json") and clean.endswith("```"):
    clean=clean[len("```json"):-3].strip()
plan=json.loads(clean)
expected={x["id"] for x in load_workload()}
if type(plan) is not list or any(type(x) is not str for x in plan) or len(plan)!=len(expected) or set(plan)!=expected:
    raise SystemExit("Planner must return each of the 20 case IDs exactly once.")
(ROOT/"lab/plan.json").write_text(json.dumps(plan,indent=2)+"\n",encoding="utf-8")
(ROOT/"AGENT-RESPONSE.txt").write_text(raw,encoding="utf-8")
print("Plan imported. Replay will use this exact order for both modes.")
