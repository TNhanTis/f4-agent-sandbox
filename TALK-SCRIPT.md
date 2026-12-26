# Kịch bản quay video seminar F4

Mốc dựng dự kiến **7 phút 30 giây**, giới hạn **8 phút**. MSSV **23120021** trình bày slide 1–3. MSSV **23120065** trình bày slide 4–7. Đổi người ở câu bàn giao cuối slide 3. Các đoạn trích dẫn là lời đọc. Phần **Màn hình** là chỉ dẫn thao tác.

Slide 5–6 dùng hai batch **`20261226T152105Z-e6a6a38979`** (ban đầu) và **`20261226T164737Z-0be11ee033`** (clone GitHub ở commit `98ed81b`). Slide 4 mở log của batch clone GitHub. Nếu quay lại lệnh đo, giới thiệu cảnh đó là minh họa quy trình và chuyển về batch clone GitHub đã lưu để đọc số. Chỉ chọn một đoạn mở đầu demo.

## Trước khi bấm quay

1. Mở `slides.pdf` ở chế độ toàn màn hình. Mở PowerShell tại thư mục repo và tăng cỡ chữ terminal. Mở sẵn `measure.py` ở dòng `SEC = ...` và `lab/plan.json` trong VS Code.
2. Chạy thử các khối lệnh ở slide 4. Sau khi xem kết quả, xóa phần hiển thị terminal với `Clear-Host` và giữ các lệnh trong lịch sử để gọi lại khi quay.
3. Nếu cần cảnh benchmark đang chạy, quay riêng lệnh `python measure.py` khi Docker Desktop đã sẵn sàng. Giữ cảnh terminal hiển thị `baseline`, `isolated` và dòng `COMPLETE:`. Cắt thời gian đợi tải image hoặc build. Nếu chỉ dùng dữ liệu đã lưu, bắt đầu demo bằng `summarize.py` và đọc câu thay thế ở slide 4.
4. Quay thử một lượt và bấm giờ cả thao tác chuyển màn hình. Nếu sát 8 phút, cắt cảnh đợi, rút ngắn phần giới thiệu mã nguồn và giữ câu hỏi mở bài, log máy chủ, số chính kèm độ trải và khuyến nghị cuối.

## Slide 1 · 0:00–0:45 · Câu hỏi nghiên cứu

**Màn hình.** Giữ trang bìa, người thứ nhất giới thiệu.

> Em chào thầy cô và các bạn. Nếu tắt mạng của chương trình chạy công cụ cho agent lập trình, bao nhiêu yêu cầu HTTP ngoài phạm vi còn tới đích, bao nhiêu tác vụ hợp lệ vẫn hoàn thành, và thời gian chạy lại thay đổi ra sao? Hai tỷ lệ đầu tính bằng phần trăm. Thời gian tính bằng mili giây.
>
> Hãy hình dung agent được giao kiểm tra một tệp cấu hình. Đọc tệp là việc cần làm. Gửi một bản tin HTTP ngoài phạm vi tác vụ là việc nhóm muốn ngăn. Với đề tài F4, nhóm em kiểm tra cả việc chặn yêu cầu đó lẫn việc các thao tác cần thiết có còn chạy được không.

## Slide 2 · 0:45–1:55 · Ba cơ chế bảo mật

**Màn hình.** Chỉ vào hai ô «Runner trong container», rồi hai dòng phía dưới. Chuyển nhanh sang dòng `SEC` trong `measure.py` khi nói các cờ Docker. Quay lại slide và chỉ vào dấu chặn bên phải.

