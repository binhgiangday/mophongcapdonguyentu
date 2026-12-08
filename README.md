# Mô phỏng cấp độ nguyên tử

Bộ cài cho Atomsk 0.13.1, LAMMPS 22 Jul 2025 Update 4 và OVITO 3.17.2 trên Linux x86-64. Cần Bash, Python 3.12 có `venv` và kết nối Internet để tải gói. OVITO Basic cần phiên desktop để mở giao diện. OVITO Python có thể đọc và render dữ liệu bằng trình điều khiển Vulkan phần mềm đi kèm.

Trong thư mục repo, chạy:

```bash
./install.sh
source activate.sh
./checks/smoke.sh
```

Bài kiểm tra tạo một ô tinh thể đồng gồm 108 nguyên tử, chạy 10 bước LAMMPS trên hai tiến trình MPI rồi dùng OVITO Python kiểm tra ba khung hình và xuất ảnh `cu.png`. Cuối bài kiểm tra, terminal in đường dẫn thư mục chứa ảnh và tệp `cu.lammpstrj`.

Để xem quỹ đạo trong OVITO Basic, chạy lệnh sau từ terminal của phiên desktop và thay đường dẫn bằng đường dẫn thực tế:

```bash
source activate.sh
ovito /duong/dan/den/cu.lammpstrj
```

Với mô phỏng của bạn, chạy `lmp -in in.simulation` trong thư mục chứa tệp đầu vào và các tệp thế tương tác mà nó tham chiếu.
