# Topic 06 · Mô phỏng kéo Ta BCC có nanovoid

[Báo cáo tiếng Anh](report/report.pdf) · [Hướng dẫn học bằng tiếng Việt](HUONG_DAN_VI.md) · [Tiến độ](STATUS.md) · [Kiểm kê](AUDIT.md)

Bốn ca D00, D15, D25 và D35 dùng cùng hộp 36×36×48 ô BCC và seed 84532. Nhánh này giữ riêng dữ liệu production trong `topic06/`. Thư mục `results/` là hồ sơ nguồn. Kết quả đã chạy được công bố theo độ dài quỹ đạo thực tại thời điểm xuất.

## Bộ kết quả hoàn chỉnh

Cả bốn mẫu đã đạt 20%. Bảng và báo cáo nằm trong Git. Để xem đúng quỹ đạo gốc, dùng bốn gói `D??-pull-resume-200000.tar` từ thư mục `topic06/live/` của phiên Cloud. Đối chiếu với [SHA-256 hiện hành](data/recovery.sha256). Các lệnh chạy mới phía dưới chỉ dành cho một thư mục riêng. Không dùng gói cũ bước 8.000 nếu có bộ hoàn chỉnh.

Để phục hồi vào checkout mới, chép bốn TAR vào `topic06/live/` và kiểm tra trước khi giải nén. Chỉ áp dụng với đúng các gói đã xác minh và chưa có cây dữ liệu của ca đó.

```bash
set -e
(cd topic06/live && sha256sum -c ../data/recovery.sha256)
for c in D00 D15 D25 D35; do
  test ! -e "topic06/live/$c"
  test ! -e "topic06/live/panels/$c"
done
for c in D00 D15 D25 D35; do
  tar -xf "topic06/live/$c-pull-resume-200000.tar"
done
python3 topic06/tests/bundles.py
topic06/task checkpoint
/usr/bin/python3 topic06/tests/production.py
topic06/task report
python3 topic06/tests/verify_report.py
```

Nếu checkout không có log biên dịch LaTeX, chạy `topic06/task report` trước khi kiểm tra PDF. Để dựng lại đồ thị chỉ cần các bảng kèm build và panels đã giải nén. Lệnh `topic06/task micro D00 D15 D25 D35 --append` kiểm tra nguồn khung và chuẩn Ω trước khi xử lý phần thiếu. Chạy trong checkout đã phục hồi đúng bốn ca. Để tạo lại toàn bộ bảng từ dump trong một bản sao độc lập, bỏ `--append`. Các tệp trong `tests/` có kiểm thử yêu cầu dữ liệu lớn ngoài Git.

## Thiết lập và chạy

Chạy từ thư mục gốc repository trên Linux x86-64. Môi trường mặc định dùng bộ cài của repository và một Python vẽ riêng có NumPy, SciPy và Matplotlib. Nếu Python phân tích khác `/usr/bin/python3`, đặt `PLOT_PY` đến đúng executable. Dựng báo cáo cần pdfLaTeX và Poppler để kiểm tra PDF. Phiên bản và cấu hình CPU của lần thực thi nằm trong [environment.txt](data/environment.txt).

```bash
topic06/task setup                     # khi chưa có môi trường repo
topic06/task build all
topic06/task benchmark                # chạy khi không có MD khác dùng CPU
topic06/task verify
topic06/task resume                    # hàng đợi D35, D00, D15, D25
```

Chạy riêng một ca với `topic06/task run D15`. Chạy riêng NPT với `topic06/task equilibrate D15`. Khi khởi chạy nhánh mới, `resume` tự phục hồi restart NPT D35 từ hồ sơ Git nếu thiếu trạng thái cục bộ, kiểm tra dữ liệu rồi tiếp tục. Mặc định stage đã có `done.json` được bỏ qua. Mỗi ca được khóa riêng. Trong một lần chạy chỉ mở một hàng đợi trên máy hai CPU.

Trong lúc chạy, `topic06/task checkpoint` xác nhận lại restart nhị phân, chụp bản cục bộ theo bước và xuất SHA-256. Chạy lại `topic06/task resume` khi tiến trình cũ đã dừng. Nếu hàng đợi còn giữ khóa, xem tiến độ qua log thay vì mở thêm tiến trình MD. Driver kiểm tra checksum cấu hình/thế/input trước khi dùng thư mục run cũ. Giữ cả thư mục run để khôi phục các log và dump đi cùng restart. Từ checkout Git mới có thể tái tạo D35 từ checkpoint NPT 29.000 của kho cũ. Các checkpoint production mới nằm trong `topic06/live/` và phụ thuộc vào việc thư mục Cloud còn truy cập được.

