# CHANGELOG — mathdb_tools

## 02a (2027-01-02)
- `tay_kiem`: nhãn đặt dời khỏi điểm cùng tên (`at ($(H)+(-0.6,0)$){$H$}`) → lấy tọa độ của điểm; trước lấy đầu nét gần nhãn nhất nên báo nhầm `QUAN_HE_SAI` (gặp khi vẽ lại THTH FIG023). Kiểm thử +1 ca `02a_tay_nhan_doi_khoi_diem`.

## 01b (2027-01-01)
Người dùng duyệt ("làm cả 3 luôn đi") sau khi rà đợt đề 8–16: 114 hình vẽ tay, 23 hình máy có khung mẫu mà không thử dựng, 53 hình dùng lý do chung "theo đúng bố cục hình gốc".
- **Siết cửa vẽ tay.** `dung.py` ghi `CFG/thu_dung.yaml` (hình có mẫu, kết quả lần dựng cuối). `loai_hinh.tay_co_mau` + `danh_gia`: hình có mẫu mà chưa thử dựng → CHẶN; đã thử thì `giu_loai_cu` phải nói bản dựng hỏng ở đâu, một lý do dùng cho nhiều hình → CHẶN. PDF so sánh: trang đầu liệt kê hình có mẫu mà vẽ tay, kèm kết quả thử + lý do. Hình đã duyệt ở gói giao: chỉ QA.
- **Kiểm toán hình vẽ tay: `tay_kiem.py` (mới).** Đọc tọa độ TikZ (calc, foreach đơn, plot, trục xiên 3D), kiểm hàm của đề, góc đường gióng, quan hệ (khoi_de tự đọc từ đề + `%[kiem: …]` trong file .tex), cạnh và nét khuất của khối lồi, hai nét gần trùng. Sai → CHẶN (`tay_cho_phep` như cũ). PDF ghi từng hình máy đã kiểm gì / chưa kiểm được.
- Đo trên 114 hình đề 8–16: 21 bảng/BBT; 93 hình còn lại, chưa khai gì máy tự kiểm được một phần ở 42 hình. Lỗi gieo: đổi hàm 23/23, đảo liền/đứt cạnh khối 166/166, lệch điểm gióng 30/35 bị bắt. Báo trên hình đã duyệt: THTH FIG023 (đáy kim tự tháp lệch hình bình hành 6,4 pt: lỗi thật, do chép tọa độ đo trên ảnh), C13HP FIG015/016 (BS, BA lệch nhau 3,1°, như gốc).
- `khoi_de.quan_he`: "M, N lần lượt là trung điểm của AB, CD" ghép đúng từng cặp (trước: N bị ghép với AB).
- **Rút gọn quy tắc.** `QUY_TAC_VE_HINH.md` V6 còn ~8 KB, là file duy nhất phải đọc trước khi vẽ; chi tiết ngưỡng, loại 6–11, G22 chuyển sang `QUY_TAC_HINH_TRA_CUU.md` (bỏ phần trùng), chỉ mở đúng mục khi cần. SKILL 4.2, VIEC_MODEL 4, README, LOI_HAY_GAP sửa theo.
- Giới hạn: hình minh họa, khối ghép, khối cong, vectơ không tọa độ: `tay_kiem` chưa kiểm được, PDF ghi rõ để nhìn kỹ. Hàm model khai trong `%[kiem: ham …]` máy không đối chiếu được với chữ của đề.

## 01a (2027-01-01)
- `mau_kho.ten_nhan` (người dùng duyệt): đọc cả nhãn có hướng `\node[left] at (A){$A$}`; trước chỉ đọc nhãn đặt tại chỗ nên hình vẽ tay của đề 8–16 không nhận ra dạng, không được đưa làm mẫu. Kiểm thử +1 ca `01a_ten_nhan`.
- Đo trên kho (đếm gần đúng, hình khối có ≥ 4 tên điểm và nét đứt): hình đề 8–16 nhận ra dạng 3/42 → 34/42, hình cũ 112/127 → 113/127; số hình bị cảnh báo nhãn xa không đổi.
- Chưa làm: `soi` (cảnh báo nhãn xa vật nó ghi) vẫn không kiểm được nhãn có hướng.

## 31c (2026-12-31)
- cỡ hình trên Moodle: rộng 250–400 px tùy cỡ tự nhiên của hình (người dùng chốt), `--rong-anh A-B` thay `--ti-le-anh`.
- rà soát `moodle_xml.py` (người dùng yêu cầu): (1) đọc thẳng LaTeX tự soạn `doc_tex` (zetafly, ex_test: `\choice`, `\choiceTF`, `\shortans`, `\True`, `\loigiai`, `\immini`, TikZ viết ngay trong đề, `\input` phần), tự nhận loại nguồn; trước phải viết script ngoài; (2) sửa sai nội dung: `\\&` trong hệ/cases mất một dấu `\`, `\\ ` ngoài công thức mất xuống dòng, chú thích `%` cuối dòng lọt vào đề, khung cột `p{…}` lọt vào ô bảng, `<` trong bảng/danh sách chưa thoát HTML; `\heva`, `\hoac` -> array; (3) thiếu hình hoặc bỏ câu: LỖI, mã thoát 1 (trước: mã 0); `--kiem` bắt khối hình rỗng và mọi lệnh LaTeX sót; (4) TLN: dấu trừ Unicode -> `-`, phân số -> `1/3`; (5) ảnh điểm (`\includegraphics`) không thu theo dpi, trần 480 px.
- Đo: 4_4 từ Word (gói `_V2` chưa duyệt hình), 1212, 1213 từ zetafly, 3B: 0 LỖI; 1848 công thức qua MathJax 3: 0 lỗi; 1212 trùng từng byte với file đã giao.

## 31b (2026-12-31)
- (31b, sau) ảnh nhúng dựng 200 dpi, hiển thị `width` = 70% cỡ ảnh 150 dpi (`--ti-le-anh`, `--dpi`) vì người dùng thấy hình trên Moodle hơi to.
- xuất Moodle XML (người dùng đưa file mẫu `Mathtype_moodle_fixed_matrix_strict_clean_no_question_labels.xml` và yêu cầu: khi họ nói, biến đề từ Word, LaTeX, PDF… thành XML đúng cú pháp đó). `moodle_xml.py` mới: gói MathDB `main.tex` (đọc bằng `doc_cau`, nên mọi nguồn đã qua onepass đều dùng được) -> `multichoice` (TN 4 phương án), `matrix` (Đúng/Sai, cột True/False, `weights-of-row` 1,0 | 0,1), `shortanswer` (TLN, số thập phân có cả `5,69` và `5.69`); tên câu Q01…, đề không nhãn "Câu N"; lời giải -> `generalfeedback` (matrix mở bằng bảng "a) Đúng …", TLN mở bằng "Đáp án: …"); công thức `\( \)` giữ nguyên, `align*` -> `aligned`, `\vec`/`\mdbv` -> `\overrightarrow`; hình TikZ / `\includegraphics` -> PNG base64 trong `<div class="media-block">`; `tabular` -> `<table class="docx-table" data-table="1">`. Lệnh LaTeX còn sót ngoài công thức, lệnh lạ trong công thức, đáp án TLN không phải số thuần -> cảnh báo (không đoán). `--kiem FILE.xml` kiểm cả file người dùng đưa (XML đọc được, `\(`/`\)`, `\left`/`\right`, ngoặc nhóm, đúng 1 fraction=100, 4 hàng matrix, bảng đáp án ở lời giải khớp weights, ảnh base64, tên câu trùng); `--selftest`: mẫu sạch + khung thẻ máy sinh trùng khung mẫu từng loại. `mau/moodle_mau.xml` = mẫu 22 câu (ảnh thay bằng ảnh 8x8). Chưa thêm ca vào kiemthu (sửa `kiemthu.py` cần người dùng duyệt, KHÓA CHUẨN).

## 31a (2026-12-31)
- kho hình làm MẪU (người dùng duyệt "làm cả ba việc"), `mau_kho.py` mới: (1) `dung.py goi_y` (onepass `--scan`) đưa hình đã duyệt gần nhất cho hình khối / vectơ còn phải vẽ: đúng dạng theo chữ của đề (hộp, lăng trụ, chóp, tứ diện, khối tròn, vectơ), dáng giống, ưu tiên có khai báo, bỏ hình đang có nhãn xa -> `CFG/mau/F.yaml|F.tex`; (2) lời người dùng từng chê (sổ lỗi) hợp với hình đang làm -> `CFG/mau/DOC_TRUOC.md`; `figflow sosanh` in `NHÃN XA` (tên đỉnh > 10 pt, tên vectơ > 9 pt so với ĐÚNG mũi tên của nó, ký hiệu góc > 9 pt so với cung), chỉ cảnh báo; (3) `kho_hinh.py bac` in hình CÙNG NHÓM trong gói và trong kho; `them` thay bản trong kho y hệt bản bị chê (trừ `sai_de`, mục có khai báo).
- Đo: 5 lời chê về nhãn ở L12_C2: bắt 4, bản đã duyệt không báo; kho 566 bản vẽ: 40 hình bị cảnh báo; bỏ chính tài liệu của hình ra: 105/143 hình khối có mẫu cùng dạng; đề 4_4 (bỏ hình của nó khỏi kho): 5/5 hình có mẫu đúng dạng. Hình phẳng không đưa mẫu (`dung.py lam` tự đọc ảnh).

## 30g (2026-12-30)
- tiết kiệm token: (1) `review_view`: bỏ khoảng trắng trong ngoặc, `\mathrm{d}x` → `dx`, `x^{2}` → `x^2`, `\(…\)` → `$…$`, khung bảng → `[bảng]`, không in nhãn câu hai lần; đo bằng bộ đếm token Claude cũ: 3B 32,1 → 27,4 nghìn, 4_4 9,9 → 9,3 nghìn; (2) `mkfix` nhận mọi dạng gọn đó, tự trả `\mathrm{d}`, `\(…\)` về file, không đặt `~` vào trong công thức; (3) SCAN chỉ in tên mục cuối. main.tex giao không đổi. kiemthu +3 ca `30g_mkfix_gon_*`.

## 30f (2026-12-30)
- sổ lỗi hình (người dùng chọn A): (1) `kho_hinh.py bac`: người dùng chê hình → lưu bản bị chê + loại lỗi + lời người dùng; `them` tự ghép bản đã duyệt, ghi `kho_hinh/so_loi/<nguồn>.yaml` kèm số hình lấy từ kho; (2) `figflow sosanh` (onepass gọi) chụp bản đang gửi vào `<tên>_hinh_da_gui.json` cạnh gói (không nằm trong zip giao), `them` nhắc hình đã đổi mà chưa ghi lý do; (3) `kho_hinh.py so_loi`: đếm lỗi theo loại (≥ 3 lần ở ≥ 2 tài liệu → xét thành quy tắc), tỉ lệ dùng lại. Nạp sẵn các cặp trước/sau của 29b, 29c lấy từ lịch sử git. kiemthu +1 hàm, +1 ca `30f_so_loi`.

## 30e (2026-12-30)
- kho hình, tra cứu: (1) vân tay DÁNG `vt` (nét lớn, cắt sát nét, 24×24 ô): ảnh cũ đổi cỡ, nén JPEG, thêm/cắt lề vẫn nhận ra; đúng đề + đúng một hình cùng dáng (hình thứ hai kém ≥ 0,1) → lắp bản đã duyệt (`cat: kho`), còn lại chỉ gợi ý; 409 mục cũ điền `vt` từ bản vẽ đã duyệt (`kho_hinh.py vt`), mục nạp mới lấy từ ảnh gốc; (2) mã đề nới `de2` (bỏ định dạng, nhãn câu, nguồn đề; giữ mọi số, tên điểm, từ), chỉ có ở mục nạp từ bản này; (3) `kho_hinh.py lap`: model đọc đề thấy số liệu giống hệt thì lắp bằng một lệnh, vẫn qua so sánh và người dùng duyệt; (4) khi có hình khớp, in `KHO: a/b hình lấy từ kho` để đo hiệu quả; đọc kho bằng CSafeLoader.
- Đo trên 34 ảnh gốc còn trong repo, giả lập thu 70%, thêm lề, bản in PDF: cũ 0/34 khớp; mới 32–33/34 tìm đúng hình. kiemthu +1 hàm, +1 ca `30e_kho_dang`.

## 30d (2026-12-30)
- Bản giao có cấu trúc (người dùng duyệt bản in 4_4, 3B): (1) `ban_giao.py` (mới, pack tự gọi): phương án → `\mdphuongan`, ý Đúng/Sai → `\mdmenhde`, dòng "Đáp án:" của câu trả lời ngắn → `\mdchigv`; đề không còn gạch chân, đáp án chỉ ở `%[answer]`; ý e)–h) → a)–d) cả đề và lời giải, ghi `%[change A#]`; thêm `%[muc_do]`; câu không chắc giữ kiểu cũ và báo lý do; đọc lại sau khi đổi, khác nội dung thì không đổi. (2) mathdb.sty 2.2: `\begin{ex}` tự đọc `%[answer]`, gạch chân mọi ý đúng ở bản giáo viên; `\mathdbhocsinh` = bản học sinh. `\choice` giữ nghĩa cũ. (3) `de_hoc_sinh.py` in được cả gói cũ và mới (trước: chặn 4_4 và 3B vì gạch chân). (4) `doc_cau`, `mathdb_index`, `mathdb_get` đọc cả hai kiểu. (5) kiemthu: +1 ca `30d_ban_giao`; ghi lại chuẩn 3B, 4_4, 23b_de_hs, 30c_doc_cau (đổi cách ghi, nội dung toán không đổi).

## 30c (2026-12-30)
- (1) `dau_goi.py` (mới): gói mang DẤU (mã băm từng câu, từng hình); `onepass` chạy đủ mà `_V2` cũ hoặc gói đã giải nén (chứa `--dir`) có chỗ sửa thẳng → DỪNG trước khi xóa, liệt kê câu/hình; `--cho-ghi-de` = cất bản sửa ở `OUT/<tên>_SUA_TAY`, dựng lại, báo chỗ nào chưa có trong bản mới. Trước: mất, không cảnh báo. Công cụ tự đổi gói thì không báo; gói cũ chưa có dấu: cất lại rồi đi tiếp; `--hinh` giữ sửa tay ở main.tex; `--dir` nằm trong `_V2` → dừng (trước: CFG bị xóa cùng gói).
- (2) `doc_cau.py` (mới): bộ đọc câu dùng chung, luật tách lấy từ `nhap_mathdb.py` của repo Soạn thảo; `mathdb_index`, `mathdb_get`, `export_records` dùng nó: hết báo nhầm `dung_sai_lech_so_y` khi nhãn ý gạch chân (đề 3B: 12 → 0), đề ghi e)–h) có mã riêng `nhan_y_e_h`, đọc mức độ `[1]`, `[Mức độ 2]` (lọc `--level 1` = `--level NB`), mục lý thuyết không còn bị đếm là câu hỏi; `records.json` có thêm `cau` (đề, phương án/ý, mức độ đã tách). Gói giao không đổi.
- (3) CI GitHub: tầng 1 và 4 sau mỗi lần push. (4) kiemthu: thêm hàm và ca `30c_dau_goi`, `30c_doc_cau` (chỉ cộng thêm).

## 30b (2026-12-30)
- `oxyz` (người dùng soi 41 hình L12_C5_2_4): (1) độ dài trục tính TRÊN GIẤY — đầu trục ló ra ngoài viền hình ≥ 18% cỡ hình, gốc kéo dài hơn thì theo gốc (máy đo đầu mũi tên trên ảnh); `truc_dai: {z: 1.5}` để kéo thêm; trục khuất tới đầu vẫn có mũi tên; tên trục nằm sát mũi tên; (2) nhãn điểm thử trước phía mà gốc đặt; (3) QA `HAI NÉT GẦN TRÙNG`: hai cạnh khác phương mà trên giấy lệch < 8° (mặt phẳng trông như đường thẳng: FIG013; MN sát SA: FIG036); (4) kiemthu +2 ca `30b_*`, đổi chuẩn 2 ca `30a_oxyz_theo_goc*` theo độ dài trục mới. (5) kho hình +43 hình người dùng duyệt (L12_C5_2_4: 41, L12_C5_1_1: FIG010, FIG019).

## 30a (2026-12-30)
- (1) `oxyz`: phép chiếu THEO GỐC — máy khớp tọa độ của đề lên ảnh gốc rồi dựng bằng chính phép chiếu đó, model không đo px, không khai thêm gì (thử trên L12_C5_2_4: dựng 41 hình có hệ trục, trong đó 30 hình trước phải để ảnh; 39 hình theo phép chiếu gốc, 2 hình gốc lệch nhiều dựng theo `huong_truc`); hình khối không có hệ trục: `goc_px` 4 đỉnh + `khuat`; tắt bằng `giu_chieu: true`; (2) `oxyz`: mặt tô lấy màu gốc, không nhầm màu nét với viền mảng tô hay viền khử răng cưa; nhãn đặt chặt như nhancheck; báo `NHÃN SAI CHỖ` khi nhãn độ dài gần cạnh khác hơn; `A_1` có nhãn `$A'$` tính là A' của đề; bớt báo nhầm nét liền/đứt; (3) `taylint` luật `DIEM_LECH_NET`: chấm điểm sát mà không trên đường (L12_C5_1_1 FIG019: H, B lệch khỏi AB); (4) `imgprint` xóa dải đen ở mép ảnh; `dung.py` đọc cỡ in từ gói đã giao; (5) kiemthu +5 ca `30a_*`.

## 29c (2026-12-29)
- kho hình: thay 3 hình đã sửa nhãn (C8B2a FIG015, C910 FIG076, FIG105); QUY_TAC_VE_HINH mục 5f: số đo góc sát đỉnh, bán kính trong khối nét đứt/mảnh, chật thì phóng to hình.

## 29b (2026-12-29)
- (1) `ngu_canh.py` (mới): số đo góc phải nằm giữa hai cạnh tạo góc, chữ bán kính phải sát bán kính; mẫu `phang` CHẶN khi sai, bắt model đọc lại đề và khai `goc … nhan` / `nhan_canh` thay cho `chu`; (2) kho hình: nạp 11 hình (4.4: 3, C3 2B: 4, C4 LT02: 2, C5 3.3: 2), sửa chỗ đặt nhãn của 17 hình; (3) kiemthu +2 ca `29b_*`.

## 29a (2026-12-29)
- (1) `dung.py` mẫu `do_thi`: hàm phân thức không còn làm máy dừng; `so_x`/`so_y`/`diem`/`giong`/`doan` nhận "pi/2", "sqrt(2)", chữ `{tai, nhan}`, không in 3,14159; (2) `mau_don.py` (mới): mẫu `truc_so`, `so_do_cay`, `ven`, `oxy` (đường tròn, elip, hypebol, đường thẳng), máy kiểm tổng xác suất, số phần tử, tọa độ so với đề; (3) gợi ý loại hình: Ven không vào biểu đồ cột, thiết diện hình chóp không vào `khoi_td`, đồ thị đỉnh–cạnh không vào `do_thi`; (4) `nhancheck`: miền tô không tính là nét, mảnh chữ gán đúng nhãn; hình lắp lại từ kho chỉ chặn nhãn đè thật; (5) kho hình: nạp 3 hình đã duyệt của 4.4 và 3B (tứ diện, hình hộp, BBT; BBT chỉ để tham khảo vì không khóa được đề); (6) kiemthu +11 ca `29a_*` (thêm ca hàm `nhancheck`).

## 28a (2026-12-28)
- `nhancheck.py`: trước đây nhiều hình báo ĐẠT dù máy không thấy chữ — `every node/.style` của hình ghi đè lệnh ẩn/hiện chữ, gói .sty đặt lề trang đẩy hình ra khỏi khung. Nay ẩn chữ ngay trong node, mặt nạ chữ = chỗ khác nhau giữa bản đủ và bản ẩn chữ, bỏ geometry khi dựng riêng; bản chữ trắng dù có nhãn thì báo lỗi chưa kiểm được; dòng lệnh không còn báo ĐẠT cho hình không có nhãn máy đọc được.

## 26b (2026-12-26)
- tái tạo đề chính xác — `so_chep.py` (mới): so bản gõ ↔ bản gốc theo thứ tự (chữ, số, tên điểm, dấu, ngoặc), bản quét đọc OCR 3 lượt, một ảnh `SOI.png` gom chỗ lệch, số mũ, hình; `pdf_nguon kiem` dùng nó cho trang quét (trước so với chuỗi rỗng), nhận nhãn "Bài N"; `kiem_de` thêm `tap` (tập nghiệm); `eqcheck` đọc `$…$` và `\begin{ex}[…]{…}`; quy tắc: đề có lỗi toán thì giữ nguyên và báo. kiemthu +3 ca `26b_*`.

## 26a (2026-12-26)
- content control cấp thân: bỏ Trang bìa Word, khối khác đọc phần trong; MathType gõ ° / ′ trên dòng được đưa lên đúng vị trí; `tab_tex` nhận ảnh bảng có `\noindent\hspace*`; kiemthu +5 ca `26a_*`.

## 25e (2026-12-25)
- bỏ quy định nhờ agent mới rà trước khi push: không tự mở agent thứ hai, chỉ khi người dùng yêu cầu; chuyển đề thì mọi model đọc `VIEC_MODEL.md` trước; gỡ mâu thuẫn "đồng bộ ngay trong lượt" ↔ "một lần cuối phiên" và "mỗi đề chạy taomau" ↔ VIEC_MODEL mục 5; chỉ sửa tài liệu thì không chạy kiemthu.
- project không giữ bản sao SKILL nữa (người dùng chọn A): chỉ giữ file trỏ về repo (`PROJECT_TRO_VE_REPO.md`); `sync_check.py` so file đó thay cho SKILL.

## 25d (2026-12-25)
- sửa theo agent rà độc lập (người dùng yêu cầu): `them` lấy bản vẽ ở `_V2`, khóa ảnh + đề ở `_V1`; không lưu bản `dung.py` cũ khi hình đã đổi đường vẽ; ảnh giữ gốc chỉ áp dụng khi đúng đề; `--bo` chịu dấu cách, tên lạ thì dừng; nhận bảng từ `tables.py`; mục rỗng không làm lỗi; bỏ chú thích cuối dòng; tra được mục nạp sau khi onepass đã nén ảnh gốc (mã bản nén khác mã lúc quét).
- gọn việc treo (người dùng 2026-12-25): SKILL mục 0 bỏ mục "việc chờ tài liệu mới" và yêu cầu tự thêm ca đầy đủ; GEO_TIKZ_AI_PLAYBOOK ghi rõ đường chính là `dung.py`.
- kho hình nhận MỌI đường vẽ khi người dùng đã duyệt rõ: hình ngoài `dung.py` (g0, sgk, tay, bảng/BBT thay trong main.tex) và TikZ sửa sau khi dựng lưu nguyên bản, gặp lại đúng ảnh + đề thì lắp bằng figplan `cat: kho` (mới); ảnh làm sạch chỉ lưu quyết định; `kho_hinh.py them --bo` loại hình chưa duyệt. TikZ kèm tệp ảnh chưa lưu được (repo công khai). Chưa rà bằng agent mới.
- VIEC_MODEL mục 4c: model làm việc tự nạp kho hình và push sau khi người dùng duyệt (người dùng đồng ý 2026-12-25).
- kho hình: thêm ca kiểm thử lưu / gặp lại / đổi đề (`25d_kho_hinh`); `kho_hinh.py them` báo số hình gộp; sửa câu mô tả nội dung kho (không lưu nguyên văn đề, nhưng khai báo và ghi chú có nhắc giả thiết) và số mục đã nạp.

## 25c (2026-12-25)
- kho hình đã duyệt `kho_hinh/` + `kho_hinh.py`: gặp lại ảnh cũ với đề giống thì lắp đúng hình đã duyệt (`dung.py goi_y`/`lam` tự tra), ảnh giống mà đề khác thì dựng lại và báo GẦN TRÙNG, ảnh na ná chỉ chỉ chỗ tham khảo; nạp sau khi người dùng duyệt (`kho_hinh.py them`). Nạp 414 hình (358 vẽ lại, 56 giữ gốc) của 8 tài liệu, thành 412 mục trong 403 tệp (356 vẽ, 56 giữ gốc; hình trùng ảnh + đề gộp một mục); chuyển lại từ Word nhận đủ 414/414.
- kiemthu.py: tắt kho hình khi kiểm thử (thư mục kho rỗng) để ca kiểm thử không phụ thuộc hình đã lưu — người dùng duyệt 2026-12-25.

## 25b (2026-12-25)
- chia ranh giới với repo ZetaFly-Soan-thao-tai-lieu (README): bỏ `\hc`, `\hangcan`, `\hanghinh` khỏi `mau/hinh_tai_lieu.sty` (trùng tên với `sotay.sty`, nạp cùng thì lỗi "already defined"), chuyển sang `hang_hinh.sty` của repo đó; mẫu `hinh_tai_lieu_example.tex` xếp hàng bằng mốc của `hv`. Công cụ không đổi.

## 25a (2026-12-25)
- máy tự viết khai báo hình phẳng, model chỉ trả lời câu ngắn — (1) `dung.py lam GOI --cfg CFG`: một lệnh chạy lại tới khi `XONG`; máy đọc nét, đường tròn, chữ của ảnh (`doc_hinh.py` + bộ chữ `doc_hinh_chu.npz`) và quan hệ trong đề (`nhap.py`) → bước dựng, tự sửa lỗi chỉ có một cách sửa, so hai chiều với mực gốc; hình còn nghi → `QA/nhap/VIEC_nn.txt/.png` (`viec_hinh.py`), model viết mỗi hình một dòng vào `CFG/TRA_LOI.txt`; dùng được cho ChatGPT/DeepSeek trên web, có chế độ `--khong_anh`; đo trên 8 tài liệu (297 hình): 80 hình máy tự xong, đúng tên hết; Sonnet ~1,2–2,3 nghìn token/hình thay cho ~7,6 nghìn (lô 6 hình) ở cách cũ; rà độc lập 12 lỗi đã sửa (câu trả lời không hiểu thì hỏi lại, không ghi đè khai tay, giữ chú thích YAML, `ep` không tắt so gốc); chưa bắt được: cung góc nhỏ sát đỉnh, dây cung rất ngắn sát đường tròn; (2) `phang.py tra <từ khóa>`: tra cú pháp khỏi đọc cả đầu file; onepass chỉ thẳng tới `dung.py lam` khi có hình phẳng chưa khai; chặn điểm chạy ra xa vô hạn; (3) VIEC_MODEL 4b viết lại theo lệnh mới; ca `25a_lam_*`.

## 24e (2026-12-24)
- mẫu `phang`: thêm `parabol` + `tren_parabol`, elip `khuat` (nửa sau đứt), vật minh họa `vat` (cây, nhà máy, cảng, kho), điểm cố định `dat` cho khung/sơ đồ chữ, màu riêng từng mũi tên/elip; người dùng duyệt thêm hàm kiểm `phang` trong `kiemthu.py` (chỉ cộng thêm); ca `24e_*`, `24c_phang_lenh_dung`.

