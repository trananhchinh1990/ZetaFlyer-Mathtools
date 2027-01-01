# QUY TẮC VẼ LẠI HÌNH — MathDB · V6 · 2027-01-01 (tools 01b)

File DUY NHẤT phải đọc trước khi vẽ. Ngưỡng, cú pháp, đường vẽ hiếm: `QUY_TAC_HINH_TRA_CUU.md` và `QUY_TAC_G0.md`, chỉ mở đúng mục khi cần. Đổi quy tắc → sửa thẳng, xóa dòng cũ.

## 1. Triết lý
1. **Đọc đề, chủ động dựng hình.** Hình dựng từ dữ kiện của đề; ảnh gốc chỉ cho góc nhìn và bố cục. Không đo pixel để chép.
2. **Đúng đề > đọc được > bố cục theo gốc** (G13). Áp cho MỌI hình, MỌI đường vẽ. "Cho giống gốc" không phải lý do để bỏ mẫu dựng theo đề.
3. **Máy làm, model khai.** Model chỉ điền số liệu của đề vào YAML; model cấp thấp phải chạy được. Cần suy luận mới vẽ tay.
4. **Người dùng duyệt.** Model không tự duyệt, không nạp kho trước khi được duyệt, không im lặng bỏ qua điều máy báo.

## 2. Đường đi của một hình
1. `dung.py goi_y` (onepass `--scan` tự chạy): máy phân loại, tìm kho hình đã duyệt, ghi `figplan.yaml` + khung `dung.yaml`. Tra lại ngay trước khi vẽ nếu kho vừa có hình mới.
2. Có mẫu → điền `dung.yaml` bằng số liệu ĐỀ → `figflow.py run` → xem `QA/dung/SO_SANH_F.png`.
3. Không có mẫu → mục 3. Có mẫu mà bản dựng hỏng → mục 4.
4. `compare` → `gate` → gửi PDF `…_so_sanh_hinh.pdf` → **chờ người dùng** → `figflow.py duyet … --nguoi-dung "<lời>"` → nạp kho (`kho_hinh.py them`).
   Người dùng chê → `kho_hinh.py bac` TRƯỚC khi sửa; sửa cả nhóm hình cùng lỗi máy in ra.

## 3. Loại hình → công cụ (dòng đầu tiên khớp)
| Hình | Đường vẽ | Máy chặn khi |
|---|---|---|
| Hình đã duyệt, cùng đề | `kho` | đề khác dù một số |
| Đồ thị, miền tô, Oxyz có tọa độ, hình phẳng, khối tròn, khối bài thể tích, trục số, sơ đồ cây, Ven, Oxy | **`dung` (mặc định)** | điểm không thuộc đường, tọa độ khác đề, thiếu cạnh, `kiem` sai |
| Bảng số liệu · biểu đồ | `tab_tex` · `hist_tikz` | tổng khác n |
| BBT, bảng xét dấu | `bbt_tikz` (khai `fn=`) | dấu, giá trị, mũi tên sai |
| Hình khối, vectơ không tọa độ | `g0_dan.py` (dòng `lenh:` trong figplan) hoặc vẽ tay | quan hệ sai > 1 px |
| Ảnh chụp không có toán; tranh màu phức tạp mà lớp toán đọc rõ | giữ ảnh (`cat: 10`) | thiếu lý do |
| Còn lại | vẽ tay (`cat: tay`) | mục 4 |

Đường hiếm (6, 7, 8, 9, 11, sgk): TRA CỨU mục 3, 4.

## 4. Vẽ tay — đường dự phòng (G21)
File `CFG/tay/FIG.tex`, figplan `{cat: tay, file: tay/FIG.tex}`. Mẫu: `mau/hinh_tay_example/`.
- **Hình có mẫu phải THỬ DỰNG trước.** Máy ghi kết quả vào `CFG/thu_dung.yaml`; chưa thử → CHẶN. Đề không đủ dữ liệu để khai → `dung.yaml`: `{mau_hinh: ngoai_mau, ly_do: "thiếu gì"}` rồi chạy `dung.py ve`.
- **Bỏ mẫu phải nói bản dựng hỏng Ở ĐÂU** (nét, điểm, nhãn nào): figplan `giu_loai_cu: "…"`. Một lý do dùng cho nhiều hình → CHẶN. Mọi hình bỏ mẫu in ở trang đầu PDF cho người dùng.
- **Máy kiểm toán (`tay_kiem.py`), sai → CHẶN.** Máy tự đọc từ đề: khối, trung điểm, song song, trọng tâm, thuộc cạnh. Model khai phần còn lại ngay trong file:
  `%[kiem: ham -x^3+3*x^2-1]` · `%[kiem: M chia A B 1/3]` · `%[kiem: phang]` · `%[kiem: khoi S.ABCD]` · đề không cho hàm: `%[kiem: khong_ham <lý do>]`.
  Khai theo ĐỀ, không chép lại từ hình vừa vẽ. Máy báo nhầm → `tay_cho_phep: {MÃ: "lý do"}` (hiện trong PDF).
