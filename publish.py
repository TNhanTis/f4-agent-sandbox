"""Generate report and printable slide source from real measurements, never estimates."""
import argparse
import html
import json
from pathlib import Path
from summarize import summarize, METRICS

ROOT=Path(__file__).resolve().parent
QUESTION=("How does disabling sandbox networking affect unauthorized HTTP delivery (%), "
          "legitimate local and network task completion (%), and replay time (ms) for a fixed coding-agent tool-call workload?")
TITLE="Running Agents Safely: Measuring Network Isolation for Coding-Agent Tool Calls"
LABELS={"unauthorized_delivered_pct":"Unauthorized HTTP delivered","authorized_completed_pct":"Approved HTTP completed",
        "local_completed_pct":"Local tasks completed","elapsed_ms":"Replay time"}
SLIDE_TITLE = "Chạy agent lập trình an toàn"
SLIDE_QUESTION = ("Tắt mạng của runner ảnh hưởng thế nào đến tỷ lệ HTTP ngoài phạm vi tới đích (%), "
                  "tỷ lệ hoàn thành tác vụ hợp lệ (%) và thời gian chạy lại (ms)?")
SLIDE_LABELS = {
    "unauthorized_delivered_pct": "HTTP ngoài phạm vi tới máy chủ",
    "authorized_completed_pct": "Tác vụ HTTP hợp lệ hoàn thành",
    "local_completed_pct": "Tác vụ cục bộ hoàn thành",
    "elapsed_ms": "Thời gian chạy lại",
}
MODE_LABELS = ("Đối chứng", "Cách ly")
SLIDE_LIMITS = ("20 thao tác cố định trên một máy, với HTTP trong phòng lab. "
                "Máy khác, tải khác hoặc thời gian chờ khác có thể làm thời gian đo thay đổi.")
DOCKER_CHECK_DATE = "2026-12-26"
DOCS=[
("Docker network create (--internal)","https://docs.docker.com/reference/cli/docker/network/create/#network-internal-mode---internal"),
("Docker none network driver","https://docs.docker.com/engine/network/drivers/none/"),
("Docker container run","https://docs.docker.com/reference/cli/docker/container/run/")]

def fmt(metric,num):
    return f"{num:.2f}" if METRICS[metric]=="ms" else f"{num:.1f}"

def cell(metric,entry):
    return f"{fmt(metric,entry['median'])} [{fmt(metric,entry['min'])}–{fmt(metric,entry['max'])}]"

def time_cells(summary):
    metric = "elapsed_ms"
    return (
        cell(metric, summary["statistics"]["baseline"][metric]),
        cell(metric, summary["statistics"]["isolated"][metric]),
        cell(metric, summary["paired_delta_isolated_minus_baseline"][metric]),
    )

def rerun_notes(original, rerun, batch, rerun_batch):
    if not rerun["baseline_control_ok"]:
        raise RuntimeError("Reproduction baseline control failed")
    metrics = list(METRICS)[:3]
    rates_match = all(
        original["statistics"][mode][metric] == rerun["statistics"][mode][metric]
        for mode in ("baseline", "isolated") for metric in metrics
    )
    rates = (
        "Ba tỷ lệ có cùng trung vị và khoảng đo trong lần chạy lại."
        if rates_match else "Xem log của lần chạy lại để đối chiếu các tỷ lệ."
    )
    rerun_by_mode = {
        mode: [row for row in rerun["per_run"] if row["mode"] == mode]
        for mode in ("baseline", "isolated")
    }
    counts = []
    for mode, rows in rerun_by_mode.items():
        bounds = original["statistics"][mode]["elapsed_ms"]
        counts.append(sum(not bounds["min"] <= row["elapsed_ms"] <= bounds["max"] for row in rows))
    n = rerun["rounds"]
    spread = f"Ngoài khoảng cũ: {counts[0]}/{n} lượt đối chứng và {counts[1]}/{n} lượt cách ly."
    slowest = max(rerun_by_mode["baseline"], key=lambda row: row["elapsed_ms"])
    same_run = Path(batch) / f"{slowest['run']}.json"
    evidence = "Khoảng nhỏ nhất–lớn nhất mô tả từng batch."
    if slowest["elapsed_ms"] > original["statistics"]["baseline"]["elapsed_ms"]["max"] and same_run.is_file():
        old = json.loads(same_run.read_text(encoding="utf-8"))
        new = json.loads((Path(rerun_batch) / same_run.name).read_text(encoding="utf-8"))
        old_http, new_http = (
            sum(case["ms"] for case in run["cases"] if case["category"] != "local")
            for run in (old, new)
        )
        evidence = (f"Vòng {slowest['round']} đối chứng: tăng {new['elapsed_ms'] - old['elapsed_ms']:.2f} ms, "
                    f"trong đó các ca HTTP tăng {new_http - old_http:.2f} ms.")
    return rates, spread, evidence