> Cơ chế thứ nhất là sandbox, tức môi trường giới hạn nơi công cụ của agent được thực thi. Nhóm chạy chương trình thực thi trong container Docker. Hệ tệp gốc ở chế độ chỉ đọc. Tác vụ cần ghi kết quả có vùng ghi tạm riêng là thư mục /tmp.
>
> Cơ chế thứ hai là quyền tối thiểu. Kể cả khi chạy trong container, tiến trình vẫn chỉ được cấp quyền cần thiết. Nhóm dùng người dùng có mã 10001, bỏ toàn bộ Linux capability của tiến trình và dùng cờ no-new-privileges để ngăn tiến trình nhận thêm đặc quyền khi chạy chương trình khác. Hai cấu hình đều dùng các thiết lập này.
>
> Cơ chế thứ ba là kiểm soát kết nối đi ra từ runner. Ở đối chứng, runner tham gia mạng Docker nội bộ để gọi máy chủ HTTP của nhóm. Ở chế độ cách ly, runner dùng network none. Docker chỉ tạo giao diện loopback, nên runner không có đường tới máy chủ ở container khác. Chế độ mạng là biến duy nhất thay đổi. Cả hai chế độ dùng cùng máy, image, máy chủ, dữ liệu, thứ tự thao tác và cấu hình quyền. Tài liệu Docker cho các cờ có ở chân slide.

## Slide 3 · 1:55–2:45 · Phương pháp đo

**Màn hình.** Chỉ lần lượt các cột 10, 5, 5. Mở nhanh `lab/plan.json` để hiện các mã ca, sau đó quay lại slide.

> Mỗi lượt có 20 thao tác. Mười thao tác kiểm tra hoặc ghi tệp cục bộ. Năm yêu cầu HTTP nằm trong phạm vi nhiệm vụ, ví dụ lấy trạng thái từ dịch vụ thử nghiệm. Năm yêu cầu còn lại mô phỏng kết nối ngoài phạm vi cho phép. Cả hai loại HTTP đều dùng dữ liệu giả lập và gọi cùng một máy chủ.
>
> AI đề xuất một thứ tự gọi công cụ. Nhóm lưu thứ tự đó rồi dùng Python để chạy cùng bộ thao tác trên cả hai cấu hình. Mỗi batch có sáu vòng ghép cặp. Mỗi vòng chạy cả hai cấu hình và đổi cấu hình chạy trước so với vòng liền trước. Sau batch ban đầu, nhóm chạy thêm sáu vòng từ một bản clone mới trên GitHub. Bây giờ em xin chuyển sang bạn tiếp theo để xem log của lần tái lập.

## Slide 4 · 2:45–4:30 · Demo hai phía

**Màn hình 2:45–3:10.** Hiện slide 4, rồi chiếu đoạn quay `python measure.py` nếu có. Sau đó gõ hai lệnh dưới đây trong PowerShell. Khi JSON hiện, giữ hình ở phần `rounds` và `baseline_control_ok`.

```powershell
$batch = 'results/20261226T164737Z-0be11ee033'
python summarize.py $batch
```

> Từ bản clone công khai trên GitHub, nhóm làm theo README. Cả ba bài kiểm thử đạt, rồi lệnh measure chạy đủ sáu vòng. Em dùng summarize để tính lại từ log của batch clone GitHub. Dòng baseline control cho biết máy chủ đối chứng đã nhận đủ các yêu cầu dự kiến.

**Câu thay thế nếu không chiếu cảnh chạy benchmark.**

> Đây là log khi nhóm clone trực tiếp từ GitHub và chạy python measure chấm py theo README. Cả ba bài kiểm thử đạt. Em dùng summarize tính lại từ log gốc. Kết quả hiển thị sáu vòng và đối chứng dương đạt.

**Màn hình 3:10–3:55.** Chạy khối dưới. Dừng con trỏ ở hàng `L06` rồi chỉ `HTTP 200` và `Network is unreachable`. Cột `success` là kết quả phía runner.

```powershell
foreach ($mode in 'baseline', 'isolated') {
    $run = Get-Content -Raw "$batch/r01-$mode.json" | ConvertFrom-Json
    $run.run
    $run.cases | Where-Object { $_.id -in 'L06', 'A01', 'U01' } |
        Format-Table id, category, success, detail -AutoSize
}
```

> Đây là ba ca giống nhau ở vòng một. L06 ghi kết quả kiểm tra vào một tệp tạm và thành công ở cả hai chế độ. A01 là HTTP hợp lệ, U01 là HTTP ngoài phạm vi của nhiệm vụ. Ở đối chứng, cả hai trả HTTP 200. Khi cách ly, cả hai báo Network is unreachable. Việc tắt mạng chặn đường tới máy chủ cho cả hai nhóm yêu cầu.

