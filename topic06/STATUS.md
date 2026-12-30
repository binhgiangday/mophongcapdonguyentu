# Tiến độ Topic 06 • INCOMPLETE

Seed 84532, Ta1 Ravelo, 36×36×48 BCC, 300 K và 1 fs. Mỗi mẫu cần 30.000 bước NPT và 200.000 bước kéo.

| Ca | N | NPT | Bước kéo trong CSV | Biến dạng | Checkpoint kéo đã đọc | Phân tích |
|---|---:|---:|---:|---:|---:|---|
| D35 | 123.173 | 30.000 | 128000 | 12.80% | 128000 | 64 frame đến bước 126000 |
| D00 | 124.416 | 0 | 0 | 0% | — | Hình học và mesh trước NPT |
| D15 | 124.303 | 0 | 0 | 0% | — | Hình học |
| D25 | 123.957 | 0 | 0 | 0% | — | Hình học |

## Phục hồi và thực thi

Lần đầu log cũ dừng ở 72.900 và restart ở 72.000. Lần kế tiếp log dừng ở 108.500 và restart ở 108.000. Hai lần nối phục hồi fix lat và pull, giữ Lz0 = 158,699433371013 Å và tính lại lần lượt 900 và 500 bước. Chuỗi hợp nhất có thêm 55100 bước so với log ban đầu, trong đó 19500 bước sau lần khởi động lại gần nhất.

Dùng lệnh `topic06/task resume` sau khi kiểm tra khóa, PID và tiến độ từng ca. Gói `D35-pull-resume-127000.tar` trong thư mục live có [checksum](data/recovery.sha256). Gói được giải nén thử và kiểm tra với LAMMPS. Dữ liệu nặng phụ thuộc vào ổ Cloud. Git lưu các bảng và mã. Xem [README](README.md) về cách phục hồi.

## Kết quả hiện có

- M0–M1 đã kiểm tra bốn mô hình và SHA-256. M2 đang thực hiện theo thứ tự D35 → D00 → D15 → D25.
- M3 có E_app = 122.158 GPa ở 0,1–0,8%. Cực đại lấy mẫu 6.7529 GPa tại 10.23%. Xem [cơ tính](data/mechanics.csv) để phân biệt đỉnh, chảy và UTS.
- M4 có V/V₀ = 0.9213696755513657 tại bước 126000 so với affine 0.991711563110085. Tổng chiều dài DXA lớn nhất trong các frame đã đo là 101.298 nm. [Bảng sự kiện](data/events.csv) và [các mục còn thiếu](report/pending.json) ghi giới hạn của bản xuất.
- M5 đã có [báo cáo tiến độ](report/report.pdf) và [hướng dẫn tiếng Việt](HUONG_DAN_VI.md). Cần hoàn tất bốn đường kéo và kiểm chứng cơ chế để kết luận theo độ rỗng.
