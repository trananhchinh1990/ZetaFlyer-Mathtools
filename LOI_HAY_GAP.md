# LỖI HAY GẶP — bảng tra (16b; tra nhanh: `python3 tra_loi.py "dòng lỗi"`)

| Thông báo | Làm |
|---|---|
| `nhancheck: … hình KHÔNG KIỂM ĐƯỢC` / `N node không đọc được cú pháp` | (23a) chưa phải đạt: xem lý do trong ngoặc — thiếu `.sty` của tài liệu thì chép cạnh `main.tex`; cú pháp node lạ thì viết lại dạng `\node[…] at (…) {…};` |
| `LỖI NHÃN ĐÈ NÉT … gợi ý dời` ở nhãn đặt theo tên điểm | (23a) thêm `xshift`/`yshift` vào tùy chọn của node (gợi ý × 1,25 pt; y của gợi ý hướng xuống nên đổi dấu) |
| `DỪNG: gói đã bị sửa thẳng` / `SỬA TAY trong …` / `CÒN THIẾU: …` | (30c) `_V2` hoặc gói giải nén có câu/hình sửa tay: đưa vào CFG (mkfix, db.py, khai hình) rồi chạy `--cho-ghi-de`; bản sửa được cất ở `OUT/<tên>_SUA_TAY`; bỏ chỗ sửa → hỏi người dùng |
| `ban_giao: … câu giữ kiểu cũ` (pack) | (30d) nguồn gạch chân khác `%[answer]`, không tách đủ phương án/ý, hoặc phương án có công thức riêng dòng: tính lại, sửa db.py/fixes; để nguyên thì bản học sinh phải in bằng `de_hoc_sinh.py` |
| `nhan_y_e_h` (mathdb_index) | (30c) đề đánh ý e)–h) nhưng đáp án ghi a)–d): chỉ là khác nhãn, thứ tự ý vẫn khớp |
| `MODEL_CAN_LAM: …` / `LỆNH TIẾP: …` | (31h) làm đúng việc đó rồi chạy đúng lệnh in ra |
| `NEN_TRANG_TO` / `THIEU_VACH` / `CO_CHU_TO` / `NHAN_DIEM_XA` (figflow `cat: tay`) | (14f) sửa `CFG/tay/F.tex` theo QUY_TAC G21 mục trình bày (đệm ô trắng ≤ 1,5pt; vạch chia tại mỗi số trục; `font=\footnotesize`; nhãn điểm `inner sep=1pt`, dời ≤ 2pt); `python3 tools/taylint.py CFG/tay/F.tex` kiểm nhanh; bắt buộc giữ → figplan `tay_cho_phep` |
| `DIEM_LECH_NET` (figflow `cat: tay`) | (30a) chấm điểm nằm sát mà không trên đường: tính lại tọa độ (giao điểm, hình chiếu, chia đoạn), không đo mắt; điểm thật sự không thuộc đường → `tay_cho_phep: {DIEM_LECH_NET: "lý do"}` |
| `KHI NGƯỜI DÙNG CHỌN A (…): … --chon-a` | (06k) người dùng trả lời "chọn A" → chạy đúng lệnh đó (`--chon-a VD12,B07` = chọn một phần); chọn B → xóa mục `cho_duyet` + dòng SOURCE_ISSUES |
| `3c. eqcheck: … N KHÁC` | (06k) xem `V1/QA/EQ_CHECK.md`: lỗi nguồn → mkfix (nhóm 1) / SOURCE_ISSUES + bản sửa `cho_duyet` (nhóm 2); máy đọc sai → `CFG/bo_qua.yaml {"chuỗi con": "lý do"}` |
| `NHÃN ĐÈ NÉT` / `NHÃN DÍNH NHAU` / `MẤP MÔ` (figflow loại 11, sgk) | (06k) xem `QA/figflow/work/FIG/FIG_nhan.png` (đỏ = chạm nét, cam = dính): dời nhãn sang phía trống / đặt giữa khe / nhỏ cỡ / `\shortstack`; bám nét → `tay.tron(…, lech=2–3)`; sửa xong chạy lại figflow → `mkplan` (hộp bo_vung) → figflow (QUY_TAC G18) |
| `CẤU TRÚC chưa khớp gốc` (figflow loại sgk) | (06l) xem `QA/figflow/work/FIG/FIG_cautruc.png`: đỏ = nét/vạch gốc có mà bản mới thiếu → thêm (vạch chia: `H.vach_x/y`; gốc không vạch → chỉ `H.nhan`); cam = nét lệch → đo lại O/đơn vị (`Src.fit`) hoặc hàm; chữ gốc bị coi là nét → `chu_vung`; `KIỂU NÉT` → đổi `kieu` (`phu` = đứt); gốc vẽ sai toán rõ → vẽ như gốc + nhóm 2 (G13) |
| `KIỂU NÉT: bản mới nét đứt … nhưng gốc là nét liền` mà gốc là đoạn đứt ĐẬM chồng lên trục liền (OA trên Ox) | (06m) giữ trục liền, vẽ đoạn đứt đậm chồng lên: kiểu `'line width=1.1pt,dash pattern=on 3pt off 2pt'` (ghi là nét liền trong cấu trúc) — mẫu `mau/sgk_2B_example.py` |
| `MIỀN TÔ THIẾU` / `MIỀN TÔ` ở nền xám trang trí của gốc (vòng cung SGK, bóng đổ GeoGebra) | (06n) figplan `nen_xam: "lý do"` (xám không màu > 175 coi là nền; QA ghi lý do); mặt phẳng/nền là NỘI DUNG thì vẽ bằng miền tô `xam` |
| `LƯỢN SÓNG nét thứ N` mà dáng lượn là của gốc (vật hình hạt lạc, eo) | (06o) KHÔNG làm trơn đổi dáng, không miễn: bám nét gốc dày hơn; còn báo → đưa người dùng quyết (G0.7) |
| `KIỂU NÉT` ở nét đứt nằm trên/sát miền tô đậm của gốc | (06o) phóng vùng đó trên gốc, đọc lại liền/đứt; vẫn không chắc → đưa người dùng quyết (bản vá bỏ-xét 06n đã gỡ) |
| `G0 CHƯA ĐẠT: … lệch chỗ đo trên gốc N px > ngưỡng` | (06p) đo lại đại lượng gốc hoặc sửa cách dựng (`print(M.bang())`); gốc vẽ sai thật (lệch lớn) → `M.giu_goc(P, 'lý do')` |
| `G0: quan hệ "…" sai N px` / `chấm/nét gần X mà không qua X` / `dấu góc vuông … không dựng từ mô hình` | (06p) dựng điểm bằng `mohinh3d` (không `nang`/gõ cho điểm có quan hệ), vẽ bằng `M.px`, dấu góc vuông `M.goc_vuong`; gốc sai thật → `quan_he_goc_sai` (máy kiểm gốc lệch > ngưỡng) |
| `G0: THIẾU MIỀN TÔ / MÀU TÔ / THIẾU CHẤM / THIẾU-LỆCH NHÃN` | (06p) xem `F_khung.png`: tô `to_poly(..., mau='#…')` đúng mã khung in; thêm chấm/nhãn đúng tâm gốc, cỡ `co=` |
| `NHÃN ĐÈ NÉT … — gốc: quanh chữ không có nét` (hình G0) | (06p) lỗi bản vẽ: nét/mũi tên to hơn gốc, chữ to hơn gốc → sửa bản vẽ, không dời nhãn; "gốc: nét chạm vùng chữ" → máy tự ghi QA chờ duyệt kèm đề xuất dời trong lân cận (≤ 0,6 chiều cao chữ; 07b) |
| `KIỂM KÊ: mực gốc chưa có trong bản vẽ — nét/chữ-mảnh/khối tại (x; y) …` (figflow loại sgk) | (07i) mở `QA/figflow/work/F/F_kiemke.png` (đỏ = gốc có mà bản vẽ không có): nhãn/ký hiệu thiếu → thêm `H.nhan`; nét/cung đứt thiếu → vẽ (cung: `cung_fit`); đó là nền/trang trí gốc → figplan `kiemke_bo_vung` + `kiemke_ly_do`. QA "dung sai hẹp" = nghi chữ/nét sát nét khác, phóng xem. Chạy riêng: `python3 tools/kiemke.py GOI FIG006` |
| `g0_spec LỖI: diem dòng N … / ve dòng N … / điểm `X` chưa …` | (11c) lỗi trong file khai `CFG/g0/F.yaml` ở đúng dòng đó: sai tên điểm/mặt phẳng, thiếu chỗ đo (thêm vào `CFG/soi/F_diem.yaml`), sai tên phép dựng (danh sách ở đầu `g0_spec.py`) |
| `CHƯA SOI TRƯỚC` / `SOI SAU — N ô khớp nét < 0,85 chưa có ghi chú` | (11a) chạy `soi_truoc.py … --cfg CFG --diem …`; xem đúng các ô máy nêu tên, sửa script hoặc ghi `soi_ghi_chu` từng ô |
| `CHÙM NÉT tại X: bản vẽ nối X–Y … gốc có nét rõ hơn theo X–Z` | (11a) nối nhầm đầu mút: đổi nét thành X–Z (xem bảng CHÙM NÉT trong `CFG/soi/F_truoc.txt`); cho là máy nhầm → đưa người dùng quyết, không nới ngưỡng |
| `DẤU GÓC VUÔNG tại H KHÔNG TRÙNG MỰC GỐC` | (07p) phóng gốc tại chân H: đo lại chân (có thể ngoài cạnh đáy), hướng hai cạnh dấu (điểm Q của `goc_vuong`), độ dài s |
| `CHẠM→HỞ` / `SÁT NHAU …` / `HỞ→DÍNH` (G0.11) | (06q) xem `F_khung.png` (bảng `noi`): chạm → dựng đỉnh/điểm chung trong `mohinh3d` (giao, thuộc), vẽ bằng `M.px`, không gõ tọa độ gần đúng; hai nét gần song song → đo lại hướng/điểm đầu; hở → giữ khe như gốc |
| `SOI: P … lệch N px so với đầu mút nét / chấm gốc … số đo khai sai` | (07c) mở `F_soi.png`: ô đỏ = đặc trưng gốc, dấu + xanh = điểm mô hình; đo lại bằng `donet` (không đọc ảnh lưới), dựng lại điểm |
| `GIỮ GỐC P (gốc lệch quan hệ N px): tự động …` | (07d) gốc tự mâu thuẫn ở P: máy vẽ như gốc (không chia sai số) — báo người dùng trong QA; `giu_goc … ≤ 3 px` → bỏ `giu_goc`, để máy nắn |
| `SOI: GIỮ GỐC P nhưng chỗ giữ … lệch … — sửa do của P = (x; y)` / `… P nằm trên nét AB …` / `NÉT AB: đầu mút khai không nằm trên đường tâm nét gốc … gợi ý do …` | (07e) chép đúng số máy in vào `do` trong script, chạy lại `figflow run --fig F`; không đọc ảnh lưới |
| Mọi thông báo G0 chỉ cho tọa độ `tại (x, y)` (SÁT NHAU, CHẠM→HỞ, SOI, nét gần …) | (07f) `python3 tools/thanhphan.py GOI F --loi "…dán dòng lỗi…"` (hoặc `x,y …`): in nét bản vẽ qua chỗ đó (số nét, liền/đứt, hai đầu = TÊN điểm mô hình, khoảng cách) + dải mực gốc theo pháp tuyến (tâm, bề dày) + ảnh `F_thanhphan.png` (nét đánh số, tên điểm) — đọc ra "nét O–Q1 với Q0–Q1" thay cho đoán |
| Cần biết gốc có những đường nào (đỉnh, cạnh liền/đứt, giao) | (07g) `python3 tools/lop.py GOI F` (tách lớp: nét / nét màu / chữ màu / miền tô → `F_lop.png`); `python3 tools/duong.py GOI F [--gan x,y]` (đường liền + đứt + giao đo trên lớp nét → `F_duong.png`); lấy tọa độ đỉnh từ dòng "giao" thay cho đọc ảnh lưới |
| `SÁT NHAU DÍNH→TÁCH` / `SÁT NHAU lệch` (hai nét < 20°) | (07h) máy đo gốc và bản vẽ CÙNG CHỖ, CÙNG HAI NÉT bản vẽ đi qua điểm (trung vị 9 pháp tuyến, bỏ pháp tuyến rơi vào khe nét đứt). Gốc dính: đạt khi khe mực ở bề dày gốc `d − w` < ngưỡng hở G0.11 (max(1,5; 0,5 w)). Gốc tách: lệch ≤ 2 px đạt; 2–6 px (mỗi nét nắn ≤ 3 px, G0.4) → QA; hơn → CHẶN: đo lại nét hoặc nét gốc nhập vào nét kia sớm → dựng điểm chạm riêng như gốc |
| `QA G0.6 nhãn đè như GỐC … đề xuất dời …` (hình G0) | (07e) chờ người dùng chọn; duyệt dời → figplan `nhan_duyet_doi: ["$B$", …]`, duyệt giữ → `nhan_duyet_giu: […]` (chép đúng chữ nhãn trong QA), chạy lại — máy tự dời |
| `THỪA MIỀN TÔ: N% miền tô bản vẽ … là nền trắng trên gốc` | (07a) đa giác tô đi sai cung/sai thứ tự đỉnh (vd. so góc tham số không có sai số làm tròn → đi vòng cung dài); sửa cách ghép biên, không bớt miền |
| `MÀU TÔ … hình toán phải tô XÁM` / `ĐẬM NHẠT ngược` / `HAI MÀU KHÁC thành cùng mức xám` / `figplan thiếu mau` | (06q) `to_poly(..., xam_cua='#mã gốc')`; tách mức `sgk_tikz.xam(h, lech=±5)` hoặc gạch một miền; khai `mau: toan|minh_hoa` (G0.2) |
| `MẤP MÔ` ở elip hẹp (đáy nón/khối tròn xoay nhìn nghiêng, rx ≪ ry) | (06m) tăng số điểm mẫu elip (`n=480`); đường phác bám nét → làm trơn bằng `np.polyfit` bậc thấp thay cho spline qua điểm đo |
| `TÓM TẮT: … N lint cần xem` (N > 0) | (06j) mở mục "Máy phát hiện" của `V2/QA/REVIEW_DRAFT.md`: lỗi thật → `mkfix.py` (A#) / `ff.py` (trình bày); báo nhầm → ghi lý do vào REVIEW; chạy lại đến 0 |
| `db.py còn TODO` | điền `'TODO'` (ID_PREFIX, GRADE, CHAPTER) hoặc chạy lại `--scan` với `--id-prefix/--lop/--chuong` |
| `KHÁC:` trong `OXYZ_CHECK.md` | đối chiếu nguồn: lỗi nguồn → mkfix (nhóm 1) hoặc SOURCE_ISSUES (nhóm 2); máy hiểu sai → bỏ qua |
| `KIỂM THỬ: … KHÁC` / `HỒI QUY: … KHÁC` | bản vá đổi đầu ra: xem diff; ngoài ý muốn → sửa bản vá; cố ý + người dùng duyệt → `kiemthu.py --cap-nhat TÊN` |
| `taomau: … đầu câu trong docx ≠ … record` | đề có câu không theo nhãn Câu/Bài/Ví dụ: chỉ tạo ca hàm + ca hình; cắt câu tay bằng `taomau.py doan --tu '…'` nếu cần |
| `format_fix CẢNH BÁO: … luật ff.py bỏ qua` | luật không áp dụng (lượt vẫn chạy): chép lại chuỗi từ `QA/main_strict.tex`, hoặc phần tử thứ 4 `'*'` = mọi chỗ |
| cờ `loi_giai_rong` | nguồn chỉ có tiêu đề "Lời giải": dán khối `no_solution_expected` của SCAN.md vào db.py (giữ như nguồn) |
| ảnh `media/fig` dư vùng so với Word | ảnh bị cắt trong Word (`srcRect`): từ 02h tự cắt, bản gốc ở `media/goc/` |
| `cần 1 khớp 2` | tạo lại mục bằng `mkfix.py` (tự mở rộng `old`), hoặc `count: 2` |
| `khớp 0 — gần giống nhất: dòng N` | chép lại `old` từ dòng N |
| `mọi nhãn trục y = tọa độ × 1000` | `ymul=1000` |
| `tại x = … ghi …, tính ra …` | sai số liệu BBT: kiểm lại nguồn |
| `đường dẫn tuyệt đối` | dùng `pathlib.Path(__file__)` |
| đề có phần ĐỀ không lời giải trùng phần ĐÁP ÁN, người dùng duyệt bỏ | (11e) `fixes.yaml` mục `regex` với `(?s)` xóa từ tiêu đề Phần 1 của ĐỀ đến trước tiêu đề ĐÁP ÁN, `count: 1`; bỏ các `FIGnnn` thuộc phần bị xóa khỏi `figplan.yaml` (gate tự bỏ qua ảnh mồ côi); sửa nguồn thật còn lại đi qua `mkfix` (khối `fixes:` phải đứng cuối file) |
| hình minh họa 3D/clipart còn là ảnh (imgprint) nên mờ khi phóng | (11f) vẽ lại thành TikZ vector bằng `vec_tikz.py` trong script loại 11: `vec_tikz.dung(T, png, net=135)` (nét đen + miền xám, hình đen trắng), `sil=True, style='…shading…'` (bóng vật + tô gradient), `k=6` (miền màu phẳng), `che=[hộp]` xóa nhãn rồi vẽ lại bằng `T.nhan`; nét đứt/trục/mặt cắt vẽ tay theo pixel; mẫu `mau/cfg_vec_LT01_example.py`, `mau/cfg_vec_LT02_example.py`. figplan: bỏ `fallback`, đặt `script`, `quan_he_mien`, `chong_mien` (chồng mực tối không dùng được cho hình tô màu nhạt) |
| hình minh họa MÀU (khối có thiết diện, thùng/vật tròn xoay) | (12h) `cat: dung` + `mau_hinh: khoi_td` / `tron_xoay` (mục 2·0). Đường cũ loại 11 + `may:` (`ve_may.py`) chỉ còn cho hình đã duyệt ở gói giao |
| `CHƯA THỬ MẪU` / `LÝ DO CHUNG` (figflow run/gate) | (01b) điền khung trong `CFG/dung.yaml`, chạy `dung.py ve GOI FIG --cfg CFG`; bản dựng hỏng thì figplan `giu_loai_cu: "hỏng ở nét/điểm/nhãn nào"`, riêng từng hình; đề thiếu dữ liệu → `{mau_hinh: ngoai_mau, ly_do: "thiếu gì"}` |
| `HAM_CHUA_KHAI` / `HAM_LECH` / `GIONG_LECH` (hình vẽ tay) | (01b) khai hàm CỦA ĐỀ trong file .tex: `%[kiem: ham x^3-3*x]`; lệch → sửa công thức `plot` hoặc tung độ điểm gióng theo hàm đó |
| `QUAN_HE_SAI` / `NET_KHUAT` / `THIEU_CANH` / `NET_GAN_TRUNG` (hình vẽ tay) | (01b) tính lại điểm bằng phép dựng (`$(A)!0.5!(B)$`, `$(B)+(D)-(A)$`); nét khuất: viền ngoài liền, các cạnh tại đỉnh khuất cùng đứt; gần trùng: đổi góc nhìn |
| `LOẠI CŨ — hình có mẫu dựng theo đề …` / `… đã gỡ dần` (figflow run/gate) | (12h) đổi figplan thành dòng máy in (`cat: dung, mau_hinh: …`), chạy `dung.py goi_y GOI --cfg CFG` lấy khung, điền dung.yaml; mẫu không dựng được hình này → figplan `giu_loai_cu: "lý do"` (QA vào REVIEW). Bảng đường: `loai_hinh.py bang`; đếm lượt dùng trong kho: `loai_hinh.py thong_ke KHO.zip` |
| `SO MÀU CHƯA ĐẠT: bóng trùng …, lệch màu …` | (11g) hình gốc có màu: figflow bắt buộc so bóng + màu bằng máy (`so_mau.py`, ảnh `F_somau.png`), `chong_mien` không còn tác dụng. Sửa cách dựng (ưu tiên `cat: dung`), không nới ngưỡng |
| `khoi_td: MÔ HÌNH KHÔNG KHỚP HÌNH GỐC` | (11g) vật trong hình không phải mô hình đã khai (a, b, td) → kiểm lại đề; vẫn không khớp → đưa người dùng quyết |
| `THIẾU/LỆCH NHÃN … dòng chữ dài ở đáy ảnh` (chú thích "Hình …") | (12i) chép dòng `bo_chu` máy in vào figplan (quy tắc: bỏ chú thích); không dùng cho nhãn toán |
| `CHÙM NÉT` / `NÉT LỆCH` ở ảnh nhỏ (< 250 px), nét xám nhạt, nét màu | (12i) máy đã đo theo cụm/kênh màu; còn báo → đọc dòng "nét bản vẽ tại chỗ lỗi", sửa đúng nét đó; vẫn cho là máy nhầm → báo người dùng |
| `MIỀN TÔ THIẾU` / `SOI … chấm gốc` trong vùng ảnh chụp ghép hoặc vật minh họa | (13a) khai vùng đó: `{anh: …}` trong file khai (ảnh giữ) hoặc figplan `bo_minh_hoa` (vật đơn giản hóa) — máy tự bỏ so |
| `LỖI FIGnnn: tìm thấy 0 dòng includegraphics` (tab_tex) mà ảnh có `\hfill` đứng trước | (14h) đã hỗ trợ `\hfill \includegraphics`; còn lỗi → ảnh nằm trong bảng/khung khác, kiểm `QA/main_formatfix.tex` |
| `figflow LỖI: chưa điền/sai cat` / `chưa có hình nào chạy run` khi MỌI hình đều là bảng tab_tex | (14h) bỏ hẳn `CFG/figplan.yaml` (ảnh không còn trong main.tex; pack chỉ ghi chú "chưa chạy figflow") |
| PDF: bảng lời giải Đúng/Sai (cột "Giải chi tiết") tràn lề phải / mất cột Đúng–Sai | (15a) tabnorm tự dùng cột X khi ô > 60 ký tự chữ (`WRAP_CHARS` trong `tabnorm.py`); gói cũ: `onepass` lại hoặc `tabnorm.py main.tex` + `mathdb.sty` 1.8 |
| PDF: ô trống thay cho `Ω` / `∣` trong công thức | (15a) format-fix `unicode_math` tự đổi `\Omega` / `\text{|}`; ký hiệu Unicode khác không có glyph → luật `ff.py` |
| nhãn ý `b)` không in đậm trong đề Đúng/Sai làm máy gộp ý a) b) cùng dòng | (15a) luật `ff.py` `ds_label_bold` cho đúng dòng đó (mẫu 18.3 DS04) |
| `CHẶN — phần tử Word chưa xử lý … {'sym_unknown': N}` (dòng `[SYM <font> <mã>]` trong main.tex) | (15b) ký hiệu Wingdings/Symbol chưa có trong `SYMMAP` của `walk.py`: xem bản in PDF để biết là gạch đầu dòng/dấu toán hay hoa văn trang trí (vd. F096/F097 quanh "HẾT"), thêm vào `SYMMAP` (trang trí → chuỗi rỗng), chạy `kiemthu.py` |
| `main.tex còn dấu ~` | chạy `v3_compact.py` |
| `… dòng %[changes: a \| b] kiểu cũ` | tách thành `%[change A#: …]`, mỗi mã một dòng |
| `FIGnnn.tex không có ảnh gốc cùng số` | đổi tên hình TikZ theo số ảnh gốc trong `media/fig/`, sửa `\input` và `%[figs]` |
| `figflow gate: … CHẶN` | làm đúng mục báo (chạy lại `run`/`compare`, điền checklist, khai `qa_da_bao`/`diem_khop_loi_giai`) |
| `QA hình gốc khác đề / khác tọa độ đề` / `GỐC KHÁC ĐỀ` | (13d) hình vẽ theo đề; đưa dòng QA vào REVIEW cho người dùng, khai `qa_da_bao: true` |
| `QA KHÁC GỐC (…)` | (13b–13d) bản vẽ đúng đề nhưng khác ảnh gốc: xem trang so sánh, ghi REVIEW, `qa_da_bao: true`; không vá ngưỡng, không khai vùng miễn |
| `ảnh gốc có nét chưa khai trong spec` | thêm cạnh vào `solid`/`dashed` (thường là hai nét sát nhau) |
| `ignore/skip_edge_check đang che nét có trong ảnh gốc` | đọc lại điểm/nét; chỉ che chữ/trang trí (`ignore_ly_do`) |
| `chồng hình CHƯA KHỚP ảnh gốc` (loại 11) | xem `FIG_chong.png`: đỏ = gốc có, bản vẽ thiếu; xanh = bản vẽ thừa → chỉnh tọa độ trong script `tay.py` |
| `geo_tikz check CHƯA ĐẠT` | đọc `QA/figflow/work/FIG/chk/CHECK_REPORT.md`; sửa spec, không sửa `fig/*.tex` |
| đề thiếu tiêu đề PHẦN II/III (TN, ĐS, TLN liền nhau dưới "PHẦN I") | `db.py` định nghĩa `make_id(m, section)` (loại theo số câu), `qtype_for`, `dup_info`, `role_for`, `no_solution_expected` (mẫu: 5B); hỏi người dùng có thêm tiêu đề PHẦN không (nhóm 2) |
| `main.tex còn … dòng tên tác giả` | (11d) dòng chỉ gồm tên tác giả/FB máy tự xóa; dòng còn sót (lẫn nội dung khác): `ff.py` luật `author_credit_removed` |
| còn câu Đ/S, TLN chưa có đáp án | (11d) `db.py`: `ANSWERS = {'TLN03': '…', 'DS01': 'a)Đ b)S c)Đ d)S'}` — khối dán sẵn + dòng cuối lời giải ở `QA/SCAN.md`; không chắc → `SOURCE_ISSUES` |
| `Chưa có vị trí cắt cho: [...]` | (11d) máy đã thử tìm theo cụm nét mà không chắc → khai `run.json` `manual_boxes: {"FIG006": [trang, [x0,y0,x1,y1]]}` (pt trên trang in) |
| đồ thị có lưới nền báo `NÉT LỆCH` / `THIẾU NÉT` hàng loạt | (11d) dùng `H.luoi(buoc, phu)` của `sgk_tikz`; không khai từng đường lưới, không dùng `cautruc_mien` |
| `deps_check: THIẾU gói Python` / `KIỂM THỬ: DỪNG — môi trường thiếu` | chạy đúng lệnh `pip` được in (13e: kiemthu tự gọi deps_check; trước đó thiếu sympy hiện thành 6 ca LỖI `UD1B_eq_*`, `3B`, `4_4`) |
| `không thấy \includegraphics` khi vẽ lại BBT | `redraw.py` (tên cố định, cạnh `spec.yaml` có `redraw: redraw.py`); script vẽ tay loại 11 đặt tên khác |
| `imgprint: BỎ QUA` | cài `opencv-contrib-python-headless<5 vtracer cairosvg`, kiểm `models/FSRCNN_x4.pb` |
| `kiem_hong` | máy kiểm (eqcheck / oxyz_check / pacheck) không ra kết quả: chạy riêng công cụ đó xem lỗi; không khai `bo_qua` |
| `KHONG RA PDF` / `main.pdf không có trang nào` | xelatex dừng giữa chừng, thường do thiếu tệp ảnh (tên ảnh in kèm) |
| `đạo hàm vế trái ≠ vế phải` / `thay số vào vế trái ≠` / `thế nghiệm vào vế trái ≠` | eqbien: tính lại đẳng thức đó; lỗi nguồn → mkfix / SOURCE_ISSUES; máy đọc sai → `bo_qua.yaml` |

