# Topic 06 Ta–BCC | Tiếp tục production từ trạng thái thật

Đây là lệnh thực thi cho ChatGPT Codex. Chọn repo `binhgiangday/mophongcapdonguyentu`, nhánh `topic06-production` hoặc nhánh kế tiếp đã chứa dữ liệu mới hơn. Ưu tiên phiên cũ nếu còn thư mục `topic06/live/`. Từ gốc repo, đọc file này, `PROMPT_TOPIC06_TA.md`, `topic06/README.md`, `topic06/STATUS.md` và các chỉ dẫn repo áp dụng. **Thực thi ngay M2, sau đó M3–M5 theo dữ liệu thực.** Không chỉ lập kế hoạch, không viết lại dự án từ đầu. Giao tiếp bằng tiếng Việt.

## 1. Lấy mốc xuất phát đúng

Bản Git đã kiểm tra là `fa4461895174e34273876371f8163c9254c4a0b7`. Không checkout ngược nếu có dữ liệu mới. Dùng bảng này làm mốc đối chiếu, không gán cứng cho lần chạy mới.

| Mẫu | N | NPT đã ghi | Kéo đã xuất | Vi cấu trúc sau NPT |
|---|---:|---:|---:|---|
| D35 | 123173 | 30000/30000 | 10100/200000, ε = 1,01% | 5 frame, bước 0–8000 |
| D00 | 124416 | chưa có | chưa có | chỉ có đối chứng lúc dựng |
| D15 | 124303 | chưa có | chưa có | chưa có |
| D25 | 123957 | chưa có | chưa có | chưa có |

Giữ nguyên bốn ca 36×36×48, Ta1 Ravelo, seed 84532, 300 K, 1 fs, NPT 0 bar trong 30 ps, kéo Z ở 10⁹ s⁻¹ đến 20% trong 200 ps, ứng suất ngang mục tiêu bằng 0. Không thay bằng pilot. Nhánh cũ `topic06-ta` chỉ là cơ sở ban đầu. Không sửa `results/`.

## 2. Kiểm tra nhanh, khôi phục đúng một lần

