# Hướng dẫn thực hiện thủ công — Seminar F4

**Không nộp ZIP ban đầu.** Đây là starter repository chưa có số liệu Docker thật, video, MSSV và điểm tự đánh giá. Các test chạy tại môi trường trợ lý không thay thế thực nghiệm Docker.

## 1. Đăng ký và chốt đề tài (Classroom)
Mở sheet giảng viên đính kèm. Chọn dòng F4 — Running agents safely: sandbox, least privilege, blocked outbound network. Nếu dòng đã có nhóm, dùng Extra row, ghi mã F4 và tên chủ đề; ghi MSSV đầy đủ. Đề tài có thể đăng ký trước khi nộp. Tên đề tài:

**Running Agents Safely: Measuring Network Isolation for Coding-Agent Tool Calls**

Research question: **How does disabling sandbox networking affect unauthorized HTTP delivery (%), legitimate local and network task completion (%), and replay time (ms) for a fixed coding-agent tool-call workload?**

Phạm vi: chỉ thay đổi network. Không tự thêm cấu hình quyền, filesystem khác nhau vì vi phạm baseline.

## 2. Cài môi trường trên Windows
1. Cài Python 3.10+ từ https://www.python.org/downloads/ (tick Add Python to PATH nếu installer cho phép), Git từ https://git-scm.com/download/win.
2. Cài Docker Desktop: https://docs.docker.com/desktop/setup/install/windows-install/. Chọn Linux containers và backend WSL 2. Nếu Windows báo thiếu WSL, dùng PowerShell với quyền quản trị và chạy `wsl --install` theo hướng dẫn Windows, khởi động lại nếu yêu cầu. Mở Docker Desktop và đợi engine chạy.
3. Mở PowerShell, kiểm tra:

```powershell
python --version
git --version
docker version
docker info --format '{{.OSType}}'
```

Lệnh cuối phải in `linux`. Nếu lệnh python không chạy, thử `py -3 --version`; thay `python` bằng `py -3` trong toàn bộ hướng dẫn. Nếu Docker thiếu quyền hoặc engine chưa chạy, mở Docker Desktop và đọc lỗi, không đổi quyền tùy tiện. Cần internet để pull official base image.

## 3. Giải nén mã nguồn và tạo repository
Giải nén bằng Windows Explorer, vào thư mục f4-agent-sandbox (nơi có Dockerfile, measure.py). Trong Explorer, bấm thanh địa chỉ, gõ powershell rồi Enter.

Tạo repository **Public** trên GitHub, ví dụ f4-agent-sandbox, không tick README/gitignore/license (đã có code). Chưa cần upload ngay. Copy HTTPS URL, ví dụ https://github.com/USERNAME/f4-agent-sandbox.git.

```powershell
git init -b main
git status --short
```

Nếu bộ starter đã có .git, không init lại. Xác nhận tên repo đúng. Không commit bất kỳ token, mật khẩu, dữ liệu riêng tư nào. Đề vốn yêu cầu public repository.

## 4. Ghi lại một planner thật (khuyến nghị)
Đọc AGENT-PROMPT.md. Mở chat AI mới, paste prompt, copy toàn bộ câu trả lời JSON vào file AGENT-RESPONSE.txt bằng Notepad (Save as: UTF-8, All files). Sau đó:

```powershell
python capture_plan.py AGENT-RESPONSE.txt
```

Script kiểm tra đủ 20 ID, mỗi ID đúng một lần rồi cập nhật lab/plan.json. Ghi tên model thật, ngày, prompt và phản hồi vào AI-LOG.md. Nếu AI trả sai, giữ lại response lỗi ngoài plan đang sử dụng và ghi cách phát hiện vào Changed/Rejected. Nếu không capture được, plan mặc định là plan do trợ lý dựng; phải nói rõ đây là controlled AI-authored replay, không phải agent live.

## 5. Test và đo thật
Đóng ứng dụng nặng để ổn định máy; đừng chạy đồng thời benchmark hoặc tải lớn. Có thể quay màn hình terminal cho video.

```powershell
python -m unittest discover -s tests -v
python measure.py
```

Chờ kết thúc. Lệnh đo tự cài image Python, tạo 1 internal test network + fixture server, chạy 6 vòng x 2 cấu hình (12 container runner); tự ghi logs và xóa tài nguyên thử nghiệm. Mỗi case HTTP timeout 1 giây. Không gọi dịch vụ thật, không cần API key. Kết quả dự kiến theo thiết kế (không phải số liệu đã đo): baseline HTTP đến fixture; isolated bị ngăn kết nối; local tasks vẫn có thể chạy. Approved network requests cũng có thể bị chặn. Thời gian có thể tăng hoặc giảm.

