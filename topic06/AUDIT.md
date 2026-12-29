# Kiểm kê và bảo toàn dữ liệu

- Nhánh làm việc `topic06-production` xuất phát từ `942c258` trên `origin/topic06-ta`. Nhánh `work` của bản checkout ban đầu ở `33cee95` và sạch. Không có AGENTS.md trong cây dự án. Hồ sơ `results/` được giữ nguyên.
- Đã đọc đề bài, hai README, bộ cài, kích hoạt, smoke test, mã chuẩn bị/chạy/hậu xử lý, báo cáo, bảng mô hình, nguồn thế, checksum và các tệp production. Các bảng tổng hợp production cũ chỉ có tiêu đề. Hai CSV NPT D35 giống nhau về dữ liệu và có 301 dòng từ bước 0 đến 30.000. CSV kéo D35 có 59 dòng (0–5.800), ứng suất cuối 0,701239 GPa ở 0,58%. Đây là dấu vết của lần chạy lịch sử. Thiếu restart kéo và dữ liệu nguyên tử đầy đủ cho đoạn này.
- Ta1 Ravelo, 1 nguyên tố Ta, checksum đúng. Restart nén cũng khớp checksum. LAMMPS 22 Jul 2025 Update 4 đọc với hai MPI rank và xác nhận bước 29.000, 123.173 nguyên tử, hệ metal, atomic, PPP, 0,001 ps, hộp 119,0228845 × 119,0228845 × 158,6971794 Å. Dump đọc lại chứa vị trí và vận tốc hữu hạn. Các đại lượng ở bước 29.000 khớp bảng lưu trữ trong độ chính xác in. Xem [bản ghi](data/archive-readback.txt).
- Input lịch sử dùng CG, seed 84532, NPT iso 300 K/0 bar và fix ID `eq`. Tập tọa độ nguyên tử của mô hình dựng mới trùng mô hình cũ khi quy về hộp tuần hoàn. Hai quy trình có thể gán ID khác nhau. Khôi phục checkpoint giữ nguyên ID và trạng thái vận tốc, thermostat, barostat của lần đã chạy. Kiểm tra khớp phần NPT phát lại trước khi dùng kết quả của đoạn cũ.
- Mã cũ dùng lọc cầu bằng Python, cắt input theo số dòng bằng sed, giả định duy nhất một dump hoặc đúng 21 frame, và một số bảng/ảnh dành riêng cho pilot. Pipeline mới dùng lệnh LAMMPS dựng/cắt, input riêng theo giai đoạn, lưu chiều dài tham chiếu, kiểm tra restart, và truy xuất các frame theo timestep. Script cũ không được chạy trong `results/`.

## Kiểm tra sau phục hồi

- Phần NPT phục hồi từ 29.000 đến 30.000 khớp toàn bộ 11 dòng chồng lấn trong sai số làm tròn của bảng cũ. LAMMPS xác nhận gán lại trạng thái fix `eq`. NPT 20–25 ps và 25–30 ps có nhiệt độ trung bình lần lượt 300,044 K và 299,987 K.
- Kiểm thử 576 nguyên tử phát hiện sai khác lực ở đúng điểm nối khi fix deform tái tạo lực. Sai khác áp suất lớn nhất tại điểm nối là 2,561 bar và sau 200 bước nhỏ hơn 0,05 bar. Replay của D35 từ bước 4.000 tới 4.100 xác nhận cùng biến dạng và sai khác áp suất cực đại 0,0303 bar tại điểm cuối.
- Bản dựng D00 không tạo vùng rỗng ở cả bốn probe trong phép kiểm tra trước NPT. Các số đo D35 sau NPT xác nhận một vùng rỗng trung tâm phân giải được. Bản dựng D00 và frame sau NPT D35 mang nhãn nguồn khác nhau trong CSV.
- Đổi phép thế biểu thức vận tốc kéo từ nội suy trực tiếp trong LAMMPS sang số đã tính ở driver sau khi kiểm thử phát hiện lỗi cú pháp. Sửa hậu xử lý nối thêm frame để lưu riêng đường dẫn tham chiếu bước 0. Bản kiểm thử và bảng công bố dùng các bản sửa.

## Nối lượt kéo từ bước 72.000

Trước khi nối, các PID MPI cũ ở trạng thái zombie, khóa D35 tự do, log dừng tại 72.900 và checkpoint đọc được gần nhất ở 72.000. Hai bản ghi biên có cùng ID, type, tọa độ, nhiệt độ, động năng và hộp. Cả hai fix lat và pull được LAMMPS phục hồi. Sau khi dựng lại lực, chênh lệch Pzz là 1,707 bar và thế năng tăng 0,084898 eV trong toàn hộp. Với một bước biến dạng dọc, công virial ước tính từ |Pzz,virial| V × 10⁻⁶ / [(1+ε) × 1.602.176,634] là 0,0849 eV. Mã kiểm tra năng lượng biên dùng 1,1 lần độ lớn công này cộng 10⁻⁷ eV mỗi nguyên tử. Giới hạn áp suất 5 bar và kiểm tra tọa độ vẫn áp dụng. Dữ liệu từ biên trở đi dùng đoạn mới. Đuôi 900 bước cũ nằm riêng trong log gốc.
