# Topic 06 · Nanovoid trong Ta đơn tinh thể BCC — lệnh thực thi cho ChatGPT Codex

## Cách khởi chạy

Trong ChatGPT Codex chọn `binhgiangday/mophongcapdonguyentu`, nhánh `topic06-ta` hoặc nhánh làm việc đã có file này. Gửi:

> Đọc toàn bộ PROMPT_TOPIC06_TA.md ở thư mục gốc, coi đó là yêu cầu của tôi và thực thi ngay từ mốc chưa hoàn thành. Kiểm tra dữ liệu cũ trước. Hãy tạo mã, chạy, kiểm thử, phân tích, viết báo cáo và lưu thay đổi vào GitHub theo hướng dẫn. Không dừng ở kế hoạch. Báo tiến độ cho tôi bằng tiếng Việt.

Nếu mở phiên mới, chọn **nhánh chứa tiến độ mới nhất** rồi gửi lại câu trên. Không cần gửi kèm ảnh đề. Phần dưới là chỉ dẫn trực tiếp cho Codex.

---

## 1. Mục tiêu và phạm vi

Hãy thực hiện bài **Effect of Nanovoid Size on Tensile Strength, Dislocation Emission, and Void Growth in Single-Crystal Tantalum (Ta – BCC)** bằng động lực học phân tử (MD) với LAMMPS và phân tích OVITO Python. Đóng vai trò người thực hiện và kiểm tra độc lập từng kết quả. Cần trả lời bằng số liệu, hình và bằng chứng nguyên tử:

1. Khi đường kính lỗ ban đầu tăng, mô đun đàn hồi biểu kiến, ứng suất chảy và độ bền kéo thay đổi thế nào theo độ rỗng ban đầu?
2. Thể tích lỗ thay đổi như thế nào trong quá trình kéo? Có giãn nở dẻo, co lại, mất tính liên thông hay chỉ biến đổi hình học do biến dạng của hộp?
3. Ứng suất có tập trung tại vùng xích đạo của lỗ không? Vòng lệch mạng với vector Burgers a/2⟨111⟩, dải song tinh và sự thay đổi thể tích xuất hiện ở đâu, theo thứ tự nào so với lần sụt ứng suất đầu tiên?

Các cơ chế đề nêu là giả thuyết cần kiểm chứng. Không bịa số liệu, suy diễn đoạn còn thiếu, sửa đường cong để ép xu hướng, lấy hình từ mẫu khác hoặc coi dữ liệu pilot là kết quả chính. Nếu không đủ bằng chứng, nói rõ điều kiện quan sát và giới hạn phát hiện.

## 2. Giai đoạn M0 — kiểm kê và bảo toàn công việc cũ

