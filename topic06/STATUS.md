# Tiến độ Topic 06 • INCOMPLETE

Seed 84532, Ta1 Ravelo, 36×36×48 BCC, 300 K và 1 fs. Mỗi mẫu cần 30.000 bước NPT và 200.000 bước kéo.

| Ca | N | NPT | Bước kéo trong CSV | Biến dạng | Restart đã đọc | Phân tích |
|---|---:|---:|---:|---:|---:|---|
| D35 | 123.173 | 30000 | 200000 | 20.00% | pull 200000 | 101 frame đến bước 200000 |
| D00 | 124.416 | 30000 | 200000 | 20.00% | pull 200000 | 101 frame đến bước 200000 |
| D15 | 124.303 | 30000 | 200000 | 20.00% | pull 200000 | 101 frame đến bước 200000 |
| D25 | 123.957 | 30000 | 126000 | 12.60% | pull 125000 | 63 frame đến bước 124000 |

## Phục hồi và thực thi

Lần đầu log cũ dừng ở 72.900 và restart ở 72.000. Lần kế tiếp log dừng ở 108.500 và restart ở 108.000. Hai lần nối phục hồi fix lat và pull, giữ Lz0 = 158,699433371013 Å và tính lại lần lượt 900 và 500 bước. Riêng chuỗi D35 có thêm 127100 bước so với log ban đầu, trong đó 91500 bước sau lần khởi động lại gần nhất.

D25 khôi phục NPT từ bước 6.000 sau khi tiến trình dừng ở 6.400. Đã kiểm tra năm dòng chồng và chỉ tính lại 400 bước.

Dùng lệnh `topic06/task resume` sau khi kiểm tra khóa, PID và tiến độ từng ca. Tên gói trong thư mục live và [checksum](data/recovery.sha256) theo từng ca. Gói được giải nén thử và kiểm tra với LAMMPS. Dữ liệu nặng phụ thuộc vào ổ Cloud. Git lưu các bảng và mã. Xem [README](README.md) về cách phục hồi.

## Kết quả hiện có

- M0–M1 đã kiểm tra bốn mô hình và SHA-256. M2 đang thực hiện theo thứ tự D35 → D00 → D15 → D25.
- D00 đã kéo đủ 20%, UTS 6,8628 GPa ở 9,82%. Dải song tinh đủ tiêu chí ở 12,8%, DXA bắt đầu ghi nhận ở 13,2%.
- D15 đã kéo đủ 20%, UTS 6,8501 GPa ở 10,17%. V/V₀ cao nhất 1,103 ở 12,0% và giảm còn 0,789 ở 20%.
- M3 của D35 có E_app = 122.158 GPa ở 0,1–0,8%. UTS 6.7529 GPa tại 10.23%. Xem [cơ tính](data/mechanics.csv) để phân biệt đỉnh, chảy và UTS.
- M4 của D35 có V/V₀ = 0.9721968343822013 tại bước 200000 so với affine 0.9833413179502961. Tổng chiều dài DXA lớn nhất trong các frame đã đo là 270.779 nm. [Bảng sự kiện](data/events.csv) và [các mục còn thiếu](report/pending.json) ghi giới hạn của bản xuất.
- M5 đã có [báo cáo tiến độ](report/report.pdf) và [hướng dẫn tiếng Việt](HUONG_DAN_VI.md). Cần hoàn tất bốn đường kéo và kiểm chứng cơ chế để kết luận theo độ rỗng.
