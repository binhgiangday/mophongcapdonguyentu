# Tiến độ Topic 06 • COMPLETE

Seed 84532, Ta1 Ravelo, 36×36×48 BCC, 300 K và 1 fs. Mỗi mẫu cần 30.000 bước NPT và 200.000 bước kéo.

| Ca | N | NPT | Bước kéo trong CSV | Biến dạng | Restart đã đọc | Phân tích |
|---|---:|---:|---:|---:|---:|---|
| D35 | 123.173 | 30000 | 200000 | 20.00% | pull 200000 | 101 frame đến bước 200000 |
| D00 | 124.416 | 30000 | 200000 | 20.00% | pull 200000 | 101 frame đến bước 200000 |
| D15 | 124.303 | 30000 | 200000 | 20.00% | pull 200000 | 101 frame đến bước 200000 |
| D25 | 123.957 | 30000 | 200000 | 20.00% | pull 200000 | 101 frame đến bước 200000 |

## Phục hồi và thực thi

Lần đầu log cũ dừng ở 72.900 và restart ở 72.000. Lần kế tiếp log dừng ở 108.500 và restart ở 108.000. Hai lần nối phục hồi fix lat và pull, giữ Lz0 = 158,699433371013 Å và tính lại lần lượt 900 và 500 bước. Riêng chuỗi D35 có thêm 127100 bước so với log ban đầu, trong đó 91500 bước sau lần khởi động lại gần nhất.

D25 khôi phục NPT từ bước 6.000 sau khi tiến trình dừng ở 6.400. Đã kiểm tra năm dòng chồng và chỉ tính lại 400 bước.

Dùng lệnh `topic06/task resume` sau khi kiểm tra khóa, PID và tiến độ từng ca. Tên gói trong thư mục live và [checksum](data/recovery.sha256) theo từng ca. Gói được giải nén thử và kiểm tra với LAMMPS. Dữ liệu nặng phụ thuộc vào ổ Cloud. Git lưu các bảng và mã. Xem [README](README.md) về cách phục hồi.

## Kết quả đã kiểm tra

M0–M5 hoàn tất. Hàng đợi đã thoát với mã 0. Bốn mẫu có 8.004 dòng kéo, 1.204 dòng NPT và 404 khung cấu trúc. So với log đầu ở bước kéo D35 72.900, dự án đã thêm 727.100 bước kéo và 90.000 bước NPT. Tổng cộng 1.800 bước phải tính lại do gián đoạn. Các đoạn khảo sát riêng gồm 12.000 bước phát lại, không cộng vào chiều dài production.

| Mẫu | E_app (GPa) | UTS (GPa) | ε ở UTS | Dải song tinh đầu | DXA đầu | V/V₀ ở 20% |
|---|---:|---:|---:|---:|---:|---:|
| D00 | 124,543 | 6,8628 | 9,82% | 12,8% | 13,2% | Không xác định |
| D15 | 124,280 | 6,8501 | 10,17% | 12,2% | 12,6% | 0,789 |
| D25 | 123,679 | 6,8224 | 10,40% | 11,6% | 12,0% | 1,247 |
| D35 | 122,158 | 6,7529 | 10,23% | 11,0% | 11,4% | 0,972 |

Các mốc cấu trúc lấy từ lưới chung 2.000 bước. Riêng đoạn phát lại khớp D35 định vị ngưỡng hình học ở 10,88%. Không thấy vòng kín a/2⟨111⟩ trên lưới chung. Cả bốn mẫu thiếu tín hiệu DXA xác nhận ở đỉnh đầu và không đạt điều kiện giao bền của đường offset. Vì vậy σ_y, mức giảm σ_y và σ₀,₂ để trống. D00 không có V₀ để chia. Hoàn tất phân tích vẫn cho phép kết quả không xác định theo tiêu chí đã đặt.

- [Cơ tính](data/mechanics.csv) · [Độ nhạy](data/fit-sensitivity.csv) · [Sự kiện](data/events.csv) · [Thể tích](data/void-growth.csv)
- [Kiểm tra production](data/check-production.txt) · [Khôi phục](data/check-bundles.txt) · [Hồ sơ từng chặng](manifest.json)
- [Báo cáo khoa học](report/report.pdf) · [Giải thích tiếng Việt](HUONG_DAN_VI.md) · [Quy trình tái lập](README.md)

Bốn gói TAR bước 200.000 là bộ phục hồi hiện hành. D35 đã được đóng gói lại sau khi tính lại ứng suất theo D00. Các bản TAR trung gian trùng dữ liệu đã được dọn sau đối chiếu. Vẫn giữ restart gốc và các đoạn log trong live. Nếu ổ Cloud bị mất, Git chỉ có mã và kết quả đã xuất cùng kho NPT lịch sử. Không thể suy ra tọa độ và vận tốc từ CSV.