## Lỗi hình đã gặp (G0)
| Lỗi | Ví dụ | Quy tắc |
|---|---|---|
| Chân đường cao đặt trên cạnh đáy thay vì trong mặt đáy; dấu góc vuông gõ tay ngang/đứng | 2B FIG003 | G0.5 (dựng trong mô hình 3D) |
| Điểm C (thiết diện vuông tại B) đo rời, nằm ngoài đường kính; `assert` ngưỡng vô nghĩa (< 300 px², 4 px) | 2B FIG006 | G0.4, G0.5, G16b (3) |
| Cắt ngắn nét đứt, khai miễn kiểm, vá máy kiểm để qua cửa chặn | 2B FIG005, FIG011, FIG028–030, FIG001 | G0.7 |
| Lưới → gạch một chiều, làm trơn đổi dáng, tô xám mất thứ tự đậm nhạt; miền tô sau bị vẽ dưới miền tô trước (lỗi `to_poly`, sửa 06o) | 2B FIG001, FIG003, FIG005, FIG016 | G0.2 |
| Kiểm 2D không bắt được chân đường vuông góc ngoài mặt phẳng / điểm ngoài đường kính; nét đứt trên mép miền tô bị đọc thành liền | 2B FIG003, FIG006 | G0.10 (`mohinh3d` + `g0check`, ca kiểm thử `2B_g0_*`); cautruc ngưỡng mực riêng từng nét |
| Nét gốc đậm dính mực (trông như cắt/chạm), vẽ lại nét mảnh thì hở; mũi tên đặc bị máy tưởng là chấm; nét đứt trên nền màu đậm đọc thành liền | 2B FIG003, 010, 011, 014, 025 | G0.11 (`cham.py`), G0.10 (chấm lệch mới chặn), cautruc luma |
| Đa giác tô đi vòng cung dài (so góc không có sai số làm tròn) → tô cả chỗ gốc trắng, máy cũ không bắt; nét mảnh trên nền đổi màu đọc thành đứt; chữ dính nét bị tính là đầu mút hở; chữ màu nhạt/gạch nét đứt sát chữ làm `goc_de` báo sai | 2B FIG001, 002, 004, 005 | G0.10 (THỪA MIỀN TÔ, luma nền tại chỗ, `goc_de`), G0.11 |
| Hộp gốc không song song (lệch 5–6 px) được khớp bình phương nhỏ nhất → đỉnh trôi khỏi gốc; cạnh T3T2 gốc chạm T1T2 cách đỉnh 9 px | 2B FIG004, FIG003 | G0.4 khung bám gốc (`mohinh3d._uon`), giữ gốc > 3 px |
| Điểm C (thuộc đường kính EF) bị giữ gốc NGOÀI nét EF: số đo khai C lệch tâm chấm 1,5 px + đầu F lệch nét đứt 2,6 px (gốc: C cách đường tâm EF 0,6 px) | 2B FIG006 | G0.10: giữ gốc phải trùng đặc trưng máy đo; kiểm đầu mút theo đường tâm nét (ca `2B_g0_FIG006_C_giu_sai_do`, `_F_lech_net`) |
| Máy chỉ so mô hình với số model tự khai → khai sai (chân H trên cạnh) vẫn ĐẠT; mắt model không phân biệt lệch 12 px | 2B FIG003 | G0.8 kính lúp `soi.py` (ca `2B_g0_FIG003_chan_tren_canh`) |
| Chữ A dính nét trục z bị loại khỏi nhãn (thành phần 411×378 > 45 px); 3 mẩu nét đứt bị nhận nhầm là nhãn; elip/cung đứt không có bộ nhận; khối màu bị coi là nét (xương sinh nét giả) | 2B FIG006, FIG001 | G0.12 (`kiemke.py`), `lop.tach` tách miền tô dày khỏi nét |
| Chân đường cao/dấu vuông vẽ theo giả định; nối nhầm đầu mút trong chùm nét (S–C thay A–C, cách 3 px); miền tô vẽ dưới nét đứt mà gốc che; đo lại từ đầu hình đã có script; chỉ số khớp nét cao nhưng hình xấu (bản nháp tự động) | 2B FIG003 (ảnh 938×774), FIG006 | G0.14–G0.17 (`soi_truoc.py`, cửa DẤU GÓC VUÔNG / CHÙM NÉT, `hinh_trung.py`; ca `2B_g0_FIG003anh2_*`, `2B_g0_FIG006_chum_net_SC`) |

