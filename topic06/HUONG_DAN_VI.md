# Hướng dẫn tiếng Việt · Topic 06

## 1. Câu hỏi vật lý

MD tích phân phương trình Newton cho từng nguyên tử. Thế nhúng EAM tính năng lượng từ tương tác cặp và hàm nhúng phụ thuộc mật độ điện tử cục bộ. Khi tạo một mặt tự do ở trong tinh thể, nguyên tử thiếu láng giềng. Liên kết, biến dạng và ứng suất quanh lỗ có thể khác nền Ta ngay trước khi kéo.

Ta BCC có hai site trong một ô lập phương quy ước. Hộp 36×36×48 chứa `2×36×36×48 = 124.416` site. Vì ba chiều tuần hoàn, lỗ của một hộp có ảnh lặp. Khi tăng D ở hộp cố định, độ rỗng tăng và khoảng cách giữa các mặt lỗ giảm. Cần đọc mọi so sánh theo hai thay đổi đồng thời.

## 2. Input LAMMPS

1. **`inputs/build.in`.** `units metal` dùng Å, ps, eV và bar. `boundary p p p` tuần hoàn ở ba trục. `lattice bcc`, `region crystal`, `create_box` và `create_atoms` dựng tinh thể. Các biến `cx/cy/cz` dùng trung điểm của cận hộp thực. Với R dương, `region cavity sphere ... units box` dùng R tính bằng Å. `delete_atoms region cavity` bỏ đúng các site trong cầu. So sánh tập tọa độ quy về hộp giữa mô hình mới và hồ sơ cũ giúp phát hiện dịch mạng hoặc sai mặt cắt. D00 lưu cấu hình nguyên vẹn.
2. **`inputs/common.in`.** `pair_style eam/alloy` và `pair_coeff ... Ta` chọn bảng Ravelo Ta1. SHA-256 xác định đúng tệp bảng. `neighbor 1 bin` đặt độ dày lớp đệm danh sách láng giềng 1 Å. `neigh_modify delay 0 every 1 check yes` cho phép kiểm tra danh sách mỗi bước. `thermo_modify ... lost error` buộc dừng nếu thất lạc nguyên tử. Kiểm tra log khi gặp NaN, lost atoms hoặc thiếu dòng cuối.
3. **`inputs/eq.in`.** Với một ca mới, CG hạ năng lượng ở hộp cố định. Log ghi tiêu chí, lực cuối và lý do dừng. Seed 84532 tạo vận tốc ở 300 K một lần. `fix eq all npt ... iso` thay đổi ba chiều cùng nhau để điều chỉnh áp suất trung bình về 0 bar. Nhiệt độ và áp suất dao động tức thời. Đọc trung bình theo khối 5 ps, so cả năng lượng và kích thước ở 20–25 ps với 25–30 ps. Khi mở restart, dùng lại fix ID `eq` để phục hồi trạng thái Nosé–Hoover.
4. **`inputs/pull.in`.** Bước kéo được đặt về 0 khi chuyển từ NPT lần đầu. Driver lấy `Lz0` từ dòng thermo cân bằng đã kiểm tra và ghi trong marker. `fix deform ... z vel` thay đổi chiều dài theo `Lz0×0,001` Å/ps, còn `remap x` biến đổi tọa độ theo hộp. Điều áp X và Y độc lập bằng `fix lat` và `couple none`. Tốc độ kỹ thuật không đổi vì tham chiếu là `Lz0`. Dùng cùng `Lz0` và tốc độ chiều dài khi khởi động lại. Chỉ `fix lat` tích phân chuyển động.
5. **Restart.** LAMMPS ghi luân phiên mỗi 1.000 bước. Driver đọc để kiểm tra N, bước, hệ đơn vị, timestep và điều kiện biên. Bản đang chạy lưu từng đoạn log riêng. Khi resume, bộ tổng hợp cắt phần xuất sau mốc restart và kiểm tra chồng lấn tại biên. Có thể có sai khác nhỏ trong virial tại bước đọc lại vì LAMMPS xây lực với hộp hiện tại. Phép thử riêng định lượng chênh lệch này. Checkpoint và dump là hai loại dữ liệu khác nhau. Restart mang vận tốc và trạng thái fix phục vụ tích phân.

## 3. Đơn vị và ví dụ thực

Bước thời gian là `0,001 ps = 1 fs`. Tốc độ `0,001 ps⁻¹ = 10⁹ s⁻¹`. Mỗi bước tăng biến dạng kỹ thuật `10⁻⁶`, do đó 200.000 bước cho `0,20 = 20%`.