Nếu đã tải gói cục bộ `D35-resume-8000.tar.gz`, giải nén ở thư mục gốc của một checkout mới trên nhánh này rồi gọi `topic06/task resume`. Gói chứa config trạng thái của run, log, frame tính đến bước 8.000 và hai restart đã kiểm tra. Chỉ giải nén vào checkout mà `topic06/live/D35` còn trống. SHA-256 của gói nằm trong bản ghi kiểm tra bàn giao.

## Hậu xử lý

```bash
topic06/task analyze
topic06/task micro D00 D15 D25 D35    # chạy từ đầu nếu chưa có bảng hợp lệ
topic06/task analyze
topic06/task figures
topic06/task report
```

`--through` giới hạn bước cần phân tích. `--append` dùng đường dẫn gốc của frame và tâm từ lô trước. Sau khi D00 đã cân bằng, chạy lại phân tích vi cấu trúc đầy đủ để đồng nhất thể tích nguyên tử chuẩn. Có thể dùng `topic06/task micro D00 D15 D25 D35 --built` để kiểm tra mesh trên mô hình dựng, với bảng riêng `*-build-mesh.csv`. Khi đủ dữ liệu, dùng `topic06/task micro D00 D15 D25 D35` cho các quỹ đạo sau NPT. Giữ nguyên `live/panels/` để tạo lại các lát cắt.

Khi đã lưu restart bước 4000 của D35, `topic06/task replay D35 4000 4100` đọc trạng thái này và xuất frame mỗi 100 bước trong `topic06/live/replays/`. Replay được quản lý độc lập. Cần đối chiếu thermo và vị trí với đoạn gốc trước khi diễn giải sự kiện.

## Dữ liệu và truy xuất

| Đường dẫn | Nội dung |
|---|---|
| `config.json`, `inputs/` | Thông số chung và input LAMMPS theo giai đoạn |
| `live/D*/geometry.csv`, `data/geometry.csv` | Thành phần hộp, số site, phần rỗng, checksum mô hình |
| `live/D*/eq/part-*/md.log` | CG, NPT, bảng thermo từ LAMMPS |
| `live/D*/pull/part-*/` | Log kéo, cận hộp, dump vị trí và virial, restart luân phiên |
| `data/*-eq.csv`, `data/*-pull.csv` | Thermo thô, đã đối chiếu bước và bên ghi tại biên restart |
| `data/*-smoothed.csv`, `data/mechanics.csv` | Đường làm trơn và chỉ tiêu có dữ liệu hợp lệ |
| `data/npt-blocks.csv`, `data/lateral-blocks.csv` | Trung bình và độ lệch chuẩn khối 5 ps |
| `data/*-mesh.csv`, `data/void-growth.csv` | Vùng trống, probe, thể tích chuẩn và đối chứng affine |
| `data/*-ptm.csv`, `data/*-dxa.csv`, `data/*-lines.csv` | Đếm cấu trúc PTM, độ dài DXA, họ Burgers và hình học đường |
| `data/*-region-stress.csv`, `data/*-twin-screen.csv` | Trung bình và phân vị ứng suất, sàng lọc định hướng |
| `data/events.csv`, `manifest.json` | Các mốc quan sát, khoảng phân giải và trạng thái từng stage |
| `data/validated-checkpoints.csv` | Step, SHA-256, đường dẫn tương đối với `topic06/` và lệnh tiếp tục |
| `figures/`, `report/`, `tests/` | Hình và PDF, bản nguồn LaTeX, kiểm thử |

`step` là bước của từng stage, `time_ps=step×0,001`. Các hậu tố `_A`, `_A3`, `_nm`, `_nm3`, `_K`, `_bar`, `_GPa`, `_eV` và `_pct` chỉ đơn vị. `strain`, `f_geo`, `f_del`, `f_mesh` là tỷ phần. Số đếm nguyên tử và trường trạng thái đi cùng đại lượng. Ô trống chỉ số chưa đo được, thiếu đối chứng, thiếu độ che phủ hoặc chưa xác nhận cơ chế. Đường dẫn `live/` tính từ `topic06/`. Nguồn `results/prod35-eq.csv` tính từ gốc repository.