## 24d (2026-12-24)
- `figflow.py sosanh`: gói V1 chưa nạp `mathdb` làm cột ẢNH MỚI in rỗng mà vẫn báo xong → tự nạp, có lỗi TeX hoặc thiếu trang thì CHẶN; tiêu đề ghi số câu/bài đọc từ đề; ca `24d_sosanh_mathdb`.

## 24c (2026-12-24)
- rà 414 hình của 8 tài liệu (Toán 9 đường tròn ngoại/nội tiếp, tứ giác nội tiếp, đa giác đều, trụ–nón–cầu; ôn hình tổng hợp; tối ưu hình phẳng), Sonnet vẽ, model mạnh giám sát — (1) `phang.py` (mới), mẫu `phang` + `khoi_tron` của dung.py: khai bước dựng theo đề, máy giải, nắn theo nét gốc, khử ảnh kéo giãn, lấy màu, đặt nhãn, báo nét thiếu/thừa, thử tính chất của đề; lệnh `viec`, `xem`, `to` để giao việc theo lô; (2) `goi_y` nhận hình phẳng và khối tròn (trước: nhầm sang `do_thi` hoặc ngoài mẫu); (3) `dung.py ve`: hình phẳng lỗi không dừng cả lô; ảnh so sánh dựng 600 dpi rồi thu (nét đều nhau); (4) VIEC_MODEL 4b, QUY_TAC G20 5d; ca `24c_*`; (5) agent mới rà độc lập (~50 lỗi tiêm) → chặn thêm: nét khai mà gốc không có, điểm bị kéo xa, `kiem` luôn đúng (`AB = BA`), số đo thiếu đơn vị, `goc_sai` cụt; đọc được `⊥`, `góc`, `AB.AC`, `2AB`, `6,5`; `thuoc_doan`; (6) `elip`, `noi_tiep ABCD` + `tiep_elip` (nón/trụ trong hộp), nét rất nhạt và nét đứt nhòe nhận đúng, màu cung góc theo gốc; (7) `dung.py` biên dịch hình thử ở thư mục riêng (gói lớn làm máy TeX từ chối chạy); (8) `labelsize.py` đọc cỡ chữ qua `m.log`: TeX chạy cách ly không trả tệp phụ nên trước đây nhãn đồ thị âm thầm dùng cỡ ước lượng.

## 24b (2026-12-24)
- rút từ Sổ tay công thức Toán 12 — (1) `kiem_menh_de.py`: thêm vectơ, điểm trong không gian (`vec3`, `diem3`) và tích có hướng `tch(u,v)`; lấy mẫu có cả cùng phương, đồng phẳng, vuông góc, trùng điểm, vectơ-không; khai trộn phẳng với không gian → `KHAI SAI`; loại `vec`, `diem` cũ giữ nguyên kết quả; (2) mẫu và LOI_HAY_GAP: 3 lỗi Toán 12 (dấu giá trị tuyệt đối thừa, đơn điệu trên D nhiều khoảng, tích có hướng bằng vectơ-không); +3 ca `24b_*`.

## 24a (2026-12-24)
- rút từ Sổ tay công thức Toán 10 — (1) `kiem_menh_de.py` (mới): mệnh đề ⇔, ⇒, công thức trong tài liệu lý thuyết; model chép câu trong tài liệu, máy thử số cả giá trị đặc biệt (0, bằng nhau, cùng phương, mốc suy từ hằng số), in phản ví dụ đã tính lại ở 400 chữ số hoặc chỗ thiếu điều kiện; rà độc lập tìm 18 lỗ ở bản đầu, đã viết lại lõi và đưa vào ca kiểm; mẫu `mau/menh_de_example.yaml` (bắt lại được 3 lỗi thật: Menelaus, dấu tích vô hướng, tỉ số hai đường thẳng); (2) QUY_TAC_VE_HINH 4.3: không kẻ bảng xét dấu bằng `tabular`; G22.3, G22.7: chiều vectơ theo tọa độ, phần gạch của miền nghiệm, mặt phẳng cắt mặt cầu, tính thử công thức trên hình; (3) LOI_HAY_GAP: 3 lỗi hình, mục "Lỗi mệnh đề lý thuyết"; ca `24a_menh_de_*`.

## 23b (2026-12-23)
- vướng ở đề THPT Việt Đức (PDF đề là ảnh quét) — (1) PDF so sánh hình không ra khi xelatex chạy cách ly (liên kết tắt) → chép thư mục thật; (2) `pdf_nguon.py`: đề ảnh quét (không tách được câu nào) → xuất ảnh trang + mẫu `khai_anh.yaml`, lệnh mới `khai`; chữ đề vẫn do model chép theo ảnh, máy không đối chiếu được, mỗi câu khai `bo_qua` KIEM; (3) `de_hoc_sinh.py` (mới): gói → PDF đề không lời giải, không đánh dấu đáp án, còn lộ thì chặn; (4) `kiem_de.py` (mới): đề đúng toán — model khai dữ kiện từng câu trong YAML, máy giải, kiểm dữ kiện khớp nhau, đúng một phương án, so đáp án in trong đề; ca `23b_*`.

## 23a (2026-12-23)
- rà soát quy tắc hình sau khi làm Sổ tay Hình học THCS — (1) `nhancheck`: biểu thức đọc nhãn cũ chỉ khớp tọa độ số nên hình đặt nhãn theo tên điểm (`at (A)`) bị bỏ qua mà vẫn báo ĐẠT (sổ tay: 60/129 hình không đọc được nhãn nào, 37 hình đọc thiếu); thay bằng bộ quét ngoặc `tach_node`, hình không biên dịch được / node không đọc được → `KHÔNG KIỂM ĐƯỢC`, mã thoát 1; chép mọi `.sty` của gói; chạy được khi không có ảnh gốc; (2) QUY_TAC_VE_HINH: thêm G22 (hình phẳng tài liệu học, sổ tay), G2 ghi rõ phạm vi, G18.1; (3) README bước 4 ghi thứ bậc ngoài mẫu ngược với G13 → sửa theo G13; (4) mẫu `mau/hinh_tai_lieu.sty` + `mau/hinh_tai_lieu_example.tex`; (5) LOI_HAY_GAP: mục lỗi hình tài liệu học; ca `23a_tach_node_*`.

## 22a (2026-12-22)
- rà soát bằng tiêm lỗi, người dùng chọn A — (1) cửa chặn giao gói: logcheck bắt mọi dạng tràn lề (công thức riêng dòng, `align*`, bảng) và PDF không ra; pack coi 0 trang là lỗi; logcheck / review_draft / eqcheck / oxyz_check / pacheck hỏng → chưa được giao (`kiem_hong`, mã 3); tọa độ KHÁC thành lint `oxyz_KHAC`; (2) `eqbien.py` (mới): đẳng thức có biến trong lời giải — nguyên hàm, đồng nhất thức, thế nghiệm; đổi ngẫu nhiên một chữ số: 4_4 bắt 14 → 25/60, 3B 0 → 11/50; 210 tệp mẫu báo 2 chỗ, đều là lỗi thật của nguồn; (3) dấu phẩy liệt kê `{1,2,3}` không còn bị đổi thành thập phân; (4) sửa lỗi có sẵn: `\log x` bị đọc thành ln (nay cơ số 10, đọc cả `\log _{a}`), `30^{0}` là độ, `\frac12x`, lũy thừa quá lớn làm treo; công cụ treo tự dừng (kiểm 180 s, xelatex 300 s); PDF so sánh hình hỏng → chưa được giao; gói lỗi không để lại zip; khóa `bo_qua` nhận cả `trái = phải`; agent độc lập đã rà; +27 ca `22a12_*`, chuẩn cũ không đổi.

## 18d (2026-12-18)
- hỉ tài liệu — SKILL mục 0 ghi việc chờ tài liệu mới: ca đầy đủ loại `bai_tap` và ca hình `khoi_td`/`tron_xoay` sẽ tự thêm khi chuyển đề có nội dung đó (người dùng chọn chờ tài liệu thật, không dùng ảnh tổng hợp/tệp ghép).

## 18c (2026-12-18)
- 12 ca tầng 1 `18c_*` (ca hàm `ve_so_lieu` trong kiemthu): bảng tab_tex (2 bộ bảng mẫu 3B, 4B_OnTap + bảng ô chéo sai tổng/tích lũy), biểu đồ cột hist_tikz (đúng; sai n + hở cột + vượt trục; cột hai dãy sai n), đồ thị graph_tikz (bậc 3, hữu tỉ có tiệm cận, bám gốc đúng / điểm chấm lệch đồ thị), BBT bbt_tikz (đúng / sai dấu f′). Độ phủ: graph_tikz 3% → 79%, hist_tikz 0% → 64%, tab_tex 0% → 40%, bbt_tikz → 82%. Không đổi mã công cụ.

## 18b (2026-12-18)
- à soát repo, người dùng chọn A/A — (1) onepass tự chạy `logcheck.py` sau pack (`5a. logcheck` + dòng `LOGCHECK`), lỗi bản in (ký hiệu thành ô trống, nội dung bị cắt, tràn lề > 5pt) -> mã 3 chưa được giao (trước: pack báo ok dù PDF mất ký hiệu); (2) gỡ tên tác giả trong thuộc tính 27 tệp Word mẫu, tên trong 24 dòng ghi công ở ca kiểm -> `Nguyễn Văn A` (vẫn kiểm việc xóa ghi công), số điện thoại mẫu -> `0900 000 000`; (3) kiểm thử nhanh hơn: tầng 5 dùng bộ nhớ khớp riêng trong lượt và chạy song song với tầng 3, hình nêm chỉ tinh chỉnh 3 ứng viên tốt nhất; (4) MANIFEST chỉ giữ 3 bản gần nhất (6 mục chưa có được chuyển sang CHANGELOG).

## 18a (2026-12-18)
- công thức đứng riêng một dòng là công thức hiển thị thật — `hienthi.py` (mới, `pack.py` gọi trên bản giao: `\[…\]`, cụm liền nhau `align*`; `ve_dong` đưa ngược cho eqcheck/mathdb_index); `walk.py` nhận thêm công thức khối `m:oMathPara` và đoạn căn giữa qua kiểu. SKILL mục 8.

## 16a (2026-12-16)
- SKILL mục 11 thêm câu chốt "công việc phiên này đã xong" (xóa REVIEW của tài liệu trong phiên). Không đổi mã.

## 15a (2026-12-15)
- +10 ca tầng 1 T1D1 (đề HSG 12, câu trả lời ngắn). Không đổi mã.

## 14d (2026-12-14)
- SKILL mục 11 ghi rõ — hết nhóm 2 thì xóa REVIEW_*, không ghi thêm mục "Đã sửa". Không đổi mã.

## 14c (2026-12-14)
- Người dùng duyệt lý luận xây dựng tool, cho thực hiện cải tiến (kho mẩu đã duyệt để lần chuyển đề tới).
- khoa_chuan.py (mới): so công cụ (kể cả chưa commit) với commit lúc clone (`origin/main` hoặc `--prev`); liệt kê ca kiểm thử bị XÓA/SỬA (gồm ghi lại chuẩn), khóa miễn MỚI trong so_mien.MIEN, hằng số VIẾT HOA đổi giá trị -> `CẦN NGƯỜI DÙNG DUYỆT`, mã 2. kiemthu.py in dòng `KHÓA CHUẨN` cuối cùng (biến môi trường `MATHDB_CLONE` = commit lúc clone, tùy chọn).
- so_mien.py (mới): danh mục 19 khóa miễn (bo_qua, nen_xam, fallback, nhan_cho_phep, giu_goc, ignore, …), đếm trong CFG gói; onepass in `SỔ MIỄN: N (…)` sau TÓM TẮT.
- hoiquy.py: ghi số dòng onepass in ra vào `hoiquy/<ca>/dong_in.json` (4_4: 44, 3B: 30; không tính dòng deps_check); tăng quá max(3, 10%) -> KHÁC (chặn token model đọc tăng).
- Rà thiết kế độc lập (A3-gọn) tìm 11 lỗ; đã vá: kiemthu thoát mã 2 khi còn mục chờ duyệt; sync_check `--prev A --commit B` báo CHƯA ĐỒNG BỘ nếu có mục cần duyệt mà commit thiếu `Người dùng duyệt:`; khoa_chuan bắt thêm khóa miễn BỊ BỎ, hằng số thụt lề/bị bỏ, file .py bị xóa, sửa công cụ kiểm (khoa_chuan, so_mien, kiemthu, hoiquy, kichban, taomau); so_mien thêm `skip_edge_check`, `fig_allow` (FIG_ALLOW trong spec), báo yaml lỗi thay vì bỏ qua; hoiquy đếm cả stderr, bỏ dòng `deps_check` (đổi theo môi trường). Người dùng duyệt 2 mục khóa chuẩn (sửa hoiquy.py, kiemthu.py) kèm 2 chỗ vá: bỏ đếm deps_check, SKILL ghi rõ làm bằng zip thì khóa chuẩn không chạy. Còn hở (chấp nhận, ghi lại): đổi logic kiểu `<`→`<=` hay bỏ lời gọi kiểm chỉ bắt được qua ca kiểm thử + rà thiết kế.
- sync_check: tiêu đề README phải ghi phiên bản (README đứng ở 10c từ lâu không ai bắt). SKILL mục 0: quy trình khóa chuẩn, A3-gọn, sổ miễn. RUNBOOK 5a.

## 14b (2026-12-14)
- Người dùng chốt: bỏ 4 bản sao trùng trên project (CACHE_CONVERTER_MTEF, converter/QUY_TAC_VE_HINH, converter/QUY_TAC_G0, converter/RUNBOOK), chỉ giữ bản sao SKILL. sync_check: `DOCS` (tài liệu có bản sao trên project) chỉ còn SKILL -> SYNC_STATE 1 dòng, "project trùng repo 1/1". SKILL mục 0/11/12, RUNBOOK 5a, MANIFEST sửa theo.

## 14a (2026-12-14)
- Công cụ chuyển lên repo GitHub `trananhchinh1990/ZetaFlyer-Mathtools` (nhánh `main` = bản chuẩn). SKILL mục 0/11/12, RUNBOOK 0·7 + 5a, MANIFEST: đầu phiên clone, sửa xong commit + push (một commit mỗi phiên, push < ~4 MB, không force), zip cả bộ chỉ khi người dùng yêu cầu hoặc không push được; dòng kết `Đồng bộ: commit <mã> (<phiên bản>) = project 5/5`.
- sync_check: phiên bản lấy từ tên thư mục `mathdb_tools_<ngày><chữ>` hoặc (thư mục repo) dòng đầu MANIFEST; `--prev` nhận commit/nhánh git (đọc bằng `git show`) ngoài zip/thư mục; `--commit` ghi dòng `Khớp commit` vào SYNC_STATE; thông báo "project trùng repo".

## 10e (2026-12-11)
- 10e (2026-12-11): người dùng chọn nhóm 2 (L10 B, L11 A), duyệt giữ ảnh in cho cả 372 hình, yêu cầu kiểm cách đánh số mục.
- format_fix `so_muc_tach` (mới, chạy sau merge_bold): số mục và tên mục là HAI đoạn Word riêng (đoạn số tô nền "2" + đoạn "Chia đa thức") -> `\textbf{2.~Chia đa thức}` như banner_heading. Điều kiện chặt: dòng chỉ gồm `\textbf{N}` (hoặc số trần N khi tên là cả dòng in đậm), tên ≤ 120 ký tự, chữ hoa đầu, không kết thúc . : ;, không phải nhãn Câu/Bài/Ví dụ + số. Trước: 91 số mục đứng riêng một dòng ở L10/L11/L12. Ca `10e_LT10_so_muc_tach`, `10e_LT11_so_muc_tach_doc_them`.
- run_all: bước tự tìm hình vectơ theo cụm nét tính khoảng trang [hình trước, hình sau] có cả `manual_boxes` (trước chỉ khung đã ghép -> khai khung tay cho một hình thì hình kế tiếp tự tìm sang trang 3/21, LT12 FIG007–030, FIG112, FIG144).
- tabnorm: bảng bố cục chữ|hình chứa bảng con -> `\begingroup…\endgroup` bọc tới `\end{tabular}` KHỚP ĐỘ SÂU (`_sub_depth`; trước: gắn `\endgroup` vào \end của bảng con -> 48 lỗi biên dịch khi pack, L11_LT "Dấu của các giá trị lượng giác"). Bảng không lồng: y hệt PAT.sub. Ca `10e_tabnorm_bo_cuc_long_bang_con`.
- tabnorm split_top: không tách hàng/ô TRONG công thức `\(…\)`/`\[…\]` hoặc môi trường `\begin…\end` khác tabular (hệ `\begin{array}` có `\\` trong ô bị cắt đôi hàng -> 29 lỗi biên dịch, L11_LT "Một vài giới hạn đặc biệt").
- format_fix unicode_math: thêm `∅` -> `\varnothing` (trong và ngoài công thức), chữ Hy Lạp Unicode trong công thức (`δ` -> `\delta`…), chữ Việt trần trong công thức -> `\text{…}` (`S_{đ}` -> `S_{\text{đ}}`) — trước: ô trống trong PDF (logcheck "Missing character"). Ca `10e_unicode_math_rong_hylap_chuviet` (kiemthu thêm hàm `unicode_math`).
- tabnorm (chỉ khi có preamble geometry, tức main.tex thật; đoạn kiểm thử không đổi): (a) bảng chuẩn hoá về cột c/l mà ĐO bằng xelatex rộng hơn dòng -> giữ bảng Word (cột p{} theo tỉ lệ, chữ xuống dòng trong ô); (b) bảng bố cục: ảnh rộng hơn cột chứa nó -> thêm `max width=\linewidth` (giữ `width=Npt` cho imgprint/figflow); ảnh ≥ 100pt đi liền công thức -> công thức xuống dòng; (c) bảng tabularx: cột có ô nhiều đoạn dài (tính cả công thức) cũng thành cột X, giữ `\par`. (d) bảng Word giữ lại / bảng bố cục mà công thức trong ô vẫn rộng hơn cột (Overfull khi đo) -> `\small`, rồi `\footnotesize` riêng bảng đó; (e) ảnh đứng riêng rộng hơn dòng -> `max width=\linewidth`. Chỉ đo khi đầu vào là main.tex đầy đủ (`\documentclass` + geometry). Trước: Overfull \hbox 6–347pt ở L10/L11/L12_LT. Ca `10e_tabnorm_anh_rong_hon_o`, `10e_tabnorm_cot_X_o_nhieu_doan`.
- tabnorm split_top: đếm cả `\begin{tabular}` lồng trong ô (độ sâu môi trường).
- onepass/pack trước đây chưa từng chạy tới pack cho ba file lý thuyết (dừng ở cửa duyệt hình): hai lỗi tabnorm trên chỉ lộ ra khi người dùng duyệt hình.
- Mẫu CFG lý thuyết (L10_LT): câu ghi nhớ in đậm VIẾT HOA trong ngoặc kép ("PHẢI CÙNG – TRÁI TRÁI") không phải tiêu đề khối (trước: cắt khối Dấu tam thức bậc hai làm ba; L10 từ 3 khối thành 11 khối theo chương).

## 10d (2026-12-10)
- 10d (2026-12-10): chuyển ba tài liệu lý thuyết Lý_thuyết_Toán_10/11/12 (L10_LT, L11_LT, L12_LT; 0 record, 10/10/11 khối lý thuyết).
- walk.py SYMMAP: Wingdings 2 F097 -> `\textbullet{}`; Symbol F044 Δ, F0B9 ≠, F0A5 ∞; Wingdings F0FC -> `\(\checkmark\)` (không dùng `\ensuremath`: lint math_as_text). Trước: sym_unknown 67 chặn LT10.
- mtef_conv: ma trận 1 cột có ô là PILE (hệ 4 dòng Vi-ét = ma trận 2×1, mỗi ô 2 dòng) -> trải phẳng thành một array trái; trước ra hệ RỖNG ("2 nghiệm dương/âm" LT10).
- mtef_conv: chữ TCVN3 (ABC) gõ trong \text của MathType -> Unicode (`tcvn3_text`, chỉ khi có ký tự TCVN3 đặc trưng và chưa có chữ Việt Unicode): "BiÓu thøc kh«ng ®èi xøng" -> "Biểu thức không đối xứng".
- mtef_conv: template 36 (tmSTRIKE, gạch chéo) -> `\not…`; trước bỏ gạch nên "u ⊥̸ n" thành "u ⊥ n" (SAI NGHĨA, LT12 bảng vị trí đường thẳng–mặt phẳng). Gạch ngang/khác -> `⟦EMB:strike⟧` (needs_user_check).
- mtef_conv MAP: ↦ \mapsto, ⊄ \not\subset (LT11); Ð (Eth gõ cho Đ trong y_CĐ) -> \text{Đ}; ▱ (hình bình hành, không có trong font toán) -> \text{hbh} (LT12).
- check_db: tài liệu lý thuyết (0 record) với mode fix-source không còn báo lỗi "không record nào có source_fix_applied" (sửa nguồn nằm trong khối lý thuyết, xem QA/SOURCE_FIXES.md).
- Mẫu CFG lý thuyết: tiêu đề chương in đậm VIẾT HOA không căn giữa -> lớp HEADING trong db.py (CFG11/CFG12).

## 10c (2026-12-10)
- 10c (2026-12-10): lượt rà soát thứ hai cho model cấp thấp (người dùng chọn A, mục 1–5).
- (1) g0_dan bước 1: MÁY tự ghi dòng figplan (`cau` theo câu chứa hình, `g0: khoi|phang` theo đề, `quan_he_kiem` đọc từ đề + lời giải); bỏ khuôn mẫu cũ có `cau: "Ví dụ …"`, `qa_da_bao: true` ghi sẵn và quan_he_kiem ví dụ mang tên điểm thật. Bước 5: đề nêu khối -> máy điền `khung:` affine (3 cạnh qua một đỉnh) + `diem:` (đỉnh khối + điểm đề định nghĩa) + chữ nhãn = tên điểm đo gần nhất (≤ 4 chiều cao chữ), báo điểm chưa thấy nhãn; MODEL_CAN_LAM chỉ còn việc kiểm/điền phần thiếu. Bước 6: điểm dựng theo quan hệ máy đọc mà lệch chỗ đo > max(20 px; 5% chéo) -> DỪNG `ĐIỂM ĐỀ XA GỐC` (tên sai, hoặc đề khác gốc -> báo người dùng, `qh_khac_goc`). Phát hiện khi thử: 4_4 FIG001 lời giải ghi "M là trung điểm BC" còn hình gốc vẽ M trên CD (mục nhóm 2 nếu chuyển lại đề 4_4).
- (2) khoi_de.quan_he: trung điểm, trọng tâm (tam giác/tứ diện), hình chiếu/chân đường vuông góc (lên đường thẳng: chan_dt; lên mặt phẳng: chan_mp + khai mp), thuộc cạnh/đoạn, X ⊥ (mp) / ⊥ đáy, tứ giác/đáy là hình bình hành|chữ nhật|vuông|thoi, cạnh bên song song của hộp/lăng trụ; khoi_de.khung_g0, van_ban_hinh. g0check thêm quan hệ `G trong_tam A B C`; mohinh3d/g0_spec thêm phép dựng `trong_tam`.
- (3) bao_loi.py (mới): mọi công cụ dòng lệnh (59 file) cài hook — lỗi chưa bắt -> `LỖI <công cụ>: <loại>: <nội dung> (tại file:dòng)` + `MODEL_CAN_LAM` theo loại (thiếu file, thư mục thay file, ảnh không đọc được, YAML, thiếu gói, thiếu khóa; khác -> báo người dùng), traceback đủ vào $TMPDIR/mathdb_loi_<công cụ>.txt, mã 1 (MATHDB_TRACEBACK=1 = như cũ). Trước: 14/20 công cụ thử với đường dẫn sai ra traceback. onepass lấy MODEL_CAN_LAM của công cụ con khi có.
- (4) except im lặng ở cửa chặn -> QA "CHƯA KIỂM ĐƯỢC": figflow net_goc (G15), khong_che (G14), goc_co_mau (MAU_GOC) qua `chua_kiem` (ghi vào state khi cài hình); oxyz khop_hinh_dang, so_net khi không đọc được ảnh gốc; review_draft báo khi db.py lỗi (trước: REVIEW thiếu nhóm 2/đáp án mà không ai biết).
- (5) kichban.py = tầng 5 kiemthu: chạy ca 4_4 như model yếu (scan -> chưa điền -> g0_dan bước 1 -> để ảnh thiếu da_thu -> chờ người dùng -> duyet có/không --nguoi-dung -> --hinh), kiểm mã thoát từng bước, không traceback, LỆNH TIẾP không chứa duyet, khuôn mẫu không ghi sẵn qa_da_bao, dung.yaml oxyz đủ 8 đỉnh. Thử trên bản 10b: bắt được lỗi bước g0_dan. ~1,5 phút.
- Sửa lỗi của 10b: `gon_tailieu.bo_lich_su` gộp cả thụt lề đầu dòng -> mọi mục danh sách con trong 6 tài liệu quy tắc thành một dấu cách (mất cấp con khi hiển thị, chữ không mất). 10c giữ thụt lề; 336 dòng được trả lại thụt lề theo bản 10a (đối chiếu 505 dòng có thụt lề: 0 lệch); `sua` nay ổn định (chạy lại không đổi). Ca `10c_gon_tailieu_giu_thut_le`.
- kiemthu: +7 ca tầng 1 `10c_*` (quan_he ×4, bao_loi ×2, gon_tailieu ×1), tầng 5 8 mục; không ca cũ nào đổi. 408/408, 76/76, 2/2, 2/2, 8/8.

