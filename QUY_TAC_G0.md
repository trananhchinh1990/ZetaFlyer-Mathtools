# QUY TẮC G0 — hình minh họa toán 2D/3D · MathDB · 2026-12-03 (tools 03b)

Tách từ `QUY_TAC_VE_HINH.md` (file gốc vượt cỡ đồng bộ project). Mọi tham chiếu "G0.n" / "QUY_TAC G0" trong công cụ và tài liệu trỏ về file này; G1–G19, phân loại, kiểm, báo cáo: `QUY_TAC_VE_HINH.md`. Đổi quy tắc → sửa thẳng file này, xóa dòng cũ.

G0 chỉ dùng cho hình NGOÀI MẪU của `dung.py` (hình có mẫu đi G20).
- Thứ bậc như mọi hình (QUY_TAC_VE_HINH G13): **đúng đề > đọc được > bố cục theo gốc** — G0 là hướng dẫn BỐ CỤC;
- lỗi toán / thiếu thành phần CHẶN, bản vẽ khác gốc về vị trí–kiểu chỉ ghi QA "KHÁC GỐC" (danh sách `g0check.KHAC_GOC`);
- figplan `chan_khop_goc: true` (chỉ khi người dùng yêu cầu chép đúng gốc) thì các mục QA "KHÁC GỐC" dưới đây thành CHẶN.


## G0. Hình minh họa toán 2D/3D
**Phạm vi:** hình phẳng, hình không gian, khối tròn xoay, hình có hệ trục + miền tô/gạch, thiết diện, đồ thị có miền tô hoặc khối (bài hình không gian, tích phân). Cả ảnh dựng bằng phần mềm (GeoGebra 3D có đổ bóng).
- NGOÀI phạm vi (giữ quy tắc riêng mục 3–4): bảng số liệu, biểu đồ cột, BBT/bảng xét dấu, đồ thị hàm số đơn giản (chỉ trục + đường + vạch + số, không tô, không khối), công thức dạng ảnh, ảnh chụp vật thật, ảnh có vật + yếu tố toán.
1. **Tinh thần:** bố cục theo gốc (góc nhìn, vị trí tương đối, thành phần), chỉ sửa khiếm khuyết (mờ, phân giải thấp, răng cưa, nhiễu, lẫn nền, watermark, màu chuyển);
  - chỗ gốc trái đề/lời giải → vẽ theo đề + QA "GỐC KHÁC ĐỀ" (khai `goc_sai`).
  - Câu hỏi cho mọi chỉnh sửa khác: "đây có phải khiếm khuyết không?" — không phải thì theo bố cục gốc.
2. **Được đổi:** độ dày nét + kiểu mũi tên (chuẩn kho `mdb`);
  - bỏ nền/trang trí/watermark (`nen_xam` cho nền xám không màu); nắn điểm theo quan hệ của đề; màu theo quy tắc màu dưới.
  - **Không được đổi (trừ chỗ gốc trái đề):** có/không có thành phần; dáng đường cong; liền/đứt; kiểu gạch/lưới (một chiều/chéo/mắt cáo, mật độ); nhãn (đủ, đúng chữ, đúng vị trí); trước/sau, nét khuất; chỗ nét chạm/hở (G0.11).
   **Màu (figplan BẮT BUỘC `mau: toan | minh_hoa`):**
   - `toan` — hình có hệ trục, điểm có tên, kích thước, ký hiệu toán, hoặc thiết diện/miền tô phục vụ lời giải.
  - **TÁI TẠO MÀU GỐC:** nét, vectơ, chấm điểm, miền tô giữ màu như gốc (miền tô ΔE ≤ 20).
  - Bản in đen trắng do `\mdbinxam`/bản in xám lo, không phải việc của hình vẽ lại.
  - Hình TikZ vẽ tay (`cat: tay`) mà gốc có màu rõ (≥ 0,3% điểm ảnh bão hòa) bắt buộc dùng màu (taylint MAU_GOC).
   - `minh_hoa` — vẽ vật thể/tình huống thực, không có các yếu tố trên: giữ màu, ĐƠN GIẢN HÓA (ít màu, màu phẳng chủ đạo, ΔE ≤ 20 so với gốc; `to_poly(..., mau='#…')`).