- Điểm phụ DỰNG bằng phép tính (`$(A)!0.5!(B)$`, giao điểm, hình chiếu), không gõ tọa độ rời (G16b).
- **Nét khuất luôn đứt**, kể cả nửa sau đáy tròn, trục nằm trong khối. Khối cong phải có đường viền tính được (`sil_ellipsoid.py`).
- PDF ghi "Máy chưa kiểm được phần toán" ở hình nào → tự soát kỹ hình đó trước khi gửi.
- Bẫy TikZ: `\foreach \p in {{(1,2)},{(3,4)}}`; nhãn có nền trắng `inner sep ≤ 1.5pt`.

## 5. Nguyên tắc nội dung
- **G1 · Luôn vẽ lại**, không chờ hỏi; ngoại lệ: dòng giữ ảnh ở mục 3. Không vẽ được → giữ ảnh, khai `da_thu`, báo người dùng. Ảnh gốc luôn còn ở `media/fig/`.
- **G2 · Chỉ giữ dữ liệu toán của hình.** Bỏ logo, watermark, nền, trang trí, chú thích "Hình …". Không thêm điểm, số, dấu góc vuông mà gốc không có; không lấy dữ liệu từ lời giải; không bỏ nét, nhãn của gốc (G15, G17).
- **G3 · Đúng quan hệ của đề**: thuộc, song song, trung điểm, tỉ lệ, vuông góc; không dịch điểm bằng mắt.
- **G4 · Số liệu theo đề.** Gốc khác đề → **vẽ theo đề**, khai `goc_sai: "gốc …, đề …"` (PDF có khung đỏ). Số ghi trên hình sai → báo, được duyệt mới sửa (`A#`).
- **G5 · Khi buộc phải đo** (ngoài mẫu): đo một lần trên ảnh lưới `figflow.py grid`.
- **G6 · Nhãn là LaTeX thật**: `\mdbv{u}` vectơ một chữ, `\vec{AB}` hai chữ, dấu −, phẩy `{,}`.
- **G7 ·** `fig/FIGnnn.tex` cùng số ảnh gốc; một ảnh một file. **G11 ·** không sửa tay file máy sinh: sửa CFG rồi chạy lại.
- **G8, G9 · Thứ tự ưu tiên**: bản đã duyệt → mẫu dựng → công cụ có kiểm → vẽ tay.
- **G10 · Máy ĐẠT chưa đủ**: vẫn nhìn gốc | mới cho MỌI hình. **G14 ·** không che lỗi, không nới ngưỡng cho qua.
- **G12 ·** không biến ảnh chụp thành tranh nét bằng xử lý ảnh.

## 6. Trình bày
- **Góc nhìn (G13):** hướng và vị trí như gốc, nhưng không để hai nét gần trùng nhau (< 4°), điểm của một mặt phẳng trông như thẳng hàng, hay đầu trục nằm trong khối. Điểm tự do thì dời; điểm cố định thì đổi góc nhìn.
- **Nhãn (G18):** sát đúng điểm của nó, cùng phía như gốc, không đè nét. Số đo góc nằm giữa hai cạnh, sát đỉnh; chữ bán kính sát bán kính.
- **Kiểu nét (G19):** bộ `mdb …` của kho. Màu như gốc (vectơ, miền tô, chấm); bản in xám do `\mdbinxam` lo. Trục có số thì có vạch.
- **Trục Oxyz** ló hẳn khỏi khối, tên trục sát mũi tên.
- Cỡ in như Word; nhãn `\small`–`\footnotesize`. Nhiều hình a), b) căn cùng hàng.
- Chữ nhắc hình: "hình dưới đây" (hình sau câu), "hình trên" (hình trước câu), "hình đã cho" (lời giải).

## 7. Kiểm và báo cáo
1. Xem bảng gốc | mới: đủ điểm, nhãn, nét; đúng chiều vectơ, liền/đứt, dấu −, chỉ số; không thừa logo, chú thích. Điền `QA/figflow/CHECKLIST.yaml`.
2. Dòng QA còn lại → báo người dùng rồi mới khai `qa_da_bao: true`.
3. Khi gửi PDF, ghi ngay trong tin nhắn: số hình `dung` / kho / vẽ tay; hình nào có mẫu mà bỏ, vì sao; hình nào máy chưa kiểm được phần toán; hình nào gốc khác đề.
4. REVIEW: chép dòng `figflow.py report`; hình tay ghi "vẽ tay (G21)".

## 8. Chỗ tra
Lỗi máy báo: `python3 tools/tra_loi.py "<dòng lỗi>"`. Chi tiết G13–G20, mẫu 5b–5f, loại 6–11 (mục 3, 4; icon R1–R9: 4.6), hình trong sổ tay lý thuyết (G22): `QUY_TAC_HINH_TRA_CUU.md`. Hình khối đo trên gốc: `QUY_TAC_G0.md`.