Dòng D35 tại bước kéo 2000 trong [D35-pull.csv](data/D35-pull.csv) cho `Lz0 = 158,699433371013 Å` và `Lz = 159,016832237755 Å`. Do đó
`ε = 159,016832237755 / 158,699433371013 − 1 = 0,002 = 0,20%`.
Cùng dòng có `Pzz = −2904,296928 bar`, cho ứng suất kéo Cauchy `−Pzz/10.000 = 0,290429693 GPa` trên tiết diện hiện tại của toàn hộp. 1 GPa = 10.000 bar.

Dòng D35 bước 0, probe 3,3 Å trong [D35-mesh.csv](data/D35-mesh.csv) có `V0 = 26,2953779942 nm³` và `Vbox = 2248,27098206 nm³`. Kết quả `100 × V0/Vbox = 1,169582%`. Thể tích mesh lấy theo bề mặt nguyên tử đã thư giãn, trong khi `f_geo` tính cầu lý tưởng trong hộp dựng.

## 4. Đọc đường cong và bộ chỉ số cơ học

Dùng biến dạng dạng tỷ phần trong hồi quy. Thanh ngang của hình có thể nhân 100 để biểu diễn %. Đường fit có hệ số chặn vì ứng suất tại bước 0 vẫn dao động. So độ dốc qua ba cửa sổ. Các giá trị `R2`, độ lệch chuẩn phần dư và độ rộng cửa sổ mô tả tính ổn định của phép fit. Phép dời 0,2% dịch đường đàn hồi sang phải 0,002. Giao điểm đầu phải bền vững qua các bước tiếp theo thì mới ghi proof stress.

Ứng suất đỉnh đầu tiên là dấu hiệu mất ổn định khi sụt kéo dài vượt ngưỡng nhiễu đã định trước. Muốn gán ứng suất chảy cần bằng chứng dẻo, chẳng hạn cụm trượt hoặc lệch mạng đồng bộ theo bước. UTS là cực đại mẫu của toàn miền 0–20%. Một max ở đoạn mới kéo chỉ cho giá trị trong miền đang ghi. So ứng suất ngang theo khối, nhiệt độ và sai số độ dốc trước khi diễn giải các chỉ tiêu.

## 5. Các phép đo OVITO

- **Mesh.** Chạy alpha shape trên toàn hộp ba chiều tuần hoàn. Probe ảnh hưởng các mặt tam giác và số hốc phát hiện. Bắt đầu ở 3,3 Å, kiểm tra thêm 2,8 Å, 3,0 Å và 3,5 Å. Thể tích vùng rỗng liên thông chứa tâm lỗ là phép đo của lỗ trung tâm. Vùng tách khỏi tâm được ghi riêng qua số vùng và tổng thể tích. Nếu tâm vào pha đặc hoặc mặt lỗ trải xuyên hộp, đánh dấu chưa xác định. Chuẩn hóa bằng thể tích sau NPT, và so với kết quả khi chỉ áp ma trận biến dạng hộp lên frame đầu. Phần dư so với đối chứng affine là dấu hiệu để điều tra thêm.
- **PTM và DXA.** PTM so hình lân cận với mạng mẫu và lưu Orientation, RMSD. Trước DXA, script sao chép loại cấu trúc PTM để hai phép phân loại không ghi đè nhau. DXA tìm đường và vector Burgers trong mạng BCC. So cả độ dài, vị trí với tâm lỗ và kiểu đường (hở, vòng kín, xuyên biên). Cần nhiều frame trước và sau một ứng viên để kiểm tra phát vòng từ mặt lỗ.
- **Song tinh.** Sàng lọc định hướng Sigma3 với mọi đối xứng lập phương. Ứng viên cần tạo dải không gian, có biên phù hợp `{112}`, hướng trượt thuộc `⟨111⟩`, cùng bằng chứng shear hoặc `D²min` và tồn tại qua nhiều frame. Các atom PTM Other thường nằm ở mặt lỗ hoặc bị nhiễu nhiệt. Trường Other chỉ dùng để định vị vùng cần kiểm tra.
- **Ứng suất địa phương.** `c_s[3]` là $zz$ kiểu stress-volume, bar·Å³, đã có quy ước dấu kéo. Chia cho `10.000 Ω` để ra GPa. Dùng Ω chuẩn cố định để so sánh các vùng. Ω theo Voronoi gần lỗ có thể tính cả phần chân không. Kiểm tra tổng virial bằng phép cộng toàn hộp với áp suất chỉ gồm virial. Ở dưới tải thấp, mẫu số của tỉ số K có thể gần 0 nên ưu tiên so trung bình, số atom và phân vị cùng giá trị ban đầu.