3. **Tiêu chí hoàn thành — máy kiểm rồi mới sang duyệt mắt:** CHẶN: (a) đủ thành phần, không thiếu (điểm, đoạn, elip/cung, đường cong, miền tô, gạch, mũi tên, nhãn); (c) quan hệ của đề đúng ≤ 1 px.
  - QA "KHÁC GỐC": (b) vị trí so với gốc (điểm/nét lệch > 1–2 px, tâm nhãn, miền tô);
  - (d) trước/sau, nét khuất khác gốc (nét khuất tính theo mô hình của đề).
4. **Quan hệ:** danh sách do MÁY lập = quan hệ của đề/lời giải (`dukien`) + quan hệ thấy trên gốc; model chỉ quyết dòng máy đánh dấu chưa chắc. Điểm dựng theo quan hệ của đề; lệch gốc nhỏ (≤ 3 px: nhiễu đo, răng cưa) là khiếm khuyết; lệch lớn → gốc sai/khác đề: vẽ THEO ĐỀ + QA "GỐC KHÁC ĐỀ".
  - Khung vẽ bám gốc (`mohinh3d._uon`), tự giữ gốc (`giu_goc`), `quan_he_goc_sai` chỉ dùng khi figplan `chan_khop_goc: true`.
5. **Hình khối: quan hệ 3D kiểm và dựng trên MÔ HÌNH 3D tối thiểu** (tọa độ 3D điểm chính theo đề/hình + phép chiếu song song khớp với ảnh gốc, như `coord_check`), KHÔNG kiểm trên ảnh 2D: chân đường vuông góc xuống mặt phẳng, tâm đáy, điểm trên đường kính, giao, trung điểm, song song/vuông góc;
  - dấu góc vuông dựng trong 3D (một cạnh theo đường cao, một cạnh trong mặt).
  - Trên hình chiếu mọi điểm đều "trông như" thuộc mặt phẳng — mắt và kiểm 2D không bắt được (lỗi 06n FIG003, FIG006).
6. **Nhãn:** vị trí gốc; cỡ chữ QUY ĐỔI theo chiều cao chữ gốc, sàn ≈ 7 pt (phóng lên sàn là sửa khiếm khuyết).
  - Nhãn bị nét đè → máy so cùng chỗ trên gốc: gốc sạch = lỗi bản vẽ (nét lệch, chữ to hơn gốc, nét dày hơn) → sửa bản vẽ, KHÔNG dời nhãn;
  - gốc cũng đè → REVIEW + đề xuất dời, chỉ dời khi người dùng duyệt;
  - đề xuất CHỈ trong lân cận chỗ gốc (≤ 0,6 chiều cao chữ, máy tính sẵn trong QA; không có chỗ trống trong lân cận → giữ như gốc —).
  - Người dùng duyệt → figplan `nhan_duyet_doi: ["$B$", …]` (máy tự dời ĐÚNG đề xuất lân cận của nó, một lần; `nhan_doi.yaml` của hình G0 chỉ chứa nhãn đã duyệt) / `nhan_duyet_giu: […]` (QA ghi "người dùng duyệt giữ"); model chỉ chép tên nhãn, không tự tính dời. Không tự dời nhãn.
  - Ngoại lệ duy nhất: đỉnh được NẮN theo đề (G0.4) thì nhãn của nó đi theo cùng vectơ dời (giữ vị trí tương đối như gốc).
7. **Máy bao quát trước, model chỉ suy luận chỗ máy chưa bao quát:** máy tách thành phần + đo + đọc quan hệ + báo chỗ chưa chắc (khung cứng) → model trả lời đúng các chỗ đó, ghi lý do → máy vẽ và kiểm toàn bộ.
  - Model KHÔNG được miễn kiểm (cấm cắt ngắn nét, cấm khai miễn để qua cửa chặn, cấm nới ngưỡng `assert`); máy báo mà model cho là nhầm → đưa người dùng quyết. Chỗ lặp lại → thành luật máy ở lượt vá sau.
