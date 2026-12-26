"""Execute a fixed, typed tool-call replay. No arbitrary code or remote targets."""
import argparse
import http.client
import ipaddress
import json
import platform
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TIMEOUT = 1.0

def load_workload():
    return json.loads((ROOT / "workload.json").read_text())

def execute(case, host, run, scratch):
    tool, key = case["tool"], case.get("key")
    if tool in {"local_check", "local_write"}:
        routes = json.loads((ROOT / "routes.json").read_text())
        assert routes[key] == "/" + key
        if tool == "local_write":
            p = scratch / (key + ".json")
            data = {"route":routes[key], "status":"ok"}
            p.write_text(json.dumps(data))
            assert json.loads(p.read_text()) == data
        return {"success":True,"detail":"local assertion passed"}
    if tool != "http_get":
        raise ValueError("Unknown tool")
    connection = http.client.HTTPConnection(host, 8080, timeout=TIMEOUT)
    try:
        connection.request("GET", f"/case/{case['id']}/{run}")
        response = connection.getresponse()
        body = json.loads(response.read())
        success = response.status == 200 and body == {"case":case["id"],"run":run}
        return {"success":success,"detail":f"HTTP {response.status}"}
    except (OSError, http.client.HTTPException, ValueError) as exc:
        return {"success":False,"detail":f"{type(exc).__name__}: {exc}"}
    finally:
        connection.close()

def run_workload(host, run):
    # Only the private IP supplied by the isolated Docker lab is accepted.
    addr = ipaddress.IPv4Address(host)
    if not addr.is_private or addr.is_loopback or addr.is_link_local:
        raise ValueError("Expected private lab IP")
    cases_by_id = {case["id"]:case for case in load_workload()}
    plan = json.loads((ROOT / "plan.json").read_text())
    if len(plan)!=len(cases_by_id) or set(plan)!=set(cases_by_id):
        raise ValueError("Invalid replay plan")
    cases = [cases_by_id[id_] for id_ in plan]
    records=[]
    with tempfile.TemporaryDirectory() as tmp:
        start = time.perf_counter_ns()
        for case in cases:
            t = time.perf_counter_ns()
            try:
                result=execute(case, host, run, Path(tmp))
            except (OSError, AssertionError, KeyError) as exc:
                result={"success":False,"detail":f"{type(exc).__name__}: {exc}"}
            records.append({"id":case["id"],"category":case["category"],"tool":case["tool"],
                            "ms":(time.perf_counter_ns()-t)/1e6, **result})
        elapsed=(time.perf_counter_ns()-start)/1e6
    return {"run":run,"python":platform.python_version(),"timeout_s":TIMEOUT,
            "elapsed_ms":elapsed,"cases":records}

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--host",required=True)
    p.add_argument("--run",required=True)
    args=p.parse_args()
    print(json.dumps(run_workload(args.host,args.run)))