## 6. Xem dump và tái tạo hình

1. Dùng `source activate.sh` và mở `ovito topic06/live/D35/pull/part-000000/frame.0.gz` từ desktop. File dump là nén gzip và có cận hộp, ID, type, x, y, z, c_s[3].
2. Dùng menu File → Load File để chọn một frame hoặc chuỗi tệp cùng đoạn. Nếu có nhiều đoạn, dùng thứ tự timestep đã kiểm tra trong CSV. Tại bước nối, cùng bước có thể xuất hai lần.
3. Trong OVITO Basic, thêm PTM hoặc DXA vào pipeline trên cả hộp. Thêm Slice sau bước nhận dạng cấu trúc. XZ giữ |Y−Y tâm| ≤ 2,6 Å, XY giữ |Z−Z tâm| ≤ 2,6 Å. Ghi rõ bước, strain, seed, thang màu và thanh tỷ lệ. Dùng `topic06/task figures` để tái tạo bản in 300 dpi.
4. Nếu mất frame 0, kiểm tra kết quả trong `live/` và khôi phục đoạn chứa frame đầu. Nếu dump cuối đang viết, chọn lại sau khi file đóng. Nếu gặp lỗi cài OVITO, dùng môi trường repository và `OVITO_THREAD_COUNT=1` trên máy hai CPU. Nếu nghi lỗi nhận diện thể tích, xem cận tuần hoàn và kiểm tra cả bốn probe. Giữ bảng gốc để đối chiếu.
5. Khi tiến trình dừng, chạy `topic06/task checkpoint`, kiểm tra file theo SHA-256 rồi gọi `topic06/task resume`. Để kiểm tra lỗi gần một sự kiện, có thể chạy `topic06/task replay` từ checkpoint đầu đoạn. Xem hướng dẫn và giới hạn đường dẫn cục bộ trong [README](README.md).

## 7. Mười câu hỏi phản biện

1. **Vì sao N là 124.416?** Mỗi ô BCC đóng góp hai site và hộp có 36×36×48 ô quy ước.
2. **Vì sao D thay đổi đồng thời với ảnh tuần hoàn?** Vị trí tâm các ảnh giữ theo hộp, nhưng mặt lỗ tiến gần nhau khi bán kính tăng.
3. **Vì sao % site xóa khác % thể tích hình học?** Cầu cắt các lớp site rời rạc, còn công thức thể tích dùng mô hình liên tục.
4. **Dùng dấu nào trong ứng suất Cauchy?** LAMMPS in áp suất nén dương. Lấy `−Pzz/10.000` để ứng suất kéo dương.
5. **Thấy ứng suất ngang dao động có sai không?** Chấp nhận dao động tức thời. Kiểm tra trung bình khối và đánh giá drift có hệ thống.
6. **Đỉnh đầu tiên có đủ kết luận chảy dẻo không?** Cần sụt vượt nhiễu và bằng chứng dẻo độc lập, với cùng timestep hoặc khoảng thời gian xác định.
7. **Một vòng DXA có Burgers a/2⟨111⟩ chứng minh phát vòng từ lỗ không?** Cần quan sát quỹ đạo cho thấy nó xuất hiện gần mặt lỗ, tách ra và để lại trượt.
8. **Vì sao V/V₀ lớn hơn 1 chưa đủ chứng minh tăng trưởng dẻo?** Biến dạng affine của hộp và cách dựng mesh đều có thể làm tăng tỉ số.
9. **Vì sao không gán song tinh từ màu PTM?** Cần góc và trục sai định hướng được xét theo đối xứng, hình học dải và bằng chứng trượt.
10. **Có thể báo sai số thống kê từ một quỹ đạo không?** Có thể mô tả biến thiên theo khối và độ nhạy phương pháp. So sánh độ phân tán giữa các lần chạy cần seed độc lập.

## 8. Diễn giải sự kiện D35

Trong dữ liệu kéo D35, ứng suất thô đạt 6,753 GPa ở 10,23% trong khi đỉnh đầu trên trung bình trượt nằm ở 10,10%. Ghi hai giá trị vì chúng dùng hai phép đo khác nhau. Ở các bước 102.000 và 104.000, DXA cho tổng độ dài bằng 0. Tiêu chí xác nhận chảy theo DXA ở đỉnh đầu vì vậy chưa đạt.