8. **Duyệt:** mỗi hình MỘT trang so sánh cỡ lớn + ảnh phóng vùng có điểm có tên; không duyệt hàng loạt.
  - **Kính lúp `soi.py` (người dùng yêu cầu: mắt model phải tin được ở mức vài px):** g0check tự chạy, mỗi điểm có tên một ô ×8 có lưới 1 px (gốc | bản vẽ | chồng) + số lệch do MÁY đo so với đặc trưng gốc (đầu mút nét dò theo phương nét — trừ phần mực chung với bản vẽ, bề dày gốc, khe nét đứt; tâm chấm đen/màu);
  - model xem `F_soi.png` thay cho đọc tọa độ trên ảnh lưới. QA "KHÁC GỐC" (không chặn): điểm có `do` mà lệch đặc trưng gốc khác số khai > 3 px (chấm 4 px) → số đo khai sai, chép số máy in; điểm dựng không `do` lệch > ngưỡng nắn.
  - Vùng gạch, ≥ 3 nét hội tụ (kể cả nét gấp khúc đi qua điểm), đầu mút trong chấm/chữ, đầu mũi tên, chạm kiểu T (đầu mút dừng trên nét khác — `cham.py` kiểm) → không so.
9. **Tiết kiệm token:** đọc đề một lần (bước rà toán) — quan hệ lấy từ bảng máy in (vài dòng/hình), không đọc lại đề;
  - mỗi hình xem ảnh lưới MỘT lần, phóng riêng vùng máy báo chưa chắc thay vì cả ảnh;
  - sửa trong cfg rồi chạy lại MỘT lệnh (`onepass --hinh` hoặc `figflow run --fig F`), không chạy lại cả lượt; không đọc lại file công cụ dài.
10. **Công cụ — figplan `g0: khoi | phang` bật cửa chặn `g0check` (figflow loại sgk: script → cautruc → **g0** → nhancheck):**
   - `khung.py GOI F` (giai đoạn 1): tách khung gốc → `QA/figflow/work/F/F_khung.yaml|png`, in NGẮN: màu miền tô, chấm, nhãn (tâm, cỡ pt; cả chữ màu), vùng gạch, đoạn liền/đứt, elip, bảng chạm/hở (`noi`);
  - `chac: false` = model phóng xem đúng chỗ đó. g0check CHẶN: thiếu miền tô; thiếu vùng gạch; thiếu nhãn. QA "KHÁC GỐC": màu miền tô lệch gốc ΔE > 20, đậm nhạt; THỪA MIỀN TÔ (miền tô bản vẽ trùm nền trắng gốc > 8%); chấm lệch 3–8 px so với chấm gốc; chạm→hở, hở→dính.
  - Khối đặc trên gốc không có chấm ở bản vẽ (có thể là đầu mũi tên) → QA; cỡ chữ lệch > 20% → QA.
   - Đo gốc bằng máy `donet.py`, không đọc tọa độ bằng mắt: `canh` (đường tâm nét) + `giao` → đỉnh;
  - `hop_hop` khớp hình hộp/lăng trụ từ các đỉnh (lệch = khiếm khuyết được nắn, máy in từng đỉnh); `elip_khop`;
  - `vien` (biên miền tô: vật thể, thiết diện — spline tuần hoàn, không đổi dáng); `cham_mau`; `cat_dung`. Mẫu: `mau/sgk_2B_g0_example.py` (2B FIG001–006).
   - `mohinh3d.Mo` (bắt buộc với `g0: khoi`): khung trực chuẩn `khung_vec(gốc, ảnh e1, e2, e3)` hoặc `khop` từ tọa độ đề;
  - dựng `tren_dt`, `trung_diem`, `doi_xung`, `tinh_tien`, `chan_mp`, `chan_dt`, `giao_dt_mp`, `giao_dt`, `tron`/`tren_tron`/`ban_day_cung`, `nang` (điểm tự do đo trên gốc, nâng vào mặt phẳng), `giao_anh` (chỗ đổi liền/đứt), `goc_vuong` (dấu góc vuông dựng 3D); vẽ bằng `M.px(tên)`, gắn `H.mo(M)`.
  - Mẫu: `mau/sgk_2B_g0_example.py`.
   - g0check CHẶN: quan hệ `quan_he_kiem` sai > 1 px (sai số quy ra px, kể cả phương chiều sâu);
  - chấm/đầu mút nét cách điểm có tên 0,5–8 px (gõ tay gần đúng); dấu góc vuông không lấy từ `goc_vuong`; thiếu mô hình.
  - QA "KHÁC GỐC": điểm dựng lệch chỗ đo > max(5 px; 2% đường chéo) (đo sai → đo lại; gốc sai đề → `goc_sai`);
  - đoạn giữa hai điểm có `do` mà hai đầu cách ĐƯỜNG TÂM nét gốc > 4 px (`NÉT AB`, kèm `do` gợi ý).
  - Khi `chan_khop_goc: true`: `M.giu_goc` / `quan_he_goc_sai` chỉ nhận chỗ máy đo trên gốc lệch > 3 px; chỗ giữ lệch đặc trưng gốc > 1,5 px là số đo khai sai.
  - Máy không đo được nét gốc → QA "CHƯA KIỂM ĐƯỢC" (không im lặng). Thông báo luôn in sẵn số để model cấp thấp chỉ việc chép.
   - G0.6 máy làm: nhãn đè nét → `khung.goc_de` so cùng chỗ trên gốc: gốc sạch → CHẶN (sửa bản vẽ); gốc cũng đè → QA chờ duyệt dời. Hình G0 không tự dời nhãn; `cautruc_mien` chỉ với `nguoi_dung_duyet: true`.
   - `cautruc` liền/đứt: ngưỡng độ sáng (luma) riêng từng nét, giữa độ đậm nét và nền phía đậm hơn, và so với NỀN TẠI CHỖ khi nền đổi dọc nét (nét mảnh xám trên nền trắng rồi trên miền tô) — nét đứt trên mép miền tô, trên nền màu đậm đọc đúng; báo lỗi theo ĐOẠN (đầu → cuối, giữa).
   - `thanhphan.py GOI F --loi "…"`: lỗi nào chỉ có tọa độ → máy in tên nét/điểm mô hình ở đó + mặt cắt mực gốc; model đọc bảng, không đoán từ ảnh.
   - CHƯA CÓ (giai đoạn 2): đường cong tự do trong khung, nét chồng, phân biệt chấm / đầu mũi tên đặc, chặn cỡ chữ, chỗ nối trong vùng gạch (kiểu + mật độ gạch: đã đo, G0.13). Phần này: model kiểm tay, ghi QA "kiểm tay".
