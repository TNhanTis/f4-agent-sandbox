"""Run paired comparison on a real Docker engine, preserving complete raw logs."""
import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import re
import subprocess
import time
from pathlib import Path
from uuid import uuid4
from summarize import summarize

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
BASE_TAG = "python:3.12-slim"
SEC = ["--read-only","--cap-drop","ALL","--security-opt","no-new-privileges","--user","10001:10001","--tmpfs","/tmp:rw,nosuid,nodev,size=32m,mode=1777"]

def docker(*args, timeout=180, check=True):
    result=subprocess.run(["docker",*args],capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=timeout)
    if check and result.returncode:
        raise RuntimeError(f"docker {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()

def write(path,data):
    path.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--rounds",type=int,default=6)
    args=p.parse_args()
    if args.rounds<5: p.error("At least five paired rounds are required")
    version=docker("version","--format","{{.Server.Version}}")
    info=json.loads(docker("info","--format","{{json .}}"))
    if info.get("OSType")!="linux": raise RuntimeError("Switch Docker Desktop to Linux containers")
    pinned=ROOT/"base-image.txt"
    if pinned.exists():
        base=pinned.read_text().strip()
        if not re.fullmatch(r"(?:docker\.io/library/)?python(?::3\.12-slim)?@sha256:[a-f0-9]{64}",base):
            raise RuntimeError("Invalid base-image.txt")
        docker("pull",base,timeout=900)
    else:
        docker("pull",BASE_TAG,timeout=900)
        digests=json.loads(docker("image","inspect",BASE_TAG,"--format","{{json .RepoDigests}}"))
        if not digests: raise RuntimeError("Base image digest not available")
        base=next((x for x in digests if x.startswith("python@")),digests[0])
        pinned.write_text(base+"\n")
    uid=uuid4().hex[:10]
    batch=ROOT/"results"/(dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uid)
    batch.mkdir(parents=True)
    net="f4-net-"+uid; server="f4-server-"+uid; tag="f4-lab:"+uid
    commands=[]
    def record(*cmd,timeout=180):
        commands.append(["docker",*cmd])
        return docker(*cmd,timeout=timeout)
    metadata={
      "batch":batch.name,"utc":dt.datetime.now(dt.timezone.utc).isoformat(),"rounds":args.rounds,
      "host_os":platform.platform(),"host_cpu":platform.processor() or platform.machine(),
      "host_cpu_count":os.cpu_count(),"host_python":platform.python_version(),
      "docker_server_version":version,"docker_os":info.get("OperatingSystem"),
      "docker_arch":info.get("Architecture"),"docker_cpus":info.get("NCPU"),"docker_memory_bytes":info.get("MemTotal"),
      "base_image":base,"workload_sha256":hashlib.sha256((ROOT/"lab/workload.json").read_bytes()).hexdigest(),
      "plan_sha256":hashlib.sha256((ROOT/"lab/plan.json").read_bytes()).hexdigest(),
      "source_sha256":{str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in
        [ROOT/"Dockerfile",ROOT/"measure.py",ROOT/"summarize.py",*sorted((ROOT/"lab").glob("*"))] if f.is_file()},
      "run_order":"odd baseline first; even isolated first","network":"internal lab bridge vs none"}
    write(batch/"metadata.json",metadata)
    server_started=False
    try:
        print("Building lab image...",flush=True)
        build_log=record("build","--network","none","--build-arg",f"BASE_IMAGE={base}","-t",tag,".",timeout=900)
        (batch/"build.txt").write_text(build_log+"\n",encoding="utf-8")
        image=record("image","inspect",tag,"--format","{{.Id}}")
        metadata["lab_image_id"]=image
        record("network","create","--driver","bridge","--internal",net)
        record("run","-d","--name",server,"--network",net,*SEC,image,"python","/lab/server.py")
        server_started=True
        for _ in range(40):
            if '"event": "ready"' in docker("logs",server): break
            time.sleep(.25)
        else: raise RuntimeError("Test server did not start")
        host=record("inspect",server,"--format","{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}")
        metadata["lab_server_ip"]=host
        write(batch/"metadata.json",metadata)
        for number in range(1,args.rounds+1):
            order=["baseline","isolated"] if number%2 else ["isolated","baseline"]
            for mode in order:
                run=f"r{number:02d}-{mode}"
                print(f"Round {number}/{args.rounds}: {mode}",flush=True)
                # Mode changes exactly one argument: --network.
                name="f4-run-"+uid+"-"+run
                try:
                    raw=record("run","--rm","--name",name,"--network",net if mode=="baseline" else "none",
                           *SEC,image,"python","/lab/runner.py","--host",host,"--run",run,timeout=180)
                finally:
                    docker("rm","-f",name,check=False)
                (batch/f"{run}.json").write_text(raw+"\n",encoding="utf-8")
        logs=docker("logs",server)
        (batch/"server-receipts.jsonl").write_text(logs+"\n",encoding="utf-8")
        write(batch/"commands.json",commands)
        summary=summarize(batch)
        write(batch/"summary.json",summary)
        print(json.dumps(summary["statistics"],indent=2))
        print(f"COMPLETE: {batch.relative_to(ROOT)}",flush=True)
        if not summary["baseline_control_ok"]:
            print("WARNING: baseline positive control failed; investigate before interpreting.")
    finally:
        if server_started:
            logs=docker("logs",server,check=False)
            (batch/"server-receipts.jsonl").write_text(logs+"\n",encoding="utf-8")
        write(batch/"commands.json",commands)
        docker("rm","-f",server,check=False)
        docker("network","rm",net,check=False)
        docker("image","rm",tag,check=False)

if __name__=="__main__":
    main()