## 10b (2026-12-10)
- 10b (2026-12-10): mục 14–15 của lượt rà soát cho model cấp thấp (người dùng: "ok, hãy tiếp tục").
- VIEC_MODEL: bảng mã thoát 0/1/2/3; mục 4 Hình gói 22 đường vẽ thành bảng 5 việc (1 `cat: dung` · 2 bảng/BBT/biểu đồ · 3 `lenh` g0_dan · 4 ảnh chụp/tranh → loại 10 · 5 `cat: tay`) + lối thoát cuối `fallback` + `da_thu`. dung.goi_y ghi số việc vào dòng goi_y ("việc 3 — NGOÀI MẪU…"); figflow CHỜ VẼ trỏ lệnh cụ thể (g0_dan / `cat: tay`) thay cho "QUY_TAC mục 0, đổi sang 6/11/sgk".
- gon_tailieu.py (mới): `kiem` / `sua` / `selftest` — bỏ dấu lịch sử ("người dùng chốt 2026-…", "(chọn A)") khỏi 6 tài liệu quy tắc + VIEC_MODEL, tách dòng dài (> 300 ký tự) ở ranh giới câu ngoài ngoặc/`…`/**…** thành gạch đầu dòng con; bảng, khối ``` không đụng. Đã chạy: 27 dấu lịch sử → 0; dòng dài nhất QUY_TAC_VE_HINH 4411 → 640 ký tự, RUNBOOK 2002 → 644, SKILL 2262 → 857, QUY_TAC_G0 1667 → 414; nội dung chữ giữ nguyên (so sau khi bỏ khoảng trắng/gạch đầu dòng: giống hệt, chỉ khác phần lịch sử). Còn 25 dòng > 300 ký tự không có chỗ tách ngoài ngoặc — để vậy. sync_check in dòng `gon_tailieu: N dấu lịch sử, M dòng dài`.
- kiemthu: +2 ca tầng 1 `10b_gon_tailieu_*`; ghi chuẩn lại có chủ ý 4 ca `dung_goi_y_*` (tiền tố "việc N —"). 401/401, 76/76, 2/2, 2/2.

## 10a (2026-12-10)
- 10a (2026-12-10): RÀ SOÁT CHO MODEL CẤP THẤP (người dùng chọn A; mục 16 chọn C: oxyz giữ dựng đúng tọa độ + QA). Mô phỏng model yếu chạy trọn ca 4_4 trên 09b: mã 0 "XONG" dù còn lỗi -> vá:
- Cửa duyệt hình: onepass mã 2 in `LỆNH TIẾP: (không có — DỪNG…)`, lệnh duyệt sang `LỆNH_NGƯỜI_DÙNG:`; `figflow duyet` bắt buộc `--nguoi-dung "<lời>"` (ghi `_nguoi_dung` vào checklist). Trước: LỆNH TIẾP = `figflow duyet …` -> model yếu tự duyệt.
- Mã thoát thống nhất: 0 xong · 1 sửa CFG · 2 chờ người dùng · 3 gói đã đóng nhưng còn lint/phương án KHÁC (onepass.ma_thoat đọc dòng `CON_VIEC:` của review_draft). g0_dan: mã "chờ model" 2 -> 1. TÓM TẮT thêm số phương án KHÁC và hình ĐỂ ẢNH.
- Để ảnh (11 fallback imgprint, hình có yếu tố toán) phải khai `da_thu` (figflow.thieu_da_thu, gate CHẶN); hình để ảnh = mục CHỜ NGƯỜI DÙNG tới khi `nguoi_dung_giu_anh`. Hình đã duyệt ở gói giao miễn.
- oxyz: `kiem_khoi` CHẶN khi đề nêu hình hộp/lập phương/lăng trụ/chóp/tứ diện mà dung.yaml thiếu đỉnh/cạnh (`bo_khoi: "lý do"` miễn; hình đã giao -> QA); `to_mau`: gốc có màu -> nét liền/đứt + chấm theo màu gốc máy đo (`mau:` khai tay / `khong`).
- khoi_de.py (mới): đọc tọa độ của đề (bỏ bộ có ẩn chữ), tên khối, suy đỉnh hộp/lăng trụ (sympy), khung dung.yaml oxyz điền sẵn; dung.goi_y dùng khung này (4_4 FIG004: 8 đỉnh + 12 cạnh, model không chép tay).
- goi_y hình ngoài mẫu: một đường duy nhất, figplan có dòng `lenh: python3 tools/g0_dan.py …` (trước: "sgk + g0_dan hoặc loại 6").
- Báo nhầm: pacheck bỏ câu lời giải rỗng (chỉ tiêu đề "Lời~giải"), khớp bộ tọa độ với hệ {a=…, b=…, c=…} (4_4: 3/3 KHÁC nhầm -> 0); onepass --scan không giao việc OXYZ_CHECK khi "0 KHÁC"; dot_ambiguous khai bo_qua được; lời nhắn lint "báo nhầm -> bo_qua.yaml" (trước "ghi vào REVIEW" -> lint không bao giờ về 0); --scan một dòng MODEL_CAN_LAM, mã 1 khi còn việc; MODEL_CAN_LAM theo đúng dòng lỗi figflow (hint_for).
- Độ bền: cfg_yaml.py (mới) — YAML CFG sai -> `LỖI CÚ PHÁP YAML: file dòng N cột M` + dòng quanh đó (figflow, dung, onepass, pacheck, eqcheck, oxyz_check, g0_dan); chú thích đầu figplan không còn chữ `cat: null` (tìm-thay làm hỏng file); onepass: thiếu db.py, tab_tex không sinh spec, `--hinh` chưa có V2 -> dừng có MODEL_CAN_LAM (trước: traceback); dung.so_sanh tìm mathdb.sty (lệnh `dung.py ve V1` trong VIEC_MODEL chết vì gói V1 không có sty); gate: dòng tổng "N mục CHẶN" không còn bị đếm là CHẶN của model.
- hoiquy nhận mã 2/3 khi zip đã đóng. kiemthu: +14 ca tầng 1 `10a_*`; kiemthu run_dung thay đường dẫn tạm trong figplan; ghi chuẩn lại có chủ ý 4 ca tầng 2 `dung_goi_y_*` (chú thích figplan, dòng goi_y/lenh). 399/399, 76/76, 2/2, 2/2.
- Tài liệu: VIEC_MODEL (mã thoát, LỆNH_NGƯỜI_DÙNG, lenh, khung oxyz điền sẵn, da_thu, bo_qua cho lint, lỗi YAML), SKILL mục 1 bước 4, RUNBOOK (duyet --nguoi-dung, 2·0 oxyz), QUY_TAC_VE_HINH (bước 3/6, bảng loại 11), README. Chưa làm (để phiên sau theo lựa chọn A): mục 14–15 (gộp 22 đường vẽ thành bảng ≤ 5 kết quả, rút gọn dòng dài/dấu lịch sử trong tài liệu quy tắc).

## 09b (2026-12-09)
- 09b (2026-12-09): người dùng chốt "các hình phức tạp như này nên giữ lại ảnh gốc" (tranh màu thuyền–biển, tam giác ABC, góc 60°/50°, 200 m). QUY_TAC G1b: tranh minh họa PHỨC TẠP có màu mà lớp toán đọc rõ trên gốc → GIỮ ẢNH GỐC (`{cat: 10, giu_goc: "lý do"}`), không vẽ lại; vẽ lại 7/8/9 chỉ khi lớp toán mờ/thiếu, gốc sai đề hoặc người dùng yêu cầu. figflow loại 10 nhận `giu_goc` (trước chỉ `khong_yeu_to_toan`); dung.goi_y gợi ý `giu_goc`; pdf_nguon: hình là ảnh nhúng -> `anh_goc: true`, cắt đúng khung ảnh, dpi gốc (≤ 1200; trước: 300 dpi cắt lại từ trang, mất nửa độ phân giải). Gói L10_HK1_10DE: 6 tranh thay bằng ảnh gốc 1536–1774 px (433–501 dpi khi in). kiemthu: ghi chuẩn lại có chủ ý `dung_goi_y_anh_chup` (dòng goi_y thêm `giu_goc`).

## 09a (2026-12-09)
- 09a (2026-12-09): NGUỒN CHỈ CÓ PDF (người dùng giao: "cập nhật mathtool để chuyển cả file pdf sang latex khi không có docx"). `pdf_nguon.py` (mới): `quet` (khối ĐỀ SỐ/PHẦN/Câu/Lời giải, bảng đáp án đọc theo từ — ô TLN có dấu phẩy lệch dòng, phần ĐỀ trùng -> câu hỏi người dùng, nhãn câu lặp, ảnh từng câu 200 dpi, khung nguon.txt, hình: cụm nét vector/ảnh nhúng + nhãn sát hình, bỏ gạch phân số/khung tiêu đề/ô "Chọn đáp án"/dòng chấm/chân trang, nét gạch sọc bị clip không tính khung, cụm kẻ ngang–dọc có chữ = `bang: true`), `v1` (nguon.txt -> V1 định dạng walk.py: "PHẦN~I.", phương án gạch chân đáp án, DS kiểm kết luận ↔ ans, TLN "Đáp án:", hình FIGnnn 300 dpi + QA/fig_crops.json), `kiem` (so từng câu phần đề nguồn ↔ bản dựng theo chữ số, phẩy thập phân, dấu −, ký hiệu; loại chữ trong khung hình, glyph (cid:), mũi tên vectơ, nhãn Câu, ô KQ in sẵn; khai `"KIEM TN03"` trong bo_qua.yaml), `selftest`. onepass: tham số nguồn .pdf -> pdf_nguon thay run_all (thư mục quét `OUT/_pdf_<tên>/` dùng chung các khối). dung.kich_thuoc nhận nguồn không phải docx (cỡ in từ fig_crops). Thử trên PDF 10 đề Toán 10 (117 trang): 10 khối, đáp án lời giải ↔ bảng đáp án 0 lệch (178 câu đọc từ lời giải, 181 nhãn ở bảng); đề 01 chạy hết onepass -> check_db ĐẠT, pacheck 11/11, PDF_KIEM 21 câu chỉ lệch đúng chỗ sửa B1. Nhận thêm: hình dẹt (trục số, điểm trên đường thẳng, đoạn thẳng có nhãn), nhãn hình chỉ lấy chữ đứng riêng (không kề từ khác trên dòng), bảng xét trước hình dẹt, nhãn "( Câu 4." có ngoặc hệ đứng trước, phẩy thập phân trong công thức -> `{,}`. Chạy kiem trên 10 đề Sonnet đã giao: bắt được 1 lỗi chép thật (D02 TN09 phương án C: nguồn $a^2\sqrt2$, bản giao $a\sqrt2$ — đã sửa gói); các dòng lệch còn lại xem ảnh đều là máy đọc lệch (chỉ số/mũi tên/nhãn hình hai cột) -> kiem là công cụ KHOANH VÙNG, mỗi dòng phải mở ảnh. kiemthu: +1 ca tầng 1 `09a_pdf_nguon`.

## 03b (2026-12-03)
- 03b (2026-12-03): RÀ SOÁT NGUYÊN TẮC (người dùng chọn A). Mã: `khoi_dd`/`nem` tô mặt, thiết diện, tấm phẳng bằng MÀU ĐO TRÊN GỐC (`khoi_dd._mau_to`; gốc xám -> `mdb xam`/`mdb xam2`/`black!8`) thay vì luôn xám; `scene_icons` mặc định GIỮ MÀU, icon lấy màu chủ đạo của vật trên gốc (`mau_vat`, trừ màu nền; figflow truyền `--anh`; spec `mau:` thắng; `--in-xam` = bản đen trắng cũ); phép kiểm bị bỏ qua lặng lẽ nay in QA `CHƯA KIỂM ĐƯỢC` (g0check GIỮ GỐC/NÉT AB/khung gốc, figflow vùng nhãn kiểm kê). Tài liệu: bỏ quy tắc đen trắng và "vẽ như gốc" còn sót (SKILL 4.2; QUY_TAC_VE_HINH G3, G13 sgk, G19, G20 5b, 4.5, R5, G21; QUY_TAC_G0 mục 1–4, 8, 10–16 viết lại đúng CHẶN/QA KHÁC GỐC của mã, bỏ đoạn đầu "nay chỉ là QA"), "4 tầng" kiểm thử, MANIFEST thêm QUY_TAC_G0. kiemthu: ghi chuẩn lại có chủ ý 4 ca (người dùng duyệt PDF trước/sau): dung_khoi_dd_FIG003, _FIG011, _tu_dat_FIG011, dung_khoi_dd_nem_FIG006 (thiết diện/mặt tô màu như gốc); +2 ca tầng 1 `03b_mau_vat_do`, `03b_mau_vat_xam` (màu vật icon / khoi_dd).

## 03a (2026-12-03)
- 03a (2026-12-03): HIỆU SUẤT, không đổi kết quả hình/chữ nào. `bo_dem.py` (mới): cache BỀN ngoài gói (`$MATHDB_CACHE/khop/`) cho phép khớp `oxyz.so_net`, `nem.khop`, `khoi_dd.khop`, khóa = mã băm ảnh + mô hình + mã nguồn hàm (trước: cache so_net nằm trong V2 nên onepass xóa mỗi lượt; nêm/khối không có cache) — hình không đổi: 25–60 s -> ~1 s từ lượt thứ hai. `kiemthu.py --jobs N` (mặc định số lõi) chạy tầng 1, 2 song song, ca nặng trước; kiemthu tắt cache khớp (`MATHDB_KHOP_DEM=0`, `--dem` bật). `sync_check.py` in lệnh `project_write … local_path=…` (không dán nội dung). Tài liệu: bỏ thẻ phiên bản trong 5 tài liệu quy tắc, ghi chú đầu RUNBOOK gộp vào mục 2·0a/2a/3/5, bảng "Lỗi đã gặp" của QUY_TAC_VE_HINH chuyển sang `LOI_HAY_GAP.md`, README cập nhật.
  Đo (máy 2 lõi): kiemthu tầng 1+2 327 s tuần tự -> song song (xem dòng kiểm thử của phiên); ca dung chạy lại với cache 110 s -> 23 s, 25/25 khớp chuẩn.

## 25f (2026-11-26)
- 25f (2026-11-26): người dùng: "hình nào gốc khác đề đều phải báo lên PDF, ghi rõ lý do: hình gốc sai toán, …" (25e mới làm cho hình `dung`).
  gocsai.py (mới): `ly_do(qa, khai)` gom lý do cho MỌI đường vẽ — khai tay `goc_sai` (dung.yaml hoặc dòng figplan, thắng) hoặc dòng QA máy nói gốc sai đề, mỗi dòng có nhãn loại lỗi: sai toán (nét thấy/khuất), sai tọa độ đề, sai dữ kiện đề, sai hướng cạnh, sai vị trí/hình dạng, trục/hướng mâu thuẫn, "có thể sai toán (máy nghi)"; không tính KHÁC GỐC (bản vẽ lệch pixel) và HƯỚNG NHÌN KHÁC GỐC.
  figflow sosanh: đọc QA của mọi hình (state.json + QA/dung/ket_qua.yaml); khung đỏ liệt kê từng lý do; TRANG ĐẦU PDF liệt kê mọi hình gốc sai + lý do; in dòng `sosanh: N hình GỐC VẼ KHÔNG ĐÚNG …`.
  dung.goc_sai chỉ còn chép lý do khai tay. kiemthu: +3 ca hàm `25f_gocsai_*`; ghi chuẩn lại có chủ ý `25e_goc_sai_tu_qa`.

## 25e (2026-11-26)
- 25e (2026-11-26): người dùng: "lần tới khi gửi PDF so sánh hình nhớ ghi chú lên file để tôi đọc ngay: hình gốc vẽ không đúng, nên vẽ theo nội dung toán".
  dung.py: `goc_sai(v, qa)` -> ket_qua.yaml thêm `goc_sai: lý do` (khai tay `goc_sai: "…"` trong dung.yaml thắng; không khai mà QA có "HÌNH DẠNG khác gốc" thì máy lấy 3 mục lệch đầu).
  figflow.py sosanh: trang của hình có `goc_sai` in khung đỏ "HÌNH GỐC VẼ KHÔNG ĐÚNG, NÊN VẼ THEO NỘI DUNG TOÁN." + Lý do, ngay dưới tiêu đề.
  kiemthu: tầng 1 +3 ca hàm `25e_goc_sai_*`.

## 25d (2026-11-26)
- 25d (2026-11-26): người dùng: FIG002 hướng đường thẳng ABC không giống gốc; muốn công cụ so "hình dạng" (cùng phương, cùng hướng, tương quan hình học, liền/đứt hợp lý) chứ không chồng khít; duyệt phương án B "nhưng không được làm sai logic toán học trong hình vẽ".
  hinhdang.py (mới): mô tả gốc (goc_px, dò nét liền/đứt dọc đoạn, viền tròn Hough), chi_phi (hướng mọi cặp điểm — cặp trên cùng nét ×3, đảo trái/phải–trên/dưới, trong/trên/ngoài viền, hướng trục), chuỗi nét.
  oxyz.py: `khop_hinh_dang` dò tham số phép chiếu song song (trục xiên ±30°, co 0,3–0,8; khung len/phai: ti_le, goc_sau) theo chi_phi; `bao_cao_hinh_dang` -> QA mục còn lệch (gốc khác đề) + so liền/đứt; đầu trục kéo ra ngoài viền cầu; xích đạo ảnh thật khi lòi ≤ 3%; `huong_truc` nhận số độ; `giu_chieu: true`.
  kiemthu: tầng 1 +1 ca hàm `25d_hinhdang_chi_phi`; tầng 2 ghi chuẩn lại có chủ ý `dung_oxyz_cau_FIG002/FIG007`, `oxyz_cau` (đầu trục ra ngoài viền cầu).(goc_px).

## 25c (2026-11-26)
- 25c (2026-11-26): người dùng duyệt 25b: FIG002 B, C sát elip; FIG007 M, N khó nhìn, "quay theo hình gốc — quy định này đã có trong tool" (12f), "tiếp điểm phải nằm trên đường tròn — có vẽ 3D không?". Nguyên nhân: 25b đổi hình cầu sang chiếu VUÔNG GÓC và bỏ `huong_truc` -> phá quy tắc phương hướng như gốc; nhìn từ trên thì tiếp điểm rơi vào trong đĩa (quy ước SGK: nằm đáy viền).
  oxyz.py: hình cầu mặc định CHIẾU XIÊN (huong_truc như mọi hình oxyz); `mat_truoc`: viền cầu = đường tròn lớn trong mặt phẳng đứng (ảnh tròn thật), nửa trước thấy/nửa sau khuất (`cau_che` mới: trong quả cầu, hoặc sau mặt phẳng đứng và ảnh trong viền); xích đạo vẽ elip trục ngang tiếp xúc viền (quy ước SGK; giữ ảnh thật nếu có điểm khai nằm trên nó); khung `chieu: {len, phai, ti_le, goc_sau}` cho hình không trục. Chiếu vuông góc còn là tùy chọn `chieu: {kieu: vuong_goc}` với khớp hướng theo gốc (`goc_px` hướng + tỉ lệ cạnh, `huong_truc`, `tren_vien`, x dài ½ y, không xoay ảnh).
  kiemthu: ghi chuẩn lại có chủ ý `oxyz_cau` (tầng 1), `dung_oxyz_cau_FIG002/FIG007`, `dung_oxyz_giao_khong_cat_FIG002` (tầng 2).

## 25b (2026-11-26)
- 25b (2026-11-26): sau L12_C5_3_3 (FIG002, FIG007 vẽ tay sai quan hệ/nét khuất qua nhiều lượt; đề xuất "chép kỹ hơn" của Sonnet là ngõ cụt cũ), người dùng chọn A: máy dựng hình cầu theo đề.
  oxyz.py: mặt cầu CHE NÉT (`cau_che`: điểm trong cầu hoặc tia nhìn cắt cầu -> đứt; trục kéo ra ngoài cầu); hình có `cau` mặc định CHIẾU VUÔNG GÓC (`chieu_vg`, khóa `chieu: {kieu, len, truoc, phuong_vi, do_cao}`; viền cầu tròn); điểm `giao_cau` (giao đường–cầu, thu_tu 1|2, `huong` hoặc điểm thứ hai; không cắt -> CHẶN; tự chấm, `khong_cham`); `cau.cat_mp` (đường tròn giao cầu–mp, nửa trước liền/sau đứt; `xich_dao: khong` vẫn vẽ được); `mat: [{dinh, vien: true}]` (viền mặt phẳng qua kiểm che); `so()` hiểu nhân ngầm `3\sqrt{6}`, `2\pi`.
  dung.py: đặt nhãn cùng ngưỡng nhancheck (hở ≥ 0,32 cỡ chữ; trước 1 pt -> máy tự đặt rồi tự chặn), thêm khoảng cách 4/5,5/11 pt và 16 hướng lệch khi 8 hướng chuẩn hết chỗ, chữ rộng (M, W, N…) ước lượng rộng hơn; `kich_thuoc` lấy cỡ in từ `QA/fig_crops.json` cho hình cắt từ PDF in (vector, không có ảnh trong docx).
  loai_hinh.py: `tay` vào CU_KHI_CO_MAU — gate CHẶN vẽ tay khi đề có Oxyz + ≥ 2 bộ tọa độ số (`oxyz_de`), miễn `giu_loai_cu`.
  tabnorm.py: khung 1 ô chứa bảng con (L12_C5_3_3 "Phương pháp") — tìm \end{tabular} khớp theo độ sâu, tách hàng chỉ ở tầng ngoài (trước: cắt nát bảng con, 111 lỗi biên dịch).
  dung.py/oxyz: bộ đặt nhãn chặt (`Ve.chat`) chỉ bật cho hình có mặt cầu — mẫu cũ và oxyz không cầu giữ nguyên kết quả.
  kiemthu: +3 ca tầng 2 `dung_oxyz_cau_FIG002`, `dung_oxyz_cau_FIG007`, `dung_oxyz_giao_khong_cat_FIG002`; tầng 1 +12 ca `3_3_*` (taomau tudong) + ca hàm `25b_tabnorm_khung_bang_con`; ghi chuẩn lại có chủ ý `oxyz_cau` (viền cầu tròn, trục ra ngoài cầu, I–N trong cầu đứt).

## 25a (2026-11-25)
- 25a (2026-11-25): sau L12_C5_3_1 (3/5 hình mặt cầu phải vẽ tay), người dùng duyệt thêm MẶT CẦU vào mẫu `oxyz` — khóa `cau: [{tam, r, xich_dao: xy|yz|xz|khong}]`: viền (ảnh đường tròn lớn ⟂ hướng nhìn, nét liền) + đường tròn lớn (nửa phía người nhìn liền, nửa sau đứt), khung hình tính cả viền cầu; điểm trên cầu khai `diem` + `cham`. kiemthu: +1 ca hàm `oxyz_cau`, các ca cũ không đổi.

## 24f (2026-11-25)
- 24f (2026-11-25): người dùng chỉ ra lỗi logic của `so_net` 24e (coi hình gốc là đúng, chặn bản đúng đề và gợi ý chép nét sai của gốc) → so theo THỨ BẬC đúng đề > gốc: từ phép chiếu đã khớp máy lấy HƯỚNG NHÌN CỦA GỐC (phương chiếu, người nhìn phía z > 0), tính nét khuất THEO ĐỀ ở hướng đó và ở hướng của bản dựng (nhiễu ±3°, lấy kết luận chung — hướng SGK dy = dz làm tia rơi đúng mép mặt, lỗi 24b), rồi từng đoạn: gốc khác đề → QA "GỐC KHÁC ĐỀ", giữ bản đúng đề; gốc đúng đề, hướng nhìn bản dựng cho cùng kết luận mà bản dựng khác → CHẶN "BẢN DỰNG SAI NÉT KHUẤT"; hướng nhìn khác cho kết luận khác → QA "HƯỚNG NHÌN KHÁC GỐC"; không có `khoi` → QA. Thử trên 2_4: cfg đã duyệt 0 báo; bi_che 24b + bỏ `khuat` → CHẶN FIG018 AB/AC', FIG028 DA, FIG033 AB; gốc giả vẽ DA liền (FIG028) → chỉ QA GỐC KHÁC ĐỀ; FIG018 đổi `huong_truc` → chỉ QA HƯỚNG NHÌN KHÁC. kiemthu ĐẠT, không ghi lại chuẩn.

## 24e (2026-11-25)
- 24e (2026-11-25): rà soát sau L12_C5_2_4, người dùng duyệt 4 điểm — (1) hình `cat: dung` qua `nhancheck` (bước `nhan` bắt buộc ở gate; trước đây chỉ `dung → install`, nên nhãn A(0;0;0) bị nét đè ở FIG024 lọt); khóa nhãn oxyz `nen: true` = nền trắng hở 2,5 pt (chỗ chật như gốc); (2) `oxyz.so_net`: khớp PHÉP CHIẾU SONG SONG bất kỳ (2×3 + tịnh tiến) từ tọa độ 3D lên ảnh gốc (tìm toàn cục hướng trục/tỉ lệ/tịnh tiến bằng tương quan FFT, tinh chỉnh Powell thô→mịn, chi phí hai chiều + chặn suy biến; kết quả lưu `QA/dung/F_net.json`), đo từng đoạn liền/đứt trên gốc (dung sai ngang ±1 px, dọc chặt), khác bản dựng -> CHẶN (gợi ý `khuat:`/`thay:` mới; miễn: `net_cho_phep`), khớp vừa -> QA, khớp kém -> QA; ảnh soát `QA/dung/F_net.png`; (3) `oxyz.ky_hieu_de`: trên gốc đã khớp, "mực lạ" (không thuộc nét/chấm nào) có dáng ô vuông hai chân thẳng trong góc vuông theo tọa độ -> thiếu `goc_vuong` CHẶN; cụm chữ giữa đoạn, xa mọi điểm -> thiếu `nhan_canh` CHẶN (chữ gợi ý lấy từ ĐỀ "OA = a"); miễn: `bo_ky_hieu`; thử trên 2_4: bỏ hết `khuat/goc_vuong/nhan_canh` khỏi cfg -> máy tự bắt đúng góc vuông ACD (FIG001, 044) và a, 2a, 2a (FIG029); cfg đã duyệt -> 0 báo; với logic nét khuất cũ (24b) -> bắt FIG018 AB, FIG028 DA, FIG033 AB; (4) sửa lỗi cũ: `oxyz.ve` nhận CẢ bảng đề từ dung.cmd_ve nên `doi_chieu_de` (tọa độ khai ≠ đề) chưa từng chạy; (5) pacheck: khóa `bo_qua.yaml` không khớp câu nào -> CẢNH BÁO (trước im lặng), khóa thừa (câu đã khớp) -> báo. kiemthu: không ghi lại chuẩn nào (ĐẠT nguyên).

## 24d (2026-11-25)
- 24d (2026-11-25): người dùng yêu cầu chấm điểm hình `oxyz` to như hình gốc (L12_C5_2_4) — `cham` bán kính 0,6 pt → 1,6 pt, khai riêng `co_cham:`. kiemthu: `--cap-nhat oxyz_tu_dien_khuat` CÓ CHỦ Ý (chỉ đổi bán kính chấm), người dùng duyệt 2026-11-25.

## 24c (2026-11-24)
- 24c (2026-11-24): sau C5 Bài 02 Dạng 04 (L12_C5_2_4), vá mẫu `oxyz` theo 8 hình người dùng chỉ ra — (1) `bi_che` dùng cận mở (`u,w ≥ 0`, `u+w ≤ 1`): tia nhìn rơi ĐÚNG đường chéo chia mặt vuông (hướng trục SGK x dưới-trái, ti_le_x 0,5 cho d_y = d_z) bị bỏ sót → cạnh đáy ở đỉnh khuất vẽ liền (FIG018 AB, FIG028 DA/DC, FIG033 AB/AD); số mẫu chia đoạn 24 → 48; (2) trục Ox/Oy/Oz KHÔNG vẽ đè đoạn trùng một cạnh của hình (`phu_canh`): hai nét đứt lệch pha chồng nhau trông thành nét liền (FIG039 SA, AD); (3) khóa mới `goc_vuong: [[P, Đỉnh, Q]]` (ký hiệu góc vuông, CHẶN khi tọa độ không vuông), `nhan_canh: {A-B: "$a$"}` (nhãn độ dài giữa đoạn), `nhan: {A: {chu, vi_tri}}` (chọn hướng đặt nhãn) — trước đây không khai được nên hình thiếu dấu góc vuông/độ dài so với gốc (FIG001, 024, 029, 044). kiemthu: cập nhật chuẩn `oxyz_tu_dien_khuat` (đoạn khuất của trục dừng đúng tại đỉnh: 0,245 vs A 0,247; trước 0,264) — người dùng duyệt sửa hình 2026-11-24.

## 24b (2026-11-24)
- 24b (2026-11-24): rà soát tối ưu dung lượng + cho model cấp thấp, không đổi đầu ra chuyển đổi/vẽ hình — (1) sửa lỗi đóng gói 24a: thiếu `kiemthu/khung/46bb0e60be74b87f.zip` (12 ca `2_3_*` LỖI); khung TÁI DỰNG từ khung 2_2 (`eccda679…`) + `numId 202` → abstractNum "Câu %1:" của numId 173, cả 12 ca KHỚP chuẩn cũ; `sync_check.kiem_du_lieu` chặn đóng zip khi khung/file dùng chung thiếu; (2) dung lượng: zip 21,4 MB → ~11,8 MB — `taomau.py gon`: ảnh raster/SVG trong `mau.zip` tầng 1 → ảnh GIỮ CHỖ cùng cỡ/mode (walk + format_fix không đọc điểm ảnh; ca mới tự áp ở `tach_khung`), đầu/chân trang trong khung tầng 1 → rỗng, file ≥ 8 KB trùng byte ở tầng 2 → `kiemthu/chung/` + `_chung.json` (kiemthu `chung_vao` chép vào khi chạy), PNG tầng 2 nén không mất bằng oxipng (tự kiểm điểm ảnh/mode/dpi); mọi bước tự kiểm tái lập, ca không tái lập giữ bản cũ; (3) ca chập chờn `2B_g0_FIG011_sat_nhau_dung` hết: `khung.py` đặt `cv2.setRNGSeed(0)` trước kmeans++ (RNG chung OpenCV làm kết quả phụ thuộc ca chạy trước); (4) gọn cho model: 62 file mẫu `*_example*` + `hinh_tay_example/` chuyển vào `mau/` (gốc 171 → 107 mục), mọi tham chiếu trong tài liệu/thông báo đổi theo, figflow `find_specs` tìm cả `tools/mau/`; bỏ `sgk_2B3d_example.py` (mẫu đường cũ "KHÔNG đạt G0", dễ làm model chép nhầm); `VIEC_MODEL.md` viết lại: gộp các ghi chú rời 23a/23c/24a vào đúng mục, thêm sơ đồ thư mục + `tra_loi.py`; tham chiếu mẫu không tồn tại (QUY_TAC 14f) sửa thành thư mục mẫu. kiemthu: không ghi lại chuẩn nào.

## 24a (2026-11-24)
- 24a (2026-11-24): sau C5 Bài 02 Dạng 03 (L12_C5_2_3), vá 5 chỗ máy để lọt lỗi người dùng phải chỉ ra — (1) g0check: MỌI dấu góc vuông đã vẽ (khung 3D) phải ứng với một quan hệ vuông góc trong `quan_he_kiem` (so trên mô hình: đường VP/VQ trùng hai đường của quan hệ, hoặc một đường ⟂ mp và đường kia nằm trong mp), thiếu → CHẶN (FIG006: dấu KH ⟂ thay vì NH ⟂ đi qua vì chỉ kiểm 90° trên mô hình tự dựng); (2)+(3) figflow loại sgk/g0 chạy taylint VEC_DAI_1_CHU (nhãn vectơ một chữ phải `\mdbv`) và MAU_GOC (gốc có màu mà bản vẽ không màu) → CHẶN, trước chỉ chạy cho `cat: tay`; (4) onepass `--chon-a` đọc được `nhom2: "TLN04"` (dấu nháy làm khớp 0 mục); (5) review_draft: dòng TÓM TẮT đếm hình có QA KHÁC GỐC (`N hình (k có QA, m KHÁC GỐC cần xem)`) để cảnh báo không chặn khỏi bị lọc mất khi đọc log. kiemthu 351/351, 73/73 (ca chập chờn `2B_g0_FIG011_sat_nhau_dung` chạy riêng KHỚP), 2/2, 2/2; ca thử âm trên gói 2_3: dấu tại H theo KH → chặn, `\vec{u}` trong FIG002 → chặn, FIG001–003 bỏ màu → MAU_GOC.

## 23c (2026-11-24)
- 23c (2026-11-24): sau C5 Bài 02 Dạng 02 (L12_C5_2_2), người dùng duyệt rà soát đề xuất tối ưu — (1) onepass `--chon-a` DỪNG khi câu vừa chọn có trong db.py `ANSWERS` (lỗi gặp: TLN11 giữ −2 trong khi lời giải mới ra 5/3, check_db vẫn ĐẠT); (2) pacheck chạy ở bước 4a (trước cửa duyệt hình, không chặn) + nhận cùng đường thẳng khác tham số hóa/điểm, cả dạng chính tắc (TN34 2_2: hết khai bo_qua); (3) khóa bo_qua.yaml so sau khi bỏ khoảng trắng (oxyz_check, eqcheck, pacheck); (4) mkfix `--tu` chép từ bản gọn review_view: máy tìm chuỗi thô (tim_gon), chặn lệch số `\(` `\)`; (5) format_fix dot_mul `_eval_nghiem`: `2.3+a-2.2a+6=0 ⇔ a=4` thế nghiệm → nhân (cfg 2_2: bỏ A50); (6) v3_compact lint: bỏ NBSP/dòng trống cuối đoạn trước khi xét dấu câu; đoạn sau viết HOA → `lint_thieu_dau_cau` (chỉ báo trong REVIEW_DRAFT, không tính lint cần xem); (7) gợi ý check_db 'khong xuat hien trong loi giai' → mkfix thêm câu kết luận. Không làm (rà soát): mẫu ảnh+lớp nhãn TikZ, nhận hình trùng khác cỡ (FIG005/007 khác tỉ lệ khung, so khớp không tin cậy), đổi đơn vị gợi ý nhancheck, sinh REVIEW đầy đủ (review_draft đã có). kiemthu: +12 ca tầng 1 `2_2_*` (taomau) + 9 ca hàm `23c_*` (handler mới mkfix_gon, lint_ngat); 339/339, 73/73, 2/2, 2/2; ca tầng 2 `2B_g0_FIG011_sat_nhau_dung` chập chờn khi chạy cả tầng (riêng lẻ KHỚP, không do bản vá).

## 23b (2026-11-23)
- 23b (2026-11-23): người dùng duyệt 8 mục sau C5 Bài 02 Dạng 01 (L12_C5_2_1) — (1) hình vẽ lại TÁI TẠO MÀU GỐC (thay G0.2 đen trắng): khung.py bỏ ép xám/chặn nét-chữ màu của `mau: toan`; taylint MAU_GOC (gốc ≥ 0,3% điểm bão hòa mà TikZ vẽ tay không dùng màu → CHẶN; figflow.goc_co_mau); (2) `mathdb.sty` 2.1: `\mdbv{x}` — một chữ cái = mũi tên ngắn đầu nhọn (`\mathaccent"017E`), từ hai chữ cái = `\overrightarrow`; taylint VEC_DAI_1_CHU chặn `\vec{u}`/`\overrightarrow{u}` một chữ trong nhãn hình; (3) `pack.py` nen_anh: ảnh gốc media/*.png ≤ 64 màu khi nhỏ ≥ 20% và sai khác ≤ 3/255 (`--khong-nen` tắt); (4) walk.banner_heading nhận biểu ngữ NGẮN "6 | Góc" (một từ ≥ 3 chữ + một số) → `\textbf{6.~Góc}` — LƯU Ý số FIG sau biểu ngữ giảm 1, cfg viết theo 23a phải đánh số lại; (5) oxyz_check: đẳng thức lệch ở dòng lời giải kết luận "Sai:" không tính KHÁC (ca selftest mới). kiemthu: +3 ca taylint (23b_*), 12 ca G0 tầng 2 ghi lại chuẩn có chủ ý (chỉ thêm/bớt dòng MÀU TÔ theo quy tắc màu mới); tầng 1 321/321, tầng 2 73/73, tầng 3 2/2, tầng 4 2/2.

## 23a (2026-11-23)
- 23a (2026-11-23): sau C5 Bài 01 Dạng 02 (L12_C5_1_2), người dùng chốt "làm hết, màu chọn A" — (1) ảnh giữ lại GIỮ MÀU: imgprint `mode: mau` (mặc định figflow loại 10 + 11 fallback; ảnh chụp JPEG q85, minh họa PNG ≤128 màu, đúng 300 dpi theo cỡ in → gói C5_1_2 từ 12,9 MB còn ~2 MB) + bản in `F_xam.*`; `mathdb.sty` v2.0 `\mdbinxam`; figflow `de_nhac_mau` (đề nhắc màu → không tạo bản xám); pack gửi kèm `_xam`; (2) format_fix: `\text{.(}` → `\cdot (`, số.số trong tử |…|/√… (khoảng cách) và `x.0` → nhân; `unicode_math` (∽ ⇒ ∥ ⊥ ≠ … → lệnh LaTeX); `heading_out_of_box` (tiêu đề Dạng/PHẦN là hàng đầu khung 1 ô → ra ngoài); (3) mathdb_convert SOL_LINE nhận `{\centering \quad \textbf{Lời giải}}`; (4) pacheck: kết luận "bằng \(2\)" khớp phương án 1 ký tự; (5) onepass `--hinh` dừng khi CFG nội dung mới hơn V2. kiemthu: cập nhật chuẩn CỐ Ý 2B_THETICH_VD02/VD03, 3B_DS25, 4DE3_DS01, 4_4_TN01, 5B_TN02 (tầng 1), 3B, 4_4 (tầng 3) — chỉ do `\cdot (`, `2\cdot 0`, `\(\Rightarrow\)`.

## 22e (2026-11-22)
22e (2026-11-22): sau đánh giá giao diện C5 Bài 01 (L12_C5_1_1) — (1) `mathdb.sty` v1.9: môi trường `mdbkhung[tiêu đề]` (tcolorbox breakable) thay khung tabular 1 ô p{} (ô bảng không ngắt trang → LT06 cao hơn trang 207pt, mất FIG009 + công thức đoạn chắn); `\choice{A}{B}{C}{D}` phương án thẳng cột 4/2/1 cột theo độ dài, GIỮ nhãn `\underline{\textbf{X}}` trong tham số (converter/pacheck/mathdb_index đọc như cũ); `loigiai` dùng `\Needspace*` + dính dòng "Lời giải" vào khối sau (hết "Lời giải" mồ côi cuối trang); (2) `tabnorm.boxes`: tự chuyển khung 1 ô rộng hết dòng → `mdbkhung` (hàng đầu in đậm → tiêu đề); (3) `mtef_conv.MAP` +⊥ ⟂ ∥ ∦ γ, xoá U+EF00 (trước: ký tự thô trong \( \) → ô trống trên PDF, 35 chỗ ⊥ ở C5 Bài 01; chỉ cộng các ký tự đang lọt, chữ Hy Lạp đã có đường khác giữ nguyên); (4) mới `logcheck.py GOI`: Missing character, Overfull \vbox, Overfull \hbox > 5pt, ký tự PUA, tiêu đề mồ côi cuối trang (xelatex rc=0 vẫn bắt) — chạy sau pack; (5) mới `choice_wrap.py` (tùy chọn, chưa bật trong onepass: bọc phương án → `\choice`, idempotent) + `pacheck.options` đọc được `\choice`. kiemthu: chuẩn ghi lại CÓ CHỦ Ý (`--cap-nhat`, người dùng duyệt sửa giao diện): `3BDE_DS01` (bỏ U+EF00), `C5_1_1_DS05`, `C5_1_1_TN17`, `C5_1_1_TN27`, tầng 3 `4_4` (⊥/∥ → \perp/\parallel); mọi ca khác KHỚP (311/73/2/2).

## 22d (2026-11-22)
- Xem MANIFEST dòng 22d: bỏ đầu/chân trang Word; pacheck.py (phương án A–D ↔ lời giải, bắt buộc trước khi giao).

## 22c (2026-11-22)
- Xem MANIFEST dòng 22c: tối ưu cho Sonnet 5.5 (VIEC_MODEL.md, oxyz_check chuỗi + bo_qua, eqcheck vô lý, review_view --phan, LỆNH TIẾP).

## 22b (2026-11-22)
- Xem MANIFEST dòng 22b: sửa sau lượt thử Sonnet 5.5 (nền trong suốt, review_view Bài tập, find_specs, goi_y Oxyz/trùng byte, cảnh báo imgprint, gợi ý đáp án).

## 22a (2026-11-22)
- Xem MANIFEST dòng 22a: banner_heading, nhãn Bài tập N, lọc đầu/chân trang; quy tắc nâng cấp chỉ cộng thêm.

Nhật ký thay đổi (mới nhất trên cùng). KHÔNG phải quy tắc: quy tắc ở SKILL / QUY_TAC_VE_HINH / QUY_TAC_G0 / RUNBOOK. Nhật ký từng file của bản cũ hơn: `MANIFEST_mathdb_tools.md`.

> Nền: `mathdb_tools_2026-11-07q` (bản người dùng lưu, chỉ định làm gốc 2026-11-11). 11c = 07q + tối ưu quy trình (11a) + hình khối cho model cấp thấp (11b). KHÔNG gồm `g0.py` / `khoi.py` của bản "11b" do một phiên chat khác tạo (người dùng không lưu bản đó).

## 20a (2026-11-20)
- OT6_4 (Ôn tập chương VI phần 3, Đề 3, Tổ 27/Tổ 18, 22 câu): chỉ thêm ca kiemthu tầng 1 `OT6_4_*` (taomau tudong); không đổi mã. Ghi chú: luật ff.py của gói chỉ khớp ĐÚNG 1 lần mỗi chuỗi cũ (dấu chấm nhân lặp lại phải viết kèm ngữ cảnh khác nhau).

## 19c (2026-11-19)
- OT6_3 (Ôn tập chương VI phần 2, Tổ 27/Tổ 18, 22 câu): chỉ thêm ca kiemthu tầng 1 `OT6_3_*` (taomau tudong); không đổi mã. Ghi chú: dấu chấm nhân MathType gõ trong `\text{).}` xử lý bằng ff.py của gói (cfg/ff.py), chưa làm thành luật chung.

## 19b (2026-11-19)
- format_fix `ds_sai_upper`: `a) s` → `a) S` trong bảng đáp án Đúng/Sai (OT6_2); kiemthu tầng 1 260/260.

## 19a (2026-11-19)
- OT6_2 (Ôn tập chương VI phần 1, Tổ 27/Tổ 18, 22 câu): `mtef_conv.tex_input` — OLE "TeX Input Language" mà MTEF có thêm embellishment gạch trên (thân dài hơn 9 byte) trả `\overline{A}` thay vì `A` (mất biến cố đối ở lời giải DS Câu 4); chỉ chuyển sang giải mã cấu trúc khi bỏ lệnh trang trí hai bên thì bằng nhau.
- format_fix `dot_mul`: bỏ `\,` `\;` bên trái dấu chấm khi phân loại (`\frac{3}{5}\,\text{.}\,\frac{11}{19}`, `10\%\,\text{.}\,50`); `_num_arith`: `6.6=36`, `5.5=25`, `3.5=15` là phép nhân khi a·b = kết quả và a.b ≠ kết quả (tính bằng số).
- kiemthu: +5 ca `OT6_2_*` (TN01, TN10, DS01, DS02, TLN01 + hàm tln/sol0 + `tex_input_overline`, `dot_phan_tram`, `dot_thin_space`, `dot_frac`); ghi chuẩn lại có chủ ý `18_2_TLN01` (`6.6=36`, `5.5=25` → `\cdot`) và `1B_B02` (`3.5=15` → `\cdot`).

## 16j (2026-11-18)
- `tab_tex.compare_from_main`, onepass 5b: bên “mới” của PDF so sánh bảng lấy nguyên văn từ `main.tex` của gói giao, không dựng lại bằng đường khác (lỗi: hai bảng khác nhau). Không tìm đúng 1 bảng → dừng.

## 16i (2026-11-18)
- `tab_tex.py`: `compare_pdf` dựng bảng mới đúng kiểu gói giao (mathdb.sty, \mdtabbegin, cỡ thường) thay vì \scriptsize riêng; người dùng duyệt qua PDF so sánh nên phải thấy đúng giao diện thật.

## 16h (2026-11-18)
- `tab_tex.py`: nhãn phải-trên của ô chéo nâng 2,5 pt (`\raisebox`) cho sát mép trên ô.

## 16g (2026-11-18) — ô chéo đầu bảng
- `tab_tex.py`: `diag_size` tự tính cỡ ô chéo (cao 1,1 cm; rộng = hai nhãn + 1,4 cm; ≥ chữ dài nhất cột đầu + 0,6 cm). Trước đó mặc định 5,2 cm rộng và cao 1 dòng (đường chéo gần ngang); OT6_1 khai tay 1,5 cm làm hàng đầu quá cao.

## 16f (2026-11-16) — sau OT6_1 (Ôn tập chương VI KNTT)
- `mathdb_convert.py`: hook `DEPENDS_ON` trong db.py → `%[depends_on: ID (lý do)]` (trước đây chỉ ghi tay vào main.tex, mất khi chạy lại).
- `v3_compact.py`: `word_linebreak` không nối nhầm các ý `a)` `b)` `c)` / `1)` `2)` khi dòng trước kết thúc bằng `;` (lỗi: 6.19 a) b) c) bị nối thành một đoạn); lint cùng quy tắc, thêm `”` là dấu kết câu.
- kiemthu +2 ca `OT6_1_*` (tầng 1: 245/245).
- db.py của gói OT6_1: `HEADING` riêng tách đoạn "Sử dụng dữ kiện sau… 6.15–6.17" thành khối `lythuyet` LT02 (trước đó bị nuốt vào lời giải câu 6.14).

## 16e (2026-11-16)
- sau 19.3 — format_fix `dot_mul`: số thập phân đứng ngay trước % (`37\text{.}5\text{\%}`) giữ thập phân (trước đây thành `37\cdot 5`), `\text{\%.}` trước `\left(` là phép nhân; tích vô hướng `1.4+3.2+0.3` (0 là thành phần) vẫn là phép nhân — sửa lỗi 16d làm ca tầng 3 `4_4` KHÁC; `loi_giai_bold` nhận cả dòng "Lời giải" trần; walk.py SYMMAP Wingdings F077 = ◆; kiemthu +ca 19_3_*.

## 16d (2026-11-16)
- sau 19.2 — format_fix `dot_mul` đọc đúng số thập phân (`0\text{.}7`, `0,7.0,8`, `0.2.0.9`, `52\text{\%.}85\text{\%}`), `loi_giai_bold`, eqcheck hiểu `0\text{.}7`; kiemthu +ca 19_2_*, 3 baseline 18_4_* ghi lại có chủ ý (`0,1.0,7` trước để nguyên dấu chấm, nay `\cdot`).

## 16c (2026-11-16) — quy tắc kho project
- SKILL mục 11: `REVIEW_*` chỉ giữ trên project tới khi hết nhóm 2 chờ quyết; tài liệu bàn giao không giữ quá thời gian thực hiện. RUNBOOK bước 6 trỏ quy tắc. Đã xoá 3 BAN_GIAO + 27 REVIEW (kho 141 KB → 61 KB). Không đổi mã.

## 16b (2026-11-16) — tối ưu token mỗi chat
- RUNBOOK 37,6 KB → 18 KB: bảng "Lỗi hay gặp" tách sang `LOI_HAY_GAP.md` (chỉ trong zip), tra bằng `tra_loi.py "<dòng lỗi>"`; mục 2c, 7·14a gộp vào 2a, 3; bỏ đoạn lịch sử 07h.
- MANIFEST 51 KB → 3 KB: nhật ký cũ chuyển xuống cuối CHANGELOG.
- Không đổi mã chuyển đổi/vẽ hình.

## 16a (2026-11-16) — đợt chuyển 18.5 (Xác suất có điều kiện, Đề số 2: TN 12, Đúng/Sai 4, TLN 6, không hình)
- `kiemthu.py` `run_dung`: tạo `cfg/` rỗng trước khi chạy `dung.py goi_y` (zip không giữ thư mục rỗng; sau giải nén 2 ca tầng 2 báo LỖI mã thoát 1).
- `kiemthu/`: +7 ca tầng 1 `18_5_*` (taomau tudong). Kiểm thử: tầng 1 216/216, tầng 2 73/73, tầng 3 2/2, tầng 4 2/2.
- Không đổi chuyển đổi/quy tắc; chuyển 18.5 chạy hết bằng `onepass` + `mkfix` (23 sửa A#, 7 mục nhóm 2 soạn sẵn).

## 15b (2026-11-15) — đợt chuyển 18.4 (Xác suất có điều kiện, Đề số 1: TN 12, Đúng/Sai 4, TLN 6, 2 bảng)
- `walk.py` `SYMMAP`: Wingdings F096/F097 (hoa văn trang trí hai bên chữ "HẾT", xác nhận bản in tr.12) → chuỗi rỗng; trước đó bị chặn `sym_unknown`. Ghi vào `CACHE_CONVERTER_MTEF.md`, `RUNBOOK.md` (bảng lỗi).
- `kiemthu/`: +16 ca tầng 1 `18_4_*` (taomau tudong: câu có sửa nguồn TN03, TN04, TN06, TN12, DS02–DS04, TLN03, TLN06; câu đầu mỗi loại; đáp án TLN). Kiểm thử: tầng 1 209/209, tầng 2 73/73, tầng 3 2/2, tầng 4 2/2.
- Ghi nhận (không đổi mã): MathType `\uef04` (khoảng trắng rộng) vẫn ra `\quad` — trong công thức liệt kê ("A,\quad B", "{TTT,\quad TTG}") rộng hơn bản in Word.

## 15a (2026-11-15) — đợt chuyển 18.3 (Xác suất có điều kiện, bài tập bổ sung phần 2)
- `tabnorm.py`: bảng có ô chữ dài (> 60 ký tự chữ ngoài công thức) → `tabularx` cột `X` rộng hết dòng, đoạn `\par` giữ trong ô (trước đây `tabular{|l|c|c|c|}` tràn lề phải, cột Đúng/Sai mất, ô nhiều đoạn bị tách thành hàng riêng). `mathdb.sty` 1.8 nạp `tabularx`.
- `format_fix.py`: `unicode_math` — `Ω`, `∣` (U+2223) trong `\( \)` → `\Omega`, `\text{|}` (font toán không có glyph: ô trống).
- `kiemthu`: ca hàm `14i_tabnorm_cot_chu_dai`; 11 ca nhỏ `18_3_*`.

## 14h (2026-11-15) — đợt chuyển 18.2 (Xác suất có điều kiện, bài tập bổ sung phần 1)
- `mathdb_convert.py`: `KIND_KEYS` nhận tiêu đề "Câu điền đáp án" / "điền kết quả" → TLN (trước đây rơi về TL = tự luận, không đọc đáp án "Đáp án:").
- `format_fix.py`: luật mới `unicode_nfc` — nguồn có đoạn gõ Unicode tổ hợp (NFD; gặp ở 18.2 Câu 21 và 5B Câu 1) được dựng sẵn NFC.
- `tab_tex.py`: tìm ảnh bảng có `\hfill` đứng trước (Word căn phải) như ảnh trần.
- `tab_tex.py`: tùy chọn bảng `diag_h` (chiều cao ô chéo, vd '1.2cm'). Ô chéo có nhãn rỗng (`diag=('','')`) cao đúng 1 dòng nên đường chéo gần như nằm ngang; khai `diag_h` để đường chéo nghiêng thật.
- kiemthu: +ca `18_2_*` (tầng 1: 20 ca); chuẩn `5B_TN01` ghi lại (cố ý: chữ NFD → NFC).

## 14g (2026-11-15) — đợt chuyển 18.1B (Xác suất có điều kiện)
- `mathdb.sty`: nạp `diagbox` (ô chéo tiêu đề bảng 2x2; trước đây tab_tex `diag=` biên dịch V1/gói lỗi `\diagbox` chưa định nghĩa).
- `mtef_conv.py`: preamble V1 thêm `diagbox`.
- `walk.py`: công thức giải mã ra rỗng không còn im lặng thành `\(\)` (ghi lỗi công thức). Ghi nhận: Equation 3.0 (MTEF v3) vẫn chưa giải mã — khôi phục tay từ bản in Word + byte OLE (mục R trong REVIEW).

## 14f (2026-11-14) — rà soát sau góp ý hình đề 4DE3
- `taylint.py` (mới), gắn vào figflow `cat: tay` trước nhancheck: CHẶN `NEN_TRANG_TO` (ô trắng sau nhãn đệm > 1,5pt — S₁ che miền gạch), `THIEU_VACH` (trục có số mà thiếu vạch chia), `CO_CHU_TO` (≥ 4 số trục chưa đặt cỡ chữ nhỏ), `NHAN_DIEM_XA` (tên điểm cách điểm neo > 4pt — B, O, O′ không sát giao điểm như gốc). Miễn: figplan `tay_cho_phep`. Chạy trên 10 hình 4DE3: bắt thêm cùng lỗi ở FIG005, FIG007, FIG009, FIG010 (đã sửa).
- `mathdb.sty` v1.7: nạp thư viện TikZ `positioning` — trước đây `below left=2pt and 3pt` qua figflow (preamble riêng) nhưng gói biên dịch 30 lỗi.
- `hinh_tay_example/`: `hai_parabol_gach_vach_chia_example.tex` (hai parabol + miền gạch, vạch chia, chữ nhỏ), `nhan_diem_sat_giao_example.tex`. kiemthu: +4 ca tầng 1 `4DE3_taylint_*`.
- QUY_TAC G21 (mục trình bày hình vẽ tay), RUNBOOK (dòng lỗi taylint).

## 14e (2026-11-14) — sau đề ôn tập số 3 (4DE3)
- `mtef_conv.py`: mẫu tích phân/tổng chọn `selector 22` (INTOP/SUMOP: ∫ ∑ ∏ ∮ ∬ ∭ ⋃ ⋂) trước đây giải mã sai (mất cận/hàm dưới dấu); nay đọc ký hiệu toán tử trong LINE thứ 4 rồi dựng `\int_{lo}^{up} f`. kiemthu tầng 1: 153/153, tầng 2: 73/73, tầng 3: 2/2.
- Ghi nhận (không đổi mã): hình vẽ tay G21 không dùng `below left=a and b` (cần thư viện positioning, gói mathdb.sty không nạp) — dùng `anchor=…,xshift,yshift`; `dung.py do_thi` lệch gốc khi đồ thị cắt mép ảnh → dùng `cat: tay`.

## 14d (2026-11-14) — giảm báo nhầm + PDF duyệt hình (người dùng duyệt nhóm 3, 5, 7)
- `figflow.py sosanh GOI [--fig …] [--out …]`: PDF mỗi hình một trang, ẢNH GỐC | ẢNH MỚI, tiêu đề = câu + ID. `onepass` tự xuất `OUT/<tên>_so_sanh_hinh.pdf` sau khi đóng gói (gửi kèm zip).
- `eqcheck.py`: `\cos 2x` đọc là cos(2x) (trước: cos(2)·x — báo KHÁC nhầm mọi chuỗi lượng giác góc nhân đôi); `≈` lấy sai số theo vế làm tròn THÔ hơn (251,33 ≈ 251; 4508263,795 ≈ 4.508.000); số có dấu chấm hàng nghìn (≥ 2 nhóm 3 chữ số) là một số.
- `v3_compact.py`: format-fix `text_punct_math` — ngoặc/dấu MathType gõ trong `\text` ở công thức (`3\text{),}`, `s\text{'(}t)`) → ký tự thường; lint `word_linebreak` bỏ qua dòng tiêu đề / nhãn ý kèm kết luận Đúng/Sai (≤ 5 từ hoặc kết thúc ĐÚNG/SAI).
- Đề 3BDE: lint cần xem 13 → 0, eqcheck KHÁC 5 → 0. kiemthu: cập nhật chuẩn tầng 3 `4_4` (chỉ đổi `\text{),}` → `),`).

## 14c (2026-11-14) — rà soát sau đề 3BDE (người dùng duyệt nhóm 1, 2, 4, 6)
- `figflow.py`: loại hình mới `tay` (TikZ vẽ tay ở `CFG/tay/`, `kem:` file đi kèm) — chép vào `fig/` mỗi lượt, `nhancheck` CHẶN, cài `\input`; chạy lại đầy đủ / `--chon-a` không còn mất hình vẽ tay. BBT/bảng/biểu đồ TikZ (loại 2–4) cũng qua `nhancheck`. `set_main_ref` nhận đường dẫn chuỗi.
- `nhancheck.py`: nhận node có tên (`\node (r1p1) at …`) và tọa độ biến `\foreach` (`(\t,-0.07)`) — trước đây chữ của các node này không được tô màu nên máy không thấy (bỏ lọt nhãn trục đè nét, giá trị BBT đè đường kẻ).
- `bbt_tikz.py`: giá trị cực trị dạng phân số ở mép hàng được neo mép trên/dưới, không còn chạm đường kẻ ngang.
- QUY_TAC G21, RUNBOOK 7·14a: quy trình hình vẽ tay mới. kiemthu: +11 ca tầng 1 từ đề 3BDE.

## 14b (2026-11-14) — sau đề ôn tập số 2 (3BDE)
- `format_fix.py`: `dot_mul` không đổi dấu chấm ngăn cách hàng nghìn (4.508.000) thành `\cdot`; còn `2.10.10` vẫn → `\cdot`.
- `mtef_conv.py`: MAP thêm ℚ → `\mathbb{Q}`. kiemthu: cập nhật chuẩn 5B_TLN05 (ℚ nay hiện đúng). Không đổi quy tắc.

## 14a (2026-11-14) — sau đề ôn tập số 1 (2BDE)
- Thêm `hinh_tay_example/`: 6 mẫu TikZ tay (lò xo, thùng bia, parabol mặt cắt, elip + viên phân, mái vòm Oxyz có nét khuất, trục đứt trong vật) + `sil_ellipsoid.py` (đường viền nửa ellipsoid)
- QUY_TAC G21 (nét khuất nét đứt gồm trục trong vật; hình vẽ tay khi chưa có mẫu; bẫy TikZ), RUNBOOK 7·14a (thứ tự mục fixes chồng chỗ). Không đổi mã công cụ.

## 13g (2026-11-13) — sau khi rà 79 + 13 hình L12 C2 (Bài tập chương 2)
- `oxyz`: `mat` (tô xám mặt phẳng, sân, đáy — dưới mọi nét), `tron` (đường tròn tâm P bán kính r trong mặt // xy | yz | xz, liền/đứt) → dựng được FIG053, FIG090, FIG082 từ đề. kiemthu +1 ca `oxyz_mat_tron`.
- Rà soát (chưa sửa, cần gói): chắc chắn sai FIG029 (mất tứ diện, nhãn "8 cm" phóng to), FIG071/FIG075 (giữ cung xám trang trí của trang SGK — G2). 10 hình ảnh chụp/tranh có lớp toán → imgprint + cờ (lựa chọn A). Nguyên nhân FIG029/071/075 xem khi có gói; không vá công cụ đoán mò.

## 13f (2026-11-13) — P3a: mẫu `oxyz` (hình Oxyz có tọa độ số, dựng từ đề)
- `oxyz.py` (MỚI): model khai điểm/cạnh/vectơ/khối/hướng trục; máy chiếu song song, xét nét khuất (tia nhìn × mặt bao lồi), nhãn, co theo cỡ in; CHẶN khi tọa độ khai khác đề. Không đọc pixel ngoài cỡ ảnh gốc (nhanh, ~1 KB TikZ/hình).
- `dung.py`: `MAU`/`KHUNG` thêm `oxyz`; `TU_KHOA` nhận đề có "Oxyz" + ≥ 2 điểm có tọa độ (đứng đầu danh sách). `loai_hinh` ghi chú.
- kiemthu: +3 ca tầng 1 (`oxyz_tu_dien_khuat`, `oxyz_hop_khuat`, `oxyz_toa_do_sai_chan`); tầng 2 không đổi (73/73).
- Còn (P3b, c): hình vectơ không tọa độ, hình phẳng Oxy, mặt phẳng/mặt cầu; thử trên 13 hình chương 2 bằng Sonnet; tự đọc hướng trục từ gốc (`huong.truc_goc`).

## 13e (2026-11-13) — P2: xác minh 6 ca kiểm thử lỗi
- Nguyên nhân: máy chạy thiếu `sympy` (eqcheck, oxyz_check) — không phải lỗi công cụ. Cài xong: tầng 1 130/130, tầng 2 73/73, tầng 3 2/2, tầng 4 2/2.
- `kiemthu.py` gọi `deps_check` đầu lượt: thiếu gói/chương trình → dừng với lệnh cài, không báo nhầm thành ca LỖI. RUNBOOK bảng lỗi.

## 13d (2026-11-13) — người dùng "chọn A hết": gốc khác đề → vẽ theo đề cho mọi hình
- `mohinh3d`: `KHOP_GOC` (env `MATHDB_KHOP_GOC`, figflow đặt theo figplan `chan_khop_goc`) mặc định tắt: không uốn khung theo gốc (`_uon`), không tự giữ gốc, `giu_goc` chỉ ghi QA; json thêm `goc_khac_de` → g0check QA "GỐC KHÁC ĐỀ".
- Quy tắc: G13 (vẽ theo đề; hình quá ngân sách → imgprint + cờ; gói cũ giữ nguyên), đầu QUY_TAC_G0, RUNBOOK (loại 6, bảng lỗi).
- kiemthu: 5 ca tầng 2 ghi chuẩn mới (cố ý). Sửa ghi chú 13c: số ca G0 chỉ bắt được nhờ so gốc là 7 (thêm FIG005_to_sai).

## 13c (2026-11-13) — P1 bàn giao: hoàn tất đổi cửa chặn (trừ mục "gốc khác đề", chờ người dùng chọn)
- `g0check.tach` + `KHAC_GOC`: lỗi so vị trí/kiểu với gốc → QA "KHÁC GỐC"; chặn: quan hệ sai, thiếu mô hình, nét/chấm gần không qua điểm, dấu vuông không dựng, thiếu nhãn/miền tô/vùng gạch, màu in. `figflow` gọi khi không có `chan_khop_goc: true`.
- Loại 6: dời điểm khi nắn, `geo_tikz check` → QA KHÁC GỐC (`net_goc`, `khong_che`, `net_trung` vẫn chặn). Loại 11: chồng hình, so màu → QA KHÁC GỐC.
- Hệ quả đã biết: 6 ca kiemthu G0 (chan_tren_canh, dau_vuong_sai, C_giu_sai_do, F_lech_net, chum_net_SC, khai_goc_sai_bua) trước chỉ bị bắt nhờ so gốc → nay là QA, vẫn phải báo người dùng; bắt tận gốc cần mẫu dựng từ đề (P3).

## 13b (2026-11-13) — đổi QUAN ĐIỂM cửa chặn: đúng đề > đọc được > bố cục theo gốc cho MỌI hình (người dùng chốt)
- G13 (QUY_TAC_VE_HINH), đầu QUY_TAC_G0, SKILL 4.2: bỏ thứ bậc riêng "khớp gốc trước" của hình ngoài mẫu.
- `figflow.run` loại `sgk`/G0: `cautruc`, soi sau (ô < 0,85), `kiemke` không còn `die` — hàm `khac_goc` ghi QA "KHÁC GỐC" (gate vẫn đòi `qa_da_bao: true` = đã báo người dùng). `chan_khop_goc: true` = chặn như cũ.
- Chưa làm (phiên sau): tách `g0check` thành phần toán (chặn) / phần so khung gốc (QA); loại 6 `geo_check` chồng pixel; mẫu vectơ/Oxyz trong `dung.py`; dọn vùng miễn (`bo_*`) và RUNBOOK.

## 13a (2026-11-13) — vẽ 92 hình "Bài tập chương 2" bằng Sonnet, vá trong lúc chạy (79/92 qua máy + duyệt)
- Đo: `donet.canh` giữ; `g0_spec` liền/đứt nới pháp tuyến ±2 px, không nới dọc nét (ảnh nhỏ không còn đọc đứt thành liền); `khung._wpt` lấy bề rộng in từ `QA/main_strict.tex` / `CFG/kich_thuoc.yaml` sau khi hình đã cài (trước: 0,75 pt/px → FIG004/023/038 vẽ sai cỡ).
- Regex `\draw[…]` nhận ngoặc lồng `Stealth[…]` (khung, g0check, cham, thanhphan): mũi tên được các cửa kiểm thấy; cham bỏ so khe tại đầu mũi, bỏ mũi tên cong, bỏ nét lưới.
- Nhận diện: khối gốc chứa đầu mũi tên bản vẽ (không có chữ bản vẽ) = đầu mũi; cautruc dùng hộp nhãn khung (chỉ hộp có nhãn bản vẽ) làm vùng chữ; kiểm kê bỏ vùng nhãn gốc (nới 0,9 h lên trên cho \vec); soi chỉ coi NÉT màu mảnh là mực (bỏ mảng màu dày); soi/kiểm kê bỏ ô và mực dưới lưới xám; SOI không chặn khi mực gốc vẫn có tới điểm và dừng ở đó.
- Lưới: `luoi` 4 góc đo (song tuyến); cautruc đo lưới dọc đường tâm; kiểm kê tính lưới mảnh xám là mực bản vẽ.
- Ảnh ghép `{anh: [box]}` (giữ ảnh chụp xám, bỏ khỏi mọi phép so); figplan `bo_minh_hoa` (vật đơn giản hóa / tranh trang trí, ≤ 60%); cautruc/soi bỏ vùng bỏ; `goc_vuong` ở khung phang không kiểm 90°.
- g0_dan: hình trùng trong gói (≥ 0,80) tự quy đổi file điểm + file khai + figplan; hinh_trung 0,80 = cùng hình, 0,60–0,80 = cùng dạng; gộp mảnh nhãn cùng dòng (cần mực ở khe); tạo .png từ .jpeg.
- Còn giới hạn: lớp toán vẽ ĐÈ lên ảnh chụp (FIG056…) chưa tách được; chữ tọa độ đè sát viền làm lệch phép đo đường tâm (FIG053/090).

## 12i (2026-11-12) — thử bằng Sonnet trên Bài tập chương 2 (L12 C2), vá trong lúc chạy
Lô 10 hình (FIG004, 007, 011, 019, 023, 032, 042, 050, 067, 077): lượt 1 Sonnet qua máy 6/10, sau vá 10/10 (FIG077 chỉ còn 11 ô soi ghi chú — việc duyệt thật).
- `dung.py` goi_y: KHOI thêm `\overrightarrow`, vector, lực, tọa/toạ độ, hệ trục, điện trường; không từ khóa + không trục -> ngoài mẫu (trước: đoán do_thi); "đồ thị" chỉ giữ do_thi khi ảnh có trục; tron_xoay cần thể tích/dung tích/tròn xoay (lọ hoa ở bài vectơ lực không còn vào tron_xoay).
- `donet.canh`: đo kiểu cũ; hướng đo lệch hướng khai > 5° -> đo lại theo CỤM mực gần nhất + bỏ mẫu lệch (ảnh nhỏ, nét xám; FIG067 O–C lệch 15° -> 0,3°).
- `khung`: figplan `bo_chu: {vung, ly_do}` bỏ so vùng chú thích "Hình …" (≤ 15% ảnh; cautruc, kiemke cũng bỏ); lỗi THIẾU NHÃN dòng chữ dài ở đáy in sẵn dòng bo_chu; "gốc quanh chữ sạch" tính cả gạch nét đứt 2–3 px của ảnh nhỏ.
- `g0_spec`: `mui_ten` `kieu: lien | dut | truc` (vectơ nét đứt có mũi), `mui:` cỡ đầu mũi, bỏ trống = máy đo liền/đứt (≥ 25 px), chuỗi TikZ thô báo lỗi; vectơ MÀU ở gốc -> đậm 0,9 pt + mũi 2 mm (`dam: false` tắt); `khung: phang` (hình phẳng, tọa độ px, `- {ten: O}` đặt đúng chỗ đo); `{luoi: [O, A, B], n: [4, 4]}` / `kieu: luoi` lưới xám nhạt mặt tọa độ.
- `sgk_tikz.duong`: kiểu thô có dash ghi là nét đứt (cautruc).
- `soi.py`: mực gồm nét màu đậm vừa (đầu mút vectơ xanh nhạt). `soi_truoc --sau`: bỏ mực gốc dưới lưới xám của bản vẽ, không soi ô điểm chỉ có lưới.
- `g0check`: không bắt "nét gần điểm" ở dấu góc vuông `goc_vuong` và nét lưới; chùm nét đo trên kênh nhỏ nhất (nét màu) và bỏ qua khi Y nằm giữa X–Z mà mực gốc dừng gần Y.
- `mohinh3d.phi`: trường dời bám gốc không ngoại suy quá 25% ngoài vùng có chỗ đo.
- `figflow`: `compare --fig F1,F2` -> `SO_SANH_<F>.png`, in trang nào chứa hình nào; lỗi CẤU TRÚC in "nét bản vẽ tại chỗ lỗi" (thanhphan) + đúng file khai.
- `g0_dan`: in trọn khối lỗi (trước cắt 700 ký tự), bước 1 nói rõ thay khối figplan cũ, `khung: phang`, `bo_chu`; mã 2 = chờ model.

## 12h (2026-11-12) — gỡ dần đường vẽ chồng lấn (người dùng duyệt nhóm 2)
- `loai_hinh.py` (MỚI): bảng trạng thái mọi đường vẽ (chính / ngoài mẫu / cũ), `danh_gia` một hình, `kiem` (gate), `bang`, `thong_ke` (đếm lượt dùng từng đường trong kho gói giao, kể cả zip lồng → điều kiện gỡ mã).
- `dung.de_xuat` (tách từ `goi_y`): MỘT chỗ quyết định đường vẽ, `goi_y` và `loai_hinh` dùng chung; thêm cờ `tu_khoa` (mẫu do từ khóa của đề quyết, không phải đoán theo dáng ảnh). Đầu ra `goi_y` không đổi (35/35 ca dung).
- `figflow`: `run` in `LOẠI CŨ` sớm; `gate` CHẶN loại 11 + `may:` (thay bằng `dung` khoi_td / tron_xoay) và hình `sgk`/`g0`/11 mà đề có mẫu dựng theo đề; miễn: hình trong `CFG/CHECKLIST_duyet.yaml` (đã duyệt ở gói giao) hoặc `giu_loai_cu: "lý do"` → QA. Loại 6 không xét.
- Mẫu cũ đánh dấu ĐƯỜNG CŨ: `figplan_may_LT02_example.yaml`, `sgk_2B3d_example.py`. Mã `ve_may.py` giữ để chạy lại gói đã giao.
- QUY_TAC mục 3.0 (mới), SKILL 4.2 một câu, RUNBOOK bảng lỗi (`LOẠI CŨ`, dòng `may:` đổi sang `dung`), README.
- kiemthu: +8 ca tầng 1 `loai_cu_*` (chặn: may thung, sgk có mẫu, g0 khối có mẫu; QA: giữ có lý do, đã duyệt; đạt: mẫu đoán theo dáng, loại 6, ngoài mẫu).

## 12g (2026-11-12) — rà soát mã + dọn tài liệu (người dùng duyệt "ok, hãy thực hiện")
- `bieuthuc.py` (MỚI): tính biểu thức an toàn (cây cú pháp `ast` chỉ cho phép số, tên, phép toán, gọi hàm, chỉ số; cấm `_…`, lambda, comprehension). Thay 7 chỗ `eval` rải rác: `dung`, `quay_ox`, `khoi_dd`, `g0_spec`, `coord_check`, `numcheck`, `oxyz_check` (chỗ này trước đây chạy `eval` có đủ `__builtins__` trên chữ lấy từ đề).
- Cửa chặn không còn nuốt lỗi: `g0check` mở ảnh gốc mọi đuôi (.jpeg …), không mở được → dòng QA (trước: lặng lẽ dùng 5 px); `figflow` bước `toa_do` không ghép được tên điểm → QA; `khung` không vẽ được ảnh soát → QA; `dung.goc_png` thiếu ảnh → báo rõ (trước: `StopIteration`); `donet.canh` dải không đủ mực → lỗi rõ (hết cảnh báo numpy `Mean of empty slice`).
- `labelsize`: cache chuyển ra `$MATHDB_CACHE` hoặc `~/.cache/mathdb/` (không còn ghi vào thư mục công cụ, không đóng vào zip). `mkplan_UD1B_example.py` bỏ đường dẫn cứng `/home/claude/work`.
- Tài liệu: README chỉ còn cách chạy + chọn đường vẽ hình + bảng công cụ hiện hành; nhật ký chuyển sang file này (CHANGELOG, không bắt buộc đọc). QUY_TAC mục 1/G13 viết lại thành MỘT quy tắc thứ bậc với hai phạm vi (dựng theo đề / ngoài mẫu), bỏ nhãn lịch sử ở tiêu đề; RUNBOOK §2 loại 6 ghi rõ là hình ngoài mẫu; MANIFEST sửa ngày.
- Kết quả cũ không đổi: kiemthu 3 tầng khớp chuẩn của 12f.

## Mới 12f — nêm cắt trụ (N3), hướng theo gốc, máy làm thêm
- `nem.py` (MỚI): `khoi_dd` `kieu: nem` — nêm cắt từ trụ (đề 2B FIG006, 012, 013). Dò góc nhìn bằng tương quan khuôn + Nelder–Mead hai bậc, tự chọn phía nêm, tự nhận có/không vẽ trụ, cung góc α (`nhan_goc`), tấm phẳng (`mat_phang`).
- `huong.py` (MỚI): hướng hình theo gốc — tìm nét trục gốc (Hough, chiều mũi tên theo chỗ giao trục), ghép theo phương rồi chiều, `huong_truc` (8 hướng) để chọn phương án đề để tự do, độ dài trục theo gốc, QA "HƯỚNG KHÁC GỐC".
- `dung.py` Ve: nhãn không được gần điểm khác hơn điểm của mình (`neo`). Khung `khoi_dd` viết gọn.
- `khoi_dd.py`: chữ đề không có số → lấy 1; thiết diện ghi chữ → máy đặt theo gốc (`tim_td`, nhiều thiết diện xếp tăng dần); tên đáy lăng trụ theo quy ước SGK; tên trường (h) dùng như chữ.
- kiemthu: +4 ca (`dung_khoi_dd_nem_FIG006/012/013`, `dung_khoi_dd_tu_dat_FIG011`).

## Mới 12e — mẫu khối đa diện của bài thể tích (N2)
- `khoi_dd.py` (MỚI) + mẫu `khoi_dd` trong `dung.py`: lăng trụ/hộp (đáy tam giác, vuông, chữ nhật, thoi, bình hành, đa giác đều, danh sách đỉnh), chóp/chóp cụt (đỉnh O, trục Ox), lều parabol. Máy ghép phép chiếu theo gốc, giữ lăng trụ xiên như gốc, trục Ox theo nét gốc, hệ trục Oxyz, nét khuất theo hướng nhìn, tô mặt/thiết diện, nhiều thiết diện + nhãn S₀/S(x)/S₁, kiểm thể tích S·h.
- `goi_y`: bài thể tích lăng trụ/hộp/chóp/lều → `khoi_dd` (trước: đồ thị hoặc ngoài mẫu); `kich_thuoc` lấy thêm cỡ in từ `width=…pt` trong main.tex khi thiếu docx.
- kiemthu: +6 ca (`dung_khoi_dd_FIG002/003/007/008/011`, `dung_goi_y_khoi_dd`); `dung_goi_y_tho` đổi chuẩn có chủ ý (cỡ in từ main.tex).

## Mới 12d — mẫu khối quay quanh Ox, nhận ảnh chụp
- `quay_ox.py` (MỚI) + mẫu `quay_ox` trong `dung.py`: khối tròn xoay quay quanh Ox. Model khai hàm, đoạn, điểm theo đề (được dùng chữ a, R, h, α); chữ đề không cho số thì khai khoảng, máy dò theo gốc (chỉ để vẽ + QA). Máy tự: hai trục, đơn vị, elip hai đầu, trục z xiên, hai hình cạnh nhau (miền phẳng | khối), kiểu tô; nét khuất SGK. Đề 2B thể tích: 6/6 hình; Sonnet chạy mù 6/6 (2 lượt).
- `goi_y`: ảnh chụp/tranh màu → loại 10 (hoặc 7/8/9), không ghi khung; bảng chỉ khi nền trắng; bài quay quanh Ox → `quay_ox` khi gốc có khối (hình phẳng chưa quay → ngoài mẫu); tách đề/lời giải nhận cả "Lời giả".
- kiemthu: +4 ca (`dung_goi_y_anh_chup`, `dung_quay_ox_FIG018/023/028`).

## Mới 12c — máy làm thêm phần phân loại hình
- `dung.py goi_y`: tự phân loại từng hình — BBT/bảng xét dấu, biểu đồ, bảng số liệu (câu dẫn ngay trước hình; dáng bảng kẻ khung) → không dựng, ghi goi_y công cụ riêng; hình khối/vectơ → NGOÀI MẪU (đường `g0_dan.py`); còn lại tự điền figplan `cat: dung` + khung `dung.yaml`. Đọc được cả main.tex THÔ (tách câu theo "Câu N."). `ve` chặn khung chưa điền (dấu …).
- `dung.py ve`: gốc khác đề → không cắt khoảng vẽ theo nét gốc, đơn vị vô nghĩa → hai trục cùng đơn vị; không có cỡ in → trang so sánh cũng đặt gốc ở 0,75 pt/px.
- `figflow`: hình `ngoai_mau` = CHỜ VẼ (không cài, gate CHẶN rõ); sửa nhận diện hình lỗi trong bảng tóm tắt `run`.
- `onepass --scan`: tự chạy `dung.py goi_y --docx`; ảnh lưới + spec nháp chỉ cho hình không dựng theo đề.
- `kiemthu`: loại ca `dung` (tầng 2, 8 ca: đồ thị, tròn xoay, gốc khác đề, điểm sai → CHẶN, khung chưa điền → CHẶN, ngoài mẫu, phân loại, main.tex thô). Ảnh gốc tổng hợp; chưa có ca `khoi_td` (cần ảnh LT02).

## Mới 12b — sau khi thử bằng Sonnet trên LT02
- Sonnet (không file mẫu, không đọc mã, không đo pixel): lượt 1 khai đúng số liệu đề nhưng lộ 5 lỗi của máy/khung; sau khi vá, lượt 2 khai đúng 9/9 hình ở lần chạy đầu, không phải sửa.
- Vá: khung `goi_y` có chú thích từng trường; khối khớp 3 hạt giống + chọn theo nét trục; đồ thị tự cắt khoảng vẽ, chạm Ox, trơn ở tiếp tuyến đứng; miền gốc không tô thì bỏ; nhãn công thức xa đường khác; tròn xoay chỉ vẽ đường tròn chỗ phình.

## Mới 12a — DỰNG HÌNH THEO ĐỀ (người dùng chốt 2026-11-12)
- Đổi hướng: model đọc đề và KHAI tham số, máy dựng hình từ mô hình toán; ưu tiên **đúng đề > đọc được > bố cục theo gốc** (QUY_TAC G13 đổi, G20 mới). Model cấp thấp chạy được: chỉ điền YAML, không đo pixel, không viết Python.
- `dung.py` (MỚI): `goi_y` (đo cỡ in từ docx, in đề + khung khai báo) · `ve` (dựng + tự kiểm + so đề–gốc + trang so sánh cỡ in thật). 3 mẫu: `do_thi`, `khoi_td`, `tron_xoay`. Mẫu khai báo: `dung_LT02_example.yaml`.
- `figflow`: loại `dung` (figplan `{cat: dung}`), QA của dung.py vào cửa chặn như các loại khác.
- Thử trên L12_C4_LT02: 9/9 hình dựng từ 60 dòng YAML; máy tự phát hiện 3 hình gốc khác đề (FIG003, 008, 009) và 1 hình Word kéo méo (FIG002); diện tích/thể tích khớp đáp án ở FIG002, 003, 009.
- CHƯA CÓ mẫu: chóp, lăng trụ/hộp, trụ/nón/cầu, hệ Oxyz, vật tròn xoay trục ngang → `ngoai_mau`, vẫn theo G0 (`g0_dan.py`).

## Mới 11g
- Nguyên tắc: công cụ làm, model chỉ khai YAML (SKILL mục 11).
- figplan `may:` + `ve_may.py`: `kieu: thiet_dien` (`khoi_td.py`), `kieu: thung` (`tron_xoay.py`); số đo máy lưu `CFG/do/`.
- `so_mau.py`: hình gốc có màu bắt buộc so bóng + màu bằng máy; `chong_mien` không còn tác dụng với hình màu. Trang SO_SANH in màu.
- CHƯA làm: kiểu `may` cho bình hoa/cốc (vật tròn xoay không đai), nón/trụ/cầu chuẩn; đai đáy thùng chưa tự nhận; lưới mặt khối vẽ theo thiết diện + đường dọc cạnh (không tái tạo vân lưới gốc).

## Mới 11f
- `vec_tikz.py`: hình minh họa loại 11 vẽ lại thành TikZ vector (không còn PNG imgprint). Chế độ: `net` (nét đen+xám), `sil` (bóng + tô gradient), màu phẳng `k`. Nhãn xóa bằng `che` rồi vẽ lại bằng chữ TeX. Mẫu: `cfg_vec_LT01_example.py`, `cfg_vec_LT02_example.py`.
- `nhancheck.py` nhận ảnh gốc .jpeg.

## Mới 11e
- figflow gate không đòi phân loại ảnh không còn nằm trong main.tex (sau khi regex xóa phần ĐỀ trùng). Quy trình bỏ phần trùng: RUNBOOK §bảng lỗi.

## Mới 11d — rà soát sau khi thử 2 đề luyện tập L12 C4 (người dùng yêu cầu 2026-11-11)
Chuyển đổi / cơ sở dữ liệu:
- `mathdb_convert`: tiêu đề `Phần 1.` / `PHẦN II:` (số Ả Rập, dấu hai chấm) nhận là mục; "đúng – sai" (có gạch) nhận là ĐS. Trước đây đề kiểu này ra sai loại câu, `check_db` lỗi hàng loạt.
- Đáp án **Đúng/Sai đọc từ câu kết luận** trong lời giải ("mệnh đề a đúng", "khẳng định b là sai", "suy ra c sai") và từ bảng `A & Đúng`; chỉ nhận khi đủ 4 ý, không ý nào có hai kết luận trái nhau; gắn cờ `answer_inferred` (`answer_from: loigiai_ket_luan`) để rà lại. Không suy từ phép tính.
- Đáp án TLN: đọc được dòng bọc `\textbf{Đáp án: 10}`.
- `db.py`: **`ANSWERS = {'TLN03': '…', 'DS01': 'a)Đ b)S c)Đ d)S'}`** (thay cho viết hàm `answer_for`); `no_solution_expected` nhận cả danh sách/tập ID. `scan.py` in dòng cuối lời giải của câu chưa có đáp án + khối `ANSWERS` dán sẵn.
- `format_fix`: luật mặc định **`author_credit_removed`** — dòng chỉ gồm "FB tác giả: …", "Tác giả: …", "FB …" tự xóa (không cần `ff.py`). 18 ca kiemthu tầng 1 ghi lại chuẩn vì lý do này (chỉ khác đúng dòng tác giả).
- `walk.py`: ảnh công thức bọc trong trường `QUOTE` xử lý như `INCLUDEPICTURE` (trước: CHẶN `field/QUOTE`).
- `run_all`: hình vectơ EMF/VML không có khung clip → **tự tìm khung cắt theo cụm nét** (cỡ khớp cỡ hình trong Word ≤ 15%, cờ `auto_stroke_box`, dòng QA); không chắc mới đòi `manual_boxes`. Chưa tự tìm được bảng xét dấu VML có chữ (nhãn là chữ, không phải nét).
- `deps_check.py` (MỚI): onepass kiểm môi trường đầu lượt, thiếu gói in một lệnh `pip`. Danh sách phụ thuộc bổ sung `scipy`, `scikit-image`, `sympy`.
Hình:
- `figflow`: gói V1 chưa có `mathdb.sty` → tự chép; bản thử (compare, chồng hình, nhancheck) luôn nạp `mathdb` — trước đây trang so sánh hiện miền xám thành ĐEN, nét đứt thành liền, hoặc lỗi biên dịch.
- `sgk_tikz`: `Hinh.tu_khung_px(O, ux, uy, khung, rong|ti_le)` (dựng hình từ số đo pixel, gọi sẵn `khop`); `H.nhan_px(px, py, chữ, co)` (nhãn đặt tâm theo pixel gốc); `mui_ten=(Ox, Oy)` (trục không mũi tên);
  **`H.luoi(buoc, phu)`** — lưới nền GeoGebra/giấy kẻ ô: vẽ trên miền tô, dưới nét; `cautruc` coi mực nhạt trên đường lưới là nền và CHẶN nếu khai lưới mà gốc không có. Hết cần `cautruc_mien` cho đồ thị có lưới (miễn kiểm này đã che một lỗi vẽ sai hàm ở LT02 FIG002).
- CHƯA làm: lớp pixel cho hình `g0: phang` dựng từ hàm số (vẫn phải tự đổi tọa độ); `imgprint ink` còn mất nền tô xám; bảng xét dấu chỉ dựng trong luồng onepass.

## Mới 11c — phần "model cấp thấp" (model cấp thấp chạy được hình khối — người dùng yêu cầu 2026-11-11)
- **`g0_dan.py` (MỚI) — người dẫn đường**: `python3 g0_dan.py GOI F --cfg CFG`; máy tự làm mọi bước làm được, dừng ở việc đầu tiên cần model, in `MODEL_CAN_LAM:` + `LỆNH TIẾP:`. 6 bước: figplan → hình trùng → tìm điểm → soi trước → file khai → figflow run.
- **`g0_spec.py` (MỚI) — hình khối KHAI bằng YAML** (figplan `spec: g0/F.yaml`), model không viết Python: `khung`, `diem` (mỗi dòng một phép dựng của `mohinh3d`), `ve` (tô, sọc, nét, elip, dấu góc vuông, mũi tên, chấm, nhãn). Nét không ghi `kieu` thì máy đo liền/đứt trên gốc. Thử: khai lại FIG003 (lăng trụ) và FIG006 (trụ) → TikZ TRÙNG từng dòng bản script, qua mọi cửa; máy đo đúng liền/đứt 20/20 đoạn. Mẫu `g0_spec_2B_FIG003_example.yaml`, `g0_spec_2B_FIG006_example.yaml`.
- **`soi_truoc.py --tim`**: máy tìm điểm (giao + đầu mút đường thẳng dài của `duong.py`, đỉnh ≥ 3 nét, chấm) → `CFG/soi/F_diem.yaml` (P01…) + ảnh `F_diem.png` có lưới tọa độ 50 px. GIỚI HẠN đo thật: FIG003 trúng 7/15 điểm cần (đủ 6 đỉnh lăng trụ + O; thiếu 3 đỉnh thiết diện sát vùng gạch, chân H, chấm trên trục), FIG006 6/8 — model phải thêm điểm thiếu theo lưới; số lệch vài px được cửa g0 in số đúng để chép.
- `g0_dan` viết sẵn file khai: nét từ cặp điểm có mực ≥ 0,6 (bỏ nét thua trong chùm — FIG006 tự chọn A–C, bỏ S–C), chấm, nhãn chữ `?` (FIG006: 5/7 nhãn).
- Đã bỏ thử nghiệm "gợi ý số đo từ giao hai đường": gợi ý sai (dời chấm C sang giao điểm khác) nên không đưa vào.
- kiemthu: loại ca `g0_spec` (`2B_spec_FIG003anh2`, `2B_spec_FIG006`); `hinh_trung` không in lặp cùng một ảnh.
- CHƯA kiểm bằng một model cấp thấp thật: mới chạy mô phỏng (tôi đóng vai model, cố ý cho số đo lệch 2–5 px; FIG006 xong sau 3 lượt sửa).

## Mới 11a (tối ưu quy trình — người dùng duyệt 2026-11-11: "bỏ hẳn nháp, thực hiện theo đề xuất")
- **BỎ loại `nhap`** (bản nháp tự động 07l–07o) và `nhap_tudong.py`, `nhap_ve.py`, `do_net.py`, `do_doan.py`: hình ra nham nhở, chỉ số khớp nét cao nhưng không phản ánh chất lượng nhìn, phần nhận vân làm hỏng hình lưới. Hình khối luôn dựng bằng mô hình 3D (`mohinh3d` + `sgk_tikz`).
- **g0check `CHÙM NÉT`** (thay cửa "nét phải có mực gốc" 07p đã bị nới ngưỡng mà vẫn lọt lỗi): bản vẽ nối X–Y mà gốc có mực rõ hơn theo X–Z lệch < 4° (hơn ≥ 0,10, Z chưa vẽ tới) → CHẶN. Bắt đúng lỗi FIG006 vẽ S–C thay A–C; mọi ca FIG006 cũ trong `kiemthu/` (đều chứa nét S–C sai) nay báo lỗi này — chuẩn đã cập nhật, ca `2B_g0_FIG006_dung` dùng bản vẽ đã sửa.
- Giữ từ 07p/07q: cửa **DẤU GÓC VUÔNG trùng mực gốc**; `H.soc` (gạch sọc bằng nét thật); mẫu `ff_2B_FIG003_lang_tru_example.py`; sửa lớp tô FIG006.
- **Soi trước BẮT BUỘC**: `soi_truoc.py PKG F --cfg CFG --diem "…"` ghi biên bản `CFG/soi/F_truoc.txt` (tấm ×6 + danh sách nét + chùm nét); figflow CHẶN hình `g0` chưa có biên bản.
- **Soi sau không còn tự khai** (`soi_da_xem` bỏ): máy chấm khớp nét từng ô (`F_soi_sau.json`), ô < 0,85 phải có `soi_ghi_chu: {"<tên ô>": "đã soi: …"}` riêng — thiếu ô nào chặn ô đó. Mẫu `figplan_2B_soi_example.yaml`.
- **`hinh_trung.py` (MỚI)**: tìm hình đã có script trong kho gói cũ / `kiemthu/hinh` + in phép quy đổi tọa độ. Thử: ảnh lăng trụ 938×774 người dùng gửi khớp 0,98 với FIG003 cũ (tỉ lệ ×1,499) — lẽ ra không phải đo lại.
- `soi.py` (kính lúp ×8 của g0check) GIỮ: nó mang phép đo chặn số đo khai sai, không chỉ là ảnh.
- **`QUY_TAC_G0.md`** tách từ `QUY_TAC_VE_HINH.md` (file cũ vượt cỡ đồng bộ project); `sync_check` 5 tài liệu. Quy tắc mới G0.17 (kỷ luật quy trình), SKILL mục 11 (một phiên bản mỗi phiên).
- Ca kiểm thử mới: `2B_g0_FIG006_chum_net_SC`, `2B_g0_FIG003anh2_dung`, `2B_g0_FIG003anh2_dau_vuong_sai`.

## Mới 07k (khắc phục hạn chế của 07j — người dùng yêu cầu 2026-11-07)
- `khung.kieu_gach` (MỚI): đo KIỂU + MẬT ĐỘ vùng gạch/lưới bằng phổ Fourier (họ nét: ∠, chu kỳ, mật độ); `khung.so_sanh` đo lại trên bản vẽ → CHẶN thiếu họ nét chính (gốc 1–2 họ) hoặc mật độ ngoài [0,5; 2]; gốc ≥ 3 họ (moiré) chỉ QA. Vùng nét to thưa không còn bị coi là gạch (FIG013).
- figplan `g0: luoi` (MỚI): hình lưới vẽ bằng nét — khung + so kiểu/mật độ, không đòi mô hình 3D; cautruc bỏ kiểm liền/đứt trong vùng lưới; `figplan_2B_example.yaml` (FIG016 luoi, FIG013 khoi). FIG016 chạy trọn chuỗi script → cautruc → g0 → nhan → kiemke → install.
- `kiemke`: dải mực mảnh sát mép ảnh gốc (rìa nền xám/viền) tự chỉ QA, không CHẶN, không tính vào tổng thặng dư (FIG013 hết cần `kiemke_bo_vung`).
- `sgk_2B_g0.py`: nhãn y của FIG013 về đúng chỗ gốc (569; 133,5) (trước đây lệch 18 px).
- Ca kiểm thử mới: `2B_g0_FIG016_luoi_dung`, `…_luoi_thua_nua` (bỏ nửa nét → CHẶN), `2B_g0_FIG013_dung`, `kiemke_FIG013_mep_anh`; 5 ca FIG003 ghi lại (chỉ thêm dòng QA đo gạch, LỖI không đổi).
- Chưa làm: khung.py không tách được nhãn y của FIG013 (dính mũi tên); chưa có OCR nhãn; phổ gạch moiré (scan lưới ~2–3 px) máy không tin.

## Mới 07j (lưới mắt cáo — người dùng duyệt FIG016 2026-11-07)
- `luoi_tamgiac.py` (MỚI): dựng lưới của vật thể đáy tròn, thiết diện ⟂ Ox là tam giác (cạnh bên, dây đáy, cung đỉnh, elip đáy, viền ngoài tiếp xúc — tất cả tính từ MÔ HÌNH 3D) và `khop()` khớp khung 3D vào mực gốc bằng bình phương tối thiểu. Mẫu: `sgk_2B_g0.py` FIG016 (độ lệch TB so với gốc 0,03–0,6 px; chồng hình 91,6% / 92,3% ở 1 px, 98% / 99,7% ở 2 px). Bản mẫu cũ `sgk_2B3d_example.py` FIG016 (gạch sọc, mất lưới) bỏ dùng.
- `chonghinh_do.py` (MỚI): đo độ khớp bản vẽ so với gốc (precision/recall theo dung sai px gốc + ảnh diff đỏ/xanh); hình nền xám đặt ngưỡng gốc ≈ 120.
- QUY_TAC G0.13: hình lưới/gạch dày mà `khung.py` chưa đo (giai đoạn 2) — cách làm bằng mô hình 3D, hình khai `mau: toan` KHÔNG `g0` (kiểm bằng cautruc + nhancheck + kiemke).
- Chưa làm: `khung.py` còn đọc lưới thành 31 đoạn + nhãn ảo (FIG016) và không nhận elip đáy; `kiemke` báo nhầm viền nền xám đổ bóng của FIG013 (khai `kiemke_bo_vung`); nhãn "y" FIG013 nhỏ hơn gốc (cỡ 9 pt, gốc đậm lớn hơn).

## Mới 07i (nhận thiếu — người dùng yêu cầu 2026-11-07)
- `kiemke.py` (MỚI): kiểm kê mực gốc chưa có trong bản vẽ, không phụ thuộc bộ nhận diện (QUY_TAC G0.12); figflow loại `sgk` gọi sau `nhan`; figplan `kiemke_bo_vung` + `kiemke_ly_do` / `kiemke_bo`.
- `lop.py`: miền tô màu DÀY không còn bị coi là nét (FIG001: mực 64 143 → 10 528 px, hết nét giả); khóa mới `muc` (định nghĩa mực duy nhất), `nua`, `cham_mau`.
- kiemthu tầng 2: +7 ca `kiemke_*`; chuẩn `2B_g0_FIG004_dung` đổi một tọa độ trong dòng QA (hệ quả lop).

## Mới 31c (tốc độ, token)
- `onepass --hinh`: chỉ chạy lại bước hình (4d) + pack trên V2 có sẵn (~10 s) — dùng sau `figflow duyet` hoặc khi chỉ sửa spec/script hình. Cuối lượt in `thời gian:` từng công cụ. Lượt đủ của một đề ~30 s: chạy foreground, không chạy nền rồi chờ.
- `review_view.py main.tex`: bản đọc gọn để rà toán (ít hơn ~1/3 token), có số dòng main.tex cho mỗi câu.
- `mathdb_convert`: tiêu đề `PHẦN I./II./III.` của đề thi nhận mặc định (không cần `HEADING` trong cfg); đáp án TN đọc mặc định cả "Chọn B" cuối dòng; lời giải và gạch chân khác nhau → cờ `answer_conflict` + CẢNH BÁO. Mẫu cfg đề thi tối giản: `cfg_4_2_example.py` (thay `cfg_4_1_example.py`).
- `figflow`: script loại 9/11 ở CFG import được `tay`/`imgprint`/`scene_icons` (PYTHONPATH = tools), không phải chép vào CFG.
- `format_fix`: `ds_label_bold` (nhãn ý Đúng/Sai luôn **a)**…**d)**), `part_heading`; `walk.py`: nhãn WMF nội dòng trong `w:pict` giải mã thành LaTeX.
- QUY_TAC mục 0 "Thẻ nhanh": đọc thẻ + mục của loại hình đang làm thay vì cả file.

## Mới 30b
- `scene_icons`: thêm icon `bird` (chim bói cá: đầu to, mỏ dài, cánh chữ V) và `fish` (thân thoi, vây lưng, đuôi chữ V); hàm `icon_px(name, at, width_px, u, orig_heading, heading_px)` để script loại 9/11 dùng icon theo pixel ảnh gốc, có kiểm R3 (mẫu: `redraw_4_1_example.py`, FIG007).

## Mới 30a
- `figflow` loại 11: sửa lỗi khi main.tex có dòng metadata `%[…]` đầu file (xelatex báo hai `\documentclass`), tự thêm TikZ vào bản thử; báo lỗi biên dịch đúng thay vì `KeyError: 'thieu'`.
- `check_db`: đáp án TN suy từ khớp nội dung phương án (`loigiai_khop_phuong_an`) không cần chữ cái xuất hiện trong lời giải.
- Mẫu mới `*_4_1_example.*` (đề ôn tập TN/ĐS/TLN — cfg nay là `cfg_4_2_example.py`; hình loại 6, 9, 11: `redraw_4_1_example.py` ảnh ghép + ảnh phòng nền làm nhạt + lớp toán TikZ).

## Mới 25x
- Hình: **chồng hình > đọc được > đúng đề** (QUY_TAC G13–G17). figflow chặn: điểm bị nắn dời xa gốc (`chong_hinh`), nét gốc chưa khai (`net_goc`), vùng che giấu nét gốc (`khong_che`); loại 11 render + chồng hình (`tay.py`).
- `dukien.py`: đọc dữ kiện hình từ chữ của đề → dòng QA khi gốc khác đề. `coord_check`: tọa độ theo cạnh `a` (a = 1).
- Tiết kiệm token: `compare` chỉ dựng ảnh hình mới đổi; `figflow.py duyet`; onepass giữ checklist, in gọn. `selftest_25w.py` kiểm sau mỗi lần sửa tool.

## Mới 25t
- `coord_check.py`: figflow loại 6 có thêm bước `toa_do` — khớp hình học đã nắn với tọa độ số trong đề/lời giải (phép chiếu song song), lệch > 3% thì chặn và chỉ điểm nghi sai.

## Mới 25s
- R9b (`scene_icons`): vectơ gắn vật bị che sau khi đã thu nhỏ vật → tự kéo dài ≤ 8% nếu spec khai `vec_len: free`; vectơ chạm vectơ khác không kéo (trừ khi khai `group`).

## Hiệu năng (25r)
- `figflow run` chạy các hình song song (`--jobs`, mặc định = số CPU); main.tex sửa tuần tự sau cùng.
- `pack`/`check_db`: XeLaTeX chạy lại chỉ khi log đòi; bản học sinh và thử giải nén chỉ 1 lượt; `main.aux` giữ ở thư mục làm việc nên đóng gói lại nhanh hơn.
- Đóng zip công cụ: `zip -r X.zip mathdb_tools_<ngày><chữ> -x "*__pycache__*"`.

## Nhật ký cũ chuyển từ MANIFEST (25u–16a)
- 25u: walk.py (SymbolPS F0DB = ⇔; bỏ drawing ẩn rỗng), run_all.py (HARMLESS_UNKNOWN thêm hidden_empty_drawing), figflow.py (set_main_ref dùng lambda, sửa lỗi \i).
- 25v: figflow.py (G13 dòng QA khi chưa kiểm toán học; G14 chặn nét gần trùng `net_trung`; G15 `lech_goc`; G16 loại 11 bắt buộc `quan_he` + assert), QUY_TAC_VE_HINH.md G13–G17 + 3 lỗi đã gặp (3.1.2).
- 25w: MÁY làm thay model (chạy tốt với model yếu):
  - dukien.py (MỚI): đọc dữ kiện hình từ chữ record (trung điểm, trọng tâm, hbh/vuông, hộp/lập phương, lăng trụ, giao, thuộc, song song, đều) và kiểm trên hình; sai -> in dòng luật cần thêm.
  - coord_check.py: tọa độ theo cạnh a (đặt a = 1).
  - geo_regularize.py: R.oblique(f, toa_do, tips, tach=True) dựng hình không gian từ tọa độ, tự tách nét gần trùng.
  - figflow.py: bước `dukien` (chặn khi sai), auto_reconcile (điểm dời theo dữ kiện -> tự miễn so nét quanh điểm + tự dời nhãn), net_trung dùng tọa độ 3D.
  - QUY_TAC_VE_HINH.md: thứ bậc Đúng đề > Đọc được > Giống gốc; sửa G3/G15/G17 cho hết xung đột; bảng "máy làm / model chỉ cần".
  - selftest_25w.py (MỚI): chạy sau mỗi lần sửa tool.
- 25x: THỨ BẬC chồng hình > đọc được > đúng đề (thay 25w).
  - figflow.py: `chong_hinh` chặn điểm bị nắn dời xa gốc; `net_goc` chặn nét gốc chưa khai (hai nét sát nhau); `khong_che` chặn ignore/skip che nét gốc;
    dữ kiện đề/tọa độ khác gốc -> chỉ QA; loại 11 render + so chồng (≤ 6%, ảnh FIG_chong.png); bỏ tự dời theo đề (auto_reconcile).
  - tay.py (MỚI): vẽ tay theo pixel ảnh gốc, có khung để máy chồng hình.
  - Tiết kiệm token: compare chỉ dựng ảnh hình MỚI ĐỔI; lệnh `figflow.py duyet PKG --cfg CFG FIG,..`; onepass giữ checklist đã duyệt và in gọn (chỉ QA/CHẶN);
    bỏ dòng nhắc grid; khóa ghi chú figplan (qa_da_bao, cau...) không bắt chạy lại.
- 25y: chỉ tài liệu — QUY_TAC mục 1 (thứ tự ưu tiên chồng hình > đọc được > đúng đề), RUNBOOK, README, SKILL 4.2, docstring figflow theo 25x.
- 25z: rà hết chỗ còn "nắn theo đề": QUY_TAC 4.5 + mục 8, RUNBOOK bảng lỗi (thêm thông báo 25x), GEO_TIKZ_SPEC_FORMAT, PLAYBOOK, ví dụ 3_1_1 (rules + spec FIG011/FIG012 giữ như gốc), docstring R.oblique.


30a thêm: fixes_4_1_example.yaml, figplan_4_1_example.yaml, geo_spec_4_1_example.yaml, regularize_rules_4_1_example.py, redraw_4_1_example.py
31a: walk.py (WMF trong w:pict). 31b: format_fix.py ds_label_bold, part_heading; bỏ luật label_bold_removed ở ff_3B/ff_4B. 31c thêm: review_view.py, cfg_4_2_example.py (bỏ cfg_4_1_example.py); sửa onepass (--hinh, thời gian), mathdb_convert (PHẦN, Chọn X, answer_conflict), figflow (PYTHONPATH script).
31d: geo_tikz.py — `ellipses` (đĩa/đáy tròn: nửa trước/sau, depth, fill), điểm `{elip: D, deg|px}` và `{offset: [P, [dx, dy]]}`; check thêm `ELIP_LECH`, `CANH_LECH` (tâm nét theo pháp tuyến, bắt đầu mút lệch vài px), kiểu nét của cạnh trong vùng tô đọc trên mực đậm. geo_regularize.py R.get cho điểm dựng không có px. QUY_TAC V1.9 (G16b + elip loại 6), GEO_TIKZ_SPEC_FORMAT. Mẫu *_4_3_example.*. Hồi quy: selftest, selftest_25w, spec_vector_8fig (8/8 ĐẠT), 4.3 (11/11).
31e: format_fix.py luật `dot_mul` (mặc định: dấu chấm làm dấu nhân → \cdot; giữ cuối câu, tên khối; số.số mơ hồ → `dot_ambiguous`). SKILL mục 3, CACHE. fixes_4_3_example.yaml bỏ A9 (nay là format-fix).
31f: sync_check.py (MỚI) — mã băm 4 tài liệu quy tắc, so bộ trước/project, sinh SYNC_STATE.md; SKILL mục 0: tự đồng bộ project + bộ nhớ trong cùng lượt, không chờ nhắc; RUNBOOK 5a.
31g: mathdb_convert.py `SOL_LINE` nhận tiêu đề "Lời giải" Word tách thành `\textbf{Lời}\textbf{~}\textbf{giải}` (trước đó 4.4 TN1–4 bị coi là không có lời giải). Tài liệu: chỉ đổi chữ phiên bản; CACHE thêm một bẫy.
31h: ưu tiên mã .py, giảm suy luận của model (chạy tốt với model cấp thấp):
  - format_fix.py: `label_merge` gộp \textbf liền nhau (sau luật ff.py); luật ff.py khớp sai số lần -> CẢNH BÁO + QA/FF_SKIPPED.txt, không dừng lượt; số lần '*' = mọi chỗ.
  - mathdb_convert.py: nhận "Lời giải" trên dòng đã gộp in đậm (cả `Lời}~\textbf{giải`); đáp án TLN từ "Đáp án:/Đáp số:/Trả lời:" ở ĐỀ hoặc lời giải (tln_answer, bỏ bọc \textit/\textbf, dài tới 220); cờ `loi_giai_rong`.
  - walk.py: nhãn MathType nổi trên ảnh (position:absolute + w:drawing cùng đoạn) -> floating_label_dropped.
  - coord_check.py: đọc nhãn bọc {\small $..$}.
  - scan.py: mục "Lời giải RỖNG" + khối no_solution_expected dán sẵn; liệt kê đáp án TLN máy đọc; dòng MODEL_CAN_LAM.
  - review_view.py: dòng `» ID · đáp án … · cờ …` dưới mỗi câu (--no-meta để tắt).
  - onepass.py: mọi điểm dừng in MODEL_CAN_LAM + LỆNH TIẾP (lệnh chép chạy); mã thoát 0/1/2.
  - mkfix.py (MỚI): tạo mục fixes.yaml từ số dòng; tự chép old nguyên văn, tự mở rộng tới duy nhất, tự đánh số A#.
  Hồi quy: 4.4 với cfg tối thiểu (không ff.py, không answer_for, không mục sửa nhãn O) ra main.tex giống gói 31g (chỉ khác danh sách A# và đáp án TLN4–5 lấy nguyên văn nguồn); selftest_25w ĐẠT.
31i: tiếp tục chuyển suy luận sang mã:
  - oxyz_check.py (MỚI): sympy tính lại đẳng thức vectơ/điểm Oxyz (\vec{AB}, tổ hợp, tích có hướng, tích vô hướng, độ dài) -> QA/OXYZ_CHECK.md (KHỚP/KHÁC); `--selftest` (lỗi thật 4.2 TLN4, 4.4 DS2). onepass bước 3b.
  - onepass --scan [--id-prefix --lop --chuong]: sinh CFG mẫu (db.py có no_solution_expected, figplan.yaml, nhap/ spec nháp detect, ảnh lưới); chạy đủ chặn khi db.py còn 'TODO'.
  - figflow compare: checklist tự điền mục đo được (_tu_dong), in "CẦN NHÌN"; report ghi "Câu 2 (TN02)".
  - review_draft.py (MỚI): REVIEW nháp + dòng TÓM TẮT (onepass gọi cuối lượt).
  - hoiquy.py (MỚI) + hoiquy/4_4 (ca mẫu đầu tiên: cfg, CHECKLIST đã duyệt, chuẩn): chạy lại đề mẫu, so main.tex/fig/đáp án; nguồn docx+pdf ngoài zip (--nguon).
  Hồi quy 31i: 4_4 KHỚP (chạy 2 lần liên tiếp giống nhau); thử bỏ A1 -> KHÁC đúng chỗ. oxyz_check --selftest ĐẠT; selftest_25w ĐẠT.
31j: quy trình chỉ 3 file (zip công cụ, docx, pdf) -> nguồn đề mẫu NẰM TRONG zip: hoiquy/<ca>/nguon/<ca>.docx|.pdf (byte gốc; qpdf nén lại không giảm).
  - hoiquy.py: mặc định đọc nguồn trong zip (--nguon thành tùy chọn); --kiem (liệt kê, kiểm đủ file, giới hạn 4 ca / 6 MB); --them (thêm ca từ đề vừa chuyển: chép nguồn + cfg + checklist đã duyệt, ghi chuẩn; vượt giới hạn -> từ chối).
  - Ca hiện có: 4_4 (1,30 MB). Hồi quy 31j: 4_4 KHỚP; thử --them rồi chạy lại ca thử: KHỚP.
  - Zip công cụ ~2,4 MB (trước 1,1 MB).
31k: chỉ tài liệu — bỏ quy tắc "mỗi chat chỉ tải 3 file" khỏi SKILL mục 0 (người dùng: không cần chặt chẽ như vậy); giữ nguồn đề mẫu trong zip. Mã không đổi; hồi quy 4_4 KHỚP.
31l: kiểm thử theo TÍNH NĂNG, không theo cả file (chạy được cho rất nhiều đề):
  - taomau.py (MỚI): `tudong` cắt từng câu của docx thành docx nhỏ (numbering.xml nhận nhãn Câu tự đánh số; phần chung tách vào kiemthu/khung/), ca hàm (đáp án TLN, tiêu đề Lời giải), ca hình (spec_r + ảnh gốc); bỏ ca trùng (băm kết quả). `doan` cắt tay.
  - kiemthu.py (MỚI): 3 tầng — nho/ (walk + format_fix, hàm), hinh/ (geo_tikz build), hoiquy/ (onepass đầy đủ); báo loại tài liệu chưa có ca đầy đủ; --cap-nhat.
  - hoiquy.py: tầng 3 — mỗi loại tài liệu 1 ca (scan.loai_tai_lieu: de_thi / ly_thuyet / bai_tap), ca cùng loại thay ca cũ; bỏ giới hạn 4 ca/6 MB; cảnh báo ca > 4 MB. 4_4: loai de_thi.
  - scan.py: loai_tai_lieu + dòng "Loại tài liệu" trong SCAN.md; db.py mẫu ghi loại (by_kind dùng chung cho đề thi và tài liệu lý thuyết — mẫu 2_1B — sửa nhận định sai trong chat).
  - pack.py + onepass: gói giao kèm cfg/ (db.py, fixes, figplan, spec image_dir ../media/fig, rules, CHECKLIST_duyet.yaml); `--khong-cfg` để bỏ. Chuyển lại từ GOI/cfg: hình cùng mã băm giữ duyệt cũ (thử 4.4: một lệnh, main.tex giống hệt gói đã giao).
  Kho kiểm thử từ 4.4: 6 ca câu (17–37 KB), 8 ca hàm, 5 ca hình (17–38 KB), 1 khung — ~0,5 MB. kiemthu: tầng 1 14/14, tầng 2 5/5, tầng 3 1/1; thử tắt label_merge -> 3 ca KHÁC, tắt nhãn nổi -> TLN03 KHÁC. Chưa có ca đầy đủ: ly_thuyet, bai_tap.


## 31m (2026-10-31) — chỉ thêm kiemthu/
  - Thêm ca từ đề 01B (Nguyên hàm, loại ly_thuyet): nho/01B_TL25, TL36, TL39, B01, TL01 + 3 ca hàm (sol0–2). Không đổi quy tắc/công cụ. kiemthu: tầng 1 21/21, tầng 2 5/5.
  - Ghi chú nguồn 01B (xử lý bằng cfg, chưa vá công cụ): nhãn câu / "Lời giải" thụt lề bằng `\quad` → db.py định nghĩa REC_START/SOL_LINE; tiêu đề Dạng có công thức → db.py HEADING/heading_level; "giải" gõ tổ hợp (a+U+0309) → ff.py `unicode_nfc`.

31n: thụt lề, nhãn câu, phân số (yêu cầu người dùng)
  - format_fix.py: mã mới `indent_normalize` (bỏ \quad/~ đầu dòng; "Lời giải" ≥2 \quad → centering) và `label_norm` (nhãn `\textbf{Câu~N.}\quad \textbf{[Mức~độ~k]}~…`, chạy sau label_merge).
  - mathdb.sty 1.2: `\everymath{\displaystyle}` (phân số/tích phân trong dòng cỡ đầy đủ) + `\linespread{1.18}`.
  - SKILL §3 thêm 2 mã, §8 ghi quy tắc hiển thị. kiemthu: cập nhật chuẩn 11 ca (chỉ khác ở nhãn câu — cố ý); thêm ca tầng 3 `01B` (ly_thuyet). Tầng 1 21/21, tầng 2 5/5, tầng 3 2/2.
31o: đánh số 1..N + ghi chú SGK, ký hiệu tích phân như SGK (yêu cầu người dùng)
  - mathdb.sty 1.3: `\int` → `\int\limits` (cận trên/dưới xếp trên–dưới dấu ∫), bỏ khe giữa tên hàm và ngoặc lớn (`\mathopen{}\left`).
  - format_fix.py: mã `differential_upright` (`\mathrm{d}x` trong công thức có `\int`).
  - mathdb_convert.py: hook cfg `renumber_label(line, seq, section)` (log `renumber`), `%[source_label]` giữ nhãn gốc đầy đủ (vd. Bài 4.5). Mẫu: cfg_01B_example.py (cũng có REC_START/SOL_LINE/HEADING cho nhãn thụt lề `\quad`).
  - kiemthu: cập nhật 3 ca 01B (dx thẳng) + làm mới ca tầng 3 01B; tầng 1 21/21, tầng 2 5/5, tầng 3 2/2.
31p: quy tắc xuống hàng công thức dòng (yêu cầu người dùng: f(-3)+f(3) phải liền một hàng)
  - mathdb.sty 1.4: công thức dòng rộng < 0,5 dòng đóng khung `\hbox` (không ngắt); công thức dài chỉ ngắt ở quan hệ (`\binoppenalty=10000`, `\relpenalty=300`, `\tolerance=9999`, `\emergencystretch=3em`). 01B: 0 Overfull (trước 4). Không đổi code Python; kiemthu 21/21, 5/5, 2/2.
01q: sửa lỗi dấu chấm/phẩy rớt xuống hàng riêng sau công thức dòng đầu đoạn (người dùng báo 2026-11-01)
  - Nguyên nhân (mathdb.sty 1.4): công thức ngắn đóng `\hbox` rồi `\box` ở chế độ dọc khi đứng đầu đoạn → thành dòng riêng, dấu câu sau mở đoạn mới.
  - mathdb.sty 1.5: `\leavevmode` đầu `\mdb@m`. Đề 2B: hàng chỉ có "." 26 → 1 (đúng chỗ, sau khối `cases`), 18 → 17 trang, 0 Overfull.
  - kiemthu.py: tầng 4 (2 ca `sty_*`, biên dịch thử mathdb.sty; bản 1.4 bị KHÁC). kiemthu 21/21, 5/5, 2/2, 2/2.
01r: thêm ca kiểm thử từ đề 3B "Nguyên hàm Đúng/Sai" (người dùng giao 2026-11-02) — chỉ thêm `kiemthu/` + `hoiquy/`; công cụ và quy tắc không đổi
  - tầng 1 +9 ca (`nho/3B_*`: câu có sửa nguồn + câu đầu loại DS), tầng 3 loại `ly_thuyet`: ca 01B → 3B (BBT loại 4 vẽ lại bằng bbt_tikz, `ff.py` luật `ds_label_bold` cho nhãn `d)\textbf{~}`/`a) ` đầu dòng). kiemthu 30/30, 5/5, 2/2, 2/2; còn thiếu ca đầy đủ loại `bai_tap`.
02a: thêm ca kiểm thử từ đề 4B "Câu hỏi trả lời ngắn" (nguyên hàm, 26 câu TLN; người dùng giao 2026-11-02) — chỉ thêm `kiemthu/`; công cụ và quy tắc không đổi
02b: SKILL mục 6 — câu trùng chỉ khi số liệu giống hệt; chỉ thay số là câu khác (người dùng giao 2026-11-02). Gói 4B đổi tiền tố ID → `L12.C3.4BTLN` (tránh trùng `L12.C3.4B` của 4B_OnTap). Công cụ không đổi.

02c: đề 1B "Tích phân" (lý thuyết + 6 bài SGK, người dùng giao 2026-11-02). walk.py (OLE `PBrush` → hình; trường `INCLUDEPICTURE` vô hại, trường khác báo `field/<TÊN>`), run_all.py (HARMLESS `field_includepicture`), figflow.py (nạp TikZ vào main.tex khi cài hình đầu tiên), tabnorm.py (bảng chứa hình: giữ bố cục Word, `\raisebox{-\height}`). SKILL 4.1 + 5, QUY_TAC mục 8, RUNBOOK tiêu đề. Thêm `kiemthu/nho/1B_*` (4 ca), mẫu `redraw_1B_example.py` + `figplan_1B_example.yaml` (đồ thị phác loại 11 theo pixel gốc, `bo_vung` nhãn/đoạn nhạt), `approved_features.json` +48 mẫu. kiemthu 49/49, 5/5, 2/2, 2/2.

02d: góp ý người dùng sau khi xem gói 1B (2026-11-03): tabnorm.py — bảng 1 cột có viền chỉ viền ngoài (không kẻ ngang), đệm trong ô; bảng chữ|hình có đệm; figflow.py — hình đứng một mình trên dòng căn giữa `{\centering \input{fig/F}\par}`. SKILL mục 5 + RUNBOOK tiêu đề.
02e: đề 3B Bài 2 Tích phân, PHẦN II Đúng/Sai (Chương IV, 16 câu; người dùng giao 2026-11-04) — figflow.py: `cat: bo` trong figplan.yaml (khai `ly_do`) cho ảnh gốc không còn trong main.tex vì phần ĐỀ đã bỏ theo D1: run chỉ kiểm main.tex không còn dùng ảnh, gate/compare/report bỏ qua; tránh phải vẽ lại hình không dùng. Quy tắc không đổi. kiemthu 49/49, 5/5, 2/2, 2/2.

02f: đề 4B Bài 2 Tích phân, PHẦN III Trả lời ngắn (Chương IV, 24 câu, BBT + đồ thị vẽ tay; người dùng giao 2026-11-04) — chỉ thêm ca kiểm thử `kiemthu/nho/L12_C4_4B_*` (taomau tudong), không đổi công cụ; kiemthu tầng 1 73/73, tầng 2 5/5.
02g: đề 5B Bài 2 Tích phân, đề kiểm tra 01 (TN 1–15, ĐS 16–19, TLN 20–25; người dùng giao 2026-11-05) — vá: `fix_source` nhận ảnh `.jpeg/.jpg` khi vẽ lại hình (trước chỉ `.png`); `pack` ghi `%[change A#]` cả cho mục `regex:` mã A#; thêm ca kiểm thử `kiemthu/nho/5B_*`; kiemthu tầng 1, 2 đạt.
02h: đề 6B (Chương IV, 25 câu, 4 hình loại 11; người dùng giao 2026-11-05) — walk.py đọc `a:srcRect` (ảnh Word bị cắt) → `figs[].crop`; run_all.py ghi ảnh gốc nguyên bản vào `media/goc/` và ảnh đã cắt vào `media/fig/` (trước đây bỏ qua srcRect, ảnh dư vùng). Thêm ca `kiemthu/nho/6B_*` (taomau tudong). (gộp lên nền 02g, có sẵn vá `.jpeg` và `%[change]` regex.)
06i: đề 1B (Chương IV, Bài 3 Ứng dụng tích phân tính diện tích, 33 câu, 20 hình loại 11 + 3 BBT; người dùng giao 2026-11-06) — walk.py: trường Word có lệnh rỗng ghi `field_empty` (vô hại, run_all HARMLESS) thay vì CHẶN `field/?`; review_draft.py: `db.py` exec có `__file__` (trước nuốt lỗi → REVIEW ghi 0 mục nhóm 2 dù SOURCE_ISSUES có mục); RUNBOOK: module vẽ lại BBT/đồ thị phải tên `redraw.py`; QUY_TAC (02d): hình gốc màu nhạt cần `bo_vung`, gạch sọc đo góc/pha. Thêm mẫu `ud_lib.py` (Src.fit/trace, hatch_lines có `phase`), `redraw_UD1B_example.py`, `redraw_UD1B_bbt_example.py`, `cfg_UD1B_example.py`, `fixes_UD1B_example.yaml`, `figplan_UD1B_example.yaml`, `mkplan_UD1B_example.py` + ca kiểm thử `UD1B_*`.
06j: rà lại UD1B sau khi người dùng chọn A (2026-11-06) — các lỗi máy để lọt được chuyển thành luật/kiểm tự động (để model thấp hơn không phải tự tìm): format_fix `dot_mul` đổi `số.số` thành `\cdot` khi vế phải là `10^` hoặc công thức đã dùng phẩy thập phân (giữ khi vế trái là 0 / vế phải bắt đầu bằng 0); v3_compact: `eval_bar` (`\text{|}_{a}^{b}` → `\Big|_{a}^{b}`), `space_punct` (`).Chữ`), `word_linebreak` TỰ NỐI đoạn bị ngắt cứng khi đoạn sau bắt đầu chữ thường (chữ hoa vẫn chỉ lint); lint mới `lint_text_in_math` (`\text{(x}`, `\text{+1)d}`…) và `lint_int_no_d` (∫ thiếu vi phân); review_draft: mục "Máy phát hiện — CẦN XEM" (lint + dot_ambiguous còn trong main.tex), TÓM TẮT có `N lint cần xem`; onepass in MODEL_CAN_LAM khi N > 0. kiemthu: thêm HAM `dot_mul`/`compact`/`lint_math` + 8 ca `UD1B_*` (tầng 1: 102). Ca cũ không đổi đầu ra.
06k: người dùng duyệt đề xuất tối ưu cho model thấp (2026-11-06) + nhận xét hình UD1B (đường cong mấp mô, nhãn bị nét che). Mới: `eqcheck.py` (bộ đọc LaTeX→sympy riêng, không cần lark/antlr: tính lại mọi chuỗi bằng nhau có số kể cả tích phân |..| tách tại nghiệm; onepass 3c → V1/QA/EQ_CHECK.md; review_draft "Máy phát hiện" `eqcheck_KHAC`, bỏ qua câu đã ghi nhóm 2; `CFG/bo_qua.yaml`); `onepass --chon-a [CÂU,…]` + spec `nhom2:`/`cho_duyet:`/`fig_a:` + `FIGS_A` (fix_source chỉ kiểm khớp mục chờ, mathdb_convert/review_draft bỏ SOURCE_ISSUES câu đã chọn, pack không ghi change cho mục chờ, ghi change cho fig_a đã chọn); `nhancheck.py` (nhãn đè nét / dính nhau theo khối chữ lấp khe, cách nét 30% chữ, ngưỡng tuyệt đối; tự dời ≤ 0,6 chữ qua `CFG/nhan_doi.yaml`; `muot`: gãy > 18°, lượn sóng); figflow loại 11 chạy nhancheck sau chong_hinh, tự dời 3 vòng, CHẶN khi còn lỗi; `tay.tron` (spline), `tay.Hinh.doi_nhan`. QUY_TAC V2.0 (G18), SKILL/RUNBOOK. kiemthu: HAM `muot`, `eqcheck` + 7 ca `UD1B_*` (tầng 1: 109). Ca cũ không đổi đầu ra.
06l: người dùng chọn hình "kiểu sgk" + yêu cầu so khớp nội dung theo cấu trúc (2026-11-06). Mới: `sgk_tikz.py` (dựng đồ thị/hình phẳng trong tọa độ toán, kiểu chung `mdb …`; `H.khop(O, ux, uy)` khai phép đổi sang ảnh gốc; tự áp `nhan_doi.yaml`; nhãn `nen=True`; `ve_truc`), `cautruc.py` (so cấu trúc 7 điểm với ảnh gốc: tách chữ tự động + `chu_vung`, bỏ lòng miền tô, phân loại thiếu ở đầu nét/giữa nét/chi tiết nhỏ, hành lang 2 ngưỡng theo cỡ hình, khớp lại phép đổi từng trục, liền/đứt, vạch chia, miền tô; ảnh FIG_cautruc.png). `mathdb.sty` v1.6 (bộ kiểu tikz `mdb`). figflow loại `sgk` (script → cautruc CHẶN → nhancheck → cài); nhancheck đọc tọa độ không đơn vị (sgk), `muot` đổi theo x/y cm. QUY_TAC V2.1: G13 "khớp nội dung > đọc được > đúng đề", G19 mới, bảng loại `sgk`. Mẫu `sgk_UD1B_example.py`, `figplan_UD1B_example.yaml` (17 hình UD1B chuyển sang sgk), bỏ `redraw_UD1B_example.py`.
06m: đề 2B "Ứng dụng tích phân tính thể tích" (31 câu, 30 hình; người dùng giao 2026-11-06) — figflow.py: `run` tạo `GOI/fig/` nếu thiếu (lỗi FileNotFoundError khi mọi hình là `imgprint` fallback). Mẫu mới `sgk_2B_example.py` (10 hình loại sgk: hình phẳng không trục, hai đường tròn, nón quay quanh Ox có trục z xiên + elip đáy + nét đứt đậm chồng trục, đồ thị phác làm trơn polyfit). RUNBOOK + QUY_TAC: 2 dòng lỗi hay gặp (nét đứt chồng trục, elip hẹp mấp mô). kiemthu: +12 ca tầng 1 (`nho/2B_THETICH_*`); tầng 1 122/122, tầng 2 12/12, tầng 3 2/2, tầng 4 2/2.
06n: đề 2B — vẽ lại 20 hình khối còn lại (người dùng giao 2026-11-06). Loại `sgk` chế độ pixel cho hình khối vẽ phẳng có elip/miền tô/thiết diện tô (mẫu `sgk_2B3d_example.py`, 20 hình: trụ, nón cụt, cầu, chỏm, lều parabol, giao hai 1/4 trụ, lăng trụ/hộp/chóp có thiết diện). cautruc.py: nét nằm trên/sát miền tô của gốc không xét liền/đứt (chỉ QA); `nen_xam` (nền xám trang trí không màu coi là nền). figflow.py: truyền `nen_xam`, tùy chọn `luon_cho_phep` (bỏ lỗi lượn sóng khi dáng lượn là của gốc, giữ lỗi gãy), thông báo LƯỢN SÓNG tách khỏi MẤP MÔ. QUY_TAC thẻ nhanh mục 4 + RUNBOOK 3 dòng lỗi hay gặp.
06o: người dùng chốt quy tắc vẽ lại hình minh họa 2D/3D sau khi phát hiện lỗi 2B (FIG003 chân đường cao, FIG006 C ngoài đường kính) (2026-11-06). QUY_TAC V2.2: mục G0 (phạm vi; chép giống bố cục, chỉ sửa khiếm khuyết; giữ màu gốc + kiểu gạch; độ dày nét theo kho; cỡ chữ nhãn quy đổi theo gốc, sàn 7 pt; tiêu chí hoàn thành 4 điểm; quan hệ 3D trên mô hình 3D; nhãn đè phân tích gốc/bản vẽ, không tự dời; máy dựng khung trước, model không miễn kiểm; duyệt 1 hình/trang; tiết kiệm token; trạng thái công cụ). sgk_tikz: tô theo đúng thứ tự gọi (lỗi to_poly). Gỡ: figflow `luon_cho_phep`, cautruc bỏ-xét-liền/đứt cạnh miền tô (06n). `sgk_2B3d_example.py` gắn cảnh báo KHÔNG ĐẠT G0. Bộ dựng khung, mô hình 3D chung, kiểm quan hệ/nhãn/màu: lượt vá sau.
06p: G0 giai đoạn 1 (người dùng duyệt bước 1, 2026-11-06). Mới: `mohinh3d.py` (mô hình 3D tối thiểu: khung trực chuẩn/khớp phép chiếu, dựng chân vuông góc, tịnh tiến, giao, đường tròn, dấu góc vuông 3D), `khung.py` (khung gốc: màu tô, gạch, chấm, nhãn + cỡ pt, đoạn liền/đứt, elip; `goc_de` so nhãn đè với gốc), `g0check.py` (cửa chặn G0: quan hệ 3D > 1 px, lệch gốc > ngưỡng, nét/chấm gõ tay gần điểm có tên, dấu góc vuông, nhãn/chấm/màu so khung; `quan_he_goc_sai`/`giu_goc` máy kiểm lại trên gốc), `sgk_2B_g0_example.py`. figflow: bước `g0` (figplan `g0: khoi|phang`), hình G0 không tự dời nhãn (máy phân tích gốc sạch/đè), `cautruc_mien` cần `nguoi_dung_duyet`. sgk_tikz: `H.mo(M)`, `mau=` cho tô/nét/nhãn, `co=` cỡ chữ, kiểu tô thô (pattern). cautruc: liền/đứt theo ngưỡng mực riêng từng nét (nét đứt trên mép miền tô). kiemthu: loại ca `g0`, 9 ca `2B_g0_*` (2 đúng, 7 sai kiểu 06n).
06q (2026-11-07): người dùng chốt nét chạm/hở theo mắt người + quy tắc màu (hình toán đen trắng, hình minh họa màu đơn giản hóa). Mới `cham.py` (bảng chạm/hở từ xương nét gốc theo bề dày gốc; kiểm bản vẽ). khung: mực mở rộng (nét/chữ màu, nét xám nhạt, bỏ khối dày), gạch một chiều thưa (đoạn song song), bảng `noi`, chấm: chỉ CHẶN khi lệch 3–8 px (đầu mũi tên đặc → QA), `render_ban_ve`. g0check/khung: figplan `mau: toan|minh_hoa` bắt buộc; toán → xám + thứ tự đậm nhạt + không màu nét/chữ; minh họa → ΔE ≤ 20. sgk_tikz: `xam(h, lech)`, `to_poly(..., xam_cua=)`. cautruc: liền/đứt theo luma; báo theo đoạn. Hiệu chỉnh trên 30 hình 2B: crossing-number thay đếm láng giềng (bậc thang chéo làm sai hàng chục điểm), sàn nét lố 2,5/4,5 px, bỏ khe theo nhịp nét đứt và chỗ bị chấm/chữ/khối dày che, chạm đạt ≤ max(0,5 px; 0,5 nét mới), hai nét < 20° giữ khoảng tâm ±2 px, hở cần khe ≥ min(1,5 nét mới; 0,8 khe gốc) ≥ 1 px. Kết quả: gốc 484 chỗ nối (429 chạm, 49 hở, 6 chưa chắc); bản 06n 10 chỗ sai (8 thật, 2 nhầm: nhãn cạnh chấm FIG002, ảnh nhòe FIG004). Ca kiểm thử: `2B_g0_*` ghi lại (mau: toan), thêm `2B_g0_FIG006_toan_to_mau`, `2B_g0_FIG003_cham_ho`, bỏ `2B_g0_FIG006_mau_xam`; `UD1B_ct_FIG008_kieu_net` đổi chữ báo lỗi (theo đoạn).
07a (2026-11-07): vẽ lại 2B đợt 1 (FIG001–006) theo G0/G0.11 + quy tắc màu; hiệu chỉnh máy theo lỗi gặp thật. Mới `donet.py` (đo gốc: đường tâm nét `canh` + `giao`, `hop_hop` khớp hình hộp 8 đỉnh, `elip_khop`, `vien` biên miền tô spline tuần hoàn, `cham_mau`, `cat_dung`). cham: đầu mút hở gốc không ứng nét nào của bản vẽ (chữ dính nét: 'h' FIG002) → QA thay vì HỞ→DÍNH; nét gốc dày/mờ ≥ 8 px (`DAY_MO`): chỗ hội tụ nới thêm 1,5 bề dày (điểm nhánh xương lệch đỉnh thật, FIG004) — nét mảnh giữ nguyên (ca `2B_g0_FIG003_chan_go_2D` vẫn bắt CHẠM→HỞ 3 px). khung.goc_de: chữ màu nhạt không tách được (ảnh mờ) → lấy khối chữ màu tại chỗ; gạch nét đứt sát chữ tính là nét (trước: mảnh nhỏ bị bỏ → báo 'gốc sạch' sai). khung.so_sanh: THỪA MIỀN TÔ (miền tô bản vẽ trùm nền trắng gốc > 8%, co 3 px). cautruc liền/đứt: so với NỀN TẠI CHỖ (nét mảnh xám trên nền trắng rồi xanh đậm trên miền tô — FIG001 đọc nhầm thành đứt). Nhãn của đỉnh bị nắn đi theo đỉnh (cùng vectơ dời, G0.6). Ca kiểm thử mới: `2B_g0_FIG001_dung`, `2B_g0_FIG002_dung`, `2B_g0_FIG004_dung`, `2B_g0_FIG005_dung`, `2B_g0_FIG005_to_sai`.
07b (2026-11-07): người dùng duyệt đợt 1: FIG003 chân đường cao chưa đúng → giữ H như gốc (trong mặt đáy), chiều cao ảnh theo đường cao T1H, sai số nội tại 12 px của gốc dồn vào chấm h (O, chấm x, mọi đỉnh giữ như gốc); FIG005 giữ như hiện tại. figflow G0.6: QA nhãn đè như gốc kèm ĐỀ XUẤT dời chỉ trong lân cận chỗ gốc (≤ 0,6 chiều cao chữ, tính bằng tìm chỗ trống của nhancheck) — người dùng chốt.
07c (2026-11-07): người dùng yêu cầu công cụ để mắt model tin được ở mức vài px (chồng hình). Mới `soi.py` (kính lúp): mỗi điểm có tên một ô ×8 lưới 1 px gốc | bản vẽ | chồng; máy đo đặc trưng gốc: đầu mút nét dò theo phương nét (xương mực cùng phương, bỏ nét cắt ngang, che chữ/chấm chắc chắn, trừ phần mực chung với bản vẽ, trừ nửa bề dày nét gốc dày, khe cuối nét đứt khi gốc NGẮN hơn), tâm chấm đen/màu; bỏ qua chỗ ≥ 3 nét hội tụ, chỗ đổi liền/đứt. g0check: CHẶN khi số khai lệch số máy đo > 3 px (chấm 4) hoặc điểm dựng không `do` lệch > ngưỡng nắn; vùng gạch → QA. khung.render_ban_ve(k=). Hiệu chỉnh trên 2B đợt 1: bản 07a (H trên cạnh) bị chặn 13 px; 6 hình hiện tại 0 lỗi. Ca kiểm thử: `2B_g0_FIG003_dung` dựng lại từ 07b, bản cũ thành `2B_g0_FIG003_chan_tren_canh` (CHẶN); các ca 2B_g0_* ghi lại (thêm dòng SOI).

07d (2026-11-07): người dùng chốt — gốc tự mâu thuẫn chỗ nào vẽ như gốc chỗ đó, không cân bằng sai số: mohinh3d khung vẽ bám gốc (ba tuyến tính theo trục khung, khớp mọi điểm đo), điểm thuộc đoạn/đổi liền-đứt vẽ trên nét đã vẽ, tự giữ gốc khi lệch > 3 px; g0check: giu_goc/quan_he_goc_sai nhận khi gốc lệch > 3 px; soi bỏ qua đầu mũi tên, chạm kiểu T, nét gấp khúc đi qua điểm. Cập nhật chuẩn 15 ca 2B_g0_* (thay đổi cố ý theo quyết định người dùng; ca khai_goc_sai_bua: gốc lệch 7,4 px > 3 px nay được nhận là vẽ như gốc).

07e (2026-11-07): người dùng chỉ ra FIG006 C nằm ngoài đường kính EF; duyệt đề xuất nhãn theo lời khuyên; yêu cầu máy làm phần lớn, suy luận đủ dễ cho model cấp thấp. g0check: GIỮ GỐC bị chặn khi chỗ giữ lệch đặc trưng gốc máy đo > 1,5 px hoặc điểm thuộc đoạn mà trên gốc nằm trên nét (in số đo đúng); mọi đoạn thẳng giữa hai điểm có chỗ đo: đầu mút cách đường tâm nét gốc (donet.canh) > 4 px → CHẶN kèm do gợi ý. mohinh3d json ghi `tren`. soi trả `nets`. figflow: figplan `nhan_duyet_doi`/`nhan_duyet_giu` (G0: máy dời đúng đề xuất lân cận đã duyệt, nhan_doi.yaml của hình G0 dựng lại chỉ từ nhãn đã duyệt). Ca mới `2B_g0_FIG006_C_giu_sai_do`, `2B_g0_FIG006_F_lech_net` (CHẶN). Mẫu sgk_2B_g0_example.py: FIG006 C, F đo bằng máy.

07f (2026-11-07): người dùng thấy model khó xác định thành phần hình. Thêm `thanhphan.py` (chỉ đọc, không đổi cửa chặn): tại tọa độ lỗi in nét bản vẽ đi qua (liền/đứt, hai đầu = tên điểm mô hình), dải mực gốc theo pháp tuyến, ảnh `F_thanhphan.png`. Thử sửa `cham.py` (đo khoảng nét theo pháp tuyến, mặt cắt nhiều chỗ, chỉ so nét qua chỗ nối, bỏ chỗ nối trong khối chữ) — không gỡ được lỗi FIG011 và làm đổi ca cũ -> gỡ, cham giữ như 07e. FIG011 (scan mờ, nét gốc 4,6–7,6 px): 7 lỗi SÁT NHAU/CHẠM→HỞ lệch 2–5 px chờ người dùng quyết.

07g (2026-11-07): người dùng duyệt sửa khâu xử lý ảnh từ đầu. `lop.py` tách lớp (nét theo nền tại chỗ, mực màu theo từng sắc: nét màu / chữ màu, miền tô); `khung.py` bỏ chữ màu khỏi lớp nét của `cham` (FIG011: chữ "a" dính cạnh S0 hết báo); `duong.py` đường liền/đứt/giao của gốc; `thanhphan.py` in thêm đường gốc. Quy tắc dùng: RUNBOOK dòng (07g); QUY_TAC giữ bản 07f. Ca G0 FIG002, FIG004, FIG006×8 ghi lại chuẩn: LỖI không đổi, chỉ bớt dòng QA "chạm không có nét" do chữ màu. Bỏ thử nghiệm `dothi.py` (xương ảnh scan quá vụn).
07h (2026-11-07): `cham.py` SÁT NHAU đo gốc và bản vẽ cùng chỗ, cùng hai nét (`_ss_cung_cho`, trung vị 9 pháp tuyến); gốc dính đạt khi khe mực ở bề dày gốc < ngưỡng hở G0.11; gốc tách lệch 2–6 px → QA (G0.4). Ca mới `2B_g0_FIG011_sat_nhau_dung`, `2B_g0_FIG011_sat_nhau_tach`; `2B_g0_FIG002_dung` ghi lại (thêm QA, cố ý). Kiểm thử: tầng 1 122/122, tầng 2 32/32, tầng 3 2/2, tầng 4 2/2.

07j (2026-11-07): người dùng duyệt bản vẽ lại 2B FIG013/FIG016 và giao cập nhật công cụ -> thêm `luoi_tamgiac.py`, `chonghinh_do.py`; `sgk_2B_g0.py` thêm FIG016 (lưới 23 tam giác + 24 dây đáy khớp mực gốc); QUY_TAC G0.13 + dòng lỗi mẫu cũ FIG016; README/RUNBOOK. Không đổi figflow/khung/kiemke. Đánh giá: khung.py chưa đo lưới (giai đoạn 2), kiemke báo nhầm nền xám FIG013.
07i (2026-11-07): người dùng chỉ ra máy "liên tục nhận thiếu" -> chẩn đoán (nhiều bộ đo, bốn định nghĩa mực lệch nhau: chỉ 64% pixel mực FIG006 cả bốn bộ đồng ý; nhãn dính nét bị loại bởi max(w,h) > 45; cung/elip nét đứt không có bộ nhận; khối màu bị coi là nét). Vá: (1) `lop.py` tách miền tô DÀY (mở hình thái bán kính 3×nửa bề dày nét) khỏi nét, thêm `muc`/`nua`/`cham_mau`; (2) `kiemke.py` MỚI + figflow loại sgk bước `kiemke`; QUY_TAC G0.12, RUNBOOK, README. soi.py GIỮ định nghĩa mực cũ (đổi sang lop.muc làm tâm chấm lệch ~1,5 px, FIG004). Chưa làm: OCR nhãn, bộ nhận cung/elip đứt, nối khung.py/cautruc.py vào mực duy nhất (cần đo lại chuẩn các ca G0). kiemthu: tầng 1 122/122, tầng 2 39/39 (+7 ca kiemke_*), tầng 3 2/2, tầng 4 2/2. Rút gọn QUY_TAC mục 8 (bỏ 6 dòng nhật ký lỗi cũ 02c/06k/31c đã có quy tắc G16b/G18/G19) và mục G0.11 dòng thống kê hiệu chỉnh, để file đọc được một lần (< 25k token).

07k (2026-11-07): người dùng: tìm cách khắc phục hạn chế 07j. `khung.py`: `kieu_gach` (phổ Fourier → họ nét ∠/chu kỳ/mật độ), vùng nét to thưa không là vùng gạch, `so_sanh` so kiểu+mật độ gạch gốc↔bản vẽ (CHẶN khi gốc 1–2 họ mà bản vẽ thiếu họ chính hoặc mật độ ngoài [0,5; 2]; gốc ≥ 3 họ chỉ QA), `g0: luoi` bỏ chạm/hở trong vùng lưới; `cautruc.check(luoi=)` bỏ liền/đứt trong lưới; `figflow` nhận `g0: luoi`; `kiemke` dải sát mép ảnh → QA; `sgk_2B_g0.py` nhãn y FIG013 (569; 133,5); `figplan_2B_example.yaml`. Ca mới: 2B_g0_FIG016_luoi_dung/_thua_nua, 2B_g0_FIG013_dung, kiemke_FIG013_mep_anh. Cập nhật có chủ ý (người dùng yêu cầu): 5 ca 2B_g0_FIG003_* chỉ thêm dòng QA đo gạch (LỖI không đổi). kiemthu: tầng 1 122/122, tầng 2 43/43, tầng 3 2/2, tầng 4 2/2.

07l thêm: nhap_tudong.py (bản nháp hình tự động từ ảnh gốc), do_net.py (đo khớp nét đối xứng). README mục "Mới 07l".
07m: figflow.py (loại nhap), nhap_tudong.py (cfg_dir, fit_multi, chuỗi nét đứt liên tục, kiểm liền/đứt bằng mực), nhap_ve.py (MỚI), QUY_TAC_VE_HINH.md + RUNBOOK.md (dòng loại nhap) → 2 tài liệu đổi: chạy sync_check, project_write, cập nhật SYNC_STATE.
07n: nhap_tudong.py (xoa áp dụng mọi thành phần), README.md
07o: nhap_tudong.py (hatch/fill: miền tô vân & màu; overlay), README.md
07p: g0check.py (dấu góc vuông phải trùng mực gốc), sgk_tikz.py (H.soc gạch sọc thật), ff_2B_FIG003_lang_tru_example.py (MỚI), README.md, QUY_TAC_VE_HINH.md (G0.14) → 1 tài liệu đổi: project_write QUY_TAC + SYNC_STATE.
07p (tiếp): sgk_2B_g0.py (FIG006 A–C thay S–C), g0check.py (cửa nét có mực gốc), do_doan.py (MỚI), QUY_TAC G0.15.
07q: soi_truoc.py (MỚI), figflow.py (g0: soi sau + soi_da_xem), sgk_2B_g0.py (FIG006 lớp tô ABC), QUY_TAC G0.16, README.
11a (2026-11-11): người dùng duyệt tối ưu quy trình. XÓA: nhap_tudong.py, nhap_ve.py, do_net.py, do_doan.py (loại nhap bỏ hẳn). figflow.py (bỏ nhap; soi trước bắt buộc; soi_ghi_chu từng ô thay soi_da_xem), g0check.py (CHÙM NÉT thay cửa nét-có-mực), soi_truoc.py (tự chứa hàm mực + render; --cfg biên bản; F_soi_sau.json), hinh_trung.py (MỚI), sync_check.py (5 tài liệu), QUY_TAC_G0.md (MỚI, tách), QUY_TAC_VE_HINH.md, RUNBOOK.md, SKILL, README. kiemthu --cap-nhat (cố ý, người dùng duyệt cửa CHÙM NÉT): 2B_g0_FIG006_{dung,C_do_roi,C_giu_sai_do,cham_go_tay,khai_goc_sai_bua,toan_to_mau}; ca mới 2B_g0_FIG006_chum_net_SC, 2B_g0_FIG003anh2_{dung,dau_vuong_sai}.
11b (2026-11-11): người dùng: để model cấp thấp chạy được. MỚI: g0_dan.py (dẫn đường 6 bước), g0_spec.py (hình khối khai YAML), g0_spec_2B_FIG003_example.yaml, g0_spec_2B_FIG006_example.yaml, ca kiemthu 2B_spec_*. SỬA: soi_truoc.py (--tim máy tìm điểm, đọc CFG/soi/F_diem.yaml), figflow.py (figplan spec:), kiemthu.py (loại ca g0_spec), hinh_trung.py, QUY_TAC_G0.md (mục 18), RUNBOOK.md, SKILL, README.
11c (2026-11-11): người dùng gửi lại 07q và chỉ định làm nền. 11c = nội dung dòng 11a + 11b ở trên, phát hành chính thức và đồng bộ project (thay tài liệu của bản "11b" phiên khác — g0.py, khoi.py không có trong dòng này).
11d (2026-11-11): rà soát sau khi thử 2 đề luyện tập L12 C4 — chi tiết README "Mới 11d". File đổi: mathdb_convert.py, scan.py, format_fix.py, walk.py, run_all.py, onepass.py, figflow.py, nhancheck.py, sgk_tikz.py, cautruc.py, pack.py; MỚI deps_check.py. kiemthu: ghi lại chuẩn 18 ca tầng 1 (5B_*, 6B_*, L12_C4_4B_tln_*) — chỉ khác dòng tên tác giả nay tự xóa.

11e (2026-11-11): chạy trọn đề LT01 bằng 11d. figflow gate bỏ qua ảnh mồ côi (phần bị regex fix_source xóa). RUNBOOK: thêm dòng bỏ phần ĐỀ trùng.

11f (2026-11-11): vec_tikz.py MỚI — vector hóa hình minh họa raster thành TikZ (trace màu/nét/bóng, RDP + Bézier trơn); nhancheck nhận ảnh gốc .jpeg; mẫu cfg_vec_LT01/LT02. Áp dụng: LT01 FIG009–010, LT02 FIG005–009 (hết ảnh raster trong hai đề).

11g (2026-11-11): người dùng: "xây công cụ, model chỉ suy luận khi thật cần". so_mau.py MỚI (so bóng + màu cho hình màu, bắt buộc, bỏ quyền miễn); SO_SANH in màu; khoi_td.py MỚI (khối đáy elip + thiết diện: máy khớp phép chiếu, dựng từ mô hình 3D); tron_xoay.py MỚI (thùng: máy đo viền/đai/ván/elip); ve_may.py MỚI + figplan `may:` (không viết script); vec_tikz thêm net/sil. LT02 FIG005–007, FIG009 vẽ lại bằng máy.

12a (2026-11-12): người dùng chốt hướng mới "đọc đề, chủ động dựng hình, ưu tiên đúng đề, model cấp thấp chạy được". dung.py MỚI (goi_y / ve; mẫu do_thi, khoi_td, tron_xoay; cỡ in từ docx; khớp trục + đơn vị bằng đường của đề; đo gạch sọc; đặt nhãn tự động; so đề–gốc; so đáp án); figflow loại `dung`; dung_LT02_example.yaml; QUY_TAC_VE_HINH V4.0 (G13 đổi thứ bậc, G20), QUY_TAC_G0 (phạm vi: hình ngoài mẫu), RUNBOOK 2·0.

12b (2026-11-12): thử `dung.py` bằng Sonnet trên LT02 (2 lượt, không file mẫu, không đọc mã): lượt 2 khai đúng 9/9 hình ngay lần chạy đầu, trùng bản khai chuẩn. Vá theo chỗ vấp: khung khai báo của `goi_y` tự giải thích từng trường (truc, goc, ve, doan, elip_sinh, dai…); khối: khớp 3 hạt giống, chọn nghiệm có trục trùng nét trục gốc (bóng đối xứng cho nhiều nghiệm); đồ thị: tự cắt khoảng vẽ theo nét gốc, nới khung để đường chạm Ox (người dùng báo elip FIG010 không chạm trục), lấy mẫu dày ở tiếp tuyến đứng, miền gốc không tô -> bỏ cả biên + QA, nhãn công thức đặt xa đường khác, gợi ý mẫu theo hệ trục trên ảnh; tròn xoay: chỉ vẽ đường tròn ở chỗ phình. kiemthu chưa có ca cho dung.py.

12c (2026-11-12): người dùng: đơn giản hóa, tiết kiệm token, máy làm nhiều nhất. dung.py (goi_y phân loại BBT/bảng/biểu đồ/hình khối + tự điền figplan + đọc main.tex thô; ve chặn khung chưa điền, gốc khác đề không cắt theo nét gốc, so sánh không cỡ in), figflow.py (CHỜ VẼ cho ngoai_mau; tên hình lỗi trong tóm tắt run), onepass.py (--scan chạy goi_y; grid/detect chỉ hình không dựng theo đề), kiemthu.py (loại ca dung) + 8 ca kiemthu/hinh/dung_*; QUY_TAC_VE_HINH V4.1 (0a, G20.6), RUNBOOK 2·0, README. kiemthu: tầng 1 122/122, tầng 2 56/56, tầng 3 2/2, tầng 4 2/2.

12d (2026-11-12): người dùng chọn A (nhận ảnh chụp) và duyệt N1, chọn phát hành ngay. dung.py goi_y nhận ảnh chụp/tranh màu (nền trắng < 35%, ≥ 200 màu) -> figplan cat null + goi_y loại 10 (hoặc 7/8/9), không ghi khung đồ thị; la_bang đòi nền trắng ≥ 60%. Ca mới kiemthu/hinh/dung_goi_y_anh_chup (đề 2B thật: 3 ảnh chụp + bảng xét dấu). kiemthu tầng 2 57/57.
   quay_ox (N1, cùng 12d): quay_ox.py MỚI + mẫu `quay_ox` trong dung.py (khối quay quanh Ox: máy tìm trục, dò đơn vị + tham số đề không cho, elip hai đầu, trục z xiên, hai hình cạnh nhau, kiểu tô; nét khuất SGK); goi_y nhận bài quay quanh Ox (chặn hình phẳng chưa quay); ca dung_quay_ox_FIG018/FIG023/FIG028; thử Sonnet mù 6/6 dựng được (2 lượt).
12e (2026-11-12): người dùng duyệt N2. khoi_dd.py MỚI + mẫu `khoi_dd` trong dung.py (lăng trụ/hộp/chóp/chóp cụt/lều parabol của bài thể tích: RANSAC đỉnh bao + chamfer + quy ước SGK; lăng trụ xiên giữ như gốc + QA; trục Ox theo nét thò ra; Oxyz; nét khuất theo tia nhìn; nhiều thiết diện). goi_y định tuyến khoi_dd; kich_thuoc lấy width từ main.tex; quay_ox._kieu_to phân biệt tô xám/gạch tốt hơn. Kiểm: luyện FIG002/003/008 + thêm FIG004, kiểm FIG011/007 đạt; Sonnet mù 5/5. kiemthu +6 ca; dung_goi_y_tho cập nhật chuẩn (cỡ in từ main.tex).
12f (2026-11-12): người dùng duyệt N3 + đề xuất "hình có phương hướng tương đồng gốc". nem.py MỚI (khoi_dd kieu nem), huong.py MỚI (trục gốc, huong_truc, độ dài trục theo gốc, QA HƯỚNG KHÁC GỐC); dung.Ve neo (nhãn không nhầm điểm: sửa B′/h, D/O); nhan_goc α (cung là vật cản); máy tự: chữ không số → 1, đặt thiết diện theo gốc, tên đáy SGK, có/không trụ. Kiểm: N3 luyện FIG006/012 + kiểm FIG013; Sonnet mù 9 hình (lỗi lộ ra đã vá). kiemthu +4 ca; cập nhật chuẩn có chủ ý: dung_goi_y_khoi_dd (khung), dung_khoi_dd_FIG002/008/011, dung_khoi_dd_nem_* (hướng, nhãn, độ dài trục).
12g (2026-11-12): người dùng duyệt rà soát 12f ("ok, hãy thực hiện"). bieuthuc.py MỚI (tính biểu thức an toàn) thay eval ở dung, quay_ox, khoi_dd, g0_spec, coord_check, numcheck, oxyz_check; g0check/figflow/khung: lỗi ở cửa chặn → QA thay vì nuốt; dung.goc_png, donet.canh báo rõ; labelsize cache ra ~/.cache/mathdb (bỏ .labelsize_cache.json khỏi zip); mkplan_UD1B_example bỏ đường dẫn cứng. Tài liệu: CHANGELOG.md MỚI (nhật ký tách khỏi README), README gọn (chạy, chọn đường vẽ hình, bảng công cụ hiện hành), QUY_TAC mục 1/G13 một quy tắc thứ bậc hai phạm vi, RUNBOOK §2 loại 6 = ngoài mẫu, CACHE thêm mục bieuthuc. kiemthu 3 tầng khớp chuẩn 12f.
12h (2026-11-12): người dùng duyệt nhóm 2 "gỡ dần các loại hình chồng lấn". loai_hinh.py MỚI (bảng trạng thái đường vẽ, kiem cho gate, thong_ke kho gói); dung.de_xuat tách từ goi_y (dùng chung, cờ tu_khoa); figflow run báo LOẠI CŨ, gate chặn 11+may và sgk/g0/11 khi đề có mẫu (miễn CHECKLIST_duyet, giu_loai_cu); figplan_may_LT02_example.yaml, sgk_2B3d_example.py đánh dấu đường cũ. Tài liệu: QUY_TAC 3.0, SKILL 4.2, RUNBOOK, README, CHANGELOG. kiemthu +8 ca tầng 1 loai_cu_*.
12i (2026-11-12): thử công cụ vẽ hình bằng phiên Sonnet trên "Bài tập chương 2" (L12 C2, 92 hình), lô 10 hình; người dùng giao "điều chỉnh công cụ trong quá trình". dung.goi_y (vectơ/lực/tọa độ -> ngoài mẫu, không đoán do_thi; tron_xoay cần thể tích), donet.canh (đo theo cụm khi hướng lệch > 5°), khung.bo_chu + nhãn sạch ảnh nhỏ, g0_spec (mui_ten kieu lien|dut|truc, mui, vectơ màu đậm, khung phang, luoi), soi/soi_truoc (nét màu, bỏ ô lưới), g0check (dấu vuông, lưới, chùm nét màu + nét dừng), mohinh3d (không ngoại suy trường dời), figflow (compare --fig, tên nét ở lỗi cấu trúc, bo_chu cho cautruc/kiemke), g0_dan (in trọn lỗi, chỉ dẫn figplan, mã 2 = chờ). kiemthu 130/130, 70/70, 2/2, 2/2; cập nhật chuẩn có chủ ý: dung_goi_y_phan_loai, 2B_spec_FIG003anh2 (thêm dòng bảng), 4 ca 2B_g0_FIG006 (0,84 -> 0,85 trong thông báo).
13a (2026-11-13): vẽ 92 hình L12 C2 Bài tập chương 2 bằng Sonnet (79 duyệt); vá đo nét/mũi tên/lưới/ảnh ghép/vật minh họa (CHANGELOG 13a). kiemthu: cập nhật chuẩn có chủ ý 2B_spec_FIG003anh2, 2B_spec_FIG006, BTC2_spec_FIG011_phang (chỉ số mực trong bảng liền/đứt), 5 ca 2B_g0_FIG003 (dòng QA "chỗ chạm chỉ một nét" ngắn đi do mũi tên trục được tính).
13b (2026-11-13): đổi quan điểm cửa chặn — đúng đề > đọc được > bố cục theo gốc cho mọi hình; figflow: cautruc/soi sau/kiemke thành QA "KHÁC GỐC" (chan_khop_goc: true = chặn như cũ)

13c (2026-11-13): P1 bàn giao — g0check.tach (so gốc → QA KHÁC GỐC, toán/thiếu thành phần chặn); loại 6 dời điểm + geo_tikz check, loại 11 chồng hình + so màu → QA KHÁC GỐC
13d (2026-11-13): người dùng chọn A cả ba câu — mohinh3d vẽ theo đề (chiếu song song thuần, không tự giữ gốc), QA GỐC KHÁC ĐỀ; kiemthu --cap-nhat 2B_spec_FIG003anh2 (dời ≤ 19,6 px: gốc méo), 2B_spec_FIG006, BTC2_spec_FIG011_phang, FIG023_vecto_dut, FIG077_luoi (≤ 2,9 px) — thay đổi cố ý
13e (2026-11-13): P2 — 6 ca kiểm thử lỗi (UD1B_eq_*, hồi quy 3B, 4_4) là do môi trường thiếu sympy, không phải lỗi công cụ; kiemthu.py gọi deps_check trước, thiếu thì dừng. Đủ môi trường: 4 tầng ĐẠT (130/130, 73/73, 2/2, 2/2)
13f (2026-11-13): P3a — oxyz.py (MỚI, ~150 dòng) mẫu `oxyz` của dung.py: hình Oxyz dựng từ tọa độ của đề, nét khuất tự xét, chặn khi tọa độ khác đề; dung.py MAU/TU_KHOA/KHUNG, loai_hinh; kiemthu +3 ca tầng 1 (oxyz_*)
13g (2026-11-13): sau rà 92 hình L12 C2 — oxyz `mat` (tô mặt) + `tron` (đường tròn trong mặt phẳng) cho FIG053/090/082; kiemthu +1 ca (oxyz_mat_tron)
14a (2026-11-14): + hinh_tay_example/ (6 mẫu TikZ tay + sil_ellipsoid.py), QUY_TAC G21, RUNBOOK 7·14a; mã công cụ không đổi.
14b (2026-11-14): format_fix.py (dấu chấm hàng nghìn không thành \cdot), mtef_conv.py (ℚ), kiemthu chuẩn 5B_TLN05; quy tắc không đổi.
14c (2026-11-14): figflow `cat: tay` + nhancheck cho hình tay/BBT, nhancheck nhận node có tên/biến foreach, bbt_tikz neo phân số mép hàng, set_main_ref nhận chuỗi; QUY_TAC G21, RUNBOOK; +11 ca kiemthu tầng 1 (3BDE).
14d (2026-11-14): figflow sosanh (PDF gốc|mới, onepass tự xuất), eqcheck (\cos 2x, ≈ làm tròn, chấm hàng nghìn), v3_compact text_punct_math + lint word_linebreak bỏ tiêu đề; chuẩn tầng 3 4_4 cập nhật (\text{),} → ),).
14f (2026-11-14): taylint.py (mới; trình bày hình vẽ tay: ô trắng, vạch chia, cỡ chữ, nhãn điểm sát giao điểm — figflow `cat: tay` chặn), mathdb.sty v1.7 (+ thư viện positioning), 2 mẫu hinh_tay_example, 4 ca kiemthu `4DE3_taylint_*`; QUY_TAC G21, RUNBOOK.
14e (2026-11-14): mtef_conv selector 22 (INTOP/SUMOP: ∫∑∏… cận + hàm) giải mã đúng; không đổi quy tắc.
14g (2026-11-15): mathdb.sty (+diagbox: ô chéo tiêu đề bảng), mtef_conv preamble V1 (+diagbox), walk.py (công thức rỗng không im lặng thành \(\)); đợt chuyển 18.1B.
14g kiemthu: chuẩn tầng 3 3B, 4_4 cập nhật vì preamble V1 + diagbox (cố ý).
14h (2026-11-15): mathdb_convert KIND_KEYS (+"Câu điền đáp án" → TLN), format_fix `unicode_nfc`, tab_tex `\hfill` trước ảnh bảng + `diag_h` (cao ô chéo); đợt chuyển 18.2.
14h kiemthu: +20 ca tầng 1 (18_2_*); chuẩn 5B_TN01 cập nhật (cố ý: NFD → NFC).
15a (2026-11-15): tabnorm.py cột X (tabularx) cho bảng có ô chữ dài (WRAP_CHARS = 60; không tách \par thành hàng), mathdb.sty 1.8 (+tabularx), format_fix `unicode_math` (Ω, ∣ trong công thức), mathdb_index nhận tabularx; kiemthu +ca hàm `14i_tabnorm_cot_chu_dai` (HAM tabnorm) +ca nhỏ `18_3_*` (taomau tudong).
15a kiemthu: chuẩn 8 ca cập nhật (cố ý: Ω/∣ → \Omega/\text{|}): 18_2_DS02/DS03/DS05/TLN01/TLN02/TLN09, 18_3_DS01/DS03. (18.2 đã dùng luật `ff.py` riêng cho việc này nên gói đã giao đúng; từ 15a là mặc định, luật ff.py đó có thể bỏ.)
15b (2026-11-15): walk.py SYMMAP: Wingdings F096/F097 (hoa văn trang trí quanh "HẾT") → chuỗi rỗng; CACHE_CONVERTER_MTEF.md + RUNBOOK (bảng lỗi `sym_unknown`) cập nhật; kiemthu +16 ca nhỏ `18_4_*` (taomau tudong); tầng 1 209/209, tầng 2 73/73, tầng 3 2/2, tầng 4 2/2.
16a (2026-11-16): kiemthu.py run_dung tạo `cfg/` rỗng khi chạy ca goi_y (zip không giữ thư mục rỗng nên 2 ca `dung_goi_y_anh_chup`, `dung_goi_y_phan_loai` LỖI sau khi giải nén); kiemthu +7 ca nhỏ `18_5_*` (taomau tudong: đáp án TLN01–06, ca hàm sol0); không đổi chuyển đổi; đợt chuyển 18.5. Kiểm thử: tầng 1 216/216, tầng 2 73/73, tầng 3 2/2, tầng 4 2/2.

16d (2026-11-16): dot_mul (số thập phân/nhân), loi_giai_bold, eqcheck 0\DOT; 19.2 chuyển xong (8 sơ đồ cây tay TikZ G21).
16e (2026-11-16): dot_mul (37.5% / 62.5%, %. trước \left(), dot_mul tích vô hướng 1.4+3.2+0.3 (sửa 4_4), loi_giai_bold dòng trần, SYMMAP Wingdings F077; 19.3 chuyển xong (3 bảng tabular, 3 sơ đồ cây tay TikZ G21, 4 mục nhóm 2).