## Lỗi hình tài liệu học, sổ tay (G22)
| Lỗi | Ví dụ (Sổ tay Hình học THCS, 2026-12) | Quy tắc |
|---|---|---|
| Hình không giống SGK: sai tỉ lệ, đoạn thẳng thay cho đường thẳng | hình bằng nhau, hình đồng dạng, định lí Thalès | G22.1, G22.2 |
| Thiếu ký hiệu nên không nổi ý: góc nội tiếp không có cung góc, tam giác đều không có vạch, tâm ngoại tiếp chỉ vẽ một đường | góc nội tiếp, tam giác đều, đường tròn ngoại tiếp / nội tiếp, tứ giác nội tiếp | G22.3 |
| Lấy hình ví dụ / chứng minh làm hình định lí nên thừa yếu tố | dấu hiệu nhận biết tiếp tuyến vẽ hai tiếp tuyến; Pythagore vẽ cả đường cao | G22.2 |
| Cung góc, dấu góc vuông quá to so với hình | tính chất tia phân giác, đường vuông góc | G22.4 |
| Hình cùng hàng lệch cao thấp vì căn theo khung bao có nhãn | 49 hàng hình, bản v13 | G22.5 |
| Ý phải hình dung mà chỉ có chữ; hình ví dụ bài tập lẫn vào phần tóm tắt | góc và các yếu tố, trục đối xứng, tiên đề Euclid | G22.6 |
| `nhancheck` báo ĐẠT nhưng không đọc nhãn nào (nhãn đặt theo tên điểm) | 60 trong 129 hình có nhãn | G18.1, G22.7 |
| Bảng xét dấu kẻ bằng `tabular`: vạch dọc cắt −∞ và các nghiệm thành ô riêng | Sổ tay Toán 10, 4 bảng xét dấu (bản v11 trở về trước) | QUY_TAC 4.3 |
| Vectơ vẽ ngược chiều so với tọa độ ghi trên hình: u = (−b; a) vẽ thành (b; −a) | Sổ tay Toán 10, vectơ chỉ phương và pháp tuyến | G22.3, G22.7 |
| Hình gốc sai: mặt phẳng cắt mặt cầu mà H nằm trên mặt cầu (IH = R) | Sổ tay Toán 10, vị trí tương đối mặt cầu và mặt phẳng | G22.3, G13 |