Dòng cuối sẽ in `COMPLETE: results/<batch>`. Sao chép đúng tên batch. Nếu lỗi thì giữ logs; không sửa số liệu. Nếu baseline positive control fail, phải sửa lỗi môi trường và chạy lại; giải thích batch lỗi trong report/AI-LOG.

Mở:
- results/<batch>/metadata.json — máy, phiên bản, digest, hash source/plan.
- r01-baseline.json và r01-isolated.json — mỗi case có outcome và ms.
- server-receipts.jsonl — xác nhận request từ phía server.
- summary.json — statistics, per_run, paired_delta_isolated_minus_baseline.

```powershell
python summarize.py results/<batch>
```

Thay <batch> bằng tên thật; so lại kết quả summary.json. Nếu số liệu ngoài spread giữa hai máy, không giấu; trình bày khác biệt phần cứng/load/timeout. Phân tích thời gian chỉ của workload chứ không gồm startup hoặc model call.

## 6. Sinh REPORT.md, chuẩn bị slides.pdf và video
Từ URL repo Public (bỏ hậu tố .git nếu muốn), thay cả URL, MSSV và batch bằng giá trị thật:
```powershell
python publish.py --repo "https://github.com/USERNAME/f4-agent-sandbox" --team "2312xxxx, 2312yyyy" --batch results/<batch>
```
Script tạo REPORT.md và slides.html bằng số từ log thật. Nếu đã có TALK-SCRIPT.md, script giữ bản đã biên tập. Khi đổi batch, đối chiếu lại số và ví dụ trong kịch bản với batch mới.
- REPORT.md phải <=3 trang khi xem/print, link GitHub dòng đầu. Có thể mở VS Code Markdown Preview và kiểm tra độ dài.
- Cách tự động xuất PDF (ưu tiên): chạy `python -m pip install reportlab`, sau đó `python make_slides.py --repo "https://github.com/USERNAME/f4-agent-sandbox" --team "2312xxxx, 2312yyyy" --batch results/<batch>`. Script tạo slides.pdf từ chính raw logs. Kiểm tra đủ 7 trang.
- Cách dự phòng không cài thêm thư viện: mở slides.html trong Chrome/Edge. Ctrl+P, Save as PDF. More settings: Margins = None, Background graphics = On, Headers and footers = Off, Scale = 100/default. CSS đã đặt page 13.333 x 7.5 inch (16:9). Nếu browser override, chọn landscape và Fit to page. Xem preview 7 trang, mỗi trang một slide; không bị cắt chữ. Save đúng tên **slides.pdf** ở repo root.
- Nếu ảnh/biểu đồ cần chỉnh, sửa slides.html hoặc làm PowerPoint từ 7 nội dung đã sinh và xuất PDF. Không thêm số không có trong log.
- Dùng TALK-SCRIPT.md để quay màn hình bằng OBS/PowerPoint/Zoom/Clipchamp tùy bạn. Mở bằng câu hỏi; hiện benchmark chạy/log thật; nêu headline + đơn vị, spread; kết thúc bằng recommendation. Tối đa 8 phút và mọi thành viên phải trình bày. Có thể nói tiếng Việt hoặc tiếng Anh.
- Upload video lên YouTube chọn Unlisted hoặc Drive bật quyền Anyone with link / Viewer (kiểm tra incognito). Dán link, thời lượng và phần nói từng người vào TALK.md.

## 7. Kiểm tra AI-LOG và tự chấm
Mở AI-LOG.md, các entry hiện có là công việc trợ lý, KHÔNG phải bằng chứng bạn tự kiểm chứng. Điền lần kiểm tra của bạn:
- Nguồn chính thức Docker docs và ngày đọc.
- Kết quả chạy unit test, Docker version, batch thật.
- Một lỗi AI thật mà nhóm phát hiện, evidence và cách sửa. Ví dụ nếu AI planner thiếu ID, lưu bản lỗi và output validator. Không bịa lỗi. Có thể kiểm tra lại cách tính spread/receipt, URL nguồn và thử negative test.
- Điền Changed/Rejected cụ thể.
Tải SELF_ASSESSMENT_REPORT.md template chính thức trên Classroom nếu có, dùng đúng rubric. Chấm từng hàng và dẫn file/log/timestamp thật; ghi điều chưa làm được. Không tự chấm 100 nếu chưa có minh chứng.