11. **Nét chạm / hở như MẮT NGƯỜI (`cham.py`, khung + g0check tự chạy).** Mắt nhìn MỰC, không nhìn đường tâm. Máy đo trên gốc theo BỀ DÀY NÉT GỐC (xương nét, bỏ chữ/chấm/khối dày/gạch), lập bảng `noi`, buộc bản vẽ đúng quan hệ ở bề dày mới:
   - Gốc: nét gặp nhau (điểm nhánh của xương) → **chạm**; nét lố qua nét kia ≤ max(1 bề dày; 2,5 px) → chạm kiểu T (dừng trên nét kia); lố > max(2 bề dày; 4,5 px) → **cắt** thật; ở giữa → chưa chắc.
  - Đầu mút tự do gần nét khác: khe mực = khoảng tâm − (w₁ + w₂)/2; khe ≥ 1,5 px và ≥ 0,5 bề dày → **hở**;
  - 0 < khe < 1,5 px → chưa chắc (model quyết theo quan hệ: chung điểm có tên, điểm thuộc cạnh, đề nói thuộc → chạm; không có → QA).
  - Khe theo nhịp nét đứt, chỗ nối bị chấm/chữ/khối dày che, đầu mút hở gốc không ứng nét nào của bản vẽ (chữ dính nét) → không kết luận (QA).
   - Bản vẽ: chạm → hai nét (hoặc nét thứ ba qua đỉnh góc) cách tâm ≤ max(0,5 px; 0,5 bề dày nét mới);
  - hai nét gần song song (< 20°) → giữ khoảng tâm như gốc ± 2 px, gốc dính mực thì bản vẽ cũng phải dính;
  - hở → khe mực ≥ min(1,5 bề dày nét mới; 0,8 khe gốc), tối thiểu 1 px.
  - Nét gốc dày/mờ ≥ 8 px (ảnh phóng, ảnh chụp): điểm nhánh xương lệch đỉnh thật → chạm đạt nếu hai nét bản vẽ gặp nhau trong đĩa nới thêm 1,5 bề dày gốc (nét mảnh không nới). Sai → QA "KHÁC GỐC" (`CHẠM→HỞ`, `HỞ→DÍNH`, `SÁT NHAU`);
  - chỗ chạm vẫn phải là điểm chung DỰNG (giao/thuộc trong `mohinh3d`), không đo rời.