## Lỗi hình học phẳng (`phang`, `khoi_tron`)

| Dòng máy in / hiện tượng | Nguyên nhân | Cách làm |
|---|---|---|
| `dung.py lam` in `CÒN VIỆC` | còn hình máy chưa chắc | đọc `QA/nhap/VIEC_nn.txt` + `.png`, viết `CFG/TRA_LOI.txt`, chạy lại đúng lệnh |
| `ep …: … (lệnh ep đã bỏ)` | ép nhầm điểm, hoặc câu đề của ý khác | hình khác vẫn chạy; kiểm lại tên điểm rồi ghi `ep` mới, hoặc `OK` nếu câu đó không thuộc hình này |
| `không hiểu "…"` khi nạp TRA_LOI | sai cú pháp một mẩu; phần còn lại vẫn được nạp | viết lại đúng mẩu đó theo thẻ đầu VIEC_01.txt |
| `hai điểm cùng tên K` | đổi tên thành tên đang dùng | ghi cả hai: `_1>K, K>H`, hoặc `K>` để xóa tên cũ |
| `HÌNH CHƯA ĐÚNG TOÁN: "AF = FC" lệch …` | bước dựng sai đề, hoặc ĐỀ SAI (1.2B1 Câu 14c: I bất kỳ trên BE) | đọc lại đề từng chữ; đúng đề mà vẫn sai → giữ `kiem`, báo nhóm 2 |
| `gốc CÓ nét C-F chưa khai` | thiếu đoạn trong `net`/`dut` | thêm đoạn; không phải nét của hình → `bo_qua: {"C-F": "lý do"}` |
| `điểm tự do bị kéo xa chỗ khai` | đọc pixel của tờ ảnh thay vì số trên lưới; khai nhầm điểm | đọc lại số trên lưới `XEM_*.png` |
| `có hai giao điểm: thêm khac/gan` | đường cắt đường tròn tại hai điểm | `giao AO (O) khac A` hoặc `gan x y` |
| gốc vẽ vuông góc/tiếp tuyến lệch vài độ, sai tỉ lệ số đo | hình gốc trái đề | giữ bước dựng + `goc_sai` nêu số đo |
| đường tròn gốc là elip | ảnh Word bị kéo một chiều | không làm gì: máy tự khử giãn; KHÔNG khai `goc_sai` |
| `nét B-O khai nhưng gốc không có` | khai thừa nét; hoặc nét nối sai điểm (đường sinh nón nối vào đỉnh hộp thay vì tiếp điểm) | mở `FIGnnn_net.png`; bỏ nét, hoặc sửa bước dựng (`tiep_elip`) |
| `quan hệ "…" luôn đúng với mọi hình` | `kiem` viết điều hiển nhiên | thay bằng tính chất của ĐỀ |
| `có số đo độ dài mà hình chưa có đơn vị` | `kiem: AB = 6` nhưng `rang_buoc` không có số đo nào | đưa một số đo của đề vào `rang_buoc` |
| `biên dịch lỗi` kèm "pass the limit of … files" | gói có thư mục `QA/figflow/work` quá lớn | bản 24c trở đi đã biên dịch ở thư mục riêng |
| hình nghiêng khi gốc trái đề | máy không biết cạnh nào nằm ngang | `rang_buoc: ["BC ngang"]` |