Kết quả kiểm thử nằm trong `data/check-*.txt`. Báo cáo lấy bảng tự động từ CSV qua `scripts/summarize.py`.

## Bàn giao qua nhiều phiên

Khi đã có dữ liệu thật, chạy `topic06/task checkpoint` rồi `topic06/task bundle D35`. Gói TAR trong `topic06/live/` có tên theo stage và bước, kèm SHA-256. Công cụ cắt log theo mốc restart, kiểm tra lịch dump, giải nén thử, đọc lại từng restart đã chọn và đếm nguyên tử từng frame. Dùng `sha256sum -c` với tệp checksum trong thư mục chứa gói. Giải nén từ gốc một checkout mới bằng `tar -xf` với tên gói. Với cùng phiên bản phần mềm, `topic06/task resume` sẽ dùng checkpoint đã lưu. Gói của một ca chỉ chứa dữ liệu ca đó. Lưu các gói và mã nguồn cùng nhau.

Để ghi nhận ứng suất chảy vận hành, đỉnh phải có sụt bền theo ngưỡng đã định. Trong cửa sổ quanh đỉnh, yêu cầu một frame trước đỉnh sạch DXA và hai frame liên tiếp từ đỉnh trở đi đều có đường họ a/2⟨111⟩, cách nhau tối đa 2.000 bước. Bảng mechanics ghi ba bước bằng chứng. Trường hợp còn lại giữ ô chảy trống kèm lý do. Phép đo này chỉ xác nhận sự kết hợp giữa đỉnh và khởi phát hoạt động lệch mạng trong độ phân giải hiện có. Phát vòng từ lỗ cần kiểm chứng hình học đường riêng. Danh mục thiếu để hoàn tất báo cáo nằm ở `report/pending.json`.

## Phân tích sự kiện D35

Dùng các lệnh sau từ gốc repository khi đã có dump liên tục qua 118.000. Bước extract dùng OVITO. Bước fit cần SciPy. Xem tiêu chí hình học và độ chồng lấn trong phụ lục báo cáo.

```bash
source activate.sh
export OVITO_THREAD_COUNT=1 OPENBLAS_NUM_THREADS=1
python topic06/scripts/bands.py extract D35 108000 110000 112000 114000 116000 118000
/usr/bin/python3 topic06/scripts/bands.py fit D35 108000 110000 112000 114000 116000 118000
```

Dùng `topic06/task event D35 108000 112000` sau khi phát lại đủ đoạn tương ứng. CSV replay lưu riêng sai khác nhiệt độ, ứng suất và tọa độ tại các khung dùng chung. Trường matched cho biết mức khớp theo dung sai của script. Khi vượt ngưỡng, chỉ diễn giải kết quả như một quỹ đạo chẩn đoán độc lập.

## Tái lập kiểm tra dải cho từng mẫu

Đã có bảng dải trong Git. Nếu tính từ các gói đã giải nén, dùng đúng các khung dưới đây. Dùng thư mục riêng cho quỹ đạo khác vì bộ trích xuất sử dụng lại tệp NPZ cùng bước. Thứ tự tham số là thứ tự đối chiếu cụm.

```bash
source activate.sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OVITO_THREAD_COUNT=1
check_bands() {
  python topic06/scripts/bands.py extract "$@"
  /usr/bin/python3 topic06/scripts/bands.py fit "$@"
}
check_bands D00 126000 128000 130000 132000 134000
check_bands D15 120000 122000 124000 126000 128000
check_bands D25 114000 116000 118000 120000 122000
check_bands D35 108000 110000 112000 114000 116000 118000
```

Các khảo sát riêng dùng cặp `topic06/task replay CASE START END` và `topic06/task event CASE START END` với ba đối số lấy từ tên bảng. Các khoảng là D00 126000–128000, D15 120000–122000, D25 114000–116000, D35 108000–112000 và D35 112000–114000. Các thư mục replay phải chưa tồn tại khi chạy lệnh đầu. Các gói giữ restart neo để tạo lại đoạn khảo sát, còn Git giữ bảng đối chiếu. Riêng D35 108000–112000 đạt điều kiện khớp. Sau khi tái lập đoạn này, dùng hai lệnh sau trong Bash để so sánh dải ở bước cách nhau 100.

```bash
python topic06/scripts/bands.py replay-extract D35 108000-112000 {108000..110100..100}
/usr/bin/python3 topic06/scripts/bands.py replay-fit D35 108000-112000 {108000..110100..100}
```