12. **Kiểm kê mực gốc chưa được bản vẽ giải thích.** Mọi kiểm cũ chỉ kiểm cái model KHAI hoặc cái bộ nhận diện THẤY;
  - nhãn dính nét, cung/elip nét đứt, nét ngắn dưới ngưỡng thì không ai thấy nên không ai báo.
  - `kiemke.py` (figflow loại `sgk`, sau `nhan`) KHÔNG nhận diện gì: mực gốc (định nghĩa mực duy nhất `lop.tach['muc']` + chữ màu; miền tô DÀY không là nét) trừ mực bản vẽ render đúng khung gốc, nới max(3 px; 1% chéo) (tầng rộng);
  - phần còn lại gom cụm (nới 3 lần để gộp vạch nét đứt), phân loại nét / chữ-mảnh / khối.
   - Báo "KHÁC GỐC" (figflow ghi QA, không chặn): nét dài ≥ max(16 px; 3,5% chéo) (hoặc ≥ 2× ngưỡng dù nhạt), cụm chữ ≥ 24 px² cao/rộng ≥ 8 px, khối ≥ 60 px² — cả ba phải có ≥ max(6; 15%) px thật tối (g < 130): vệt bóng/viền miền tô xám nhạt chỉ QA; hoặc tổng thặng dư ≥ 2% mực gốc.
   - QA (tầng hẹp, max(2 px; 0,4% chéo) + nửa bề dày nét): nghi thiếu chữ/nét SÁT nét khác (A cạnh trục z, α trên nét đứt) — chưa đủ tin để chặn; mực bản vẽ không có trên gốc (thừa).
   - Vùng gạch bỏ (kiểu gạch kiểm riêng); dải mực mảnh sát MÉP ảnh gốc (rìa nền xám/viền) tự chỉ QA;
     - nền/trang trí của gốc: figplan `kiemke_bo_vung: [[x0,y0,x1,y1]]` + `kiemke_ly_do` (G14: không che mực thật); `kiemke_bo: "lý do"` bỏ cả hình. Ảnh `F_kiemke.png` (đỏ = gốc có/bản vẽ không, cam = thừa).
   - GIỚI HẠN (ca `kiemke_*`): chữ A sát trục chỉ QA; chữ α trên nét đứt chưa bắt được.

13. **Lưới mắt cáo / gạch dày.** Dựng lưới từ MÔ HÌNH 3D rồi KHỚP khung vào mực gốc (`luoi_tamgiac.khop`, bình phương tối thiểu), giữ kiểu + mật độ gốc (G0.2), viền ngoài do máy tính. figplan `g0: luoi` + `mau: toan` (không mô hình 3D, không `quan_he_kiem`);
  - mẫu `sgk_2B_g0.py` FIG016, `mau/figplan_2B_example.yaml`. Máy: `khung.kieu_gach` đo phổ Fourier vùng gạch → họ nét (∠, chu kỳ, mật độ);
  - `khung.so_sanh` đo lại trên bản vẽ: QA "KHÁC GỐC" khi gốc có 1–2 họ mà bản vẽ thiếu họ chính (∠ ±10°, chu kỳ ±25%) hoặc mật độ mực bản vẽ/gốc ∉ [0,5; 2]; gốc ≥ 3 họ (moiré/nhòe, vd. FIG003) chỉ QA.
  - `g0: luoi`: bỏ kiểm liền/đứt từng nét và chạm/hở bên trong vùng lưới.
  - Vùng nét to thưa (chu kỳ > 20 px) không còn bị coi là vùng gạch.
  - Kiểm: `cautruc` + `nhancheck` + `kiemke` + `chonghinh_do.py` (≥ 90% ở 1 px).