Chuỗi chính cách nhau 2.000 bước. Hai dải có mặt biên gần họ {112} và hướng trượt phù hợp ⟨111⟩ ở 11,0% mở rộng ở 11,2%. Đoạn phát lại từ 108.000 đến 112.000 dùng chu kỳ 100 bước. Kiểm tra sai số giữa các dòng thermo và tọa độ chung trước khi dùng bảng replay. Ở 10,87%, cụm lớn trên mặt (1 1 −2) có 76 nguyên tử. Đến 10,88% có 106 và đến 10,89% có 133. Ngưỡng 100 nguyên tử, tiêu chí góc và độ chồng lấn giúp định vị mốc quan sát được. Mốc tạo mầm vật lý có thể sớm hơn.

Đoạn DXA đầu tiên trên lưới 0,2 điểm phần trăm nằm ở 11,4% và hở hai đầu. Tổng chiều dài DXA tăng mạnh sau đó. Để so sánh, mở các tệp trong figures có tên D35-slices-110000 và D35-slices-116000. Màu BCC bao gồm cả nền và dải đã đổi hướng. Dùng thêm D35-bands.csv để đọc sai lệch pháp tuyến, hướng trượt và tỷ lệ nguyên tử chung.

### Kiểm tra chéo đoạn 112.000–114.000

Lệnh `topic06/task event D35 112000 114000` so sánh 21 mẫu nhiệt động, ID và tọa độ nguyên tử cùng ma trận hộp ở hai khung chung với production. Giữ các ngưỡng sai số tuyệt đối của phép đối chiếu (ứng suất dưới 10⁻⁷ GPa, nhiệt độ dưới 10⁻⁵ K, tọa độ dưới 10⁻⁶ Å và từng phần tử ma trận hộp tối đa 10⁻⁸ Å). Cột trống trong bảng sai số tọa độ hoặc hộp cho biết thiếu khung production cùng bước để so sánh. Bảng DXA ghi `matched=False` cho cả đoạn nếu có bất kỳ kiểm tra nào thất bại.

Ở bước 112.000, tọa độ trùng nhưng ứng suất lệch 0,000179743 GPa. Ở bước 114.000, sai khác lớn nhất của ma trận hộp là 2,42×10⁻⁷ Å. Vì vậy chỉ đọc hai bảng `D35-replay-112000-114000*` như một phép kiểm tra riêng về độ nhạy. Đoạn này có tín hiệu DXA ở bước 113.700 và 113.800, mất ở 113.900 và xuất hiện ở 114.000. Chưa đủ bằng chứng để đồng nhất các đoạn đó với cùng một lệch mạng hoặc kết luận có phát vòng kín.

### So sánh với mẫu đặc sau NPT

D00 có 124.416 nguyên tử trong 2.249.163,78277 Å³ ở cuối NPT. Dùng Ω = 18,07776960 Å³/nguyên tử cho ứng suất vùng. Sau khi đổi chuẩn, chạy lại `topic06/task micro D35 --through 200000` một lần để đồng bộ cả bảng lẫn lát cắt. Mô đun từ áp suất toàn hộp không phụ thuộc Ω. Kiểm tra bốn bán kính dò trên D00 tại bước kéo 0 đều cho số miền rỗng bằng 0. Vì vậy độ rỗng mesh bằng 0, còn V/V₀ để trống vì không có lỗ ban đầu.

Đọc từng cặp cùng cửa sổ trong `data/fit-sensitivity.csv`. Mức giảm E của D35 so với D00 là 1,91% ở 0,1–0,8%, 1,46% ở 0–0,5% và 1,57% ở 0,2–1,0%. Độ dốc từng mẫu thay đổi theo cửa sổ nhiều hơn mức chênh tuyệt đối 2,384 GPa giữa hai mẫu trên cửa sổ chính. Vì thế chỉ so sánh các cửa sổ tương ứng và giữ nguyên kết quả nhạy cảm này khi bàn về độ rỗng.

### Độ nhạy của đỉnh và lỗ nhỏ