- Đọc AGENTS.md nếu có, README.md, results/README.md. Kiểm tra git status, HEAD, remotes, nhánh xuất phát, quyền ghi và cây thư mục. Nếu đang ở main mà thiếu results/, tìm nhánh topic06-ta và lấy đúng cơ sở qua git worktree hoặc nhánh làm việc an toàn. Không reset cứng, không ghi đè thay đổi có sẵn. Nếu chỉ có bản sao rời, tiếp tục phần làm được và nêu rõ hạn chế.
- Đọc results/{prepare.py,ta.in,production.sh,run.sh,post.sh,full_dxa.py,micro.py,mesh.py,analysis_plots.py,offset.py,quality.py,report.tex}, models.csv, SHA256SUMS, source.url, snapshot/, prod*.csv và dữ liệu mới hơn nếu có. Giữ nguyên results/ làm hồ sơ cũ. Tạo **topic06/** riêng. Tái sử dụng mã đã kiểm chứng, ghi các sửa đổi trong AUDIT.md. Không chạy lại script ghi đè file cũ.
- Khi soạn yêu cầu, results/ có các mô hình full 36×36×48 và pilot 18×18×24. README mô tả pilot cân bằng 1,5 ps, kéo ở 4×10¹⁰ s⁻¹. File prod35-loading.csv đã có đoạn đến bước 5800 (ε = 0,0058), trong khi mô tả cũ chỉ nhắc NPT. Xác minh lại theo dữ liệu thực, không coi mốc này là trạng thái vĩnh viễn. CSV, hình và log không chứa đầy đủ trạng thái MD để tiếp tục.
- Kiểm tra checksum của snapshot/eq.restart.gz, giải nén bản sao trong thư mục tạm. Đây có thể là checkpoint NPT luân phiên **trước** mốc 30 ps. Dùng LAMMPS phù hợp kiểm tra số bước thật, đơn vị, số nguyên tử, hộp, thế, vận tốc, fix và lịch sử tạo mẫu. Chỉ tái sử dụng nếu chứng minh tương thích cả cấu trúc, quy trình và dữ liệu cần phân tích. Nếu không, chạy lại từ mốc hợp lệ gần nhất hoặc từ đầu. Không nối chuỗi ngẫu nhiên khác nhau thành một đường.
- Rà soát đặc biệt cách tạo lỗ bằng Python trước đây so với yêu cầu region sphere và delete_atoms, các chỉ số dòng cố định trong sed, biến chiều dài khi restart, bộ phân tích giả định chỉ một dump hoặc 21 frame, bảng và báo cáo gắn cứng pilot. Kiểm tra các file mới trước khi kết luận.
- Tạo topic06/STATUS.md và manifest có trạng thái theo từng D, seed, giai đoạn, bước cuối hợp lệ, bằng chứng, vị trí dữ liệu và lệnh tiếp tục. Dùng các trạng thái chưa chạy, đang chạy, hoàn tất đã kiểm tra, thiếu dữ liệu hoặc thất bại. Ghi mã phiên bản, checksum input, thế, cấu hình, log và thời điểm chạy.

## 3. M1 — môi trường, chi phí tính toán và mô hình

**Chuẩn bị.** Kiểm tra hệ điều hành, RAM, dung lượng trống, giới hạn CPU/thời gian, MPI, lmp -h, Python, OVITO, NumPy, SciPy, Matplotlib, pandas, công cụ dựng PDF. Đọc install.sh, activate.sh và checks/smoke.sh trước khi dùng. Ưu tiên môi trường sẵn có, tách Python OVITO và Python vẽ hình nếu cần. Không cài đè môi trường của người dùng. Có phương án render không cần màn hình. Ghi phiên bản thực tế và kiểm tra các API bằng một frame thử.

**Vật liệu.** LAMMPS `units metal`, `atom_style atomic`, `boundary p p p`. Ta BCC đơn tinh thể, a = 3,304 Å, X ∥ [100], Y ∥ [010], Z ∥ [001]. Dùng đúng `pair_style eam/alloy`, `pair_coeff * * <đường_dẫn_đã_xác_minh>/Ta1_Ravelo_2013.eam.alloy Ta`. Kiểm tra file thực và nguyên tố, đối chiếu SHA-256 tham chiếu trong results/SHA256SUMS là `d3be7e5aca3d0a11d7bb7f68d3464f9aa31d9ea85c264490349ff1bb1c2526d5`. Nếu thiếu hoặc sai, kiểm tra bản Ta1 từ NIST và nguồn trong results/source.url. Không thay bằng Ta2 hay một thế Ta khác.

**Hộp chính.** Dùng một trong hai kích thước đề cho. Ưu tiên 36×36×48 ô BCC quy ước, tức 11,8944 × 11,8944 × 15,8592 nm, 124.416 nguyên tử trước khi xóa, phù hợp phương án xấp xỉ 12 × 12 × 16 nm. Phương án lớn 45×45×60 cho 14,868 × 14,868 × 19,824 nm, 243.000 nguyên tử, chỉ cần nếu có tài nguyên để kiểm tra ảnh hưởng kích thước. Không trộn hai kích thước trong cùng phép so sánh bốn mẫu.

| Mã | D (nm) | R (Å) | Vai trò |
|---|---:|---:|---|
| D00 | 0 | 0 | Mẫu chuẩn hoàn hảo, bỏ qua cả thao tác xóa |
| D15 | 1,5 | 7,5 | Lỗ nhỏ |
| D25 | 2,5 | 12,5 | Lỗ trung bình |
| D35 | 3,5 | 17,5 | Lỗ lớn |

- Dựng bằng lattice bcc, region block theo số ô nguyên, create_box, create_atoms. Xác định tâm từ cận hộp thực trên ba trục. Với D > 0 dùng `region cavity sphere ... units box` rồi `delete_atoms region cavity` trước khi thư giãn. Nếu dùng Atomsk, chỉ dùng làm bước tạo tinh thể nguyên vẹn hoặc đối chiếu. Không xóa lần hai.
- Lưu cấu hình nguyên vẹn và sau xóa. Kiểm tra N = 2NxNyNz, khoảng cách gần nhất, tâm, bán kính, số nguyên tử xóa và đối xứng. So với dữ liệu cũ cùng gốc mạng: 0, 113, 459, 1243 nguyên tử bị xóa theo thứ tự D. Giải thích sai lệch, không ép kết quả. So sánh tọa độ sau quy về hộp tuần hoàn, không chỉ so số nguyên tử.
- Báo cáo riêng độ rỗng hình học f_geo = πD³/(6V_box,build), tỷ phần nguyên tử xóa f_del = ΔN/N_ref và độ rỗng mesh ban đầu f_mesh = V_void,eq/V_box,eq. Dùng cùng đơn vị cho D và hộp, lưu cả tỷ phần và %. Nêu đây là mạng lỗ tuần hoàn và D thay đổi cùng độ rỗng ở hộp cố định.

**Đánh giá chi phí.** Chạy kiểm tra ngắn độc lập rồi benchmark một hộp chuẩn, đo bước/giây, thời gian ước tính cho lượt còn lại và dung lượng dump. So sánh số MPI rank hợp lý, tránh vượt CPU được cấp. Không chiếm tài nguyên trả phí hay khởi chạy dịch vụ bên ngoài. Bài chính có 4 × 230.000 bước MD trước các phép lặp. Ưu tiên đủ bốn D đúng điều kiện với một seed đã ghi và phân tích bắt buộc, sau đó mới bổ sung lặp hoặc hộp lớn.

## 4. M2 — tối thiểu hóa, cân bằng, kéo và khôi phục

1. Tối thiểu hóa năng lượng ở hộp cố định bằng CG. Ghi năng lượng, lực dư, tiêu chí và nguyên nhân dừng. Tạo vận tốc ở 300 K với seed lưu trong cấu hình, khử chuyển động tịnh tiến ban đầu. Không tạo lại vận tốc khi resume.
2. Dùng Δt = 0,001 ps = 1 fs. NPT đẳng hướng 300 K, 0 bar, 30 ps = 30.000 bước. Giá trị khởi đầu có thể dùng Tdamp = 0,1 ps, Pdamp = 1 ps. Ghi T, Pxx, Pyy, Pzz, thế năng, thể tích, chiều dài hộp. So sánh trung bình theo khối 5 ps cuối với khối trước, kiểm tra độ trôi và dao động. Nếu chưa cân bằng, báo rõ và tách thử nghiệm kéo dài khỏi bộ chuẩn.
3. Tháo fix NPT đẳng hướng, lưu restart và frame cân bằng. Đặt mốc bước kéo ở 0 đúng một lần. Lưu cố định Lx0, Ly0, Lz0, Vbox0, N và trạng thái ở ε = 0 vào metadata. Với LAMMPS có thể chụp tức thời bằng `variable L0 equal $(lz:%.16g)`. Không dùng biến tham chiếu tự cập nhật theo lz.
4. Kéo Z ở tốc độ biến dạng kỹ thuật không đổi 10⁹ s⁻¹ = 0,001 ps⁻¹ đến ε = 0,20. Thời gian kéo = 200 ps = 200.000 bước. Dùng fix deform z erate 0.001 remap x cho lịch liên tục hoặc z vel với tốc độ đổi chiều dài Lz0 × 0,001 Å/ps cố định để nối các đoạn. Không đổi sang trate. Duy trì 300 K bằng một fix npt chỉ điều áp X và Y độc lập về 0 bar (couple none). Không điều áp Z khi kéo, không tích phân một nhóm hai lần. Kiểm tra định nghĩa nhiệt độ và lựa chọn remap đối với chất rắn.
5. Lưu thermo với khoảng cách tối đa 100 bước kể cả hai đầu, kèm timestep, time_ps, strain, stress, T, Pxx/Pyy/Pzz, PE, KE, Etot, thể tích, Lx/Ly/Lz. Kiểm tra ε = Lz/Lz0 − 1 khớp 10⁻⁶ × số bước kéo, Lz cuối bằng 1,2 Lz0. Đánh giá áp suất ngang trung bình theo khối, không đòi từng bước bằng 0. Phát hiện lost atoms, NaN, gián đoạn, drift, quá nhiệt, biến dạng hộp sai hoặc áp suất ngang bị lệch hệ thống.
6. Lưu dump có ID, type, tọa độ, cận hộp, timestep, ứng suất nguyên tử hoặc thông tin đủ để tính lại virial bằng rerun. Lưu cả ε = 0 và 20%. Gợi ý mỗi 1.000–2.000 bước, dày hơn mỗi 100–500 bước gần sự kiện. Giữ checkpoint 1.000–5.000 bước và khả năng phát lại đoạn ngắn để tăng độ phân giải. Đồng bộ theo bước thật. Nếu phát lại khác quỹ đạo gốc, phân tích riêng và ghi rõ.
7. Kiểm thử restart trước lượt dài, so chạy liên tục với ngắt/nối trên ca nhỏ. Kiểm tra fix ID/style, timestep, thế, trạng thái thermostat/barostat, số bước còn lại, Lz0 và độ dốc ε(t). Sau restart không đặt lại mốc biến dạng, không chạy lại nguyên 200.000 bước. Hợp nhất dump nhiều phần, xử lý trùng frame tại ranh giới, từ chối dữ liệu mâu thuẫn, liệt kê khoảng trống. Ghi restart luân phiên, xác thực đọc được rồi mới đánh dấu hoàn thành.
8. Nếu tài nguyên cho phép, bổ sung các lượt chạy để có ít nhất 3 seed tổng cộng mỗi D, ghi riêng từng seed, trung bình và độ phân tán. Một seed chỉ cho kết quả của một lần chạy. Không coi các frame liên tiếp là mẫu độc lập.

## 5. M3 — đường cong kéo và tính chất cơ học

- Ứng suất kéo Cauchy trung bình trên toàn hộp σzz [GPa] = −Pzz [bar] / 10.000. Dùng biến dạng kỹ thuật dạng số thập phân trong tính toán, % khi vẽ. Nếu báo ứng suất danh nghĩa, dùng σ_eng = σzz × LxLy/(Lx0Ly0), gắn nhãn riêng. Công bố quy ước cho tất cả hình.
- Vẽ một hình có đủ bốn đường σ–ε từ 0 đến 20% khi có dữ liệu. Giữ dữ liệu thô và lưu riêng bản làm trơn, công bố cửa sổ theo % biến dạng và kiểm tra độ nhạy. Không để làm trơn dịch chuyển giả điểm chảy. Đánh dấu điểm đặc trưng và vẽ ô phóng đại vùng đàn hồi.
- Fit σ = b + E_app ε bằng hồi quy tuyến tính trong 0,1–0,8% trước khi có dấu hiệu mất tuyến tính. Kiểm tra thêm 0–0,5% và 0,2–1,0% nếu dữ liệu hợp lệ. Công bố cửa sổ, số điểm, b, E_app theo GPa, R², phần dư và độ nhạy. Không ép đường qua gốc, không fit xuyên qua biến dạng dẻo. Có thể đối chiếu E[001] tính từ hằng số đàn hồi của chính thế này và giải thích chênh lệch nhiệt độ.
- Định nghĩa trước σ_y vận hành là cực đại đầu tiên sau vùng đàn hồi đi kèm sụt ứng suất kéo dài vượt nhiễu. Đặt ngưỡng định lượng dựa trên nhiễu phần dư vùng đàn hồi và độ dài tối thiểu theo ε, lưu tham số trước khi so sánh D. Đối chiếu PTM/DXA, biến dạng trượt cục bộ, khả năng dỡ tải hoặc biến dạng dư. Phân biệt điểm mất ổn định, bằng chứng chảy dẻo và UTS = max σ trong khoảng đã chạy. Khi chưa có chứng cứ, chỉ gọi là ứng suất đỉnh đầu tiên.
- Tính thêm σ0,2 bằng giao điểm sau đoạn fit với đường b + E_app(ε − 0,002), nội suy qua hai điểm kẹp nghiệm và kiểm tra giao giả do nhiễu. Không có giao điểm tin cậy thì báo N/A. Không thay σ_y thiếu bằng UTS hay σ0,2 mà không ghi rõ.
- Lập bảng D, f_geo, f_del, f_mesh, E_app, σ_y, ε_y, σ0,2, σ_peak, UTS và biến dạng tương ứng, kèm trạng thái từng phép tính. Với X = E_app hoặc σ_y, tính ΔX = X(0) − X(D) và mức giảm % = 100[1 − X(D)/X(0)]. Giữ nguyên giá trị âm nếu tăng. Vẽ X và mức giảm theo f_geo, ghi nhãn D, đối chiếu với f_mesh khi hợp lệ. Không ngoại suy từ bốn điểm.

## 6. M4 — thể tích lỗ và kiểm chứng cơ chế bằng OVITO

**Thể tích.** Chạy Construct Surface Mesh (alpha-shape, identify_regions=True) trên toàn hộp tuần hoàn trước khi cắt hình. Bắt đầu với probe 3,3 Å, smoothing 0, kiểm tra độ nhạy với 2,8, 3,0 và 3,5 Å trên mẫu đặc và ba mẫu có lỗ. Ghi tham số và điều kiện lựa chọn, giữ cùng quy tắc cho mọi D. Xác định vùng trống trung tâm bằng vị trí, liên thông, ảnh tuần hoàn và độ liên tục qua frame. Không cộng mặc định mọi hốc trống hoặc nhầm thể tích vật chất với lỗ. Ghi cách xử lý tách, nhập, mở xuyên biên và frame không xác định.

- V₀ là thể tích mesh sau NPT ngay trước kéo của từng mẫu. Đổi Å³ sang nm³ bằng cách chia cho 1000. Vẽ V/V₀ theo ε cho ba D > 0, yêu cầu điểm đầu xấp xỉ 1. D = 0 chỉ dùng làm kiểm soát hốc giả hoặc báo thể tích trống tuyệt đối, V/V₀ không xác định. Nếu V₀ không đo được, báo thiếu và điều tra, không thay bằng giá trị lý thuyết.
- Báo V₀, cực đại, ε tại cực đại, giá trị ở 20% nếu có. So sánh với thể tích tương đối của hộp và một kiểm tra biến dạng affine áp lên frame ban đầu dùng cùng probe. Đánh giá trục dài/ngắn của lỗ nếu làm được. Đừng suy ra tăng trưởng dẻo chỉ từ V/V₀ > 1.

**Ứng suất cục bộ.** Dùng compute stress/atom NULL virial. c_s[3] là thành phần zz dạng ứng suất nhân thể tích, đơn vị bar·Å³. Giá trị gần đúng theo GPa bằng c_s[3]/(10.000 Ω_i), không thêm dấu âm lần hai. Nêu cách chọn Ω_i, chẳng hạn thể tích nguyên tử nền hiệu chuẩn từ mẫu đặc. Giải thích sai số ở mặt lỗ nếu dùng Voronoi. Kiểm tra tổng c_s[3]/V_box với −Pzz chỉ gồm virial, không so trực tiếp với áp suất có cả động năng. Báo trung bình theo vùng, phân vị và độ nhạy thay vì dựa vào một nguyên tử cực trị.

**Vi cấu trúc.** Chạy PTM có orientation và RMSD, DXA chọn BCC trên toàn bộ cấu hình. Lưu kết quả PTM dưới tên riêng trước khi DXA thay đổi Structure Type. Kiểm tra ảnh hưởng của dao động nhiệt, ngưỡng RMSD và độ phân giải thời gian. Nếu dùng bản sao quench để chẩn đoán, giữ riêng khỏi dữ liệu 300 K.

1. Xác định tâm lỗ theo thời gian, lấy lát XZ hoặc YZ qua tâm chứa trục tải và lát XY tại xích đạo. Chỉ cắt sau khi nhận dạng cấu trúc. Dùng cùng hướng nhìn, tỉ lệ, chiều dày lát, thang màu σzz và có thanh tỷ lệ nm. Cắt/chiếu cả đường DXA một cách nhất quán với lát cắt. Ghi D, seed, bước, ε, trục và chú giải. Mẫu D00 dùng lát tương ứng qua tâm hộp.
2. Định nghĩa trước vùng vành xích đạo, vùng cực và vùng xa lỗ bằng khoảng cách tới mặt lỗ và góc với Z. Tránh ảnh tuần hoàn. Báo số nguyên tử và trung bình ứng suất từng vùng. Có thể vẽ K = σ_eq/σ_far khi mẫu số đủ xa 0. Không suy ra tập trung ứng suất chỉ từ bảng màu.
3. Xuất tổng chiều dài lệch mạng, mật độ với thể tích chuẩn ghi rõ, họ vector Burgers, số vòng kín, vị trí gần lỗ và khoảng biến dạng xuất hiện đầu tiên. Phân biệt vòng khép kín, đoạn mở tại mặt lỗ, đường xuyên biên tuần hoàn và lỗi nhận dạng. Dùng quỹ đạo nhiều frame để xác nhận vòng phát ra từ mặt lỗ và dấu hiệu trượt. DXA một frame có a/2⟨111⟩ chưa đủ chứng minh phát vòng trượt.
4. Kiểm tra dải song tinh BCC bằng quan hệ định hướng có xét đối xứng lập phương, mặt biên tương thích {112}, hướng trượt ⟨111⟩ và tính liên tục không gian–thời gian. Đối chiếu shear strain hoặc D²min. Không đồng nhất nguyên tử PTM “Other” với song tinh. Nếu không phát hiện, báo “không quan sát thấy trong độ phân giải hiện có”.
5. Chọn các frame trước tải, trước/sau sự kiện đầu, gần đỉnh và ở 20%. Nếu thiếu sự kiện, dùng các mốc cố định có dữ liệu. Với mỗi D, ghép các ảnh PTM, DXA và σzz cùng bước, thêm hình so sánh ở cùng ε. Lập bảng liên hệ thời điểm đỉnh/sụt ứng suất, phát lệch mạng, song tinh và thay đổi V/V₀. Không khẳng định quan hệ nhân quả chỉ theo thứ tự thời gian.

## 7. M5 — sản phẩm, kiểm thử và giải thích

Trong topic06/ tạo cấu trúc dễ chạy lại. Có thể điều chỉnh tên theo repo nhưng phải ghi đường dẫn thật trong README.md.

- **Mã và hướng dẫn**: inputs/, scripts/, tests/, cấu hình thống nhất cho bốn D, môi trường, câu lệnh setup, kiểm tra, benchmark, chạy một mẫu, chạy toàn bộ, resume, hậu xử lý, dựng báo cáo. Cung cấp một giao diện dòng lệnh nhất quán và thử chính các lệnh trong README. Mặc định không chạy đè một ca đã xong.
- **Dữ liệu**: bảng CSV theo mẫu/seed cho hình học, cân bằng, đường kéo, cơ tính, mesh, PTM, DXA, ứng suất theo vùng và sự kiện. Ghi rõ tên cột, đơn vị, nguồn, tổng số frame, bảng tóm tắt so sánh và lý do giá trị thiếu. Mọi điểm trên đồ thị truy ngược được đến run, bước và dữ liệu thô.
- **Hình**: sơ đồ mô hình, kiểm tra NPT, bốn đường kéo trên cùng trục, fit mô đun và offset, cơ tính theo độ rỗng, mức giảm %, V/V₀, tiến hóa lệch mạng, ứng suất vùng và các lát cắt. Đồ thị xuất PDF vector và PNG tối thiểu 300 dpi, ảnh nguyên tử độ phân giải đủ in. Kiểm tra trục, đơn vị, chú giải, chữ Hy Lạp và độ dễ đọc. Không dựng ảnh giả khi OVITO lỗi.
- **Báo cáo**: viết report/report.tex và biên dịch report/report.pdf bằng tiếng Anh học thuật. Gồm Abstract, Introduction, Methods, Validation, Results, Discussion, Limitations, Conclusions, References và phụ lục tái lập. Chèn bảng/hình từ dữ liệu bằng mã, đánh số phương trình, dẫn nguồn bài báo đúng DOI và phiên bản phần mềm. Mỗi kết luận phải chỉ ra số liệu/hình tương ứng. Phân tích tác động của tốc độ kéo MD, kích thước hữu hạn, ảnh tuần hoàn, nhiệt, thế EAM, seed và probe. Không dùng bài báo về tải sốc làm giá trị chuẩn cho kéo đơn trục. Nếu chưa đủ bốn mẫu, xuất báo cáo tiến độ có nhãn INCOMPLETE và bảng hạng mục còn thiếu.
- **Tài liệu học**: viết HUONG_DAN_VI.md bằng tiếng Việt giải thích từ nguyên lý đến từng khối input LAMMPS và script OVITO, quy đổi đơn vị, đọc đồ thị, cách mở dump trong OVITO Basic, tái tạo hình và xử lý lỗi. Minh họa phép tính từ một dòng dữ liệu thật ghi rõ nguồn. Thêm 10 câu hỏi phản biện và trả lời bám sát giới hạn của bài.
- **Kiểm thử**: xác nhận N, D và đơn vị, tốc độ kéo, dấu ứng suất, bước cuối, tính liên tục của restart, tính đúng của fit/offset trên dữ liệu kiểm thử tách biệt, V/V₀ ban đầu, đối chứng D00, liên kết frame và số liệu bảng–hình. Kiểm tra báo cáo PDF từng trang, thiếu hình, tham chiếu lỗi và số liệu pilot lọt vào kết quả chính. Lưu lệnh, mã thoát và bản ghi kiểm thử. Không đánh dấu đạt nếu chỉ kiểm tra cú pháp.

## 8. Thực thi thực tế và lưu GitHub

- Làm M0 → M5 ngay trong phiên, mỗi mốc có tiêu chí đạt và log. Không chờ người dùng xác nhận từng mốc. Ưu tiên một chuỗi chạy thử xuyên suốt để xác minh pipeline, sau đó chạy đúng thông số đề. Có thể chuẩn bị hậu xử lý và báo cáo trong lúc MD chạy. Không mô tả pilot là full hoặc tự tăng tốc độ kéo để kịp thời gian.
- Nếu thời gian phiên ngắn, chia đoạn có thể tiếp tục theo ngân sách đo được. Ghi rõ trạng thái đã chạy tới đâu, kết quả nào có thật, vị trí checkpoint, dữ liệu nào có thể mất sau phiên, dung lượng và ETA dựa trên benchmark. Tạo lệnh chạy tiếp trên máy Linux hoặc máy chủ được cấp quyền. Chỉ tuyên bố có thể tiếp tục ở phiên mới nếu checkpoint truy cập được và đã kiểm tra đọc lại. Không hứa tiến trình nền sẽ sống sau khi phiên kết thúc.
- Dùng nhánh làm việc của Codex xuất phát từ topic06-ta hoặc tạo nhánh riêng từ đúng cơ sở nếu cần. Commit theo mốc với đường dẫn cụ thể. Chỉ stage file liên quan. Kiểm tra git diff --cached, kích thước và thông tin riêng tư trước khi đẩy. Lưu mã, manifest, log rút gọn, bảng, hình, báo cáo và hướng dẫn. Bỏ qua môi trường, dump lớn, file tạm và restart nặng. Chỉ dùng kho lưu trữ lớn đã có và được phép, nếu không thì giữ file nặng cục bộ, ghi checksum, cách tái tạo và giới hạn phục hồi. Không force-push, không tự merge, không xóa kết quả trước đây.
- Khi có quyền, đẩy các commit lên nhánh làm việc GitHub, xác minh SHA từ xa. Nếu Codex chỉ cung cấp diff hoặc tạo PR qua giao diện, ghi rõ trạng thái local, cách lưu và bước còn lại. Không báo “đã push” nếu chưa xác minh.
- Cuối phiên trả lời tiếng Việt: bảng 4 mẫu (N, bước cân bằng, % kéo thực, phân tích đã xong), các kết quả định lượng hợp lệ, kết luận nào còn mở, kiểm thử, đường dẫn đến sản phẩm và liên kết commit nếu có. Nếu chưa xong, cung cấp **một câu lệnh tiếp tục cụ thể đã kiểm tra**, không đưa đường dẫn giả.

## Tài liệu kỹ thuật để đối chiếu

- [Ravelo et al., Physical Review B 88, 134101 (2013)](https://doi.org/10.1103/PhysRevB.88.134101) và [NIST Ta1](https://www.ctcms.nist.gov/potentials/entry/2013--Ravelo-R-Germann-T-C-Guerrero-O-et-al--Ta-1/).
- LAMMPS: [delete_atoms](https://docs.lammps.org/delete_atoms.html), [fix npt](https://docs.lammps.org/fix_nh.html), [fix deform](https://docs.lammps.org/fix_deform.html), [compute stress/atom](https://docs.lammps.org/compute_stress_atom.html), [read_restart](https://docs.lammps.org/read_restart.html).
- OVITO: [Construct Surface Mesh](https://www.ovito.org/manual/reference/pipelines/modifiers/construct_surface_mesh.html), [PTM](https://www.ovito.org/manual/reference/pipelines/modifiers/polyhedral_template_matching.html), [DXA](https://www.ovito.org/manual/reference/pipelines/modifiers/dislocation_analysis.html). Kiểm tra cả tài liệu đúng phiên bản thực cài.