14. **Chân đường cao / dấu góc vuông.** phóng gốc tại chân trước khi dựng;
  - KHÔNG giả định chân nằm trên cạnh, KHÔNG giả định dấu vuông là hình vuông trên ảnh.
  - Đo chân, hướng hai cạnh dấu và độ dài trên gốc, dựng bằng `M.chan_mp` + `M.goc_vuong`; nét đứt chạm cạnh khác thì dựng điểm chung (`tren_dt`). Dấu không trùng mực gốc → QA "KHÁC GỐC".
  - Mỗi dấu góc vuông (khung 3D) phải ứng với một quan hệ vuông góc khai trong `quan_he_kiem` ĐÚNG THEO ĐỀ/LỜI GIẢI (máy so trên mô hình, chấp nhận cách viết tương đương: cùng đường, hoặc đường ⟂ mp chứa cạnh kia); thiếu → CHẶN — đặt dấu sai đỉnh là sai bản chất bài toán.
15. **Chùm nét quy tụ.** Nhiều nét từ một đỉnh lệch nhau vài độ (chùm S–A, S–C, S–O…): đầu mút lấy từ bảng CHÙM NÉT của biên bản soi trước (`soi_truoc.py` in độ phủ mực từng cặp, chọn cặp cao nhất);
  - không suy đầu mút từ đề hay từ trí nhớ. g0check báo QA "KHÁC GỐC" `CHÙM NÉT`: bản vẽ nối X–Y mà gốc có mực rõ hơn theo X–Z (lệch < 4°, hơn ≥ 0,10, Z chưa được vẽ tới) — ca `2B_g0_FIG006_chum_net_SC`.
16. **Soi trước, soi sau — bắt buộc với mọi hình `g0`.** TRƯỚC khi viết script: `soi_truoc.py PKG F --cfg CFG --diem "<mọi điểm đo>"` → xem tấm phóng ×6 (điểm khai + đỉnh ≥ 3 nét máy tìm) và DANH SÁCH NÉT / CHÙM NÉT máy in;
  - máy ghi biên bản `CFG/soi/F_truoc.txt`, figflow CHẶN `run` khi chưa có.
  - SAU: figflow tự sinh `F_soi_sau_*.png` (gốc | bản vẽ ×6 tại mọi điểm mô hình có nét đi qua) + số khớp nét từng ô;
  - ô < 0,85 phải được soi và ghi chú riêng trong figplan `soi_ghi_chu: {"<tên ô>": "đã soi: …"}` — thiếu ô nào máy ghi QA "KHÁC GỐC" cho ô đó (`soi_da_xem` tự khai không được nhận).
  - Không tiết kiệm bước này: một tấm ≈ 1.600 token, rẻ hơn nhiều lần vẽ lại.
17. **Kỷ luật quy trình.** (a) Hình mới: chạy `hinh_trung.py PKG F <kho gói cũ> tools/kiemthu/hinh` TRƯỚC khi đo — hình đã có script thì quy đổi số đo theo phép máy in, không đo lại từ đầu (G9).
  - (b) Thử script sai / thử cửa chặn chỉ trong BẢN SAO gói (`cp -r GOI thu`), không chạy trên gói thật (lần thử cài đè làm gửi nhầm ảnh sai). (c) Không gửi hình cho người dùng trước khi soi sau đạt. (d) Không nới ngưỡng cửa chặn cho hình cũ qua;
  - cửa bắt nhầm → sửa phép đo hoặc đưa người dùng quyết (G0.7).
  - (e) Không có đường "bản nháp tự động từ ảnh": loại `nhap` đã bỏ — hình khối luôn dựng bằng mô hình 3D.