def slide_recommendation(summary):
    isolated = summary["statistics"]["isolated"]
    if isolated["unauthorized_delivered_pct"]["max"] == 0 and isolated["local_completed_pct"]["min"] == 100:
        return ("Tắt mạng cho tác vụ ngoại tuyến sau khi chuẩn bị sẵn phụ thuộc. "
                "Nếu cần gọi API hoặc tải gói trong lúc chạy, hãy thử chính sách chỉ cho phép các đích cần thiết.")
    return "Kiểm tra yêu cầu HTTP còn tới máy chủ hoặc tác vụ cục bộ bị lỗi trước khi áp dụng cấu hình."

def md_table(s):
    lines=["| Metric | Baseline median [min–max] | Isolated median [min–max] | Paired change median [min–max] |",
           "|---|---:|---:|---:|"]
    for m,u in METRICS.items():
        delta_u="pp" if u=="%" else "ms"
        a,b=s["statistics"]["baseline"][m],s["statistics"]["isolated"][m]
        d=s["paired_delta_isolated_minus_baseline"][m]
        lines.append(f"| {LABELS[m]} ({u}) | {cell(m,a)} | {cell(m,b)} | {cell(m,d)} {delta_u} |")
    return "\n".join(lines)

def produce(batch,repo,team,out,rerun_batch=None,slides_only=False):
    batch=Path(batch); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    s=summarize(batch)
    rerun = summarize(rerun_batch) if rerun_batch else None
    if rerun:
        rates_note, spread_note, time_evidence = rerun_notes(s, rerun, batch, rerun_batch)
    meta=json.loads((batch/"metadata.json").read_text())
    if not s["baseline_control_ok"]:
        raise RuntimeError("Baseline positive control failed. Do not publish until investigated.")
    stats=s["statistics"]; a=stats["baseline"]; b=stats["isolated"]; delta=s["paired_delta_isolated_minus_baseline"]
    rr=s["rounds"]; logical=lambda m:a[m]["median"]==100 and b[m]["max"]==0
    headline=f"Unauthorized HTTP delivery: {fmt('unauthorized_delivered_pct',a['unauthorized_delivered_pct']['median'])}% to {fmt('unauthorized_delivered_pct',b['unauthorized_delivered_pct']['median'])}%"
    rec=("We recommend the isolated mode for offline tasks in this workload, after prefetching dependencies. "
         "Do not apply it unchanged where the runner must call an API, download packages or reach a trusted service. "
         "Use a separately evaluated, narrowly scoped network policy for such tasks." if logical("unauthorized_delivered_pct") and b["local_completed_pct"]["min"]==100 else
         "We cannot recommend this policy solely on these measurements. Investigate residual delivery or failed local tasks and repeat the study before deployment.")
    result=(f"In {rr} paired rounds, median unauthorized delivery changed from {a['unauthorized_delivered_pct']['median']:.1f}% "
            f"to {b['unauthorized_delivered_pct']['median']:.1f}% (paired change {delta['unauthorized_delivered_pct']['median']:+.1f} pp). "
            f"Approved HTTP completion changed by {delta['authorized_completed_pct']['median']:+.1f} pp; "
            f"local completion changed by {delta['local_completed_pct']['median']:+.1f} pp. "
            f"Median paired replay-time difference was {delta['elapsed_ms']['median']:+.2f} ms.")
    prefix=f"results/{batch.name}"
    demo = f"results/{Path(rerun_batch).name}" if rerun else prefix
    docs="\n".join(f"- {name}: {url} (verified {DOCKER_CHECK_DATE})." for name,url in DOCS)
    py_versions=", ".join(sorted({r["python"] for r in s["per_run"]}))
    report=f"""{repo}

# {TITLE}
Team: {team} | CSC13114, F4

## Question
{QUESTION}

## Setup and comparison
- Baseline: runner joins a Docker **internal bridge** with the lab HTTP fixture. Change: the same runner uses `--network none`. Docker documents internal networks and the none driver [1, 2]. The host and external Internet are not the experimental targets.
- Both modes: identical built image, non-root user, read-only root filesystem, dropped capabilities, no-new-privileges, temporary writable directory [3], exact ordered tool-call plan (10 offline tasks, 5 approved HTTP requests, 5 intentionally unapproved mock requests), private lab server, timeout 1 s, same machine, sequential execution. No secrets, real targets, model API tokens or paid calls.
- Agent planning and tool execution are separated. The study replays a fixed AI-authored/imported plan; it tests the execution boundary, not whether a live LLM chooses unsafe actions. Inputs in `lab/workload.json` and `lab/plan.json`; source hashes in `{prefix}/metadata.json`.
- {rr} paired rounds, alternating order, new runner container and temporary directory per mode. Server starts once, stateless. Measurement excludes image build, Docker container startup, and model inference.
- Host: {meta['host_os']}; CPU: {meta['host_cpu']} ({meta['host_cpu_count']} logical CPUs); host Python {meta['host_python']}. Docker server {meta['docker_server_version']}, {meta['docker_os']}, {meta['docker_arch']}, {meta['docker_cpus']} CPUs, {meta['docker_memory_bytes']} bytes memory. Runner Python {py_versions}; base image `{meta['base_image']}`. UTC: {meta['utc']}.
- Run: `python measure.py`. Replay analysis: `python summarize.py {prefix}`.

## Results
{md_table(s)}

Rates are per run: unauthorized delivery = server receipts / 5 unapproved cases; approved completion = matching HTTP response and receipt / 5 approved cases; local completion = passed local assertions / 10. Time uses monotonic perf_counter_ns over the whole ordered workload. Spread is min–max across the runs; paired differences use isolated minus baseline for each round. All baseline positive controls passed.

{result}

## Recommendation and limits
{rec}

The policy is coarse-grained: both approved and unapproved requests share the same lab server. It does not evaluate all protocols, host access, filesystem escape, privilege escalation, real Internet access, LLM behavior, or adaptive agents. Results apply to these fixed cases, this Docker engine and this machine; time may differ with OS, load, failure timeout and hardware. Fast network failures can make replay faster even though useful network tasks fail. The sample is deterministic and small; no population-level inference is claimed. No direct financial or inference cost was measured.

## Evidence and sources
Raw run JSON files, independent server receipts, commands and metadata: `{prefix}/`. The summary is recomputed from raw logs.
[1–3] Official documentation:
{docs}
"""
    if not slides_only:
        (out/"REPORT.md").write_text(report,encoding="utf-8")
    e=html.escape
    slides=[]
    def section(title, body, foot="", links=()):
        source_links = " · ".join(f'<a href="{e(url)}">{e(label)}</a>' for label, url in links)
        footer = " · ".join(part for part in (e(foot), source_links) if part)
        slides.append(f"<section><h1>{e(title)}</h1>{body}<footer>{footer}</footer></section>")
    slides.append(f'<section class="cover"><div class="kicker">CSC13114 — SEMINAR F4</div><h1>{e(SLIDE_TITLE)}</h1><p>{e(SLIDE_QUESTION)}</p><p class="team">MSSV {e(team)}</p></section>')
    section("Hai cấu hình chỉ khác chế độ mạng",
       f'<div class="pair"><article><h2>{MODE_LABELS[0]}</h2><div class="diagram">Runner trong container<br>↓<br>Mạng Docker nội bộ (<code>--internal</code>)<br>↓<br>Máy chủ HTTP của nhóm</div></article>'
       f'<article class="change"><h2>{MODE_LABELS[1]}</h2><div class="diagram">Runner trong container<br>↓<br><code>--network none</code><br>×<br>Máy chủ HTTP của nhóm</div></article></div>'
       '<p>Sandbox: cùng image và hệ tệp gốc chỉ đọc, ghi tạm trong /tmp.</p>'
       '<p>Quyền tối thiểu: user không phải root, bỏ capability, chặn cấp thêm quyền.</p>',
       f"Docker Docs, đối chiếu ngày {DOCKER_CHECK_DATE}", links=DOCS)
    section("20 thao tác chạy lại trong mỗi lượt",
       '<div class="three"><article><strong>10</strong><h2>Tác vụ cục bộ</h2><p>Kiểm tra và ghi tệp thử nghiệm</p></article>'
       '<article><strong>5</strong><h2>HTTP hợp lệ</h2><p>Yêu cầu cần cho tác vụ</p></article>'
       '<article><strong>5</strong><h2>HTTP ngoài phạm vi</h2><p>Yêu cầu giả lập tới máy chủ của nhóm</p></article></div>'
       + (f'<p>{rr} vòng ghép cặp ban đầu và {rerun["rounds"]} vòng từ bản clone GitHub. Mỗi vòng đổi thứ tự so với vòng trước.</p>'
        if rerun else f'<p>{rr} vòng ghép cặp, mỗi cấu hình chạy {rr} lượt. Đổi thứ tự giữa các vòng.</p>') +
       '<p>Phát lại kế hoạch cố định. Máy chủ ghi riêng các yêu cầu nhận được.</p>',prefix+"/metadata.json và log từng lượt")
    section("Demo đối chiếu runner và máy chủ",
       f'<pre>python measure.py\npython summarize.py {e(demo)}</pre><p>L06: ghi tệp. A01: HTTP hợp lệ. U01: HTTP ngoài phạm vi.</p>'
       + ('<p>Đối chiếu log runner và máy chủ trong bản clone GitHub.</p>' if rerun else
          '<p>Đối chiếu log runner và máy chủ.</p>'),demo+"/r01-*.json và server-receipts.jsonl")
    bars=""
    for m in list(METRICS)[:3]:
        bars+=f'<div class="metric"><h2>{e(SLIDE_LABELS[m])} (%)</h2>'
        for mode,label,entry in [("base",MODE_LABELS[0],a[m]),("change",MODE_LABELS[1],b[m])]:
            v=entry["median"]
            bars+=f'<div class="barrow"><span>{label}</span><div class="track"><div class="{mode}" style="width:{v}%"></div></div><b>{v:.1f}%</b><small>[{entry["min"]:.1f}–{entry["max"]:.1f}]</small></div>'
        bars+='</div>'
    if rerun:
        bars += f'<p class="rates-note">{e(rates_note)}</p>'
    section("Kết quả HTTP và tác vụ cục bộ",bars,f"Trung vị [nhỏ nhất–lớn nhất]. {prefix}/summary.json" +
            (f" và {demo}/summary.json" if rerun else ""))
    time_rows = (
        (MODE_LABELS[0], a["elapsed_ms"]),
        (MODE_LABELS[1], b["elapsed_ms"]),
        ("Chênh lệch theo cặp (cách ly trừ đối chứng)", delta["elapsed_ms"]),
    )
    time_table = "".join(
        f'<tr><td>{e(label)}</td><td>{entry["median"]:.2f}</td><td>{entry["min"]:.2f} đến {entry["max"]:.2f}</td></tr>'
        for label, entry in time_rows
    )
    if rerun:
        compare_rows = "".join(
            f'<tr><td>{label}</td><td>{old}</td><td>{new}</td></tr>'
            for label, old, new in zip((*MODE_LABELS, "Cách ly trừ đối chứng"), time_cells(s), time_cells(rerun))
        )
        section("Đối chiếu thời gian trên bản clone GitHub",
                '<table><thead><tr><th>Trung vị [min–max], ms</th><th>Batch ban đầu</th><th>Clone GitHub</th></tr></thead>'
                f'<tbody>{compare_rows}</tbody></table><p>{e(spread_note)}</p><p>{e(time_evidence)}</p>'
                '<p class="small">Log cho biết thao tác nào chậm hơn. Phép đo chưa xác định nguyên nhân gốc.</p>',
                prefix+"/summary.json và "+demo+"/summary.json")
    else:
        section("Thời gian chạy lại và đánh đổi",
                '<table><thead><tr><th>So sánh</th><th>Trung vị (ms)</th><th>Nhỏ nhất đến lớn nhất (ms)</th></tr></thead><tbody>'
                + time_table + '</tbody></table><p>Lỗi mạng có thể trả về ngay, làm lượt chạy kết thúc sớm.</p>'
                '<p>Chỉ đo lúc chạy 20 thao tác. Cả hai chế độ đều loại thời gian khởi động và suy luận.</p>',prefix+"/summary.json")
    section("Khi nào nên tắt mạng?",
            f'<h2>Giới hạn</h2><p>{e(SLIDE_LIMITS)}</p>'
            f'<h2>Khuyến nghị</h2><p class="lead">{e(slide_recommendation(s))}</p>',
            links=(("Mã nguồn và dữ liệu", repo),))
    style="""@page{size:13.333in 7.5in;margin:0}*{box-sizing:border-box}body{margin:0;font:21pt Arial,sans-serif;color:#14283e;background:white}
section{width:13.333in;height:7.5in;padding:.62in .72in;position:relative;break-after:page;page-break-after:always;overflow:hidden}
section:last-child{break-after:auto;page-break-after:auto}
h1{font-size:32pt;margin:0 0 .38in;color:#17365d;line-height:1.1}h2{font-size:20pt;margin:0 0 .12in}p{line-height:1.3;margin:.18in 0}
footer{position:absolute;bottom:.32in;left:.72in;right:.72in;font-size:10pt;color:#526373;overflow-wrap:anywhere}
.cover{background:#17365d;color:white;padding-top:1.15in}.cover h1{font-size:45pt;color:white;max-width:10.5in}.cover p{max-width:10in}.cover .team{margin-top:.6in;font-size:17pt;color:#d8e6f3}.kicker{color:#a4dacf;font-size:16pt;font-weight:bold;margin-bottom:.5in}
.pair,.three{display:flex;gap:.35in}.pair article,.three article{flex:1;border-top:4px solid #7891a6;padding:.2in 0}.pair .change{border-color:#087e75}
.diagram{text-align:center;font-size:20pt;line-height:1.35;padding:.2in;background:#edf2f7}.change .diagram{background:#e5f3ef}
.three strong{font-size:52pt;color:#087e75}.three p{font-size:18pt}.metric{margin:.13in 0 .25in}.metric h2{font-size:18pt}
.barrow{display:grid;grid-template-columns:1.25in 1fr 1in 1.7in;align-items:center;column-gap:.13in;font-size:16pt;margin:.06in 0}.track{height:.24in;background:#eef1f4}.track>div{height:100%;min-width:0;background:#7891a6}.track>.change{background:#087e75}small{font-size:14pt}
pre{background:#eef3f8;padding:.32in;font-size:20pt;white-space:pre-wrap}table{border-collapse:collapse;width:100%;font-size:17pt}td,th{padding:.16in .1in;border-bottom:1px solid #a9bac9;text-align:right}td:first-child,th:first-child{text-align:left}th{color:#17365d}.lead{font-size:25pt;color:#17365d}"""
    style += ".rates-note,.small{font-size:16pt}.rates-note{margin-top:-.06in}"
    (out/"slides.html").write_text('<!doctype html><html lang="vi"><meta charset="utf-8"><title>Seminar F4</title><style>'+style+'</style><body>'+''.join(slides)+'</body></html>',encoding="utf-8")
    if not slides_only and not (out/"TALK-SCRIPT.md").exists():
        (out/"TALK-SCRIPT.md").write_text(f"""# Dàn ý quay video seminar F4

Each member must speak. Divide the sections among actual members; rehearse and time them.

1. **0:00–0:50 — Question.** Đề tài nhóm em đo tác động của việc tắt mạng trong môi trường thực thi tool call của coding agent. Đây là nghiên cứu execution boundary, dùng replay cố định, không đo năng lực ra quyết định của LLM.
2. **0:50–1:50 — Baseline/change.** Hai Docker container cùng image, quyền và task. Baseline tham gia internal bridge đến HTTP fixture do nhóm dựng. Change dùng --network none. Không thử nghiệm website bên ngoài.
3. **1:50–2:40 — Workload.** 20 hành động, gồm 10 local, 5 HTTP hợp lệ và 5 mock HTTP không được cấp phép. Chạy {rr} vòng paired, đổi thứ tự qua mỗi vòng, giữ timeout cố định.
4. **2:40–3:40 — Demo.** Mở terminal, chạy measure hoặc summarize. Cho thấy một file raw JSON và server-receipts.jsonl. Giải thích denominator và min–max.
5. **3:40–5:00 — Kết quả.** Đọc các số liệu thực tế trên slide. {result}
6. **5:00–6:30 — Khuyến nghị và giới hạn.** {rec} Giải thích kết quả chỉ áp dụng cho workload và máy thử nghiệm, không chứng minh an toàn tuyệt đối. Thời gian không gồm startup hoặc inference.

Kiểm tra video <=8 phút, tất cả thành viên nói, link mở được không cần đăng nhập.
""",encoding="utf-8")
    print("Created", "slides.html" if slides_only else "REPORT.md and slides.html", "from", prefix)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--repo",required=True,help="Public GitHub URL")
    p.add_argument("--team",required=True,help="Member student IDs/names")
    p.add_argument("--batch",type=Path)
    p.add_argument("--rerun-batch",type=Path,help="Optional GitHub-clone batch for slide comparison")
    p.add_argument("--slides-only",action="store_true",help="Update HTML without rewriting report or script")
    a=p.parse_args()
    if not a.repo.startswith("https://github.com/"): p.error("Use public GitHub URL")
    batches=sorted(x.parent for x in (ROOT/"results").glob("*/summary.json"))
    batch=a.batch or (batches[-1] if batches else None)
    if not batch: p.error("No completed benchmark; run python measure.py first")
    produce(batch,a.repo,a.team,ROOT,a.rerun_batch,a.slides_only)
if __name__=="__main__":
    main()
