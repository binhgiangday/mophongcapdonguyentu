# Tiến độ Topic 06

**INCOMPLETE.** Seed 84532, hộp 36×36×48 BCC. Mỗi ca yêu cầu 30.000 bước NPT và 200.000 bước kéo. Dữ liệu đã được chụp và xuất đến mốc dưới đây.

| Ca | N | Bước NPT đã xác nhận | Kéo thực trong bảng | Đã phân tích |
|---|---:|---:|---:|---|
| D00 | 124.416 | 0 | 0% | Hình học, mesh đối chứng trên cấu hình dựng |
| D15 | 124.303 | 0 | 0% | Hình học |
| D25 | 123.957 | 0 | 0% | Hình học |
| D35 | 123.173 | 30.000 | 1.01% | NPT, thermo kéo, fit đàn hồi, mesh/PTM/DXA/virial đến bước 8000 |

- **M0–M1.** Hoàn tất kiểm kê, đối chiếu thế và checkpoint cũ, xác nhận các mô hình. Bốn tập tọa độ trùng với các tập site đã tạo trước đó qua phép quy về hộp tuần hoàn. Benchmark mới đạt 10,43 bước/giây với một rank và 14,96 bước/giây với hai rank trên D00.
- **M2.** Khôi phục D35 từ bước NPT 29.000 và hoàn tất cân bằng. Hàng đợi chạy theo thứ tự D35, D00, D15, D25. Phần kéo xuất đến bước 10100. Checkpoint đọc lại mới nhất của bản chụp là bước 10000. Xem [bảng checksum](data/validated-checkpoints.csv).
- **M3.** Fit chính D35 trên 0,1–0,8% cho 122.158 GPa với 71 mẫu và R² = 0.9935. Còn thiếu đường kéo đầy đủ, kiểm chứng chảy, UTS và so sánh theo độ rỗng.
- **M4.** D35 có V₀ = 26.295 nm³ ở probe 3,3 Å. DXA và sàng lọc định hướng trong 5 frame chưa phát hiện đường lệch mạng hay ứng viên song tinh. Còn thiếu chuỗi qua mất ổn định, đối chứng D00 sau cân bằng và loạt mesh của D15/D25.
- **M5.** Báo cáo tiến độ tiếng Anh và hướng dẫn tiếng Việt đã có. Đã kiểm tra restart NPT và kéo, replay D35 bước 4000–4100, bảng/hình, checksum và PDF. Kết luận về độ bền, cơ chế và tăng trưởng ở 20% còn mở.

Khoảng 16–19 giờ MD còn lại theo benchmark, cộng thời gian ghi dump và phân tích. Một frame D35 khoảng 3,6 MB nén. Dung lượng ước tính cho chuỗi frame production khoảng 1,5 GB. Tệp nặng nằm trong `topic06/live/`. Gói cục bộ `D35-resume-8000.tar.gz` đã được giải nén và đọc lại bằng LAMMPS. Tệp Git chỉ lưu bảng, hình, báo cáo, mã và dấu kiểm chứng. Khi tiến trình cũ dừng, chạy `topic06/task resume` từ gốc repository.