## Lỗi mệnh đề lý thuyết (`kiem_menh_de.py`)
Máy chỉ tìm phản ví dụ; ĐẠT không phải chứng minh. `CHƯA ĐỦ` → tham số hóa bằng `cho` hoặc tính tay, không coi là đúng.

| Lỗi | Ví dụ (Sổ tay Toán 10, Toán 12, 2026-12) | Cách bắt |
|---|---|---|
| "Khi và chỉ khi" chỉ đúng một chiều | Menelaus với tỉ số không dấu: ba trung điểm có tích 1 mà không thẳng hàng | thử số cả hai chiều |
| Bỏ sót trường hợp biên | a·b > 0 ⇔ "góc nhọn": sai khi góc 0°; a·b < 0 ⇔ "góc tù": sai khi góc 180° | máy có thử 0, bằng nhau, cùng phương, góc bội 15° và mốc suy từ hằng số trong mệnh đề |
| Thiếu điều kiện để biểu thức có nghĩa | tỉ số a₁/a₂, b₁/b₂, c₁/c₂ khi mẫu bằng 0; góc với vectơ-không | `THIẾU ĐIỀU KIỆN` |
| Bảng ngầm dùng thứ tự mà câu dẫn không nói | so sánh nghiệm với α, β: phải ghi x₁ < x₂, α < β | khai đúng câu trong tài liệu, không tự thêm giả thiết |
| Thêm dấu giá trị tuyệt đối làm nới điều kiện | b² = 4√2·\|ac\| (trục hoành chia đôi tam giác cực trị): khi ac < 0 trục hoành không cắt tam giác; đúng là b² = 4√2·ac | thử số cả hai chiều, khai cả trường hợp trái dấu |
| Kết luận đơn điệu trên D khi D gồm nhiều khoảng | y′ > 0 trên D ⇒ "đồng biến trên D": sai với y = −1/x; phải ghi "trên từng khoảng của D" | khai hàm cụ thể, hai biến x1, x2 thuộc D |
| Tích có hướng bằng vectơ-không | (α) qua A, B và vuông góc (β): [n, AB] = 0 khi AB ⊥ (β); đường vuông góc với d₁, d₂ khi d₁ ∥ d₂ | (24b) `vec3`, `diem3`, `phai: "dai(tch(u,v)) > 0"` |