## 8. Push lên GitHub và chạy lại từ fresh clone
```powershell
git add .
git status
git commit -m "Complete F4 experiment and submission files"
git remote add origin https://github.com/USERNAME/f4-agent-sandbox.git
git push -u origin main
```
Nếu remote đã tồn tại, kiểm tra `git remote -v` và sửa đúng bằng `git remote set-url origin <URL>`. Đăng nhập GitHub theo prompt, không lưu token trong repo. Mở repo ở browser incognito kiểm tra public và đủ files. Đảm bảo base-image.txt và tất cả results hợp lệ được commit.

Kiểm tra clone mới ở thư mục khác (không sửa clone ban đầu):
```powershell
cd ..
git clone https://github.com/USERNAME/f4-agent-sandbox.git f4-recheck
cd f4-recheck
python -m unittest discover -s tests -v
python measure.py
```
So sánh batch mới với spread đã báo cáo. Ghi kết quả thực tế vào AI-LOG/REPORT. Nếu dùng batch mới trong kết luận, copy nó về repo gốc, commit/push toàn bộ raw logs, regenerate report/slides. Nếu kết quả ngoài phạm vi cũ, không chọn run đẹp nhất; giải thích và cân nhắc báo cáo cả hai lần. Xóa clone thử chỉ khi chắc bạn không cần evidence nữa.

## 9. ZIP nộp Classroom
Hạn 30/12/2026 22:00 (giờ Việt Nam). Một thành viên nộp bằng tài khoản <StudentID>@student.hcmus.edu.vn.

Kiểm tra repo root: README.md, code, results/, REPORT.md, slides.pdf, TALK.md, AI-LOG.md, SELF_ASSESSMENT_REPORT.md, **.git**. Kiểm tra `git status` sạch và public GitHub đã cập nhật.

Dùng 7-Zip hoặc Windows Explorer (bật View > Show > Hidden items), nén thư mục repository bao gồm cả .git. Đặt tên theo MSSV tăng dần và tổng tự chấm thật, ví dụ **23120001-23120002-23120003_84.zip** (chỉ là ví dụ, không phải MSSV/điểm của bạn). Mở ZIP bằng phần mềm để kiểm tra .git/HEAD tồn tại và các file ở trong. Nếu dùng PowerShell có tar.exe, từ thư mục CHA của repository:
```powershell
tar -a -cf "MSSV1-MSSV2_DIEM.zip" -C "f4-agent-sandbox" .
tar -tf "MSSV1-MSSV2_DIEM.zip" | Select-String "\.git/HEAD|REPORT.md|slides.pdf|TALK.md|results/"
```
Thay tên repo, MSSV, điểm đúng. Không dùng git archive vì nó không bao gồm .git. Không nén lại file ZIP vào chính repo.

Đăng Classroom. Theo brief, bài đăng Facebook AWAD FIT HCMUS bắt đầu #AWADSeminar23_3, có title, câu hỏi, một headline number thật và link video; kỳ vote đã qua, không ảnh hưởng điểm nếu không post. Nếu không chắc giảng viên vẫn yêu cầu post, làm theo thông báo Classroom.

## 10. Red-team
Nếu nộp trước đợt ghép ngày 28/12, theo dõi lịch trên Classroom. Nếu nộp sau đợt 28/12, ghép 31/12 và deadline issue 07/01/2027 22:00. Clone repo nhóm được giao, chạy theo README, nêu số thật so với số họ báo và ít nhất một phát hiện có evidence. Tạo GitHub Issue tên:
```
[red-team] MSSV1-MSSV2
```
Nội dung:
- Commit / máy / ngày thử.
- Exact command executed.
- Their reported numbers vs your observed numbers (with units/spread).
- Finding, explanation, file/log/timestamp and reproduction.
Không có issue đúng hạn bị trừ 10 điểm. Không thực hiện test vào hệ thống ngoài phạm vi repo/lab của nhóm kia.

## Troubleshooting
- "docker not found" / daemon error: mở Docker Desktop; kiểm tra docker version và Linux containers.
- Image pull/build lỗi: internet, Docker Desktop proxy/certificate theo hướng dẫn IT; không tắt security settings.
- Unit HTTP roundtrip lỗi port 8080 in use: dừng dịch vụ local dùng cổng đó hoặc kiểm tra test; Docker benchmark không publish cổng lên host.
- Nếu bị interrupt: `docker ps -a --filter "name=f4-"`, `docker network ls --filter "name=f4-net-"`, chỉ remove container/network theo tên batch bạn xác nhận thuộc lần chạy của mình. Không dùng prune hoặc xóa tài nguyên nhóm/người khác.
- Nếu generated slides hoặc report dài/cắt, sửa layout nhưng giữ số/đơn vị, export lại. Nếu thiếu Docker thì không thể claim đã đo Docker; chạy trên máy thành viên khác hoặc một Linux machine được phép dùng, ghi setup thật.
