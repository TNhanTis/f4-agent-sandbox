# Kiểm chứng seminar F4

Cập nhật ngày 26/12/2026. Tệp này ghi các bước kiểm tra đã thực hiện và giới hạn còn lại. Cách chạy mới nằm trong [README](README.md#reproduce-from-a-fresh-clone).

## Chạy từ bản clone công khai

- Clone GitHub ở commit [`98ed81b`](https://github.com/TNhanTis/f4-agent-sandbox/commit/98ed81b9ed3f2f4cf95c6b6ee92cfc54a797c2a6) vào thư mục mới. Docker Engine chạy container Linux. [Cấu hình đã ghi](results/20261226T164737Z-0be11ee033/metadata.json).
- `python -m unittest discover -s tests -v` đạt **3/3**: thao tác file cục bộ, vòng gửi và nhận HTTP trong lab, tổng hợp và kiểm tra log phía máy chủ. [Mã test](tests/test_lab.py).
- `python measure.py` hoàn thành **6 vòng ghép cặp, 12 lượt**. Tất cả đối chứng dương đạt. `python summarize.py results/20261226T164737Z-0be11ee033` tính lại đúng bản tổng hợp đã lưu từ 12 log runner và log máy chủ. [Batch GitHub](results/20261226T164737Z-0be11ee033/), [tổng hợp](results/20261226T164737Z-0be11ee033/summary.json), [log máy chủ](results/20261226T164737Z-0be11ee033/server-receipts.jsonl).
- Ba tỷ lệ khớp với [batch ban đầu](results/20261226T152105Z-e6a6a38979/summary.json) trong cả sáu vòng. HTTP ngoài phạm vi tới đích và HTTP hợp lệ hoàn thành đều từ **100% xuống 0%**. Tác vụ cục bộ đạt **100%** ở cả hai cấu hình.

## Thời gian nằm ngoài khoảng ban đầu

| Lượt clone GitHub | Thời gian (ms) | Tối đa ban đầu (ms) |
|---|---:|---:|
| [Đối chứng vòng 1](results/20261226T164737Z-0be11ee033/r01-baseline.json) | 20,89 | 17,80 |
| [Đối chứng vòng 2](results/20261226T164737Z-0be11ee033/r02-baseline.json) | 21,81 | 17,80 |
| [Đối chứng vòng 5](results/20261226T164737Z-0be11ee033/r05-baseline.json) | 27,98 | 17,80 |
| [Cách ly vòng 4](results/20261226T164737Z-0be11ee033/r04-isolated.json) | 8,76 | 8,73 |

Chênh lệch theo cặp (cách ly trừ đối chứng) cũng vượt khoảng cũ **−12,24 đến −3,89 ms** ở vòng 1 (**−12,98**), 2 (**−15,80**), 4 (**−3,50**) và 5 (**−20,56 ms**). Riêng vòng 5 đối chứng, tổng thời gian tăng **11,68 ms**, trong đó các ca HTTP tăng **10,40 ms** so với [vòng 5 ban đầu](results/20261226T152105Z-e6a6a38979/r05-baseline.json). Log định vị phần thời gian tăng, còn nguyên nhân gốc chưa được xác định. [Đối chiếu trong báo cáo](REPORT.md#reproduction-from-github).

## Kiểm tra bộ tài liệu

- Đã xuất và xem **7 trang PDF** tiếng Việt, đối chiếu các số trên slide với log của hai batch và chạy thử các lệnh demo trong kịch bản bằng log GitHub. [Slide PDF](slides.pdf), [kịch bản](TALK-SCRIPT.md).
- Đã clone bản bàn giao [`a9efd56`](https://github.com/TNhanTis/f4-agent-sandbox/commit/a9efd56c19be850dd941787e68ce2cd31dc66c03) và thử tạo ZIP. Gói thử có `.git/HEAD`, các tệp nộp theo rubric và log chạy lại.
- Chờ bản video thật để xác nhận thời lượng, lời trình bày của cả hai thành viên và quyền mở liên kết. Chờ điểm video để chốt tổng điểm và tên ZIP. [Thông tin video](TALK.md), [bản tự chấm](SELF_ASSESSMENT_REPORT.md).

## Lịch sử bản starter · 24/12/2026

Môi trường trợ lý ban đầu chỉ chạy kiểm tra cú pháp, ba unit test và thử công cụ xuất slide bằng dữ liệu tổng hợp tạm. Docker chưa có trong phiên đó. Các kết luận ở trên dùng log Docker thật và kết quả clone GitHub ngày 26/12/2026.