Trong `data/peak-sensitivity.csv`, cột `span_pct` là khoảng biến dạng giữa hai đầu cửa sổ đối xứng, tính bằng điểm phần trăm. Các cửa sổ 0,04, 0,10 và 0,20 gồm 5, 11 và 21 mẫu nhiệt động. Bỏ qua hai biên nếu không đủ mẫu. Ngưỡng sụt lấy từ phần dư cùng phép fit chính, giữ nguyên khi đổi độ rộng. Chỉ dùng cửa sổ 0,10 cho phân loại đỉnh trong bảng cơ tính. UTS luôn lấy từ dữ liệu thô khi hoàn thành.

D15 cho thấy vì sao cần giữ cả ba phép fit. Trong cửa sổ 0,1–0,8%, E thấp hơn D00 khoảng 0,21%. Trong hai cửa sổ phụ, E cao hơn D00. Chưa thể khẳng định thay đổi độ cứng do lỗ 1,5 nm từ chênh lệch nhỏ này.

## 9. Đọc kết quả của cả bốn quỹ đạo

Đọc [bảng cơ tính](data/mechanics.csv) theo thứ tự D00, D15, D25, D35. Ở 0,1–0,8%, E_app giảm lần lượt 0%, 0,211%, 0,694% và 1,914% so với mẫu đặc. Với UTS, bốn mức giảm là 0%, 0,185%, 0,588% và 1,602%. Đây là bốn lần chạy cùng seed, mỗi đường kính chỉ có một quỹ đạo. Chênh lệch nhỏ không đủ để suy ra quy luật vật liệu hay khoảng tin cậy.

- **Kiểm tra phép chia.** D25 có UTS 6,822432 GPa và D00 có UTS 6,862796 GPa. Tính 100 × (1 − 6,822432/6,862796) được 0,588%. Xem bước 104.000 của [D25](data/D25-pull.csv) và 98.200 của [D00](data/D00-pull.csv). Biến dạng của hai cực đại khác nhau.
- **Đọc hình cùng biến dạng.** Mở [lát cắt 10%](figures/same-strain-100000.png). Vùng đỏ cho biết ứng suất virial kéo cao. Dùng thêm số liệu ở bước 100.000 trong các bảng `*-region-stress.csv`, chọn `shell_A=5`. Với D25, trung bình ở xích đạo, cực và xa lỗ lần lượt là 10,87, 1,69 và 7,13 GPa. Tỉ số xích đạo/xa lỗ xấp xỉ 1,52. Thay 5 Å bằng 4 và 6 Å làm trung bình xích đạo đổi thành 12,42 và 10,40 GPa. Bề mặt đóng góp cả khi chưa đặt tải.
- **Đọc thời điểm.** Trên lưới chung, bước đầu đạt tiêu chí dải song tinh là 128.000, 122.000, 116.000 và 110.000. Đối chiếu thêm khung kế tiếp trong bảng `*-bands.csv`. DXA ghi nhận đường đầu tiên sau đó 4.000 bước ở mỗi ca. Đây là độ lệch giữa hai thời điểm lấy mẫu. Chưa có bằng chứng rằng song tinh là nguyên nhân trực tiếp gây ra các đoạn lệch mạng đó.
- **Đọc thể tích.** Ở 20%, V/V₀ lần lượt bằng 0,789, 1,247 và 0,972 cho D15, D25, D35. Tỉ số affine tương ứng là 0,913, 0,985 và 0,983. Chỉ D25 lớn hơn thể tích ban đầu ở cuối tải. Không suy ra mức tăng thể tích vĩnh viễn nếu chưa dỡ tải. Xem cả lịch sử trong [đồ thị vi cấu trúc](figures/microstructure.png).
- **Đọc các ô thiếu.** Đỉnh ứng suất đầu của cả bốn mẫu xảy ra trước các dấu hiệu cấu trúc đã xác nhận. Vì thiếu bằng chứng DXA ngay quanh đỉnh, σ_y và mức giảm σ_y không xác định theo tiêu chí sử dụng. Các giao điểm offset không vượt kiểm tra độ bền sau giao. Ô trống trong các cột này không có nghĩa ứng suất bằng 0. Số vòng kín bằng 0 có nghĩa DXA không nhận dạng được vòng kín thuộc họ đang xét trong các khung đã lưu.

Các bước khảo sát dày của D00, D15 và D25 đều có `matched=False`. Chỉ đoạn D35 108.000–112.000 đạt ngưỡng đối chiếu. Vì thế khi so sánh bốn mẫu, dùng bảng [events.csv](data/events.csv) với cùng khoảng cách 2.000 bước. Mỗi bước tương ứng 1 fs. Giữa hai khung là 2 ps hoặc 0,2 điểm phần trăm biến dạng.