18. **Hình khối cho model cấp thấp: KHAI bằng YAML, không viết Python; đi theo người dẫn đường.** `python3 tools/g0_dan.py GOI F --cfg CFG` — mỗi lần chạy máy làm mọi việc làm được, dừng ở việc đầu tiên cần model và in `MODEL_CAN_LAM:` + `LỆNH TIẾP:` (chép chạy): (1) MÁY tự ghi dòng figplan (`cau`, `g0: khoi|phang`, `quan_he_kiem` đọc từ đề + lời giải bằng `khoi_de.quan_he`; không bao giờ ghi sẵn `qa_da_bao`);
  - (2) hình trùng (`hinh_trung`); (3) máy tìm điểm `soi_truoc --tim` → `CFG/soi/F_diem.yaml` + ảnh `F_diem.png` có lưới — model chỉ ĐỔI TÊN / XÓA / THÊM điểm (máy tìm được khoảng nửa số điểm: đủ đỉnh khối, thường thiếu đỉnh thiết diện sát vùng gạch, chân đường cao, giao nét đứt); (4) soi trước;
  - (5) máy viết sẵn file khai `CFG/g0/F.yaml`: nét (cặp điểm có mực ≥ 0,6, đã bỏ nét thua trong chùm), chấm, nhãn (chữ `?`) — đề nêu khối (tứ diện, chóp, lăng trụ, hộp): MÁY điền `khung:` affine (3 cạnh qua một đỉnh) + `diem:` (đỉnh khối, điểm đề định nghĩa: trung điểm, trọng tâm, hình chiếu, thuộc cạnh) và chữ nhãn gần điểm đo;
    - model kiểm, điền phần còn thiếu (phép dựng: dat, nang, vec, tinh_tien, chan_mp, tren_dt, trung_diem, trong_tam, giao_dt_mp, tren_tron…), miền tô;
  - (6) `figflow run` (`g0_spec.py` dựng → mọi cửa như script). Liền/đứt: nét không ghi `kieu` thì MÁY ĐO trên gốc (in bảng; sai → ghi `kieu: lien|dut`, cautruc vẫn kiểm).
  - Số đo lệch vài px: cửa g0 in `gợi ý do P = (x; y)` → chép vào file điểm.
  - Điểm dựng theo quan hệ máy đọc từ đề mà lệch chỗ đo > max(20 px; 5% đường chéo) → g0_dan DỪNG (`ĐIỂM ĐỀ XA GỐC`): tên điểm sai → sửa; đề/lời giải khác hình gốc → soát `ve:`, báo người dùng như nhóm 2, rồi figplan `qh_khac_goc: {M: "đã báo người dùng"}`.
  - Mẫu: `mau/g0_spec_2B_FIG003_example.yaml` (lăng trụ), `mau/g0_spec_2B_FIG006_example.yaml` (trụ) — sinh TikZ trùng từng dòng với bản script.
  - Script Python (`script:`) vẫn dùng được cho hình máy khai chưa tả nổi (lưới mắt cáo, biên miền tô cong).

**Vectơ, chú thích, lưới.** Hình toán: vectơ có MÀU ở gốc vẽ ĐẬM hơn cạnh (màu như gốc) (0,9 pt, mũi 2 mm) để rõ khi in;
- vectơ nét đứt vẽ nét đứt có mũi (`kieu: dut`), không ghép đoạn mũi ngắn.
- Chú thích "Hình …" nằm trong ảnh gốc không vẽ lại (quy tắc chung) và khai `bo_chu` để máy không đòi nhãn đó.
- Lưới kẻ ô mặt tọa độ vẽ xám nhạt dưới mọi nét (`luoi`), kiểm như lưới nền; điểm chỉ có lưới đi qua không cần ô soi.

**Ảnh ghép, vật minh họa, gốc phối cảnh.** Hình "ảnh chụp | sơ đồ" (4.8): phần ảnh chụp giữ (làm sạch — lệnh `anh`), sơ đồ vẽ lại; máy không so vùng ảnh.
- Vật trong ảnh có lớp toán (xe, bàn, cần cẩu, quả táo…; 4.6 R1, G12): vẽ đơn giản hóa bằng vài khối màu phẳng như vật gốc, đúng vị trí, cỡ, hướng; phần toán vẽ chính xác; thân vật khai `bo_minh_hoa` (QA ghi lý do vào REVIEW).
- Tranh trang trí không có yếu tố toán (robot, nhân vật) bỏ theo G2;
- chữ nằm trong tranh là nội dung → người dùng duyệt cách giữ.
- Gốc vẽ phối cảnh (không là phép chiếu song song): `khung: phang`, lưới qua 4 góc đo, dấu góc vuông theo hai cạnh như gốc.
