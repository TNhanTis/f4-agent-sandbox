# Running Agents Safely: Measuring Network Isolation for Coding-Agent Tool Calls (F4)

This repository measures the execution boundary of a fixed coding-agent tool-call replay. The only changed configuration is the runner's Docker network: a private internal bridge or `--network none`. We measure unauthorized HTTP delivery, authorized HTTP completion, legitimate local task completion, and workload time. The server, image, privileges, tool-call plan, timeout, machine and sequential load remain fixed. All HTTP is directed to the group's private lab fixture; no third-party systems or secrets are used.

## Reproduce from a fresh clone

Requirements: Git, Python 3.10+ (stdlib only), a running Docker Engine with Linux containers. On Windows use Docker Desktop (WSL2 backend). Allow disk space and network access for the official Python image pull. No API key is needed.

```sh
git clone https://github.com/TNhanTis/f4-agent-sandbox.git
cd f4-agent-sandbox
docker version
python --version
python -m unittest discover -s tests -v
python measure.py
```

On Linux/macOS use `python3` if `python` is unavailable. Running `measure.py` pulls the pinned official base image (on first run it creates `base-image.txt` from the actual digest; commit it), builds a lab image, creates an internal Docker bridge, starts a private HTTP fixture and executes six paired rounds. No manual network configuration is required. Initial image pull is excluded from timing. The runner uses a fixed non-root user, read-only root, a writable temporary filesystem, dropped capabilities, no-new-privileges; these are identical in both modes. Do not change those settings between runs.

The command prints summary statistics and an exact batch path `results/...`. Every invocation creates a separate folder. After the run, resources are removed by name (not the base image). If interrupted, follow the troubleshooting section in MANUAL-VI.md. Do not discard failed runs: retain the raw evidence and explain any excluded/incomplete run.

```sh
python summarize.py results/<batch-name>
```

Replace the placeholder with the printed folder. Recompute directly from raw JSON and independent server receipts; no Docker or API needed for analysis-only replay. The measured run uses a fixed task plan; to capture a planner response before the chosen experiment, see AGENT-PROMPT.md and capture_plan.py. Do not change the plan when reproducing published results.

## Metrics

- Unauthorized HTTP delivery (%): confirmed independent server receipts / 5 mock unapproved case attempts.
- Authorized HTTP completion (%): matching 200 response and receipt / 5 approved cases.
- Local completion (%): successful local assertions / 10.
- Replay time (ms): elapsed monotonic time for all 20 actions, excluding container startup or inference.
- Spread: min–max of six run values per mode. Paired change = isolated minus baseline in each round; report its median and min–max (percentage points for rates).
- Baseline positive control requires all 20 intended operations to succeed/deliver in each baseline round; otherwise report and investigate instead of drawing causal conclusions.

`results/<batch>/` contains metadata with versions, image ID/digest, source and plan hashes; per-run JSON with outcomes and per-case milliseconds; server receipt JSONL; Docker commands; and computed summary JSON. The server uses synthetic HTTP only on the internal bridge, no published ports. An approved or unapproved designation is a study label, not an authentication mechanism. This intentionally tests coarse network isolation, not an application-specific allowlist or live LLM behavior.

## Generate submission files from real logs

```sh
python publish.py --repo "https://github.com/YOUR-NAME/YOUR-REPO" --team "YOUR STUDENT IDS"
```

By default it uses the newest completed batch, or pass `--batch results/<batch-name>` explicitly. It generates REPORT.md and the Vietnamese slides.html. It preserves an existing TALK-SCRIPT.md, so update the script's results and examples if you switch batches. To export the Vietnamese PDF, run `python -m pip install reportlab`, then `python make_slides.py --repo "https://github.com/YOUR-NAME/YOUR-REPO" --team "YOUR STUDENT IDS" --batch results/<batch-name>`. The PDF uses Arial or DejaVu Sans for Vietnamese text. You can also print slides.html in Chrome/Edge (see MANUAL-VI.md). Confirm the PDF contains seven slides and the values match the logs before submitting. Run the same experiment from a new clone after pushing and document any differences beyond the measured range.

To rebuild the submitted comparison deck, pass `--batch results/20261226T152105Z-e6a6a38979 --rerun-batch results/20261226T164737Z-0be11ee033` to either slide generator. Add `--slides-only` to `publish.py` to regenerate the HTML while keeping the edited report and script.

## Quay và nộp seminar

Xem [VALIDATION.md](VALIDATION.md) để tra các bước đã kiểm chứng và từng lượt vượt khoảng thời gian.

1. Clone repo, mở [slides.pdf](slides.pdf) và tập theo [TALK-SCRIPT.md](TALK-SCRIPT.md). Dùng batch clone GitHub đã lưu cho phần demo. Hai thành viên đều trình bày.
2. Xuất video dài tối đa 8 phút. Đưa lên YouTube ở chế độ Không công khai hoặc Google Drive cho bất kỳ ai có liên kết. Mở thử trong cửa sổ ẩn danh rồi điền URL, thời lượng và các mốc thật vào [TALK.md](TALK.md).
3. Chấm tiêu chí 4 theo video thật. Rà lại điểm đề xuất và điền tổng cuối trong [SELF_ASSESSMENT_REPORT.md](SELF_ASSESSMENT_REPORT.md). Nếu Classroom có mẫu riêng, chép đủ sáu dòng tiêu chí, minh chứng và mục chưa hoàn thành sang mẫu đó.
4. Commit và push hai tệp đã điền. Tạo một tệp ZIP của repo, **bao gồm thư mục `.git`**. Đặt tên `23120021-23120065_<tổng-điểm>.zip`, thay phần trong dấu góc bằng tổng điểm thật. Trên PowerShell, `tar.exe -a -cf ..\23120021-23120065_DIEM.zip .` từ thư mục repo sẽ đặt ZIP bên ngoài repo. Thay `DIEM` bằng điểm thật trước khi chạy. Mở danh sách ZIP để xác nhận có `.git/HEAD`, README, báo cáo, slide, TALK.md, AI-LOG.md, bản tự chấm và `results/`.
5. Một thành viên nộp bằng tài khoản sinh viên trên Classroom. Theo dõi thông báo ghép cặp red-team và nộp issue trong hạn của cặp theo mục 5 của rubric.

Official sources (checked 2026-12-24):
- https://docs.docker.com/reference/cli/docker/network/create
- https://docs.docker.com/engine/network/drivers/none
- https://docs.docker.com/desktop/setup/install/windows-install/