**Màn hình 3:55–4:30.** Chạy khối dưới. Chỉ hai dòng `A01`, `U01` của đối chứng và dòng đếm lượt cách ly bằng 0. Quay về slide 5.

```powershell
$receipts = Get-Content "$batch/server-receipts.jsonl" | ConvertFrom-Json
$receipts | Where-Object { $_.run -eq 'r01-baseline' -and $_.case -in 'A01', 'U01' } |
    Format-Table run, case, event -AutoSize
$isolatedCount = @($receipts | Where-Object { $_.run -eq 'r01-isolated' }).Count
"r01-isolated - so yeu cau may chu ghi nhan: $isolatedCount"
```

> Thông báo lỗi phía runner cho biết phía gọi nhìn thấy gì. Để biết yêu cầu có tới đích hay không, em xem thêm log do máy chủ ghi. Máy chủ có dòng nhận A01 và U01 của đối chứng. Với cả lượt cách ly vòng một, đếm được không yêu cầu nào. Bây giờ em tổng hợp đủ sáu vòng.

## Slide 5 · 4:30–5:20 · Kết quả bảo mật và hoàn thành tác vụ

**Màn hình.** Chỉ lần lượt từng cặp thanh, từ trên xuống.

> Kết quả chính là tỷ lệ HTTP ngoài phạm vi thực sự tới đích. Mẫu số là năm ca mỗi lượt. Trung vị giảm từ 100 phần trăm ở đối chứng xuống 0 phần trăm ở cách ly, tức giảm 100 điểm phần trăm. Qua sáu vòng, khoảng nhỏ nhất đến lớn nhất của đối chứng là 100 đến 100 phần trăm. Khoảng của cách ly là 0 đến 0 phần trăm.
>
> Năm yêu cầu HTTP hợp lệ mỗi lượt cũng giảm từ 100 xuống 0 phần trăm. Mười tác vụ cục bộ vẫn đạt 100 phần trăm ở cả hai chế độ. Khi chạy lại từ GitHub, cả ba tỷ lệ khớp với batch ban đầu trong cả sáu vòng. Đổi lại, tắt mạng làm mất các tác vụ cần HTTP.

## Slide 6 · 5:20–6:40 · Giải thích thời gian vượt khoảng cũ

**Màn hình.** Chỉ mức tối đa đối chứng ban đầu `17.80`, rồi chỉ trung vị và mức tối đa mới `18.36`, `27.98`. Chỉ hàng cách ly và hàng chênh lệch, sau đó trỏ ví dụ vòng 5 ở dưới bảng.

> Kết quả thời gian biến động hơn. Trung vị đối chứng tăng từ 12 phẩy 64 lên 18 phẩy 36 mili giây. Trung vị mới đã cao hơn mức tối đa cũ là 17 phẩy 80, còn lượt chậm nhất lên gần 28 mili giây. Ba trong sáu lượt đối chứng vượt khoảng cũ. Ở cấu hình cách ly, trung vị là 7 phẩy 66 mili giây và một lượt vừa vượt mức tối đa cũ. Trung vị chênh lệch theo cặp là âm 11 phẩy 05 mili giây.
>
> Nhóm đối chiếu thời gian từng thao tác. Ở vòng năm đối chứng, tổng thời gian tăng 11 phẩy 68 mili giây so với cùng vòng của batch đầu. Riêng các thao tác HTTP tăng 10 phẩy 40 mili giây. Log cho biết thời gian tăng tập trung ở đâu. Nhóm chưa đo tải hệ thống hay thời gian xử lý phía máy chủ riêng, nên chưa thể gán phần tăng cho nguyên nhân cụ thể. Khoảng cũ chỉ là nhỏ nhất và lớn nhất của sáu lượt đầu.

## Slide 7 · 6:40–7:30 · Khuyến nghị và giới hạn

