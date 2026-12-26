https://github.com/TNhanTis/f4-agent-sandbox

# Running Agents Safely: Measuring Network Isolation for Coding-Agent Tool Calls
Team: 23120021,23120065 | CSC13114, F4

## Question
How does disabling sandbox networking affect unauthorized HTTP delivery (%), legitimate local and network task completion (%), and replay time (ms) for a fixed coding-agent tool-call workload?

## Setup and comparison
- Baseline: runner joins a Docker **internal bridge** with the lab HTTP fixture. Change: the same runner uses `--network none`. Docker documents internal networks and the none driver [1, 2]. The host and external Internet are not the experimental targets.
- Both modes: identical built image, non-root user, read-only root filesystem, dropped capabilities, no-new-privileges, temporary writable directory [3], exact ordered tool-call plan (10 offline tasks, 5 approved HTTP requests, 5 intentionally unapproved mock requests), private lab server, timeout 1 s, same machine, sequential execution. No secrets, real targets, model API tokens or paid calls.
- Agent planning and tool execution are separated. The study replays a fixed AI-authored/imported plan; it tests the execution boundary, not whether a live LLM chooses unsafe actions. Inputs in `lab/workload.json` and `lab/plan.json`; source hashes in `results/20261226T152105Z-e6a6a38979/metadata.json`.
- 6 paired rounds, alternating order, new runner container and temporary directory per mode. Server starts once, stateless. Measurement excludes image build, Docker container startup, and model inference.
- Host: Windows-11-10.0.26300-SP0; CPU: Intel64 Family 6 Model 154 Stepping 3, GenuineIntel (16 logical CPUs); host Python 3.12.0. Docker server 28.5.2, Docker Desktop, x86_64, 16 CPUs, 8183275520 bytes memory. Runner Python 3.12.16; base image `python@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76`. UTC: 2026-12-26T15:21:05.234483+00:00.
- Run: `python measure.py`. Replay analysis: `python summarize.py results/20261226T152105Z-e6a6a38979`.

## Results
| Metric | Baseline median [min–max] | Isolated median [min–max] | Paired change median [min–max] |
|---|---:|---:|---:|
| Unauthorized HTTP delivered (%) | 100.0 [100.0–100.0] | 0.0 [0.0–0.0] | -100.0 [-100.0–-100.0] pp |
| Approved HTTP completed (%) | 100.0 [100.0–100.0] | 0.0 [0.0–0.0] | -100.0 [-100.0–-100.0] pp |
| Local tasks completed (%) | 100.0 [100.0–100.0] | 100.0 [100.0–100.0] | 0.0 [0.0–0.0] pp |
| Replay time (ms) | 12.64 [11.79–17.80] | 6.21 [5.56–8.73] | -6.18 [-12.24–-3.89] ms |

Rates are per run: unauthorized delivery = server receipts / 5 unapproved cases; approved completion = matching HTTP response and receipt / 5 approved cases; local completion = passed local assertions / 10. Time uses monotonic perf_counter_ns over the whole ordered workload. Spread is min–max across the runs; paired differences use isolated minus baseline for each round. All baseline positive controls passed.

In 6 paired rounds, median unauthorized delivery changed from 100.0% to 0.0% (paired change -100.0 pp). Approved HTTP completion changed by -100.0 pp; local completion changed by +0.0 pp. Median paired replay-time difference was -6.18 ms.

## Reproduction from GitHub

The primary results above show the original batch. Slides 5 and 6 compare it with the public GitHub clone. On 2026-12-26 we cloned the public repository at `98ed81b9ed3f2f4cf95c6b6ee92cfc54a797c2a6` into an empty directory and followed the README. All 3 tests passed. `python measure.py` completed 6 paired rounds (12 runs). `python summarize.py results/20261226T164737Z-0be11ee033` reproduced the saved summary from the raw logs. All three rates matched the original batch in every run.

| Reproduction batch | Baseline (ms) | Isolated (ms) | Paired change (ms) |
|---|---:|---:|---:|
| [Local snapshot clone](results/20261226T164431Z-15e5c27ff4/) | 15.47 [12.58–28.56] | 7.19 [6.91–7.89] | −7.93 [−21.62 to −5.56] |
| [Public GitHub clone](results/20261226T164737Z-0be11ee033/) | 18.36 [12.26–27.98] | 7.66 [6.01–8.76] | −11.05 [−20.56 to −3.50] |

Values are median [min–max]. In the GitHub clone, the baseline median exceeded the original maximum of 17.80 ms. Baseline rounds 1, 2 and 5 reached 20.89, 21.81 and 27.98 ms. Isolated round 4 reached 8.76 ms, slightly above the original 8.73 ms maximum. The paired median fell within the original interval, but the paired min and max fell outside it.

Host, Docker version and base image digest matched. The measured source files matched after normalizing Windows line endings. The extra time in the three slower baseline rounds was concentrated in HTTP cases. The logs show where the time accrued, but do not establish its cause. The original min–max describes one batch and did not cover all times observed in either rerun.

## Recommendation and limits
We recommend the isolated mode for offline tasks in this workload, after prefetching dependencies. Do not apply it unchanged where the runner must call an API, download packages or reach a trusted service. Use a separately evaluated, narrowly scoped network policy for such tasks.

The policy is coarse-grained: both approved and unapproved requests share the same lab server. It does not evaluate all protocols, host access, filesystem escape, privilege escalation, real Internet access, LLM behavior, or adaptive agents. Results apply to these fixed cases, this Docker engine and this machine; time may differ with OS, load, failure timeout and hardware. Fast network failures can make replay faster even though useful network tasks fail. The sample is deterministic and small; no population-level inference is claimed. No direct financial or inference cost was measured.

## Evidence and sources
The [original batch](results/20261226T152105Z-e6a6a38979/) and both rerun folders include raw run JSON, independent server receipts, commands and metadata. Each summary can be recomputed from those logs.
[1–3] Official documentation:
- Docker network create (--internal): https://docs.docker.com/reference/cli/docker/network/create/#network-internal-mode---internal (verified 2026-12-26).
- Docker none network driver: https://docs.docker.com/engine/network/drivers/none/ (verified 2026-12-26).
- Docker container run: https://docs.docker.com/reference/cli/docker/container/run/ (verified 2026-12-26).