- Kiểm tra git status, SHA, CPU, ổ đĩa, thời gian còn lại, tiến trình LAMMPS, MPI và driver hàng đợi, khóa thật của từng ca và sự tăng timestep trong log. Không giết tiến trình hay xóa lock. Nếu có hàng đợi đang tiến triển, giữ nó chạy, theo dõi và xử lý frame đã ghi xong. Không mở hàng đợi thứ hai kể cả khi D35 xong nhưng D00 đang chạy. Trạng thái “đang chạy” trong manifest không phải bằng chứng PID còn sống.
- Đọc `topic06/task`, config.json, manifest.json, data/validated-checkpoints.csv, scripts/{archive,checkpoint,md,series,analysis,micro}.py và inputs/*.in. Bảo toàn snapshot bảng, hình, báo cáo và thay đổi chưa commit trước mọi lệnh ghi. Không chạy checkpoint/analyze trên live trống làm mất bằng chứng cũ. Nếu tác vụ không có quyền thực thi, dùng `bash topic06/task ...`.
- Kiểm tra môi trường Linux, LAMMPS, MPI 2 rank như run cũ, OVITO và PLOT_PY. Chỉ setup phần thiếu, không benchmark lại nếu không cần. Giữ các checksum config, input, thế, build.data và settings.json. Không chỉnh input giữa một chuỗi để né kiểm tra.
- **Nếu còn live:** kiểm tra tất cả các part, done.json, end.restart và checkpoint luân phiên hoặc đã lưu. Xác thực lại với LAMMPS, SHA-256, bước thực, N, đơn vị và chuỗi log/frame cùng nguồn. Chọn mốc hợp lệ mới nhất trên đúng quỹ đạo; ưu tiên mốc mới hơn bảng. Ở bản đã kiểm tra, checkpoint kéo D35 bước 10000 có SHA-256 `8593d2529a5ac3c9ad5d71acc72a462ea17bfe25723d18a7d5f4c27b9181fac3`. Bước 10100 chỉ là thermo. Nếu resume từ 10000, loại phần đuôi cũ sau mốc đó khỏi chuỗi ghép và tính lại, không ghép hai lần. Không ép lùi về 10000 nếu đã chạy xa hơn.
- **Nếu mất live:** tìm bundle mới nhất do người dùng cung cấp, kiểm tra checksum và giải nén vào thư mục tạm an toàn, đối chiếu log, restart, metadata và frame trước khi dùng. Gói cũ `D35-resume-8000.tar.gz` nếu có phải khớp `topic06/data/check-bundle.txt`. Không giải nén đè dữ liệu còn dùng. Nếu không có bundle, dùng restart cuối NPT đã xác minh nếu còn. Nếu chỉ có Git, `topic06/task resume` có cơ chế gọi archive.py đọc `results/snapshot/eq.restart.gz` tại **bước NPT 29000**, hoàn thành 1000 bước NPT rồi kéo lại từ 0. Kiểm tra nguồn trước khi chạy. Không chế tạo restart từ CSV. Nếu phải phát lại, so sánh đoạn chồng cũ–mới, ghi rõ sai khác, giữ các quỹ đạo độc lập. Nếu khôi phục D35 lỗi, ghi nguyên nhân và làm ca độc lập D00 nếu khả thi.
- Nếu phiên cũ chưa có file prompt này, chỉ lấy file hướng dẫn từ nhánh mới. Không reset, clean hay checkout đè thư mục live.

## 3. Ưu tiên tính thêm bước MD, giữ được tiến độ xuyên phiên

Khi xác minh hàng đợi đã dừng và trạng thái an toàn, chạy từ thư mục gốc:

```bash
topic06/task resume
```

Hàng đợi D35 → D00 → D15 → D25. Nếu phải chạy riêng từng ca, nhớ `topic06/task run D35` không tự xét kho NPT cũ như lệnh resume. Không chạy đồng thời hai cách. Duy trì Lz0 cân bằng, mốc bước kéo, vận tốc dãn hộp và fix khi nối. Không cấp lại vận tốc, không bắt đầu lại stage đã xác nhận. Xác minh ε = step × 10⁻⁶ = Lz/Lz0 − 1, σzz[GPa] = −Pzz[bar]/10000. Mỗi ca đủ khi kéo đến bước 200000 và có frame đầu/cuối, không thiếu dữ liệu bắt buộc.

- Mục tiêu ưu tiên là hoàn tất D35 rồi chạy các mẫu còn lại. Dành phần lớn thời gian cho MD, không dừng ở mốc trung gian nếu còn tài nguyên. Đo tốc độ thực, cập nhật ETA. Nếu sắp hết phiên, chừa thời gian xác thực và bàn giao. Không hứa chạy ngầm qua phiên.
- Driver có restart mỗi 1000 bước, frame mỗi 2000. Dùng `topic06/task checkpoint` khi có dữ liệu hợp lệ, kiểm tra file ổn định. Bảo toàn checkpoint gần sự kiện để replay. Nếu cần chạy chia chặng, dùng cách kiểm soát điểm dừng đã kiểm thử, không đánh dấu done ở bước trung gian, không sửa đích 200000 trong config. Không tạo hai lần cùng part.
- **Chống mất tiến độ:** tạo gói khôi phục mới có số bước thật trong tên. Bao gồm settings, build, geometry, metadata từng part, NPT, restart đã đọc lại, log và frame cần thiết theo đúng cây thư mục. Chụp nhất quán tại một bước, không sao chép file đang ghi dở. Ghi SHA-256, kiểm tra giải nén và đọc lại trên bản tạm cách ly, xác nhận bước được chọn. Nếu quá lớn, chia gói theo phần và kèm manifest, không loại bỏ dữ liệu mà không báo. Xuất gói dưới dạng artifact có thể tải xuống hoặc tại nơi lưu bền đã được cấp quyền. Không đưa file nặng vào Git. Nếu chỉ có ổ tạm, nói rõ nguy cơ mất và vị trí gói, không coi đường dẫn cục bộ là liên kết tải.

## 4. Cập nhật phân tích, không kết luận sớm

- Chỉ chạy hậu xử lý trên dữ liệu cùng nguồn và đã ghi hoàn chỉnh. Tránh để lần replay ngắn hơn ghi đè bản xuất tốt hơn. Dùng `topic06/task analyze`, sau đó `topic06/task micro D35 --append --through <bước_frame_đã_xác_nhận>` nếu còn đủ lịch sử, khớp đường dẫn frame, panel và chuẩn thể tích. Thay dấu giữ chỗ bằng số thật. Nếu đã ở bước 10000 và có dump hợp lệ thì xử lý ngay frame này. Nếu đổi quỹ đạo, thiếu panel hoặc D00 vừa cân bằng làm đổi Ω, tính lại không dùng --append. Áp dụng cho các ca có dữ liệu. Khi đủ, chạy `topic06/task micro D00 D15 D25 D35`.
- Chạy lại `topic06/task analyze` sau micro. Đối chiếu D35 cũ: hồi quy có hệ số chặn, 71 điểm ở 0,1–0,8%, E_app ≈ 122,158 GPa, R² ≈ 0,99347. Dùng làm kiểm tra mốc cũ, không ép kết quả mới trùng. Không gọi cực đại ở đoạn kéo ngắn là UTS.
- Kiểm tra điểm còn thiếu trong scripts/analysis.py: hiện có cột yield_GPa nhưng phần tìm đỉnh chỉ gán first_peak_GPa. Bổ sung quy trình gắn bằng chứng và xác nhận chảy theo prompt gốc, tách đỉnh đầu, σ0,2 và UTS. Có kiểm thử trường hợp không đủ dữ liệu, không tự điền σ_y bằng cực đại. Tính mức giảm theo D00 khi thực sự đủ dữ liệu. Khi có sự kiện, định vị bằng DXA/PTM, ứng suất vùng và V/V₀, replay nếu có checkpoint phù hợp. Không suy diễn phát vòng hoặc song tinh từ một frame.
- Chạy `topic06/task figures`, `topic06/task report`, `python3 topic06/tests/verify_report.py` khi dữ liệu và công cụ cho phép. Chạy test liên quan nếu sửa mã. Sửa điều kiện COMPLETE trong scripts/summarize.py và kiểm thử tương ứng để phản ánh cả độ đầy đủ phân tích bắt buộc, hình và báo cáo, không chỉ tám dấu hoàn tất MD. Giữ INCOMPLETE khi thiếu. Phân biệt không quan sát thấy với chưa phân tích.

## 5. Bàn giao

Cập nhật STATUS.md, manifest, bảng checkpoint, kết quả, báo cáo và lệnh tiếp tục theo trạng thái thật. Commit thay đổi liên quan trên nhánh làm việc dựa trên topic06-production, push khi được phép và xác minh SHA từ xa. Không force-push hoặc merge. Nếu nền tảng chỉ lưu diff, nói rõ. Trả lời bằng tiếng Việt với bảng từng ca: bước NPT, bước kéo đầu và cuối phiên, % biến dạng, bước checkpoint đọc lại được, frame cuối đã phân tích, trạng thái tiến trình. Nêu số bước **mới** và số bước **phải phát lại**, thời gian còn lại, đường dẫn artifact khôi phục, lệnh tiếp tục và commit. Nếu không tăng được số bước, nêu lỗi thực, cách đã thử và phần độc lập đã hoàn thành.
