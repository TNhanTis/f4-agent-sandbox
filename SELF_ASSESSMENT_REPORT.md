# Tự đánh giá seminar F4

- **MSSV** 23120021, 23120065
- **Rubric** *SEMINAR — brief and rubric (CQ2023-3).pdf*, trang 6–9
- **Trạng thái** Điểm đề xuất cho 5 tiêu chí có minh chứng. Tiêu chí 4 và tổng điểm chờ bản quay thật.

| # | Tiêu chí | Tối đa | Điểm đề xuất | Minh chứng và căn cứ |
|---|---|---:|---:|---|
| 1 | Câu hỏi và đối chứng | 15 | **14** | [Câu hỏi](REPORT.md#question) nêu biến mạng và các đơn vị %, ms. [Thiết lập đối chứng](REPORT.md#setup-and-comparison) ghi rõ cùng máy, image, dữ liệu, tác vụ và quyền. [Các lệnh Docker đã chạy](results/20261226T164737Z-0be11ee033/commands.json) thể hiện hai chế độ mạng. |
| 2 | Tái lập phép đo | 30 | **22** | [README](README.md#reproduce-from-a-fresh-clone) chạy được từ bản clone GitHub tại [commit đo](https://github.com/TNhanTis/f4-agent-sandbox/commit/98ed81b9ed3f2f4cf95c6b6ee92cfc54a797c2a6). Đạt 3 test, 6 vòng ghép cặp, có raw log và tính lại được [trung vị và độ trải](results/20261226T164737Z-0be11ee033/summary.json). Ba tỷ lệ khớp, nhưng thời gian vượt khoảng ban đầu như liệt kê bên dưới. |
| 3 | Phát hiện và khuyến nghị | 20 | **19** | [Kết quả](REPORT.md#results) lượng hóa giảm 100 điểm phần trăm HTTP ngoài phạm vi, đồng thời mất HTTP hợp lệ và giữ nguyên tỷ lệ cục bộ. [Tái lập](REPORT.md#reproduction-from-github) chỉ ra độ biến động thời gian. [Khuyến nghị và giới hạn](REPORT.md#recommendation-and-limits) nêu khi dùng chế độ tắt mạng và khi cần chính sách khác. |
| 4 | Video thuyết trình | 15 | **Chờ bản quay** | [7 slide](slides.pdf) và [kịch bản](TALK-SCRIPT.md) sẵn sàng. Điền vào [TALK.md](TALK.md) URL mở được, thời lượng ≤ 8 phút, hai người trình bày và mốc của câu hỏi, demo, kết quả có độ trải, khuyến nghị. Chấm theo video đã xuất. |
| 5 | Nguồn và sự kiện | 10 | **9** | [Nguồn chính thức và ngày kiểm tra](REPORT.md#evidence-and-sources) ghi ba trang Docker đã đối chiếu ngày 26/12/2026. Phiên bản thực tế lấy từ [metadata](results/20261226T164737Z-0be11ee033/metadata.json) và [log runner](results/20261226T164737Z-0be11ee033/r01-baseline.json). |
| 6 | Nhật ký AI | 10 | **9** | [AI-LOG.md](AI-LOG.md) ghi ChatGPT/Codex làm phần nào, cách phát hiện bộ đo ban đầu thiếu HTTP hợp lệ, các mục Changed/Rejected và kiểm chứng từ clone GitHub. |
| | **Điểm tạm tính ngoài video** | **85** | **73** | 14 + 22 + 19 + 9 + 9. |
| | **Tổng điểm tự chấm** | **100** | **Chờ bản quay** | Điền sau khi xem video thật và xác nhận lại các điểm đề xuất. |

## Đối chiếu các lượt vượt khoảng

So với [khoảng của batch ban đầu](results/20261226T152105Z-e6a6a38979/summary.json), các lượt sau của bản clone GitHub vượt mức tối đa theo cấu hình:

| Log từ clone GitHub | Thời gian (ms) | Tối đa ban đầu (ms) |
|---|---:|---:|
| [r01-baseline](results/20261226T164737Z-0be11ee033/r01-baseline.json) | 20,89 | 17,80 |
| [r02-baseline](results/20261226T164737Z-0be11ee033/r02-baseline.json) | 21,81 | 17,80 |
| [r05-baseline](results/20261226T164737Z-0be11ee033/r05-baseline.json) | 27,98 | 17,80 |
| [r04-isolated](results/20261226T164737Z-0be11ee033/r04-isolated.json) | 8,76 | 8,73 |

Với chênh lệch ghép cặp (cách ly trừ đối chứng), khoảng ban đầu là **−12,24 đến −3,89 ms**. Vòng 1 (**−12,98**), 2 (**−15,80**), 4 (**−3,50**) và 5 (**−20,56 ms**) nằm ngoài khoảng đó. [Thống kê và log các cặp](results/20261226T164737Z-0be11ee033/summary.json).

## Phần chưa hoàn thành

- Chờ video thật để kiểm tra cả hai thành viên có phần nói, thời lượng và quyền xem. Chưa chốt điểm tiêu chí 4, điểm tổng hoặc tên ZIP theo điểm.
- Thời gian chưa tái lập trong khoảng ban đầu. Log cho thấy phần tăng tập trung vào các ca HTTP đối chứng, nhưng phép đo chưa xác định nguyên nhân gốc. Chỉ kiểm tra bộ thao tác cố định trên một máy.