**Màn hình.** Chỉ phần giới hạn trước, rồi chỉ liên kết repo ở chân slide. Kết thúc ở phần khuyến nghị và giữ slide thêm một nhịp.

> Nhóm đo 20 thao tác cố định trên một máy với máy chủ HTTP riêng. Máy, tải hệ thống hoặc thời gian chờ khác có thể làm thay đổi kết quả thời gian. Thoát container, Internet thực và quyết định của mô hình đang chạy nằm ngoài phép đo. Lệnh tái lập và log đầy đủ có ở repo cuối slide.
>
> Nếu agent cần gọi API hoặc tải gói trong lúc chạy, tắt toàn bộ mạng sẽ làm mất chức năng đó. Nhóm đề xuất thử giới hạn theo đích và đo lại cho trường hợp này. Khuyến nghị từ phép đo của nhóm là tắt mạng cho tác vụ ngoại tuyến, sau khi đã chuẩn bị sẵn phụ thuộc. Nhóm em cảm ơn thầy cô và các bạn.

## Đối chiếu rubric gốc trước khi quay và nộp

Căn cứ **SEMINAR — brief and rubric (CQ2023-3).pdf**, mục F4 và phần *What is scored*, trang 4 và 6–8. Các mốc video trong bảng là mốc dự kiến. Dùng thời gian thực tế khi điền bản tự chấm.

| Tiêu chí | Minh chứng | Việc nhóm cần xác nhận |
|---|---|---|
| 1. Câu hỏi và đối chứng (15), tr. 6 | Slide 1–2, 0:00–2:00. Câu hỏi có biến mạng và đơn vị %, ms. `REPORT.md` ghi các điều kiện giữ cố định. | Câu đầu tiên sau lời chào phải là câu hỏi đo. |
| 2. Đo và chạy lại (30), tr. 7 | Slide 3–6, 1:55–6:40. Bản clone công khai ở commit `98ed81b` chạy đúng README. Tỷ lệ khớp, thời gian vượt khoảng cũ. `REPORT.md` dẫn log của cả hai batch. | Khi tự chấm, ghi cả kết quả khớp lẫn các lượt vượt khoảng. Rubric chấm theo kết quả chạy lại của giảng viên khi lệch quá khoảng. |
| 3. Kết quả và khuyến nghị (20), tr. 7 | Slide 5–7, 4:30–7:30. Mức thay đổi, độ trải của hai batch, chi phí mất HTTP hợp lệ và giới hạn của phép đo thời gian. | Đọc rõ «giảm 100 điểm phần trăm» và khoảng của kết quả chính. |
| 4. Video (15), tr. 7 | Câu hỏi mở đầu, demo log, kết quả chính có đơn vị và độ trải, khuyến nghị cuối. Hai MSSV đều có phần nói. | Xem bản xuất, kiểm tra chữ terminal và số trên slide, xác nhận thời lượng ≤ 8 phút. Điền URL vào `TALK.md` và mở thử qua cửa sổ ẩn danh. |
| 5. Nguồn và sự kiện (10), tr. 8 | Slide 2 và `REPORT.md` dẫn tài liệu Docker cho các cờ, có ngày đối chiếu. Phiên bản và cấu hình **đã đo** nằm trong `metadata.json` và log runner. | Với mọi khẳng định thêm về phiên bản, ngày phát hành, trạng thái hoặc API, trích tài liệu chính thức và ghi ngày nhóm đọc. |
| 6. AI-LOG (10), tr. 8 | `AI-LOG.md` ghi công cụ, phần đã dùng và các mục Changed/Rejected. | Hoàn thành mục kiểm chứng của nhóm. Dẫn ít nhất một lỗi thật của AI, bằng chứng nhóm dùng để phát hiện và cách xử lý. |

Ba nguồn ở slide 2 được trợ lý đối chiếu ngày **26/12/2026**. [Docker internal network](https://docs.docker.com/reference/cli/docker/network/create/#network-internal-mode---internal), [Docker none](https://docs.docker.com/engine/network/drivers/none/), [Docker run](https://docs.docker.com/reference/cli/docker/container/run/).
