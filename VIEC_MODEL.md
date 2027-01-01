# VIỆC CỦA MODEL — thẻ 2 trang (đọc file này TRƯỚC; chỉ mở SKILL/RUNBOOK/QUY_TAC khi thẻ trỏ tới)

Viết cho model chạy công cụ (Sonnet, Haiku…). Máy làm việc lặp lại; model chỉ điền chỗ máy hỏi.
Mọi lần dừng, onepass in `MODEL_CAN_LAM:` (việc) và `LỆNH TIẾP:` (chép nguyên văn để chạy). Mã thoát (mọi công cụ):

| Mã | Nghĩa | Model làm |
|---|---|---|
| 0 | xong, giao được | báo cáo (mục 6) |
| 1 | còn việc của model | làm MODEL_CAN_LAM, chạy LỆNH TIẾP |
| 2 | CHỜ NGƯỜI DÙNG (`LỆNH TIẾP: (không có …)`) | DỪNG, gửi zip/PDF, hỏi; dòng `LỆNH_NGƯỜI_DÙNG:` chỉ chạy SAU khi người dùng trả lời |
| 3 | gói đã đóng nhưng CHƯA được giao (còn lint / phương án KHÁC / tọa độ KHÁC / máy kiểm hỏng `kiem_hong` / dòng `LOGCHECK` lỗi bản in) | xử lý mục "Máy phát hiện" và từng dòng `LOGCHECK`, chạy LỆNH TIẾP |

Thư mục `tools/`: file `*.py` ở gốc = công cụ (chỉ chạy, không sửa) · `mau/` = file mẫu để CHÉP sang `CFG/` rồi sửa ·
`kiemthu/`, `hoiquy/` = dữ liệu kiểm thử (không động tới). Gặp dòng lỗi lạ: `python3 tools/tra_loi.py "<dòng lỗi>"`.

## 1. Lượt chuẩn
```
python3 tools/onepass.py SRC.docx PRINT.pdf OUT --code <mã> --dir CFG --prefix L12_C5_<mã> --scan --id-prefix L12.C5.<mã> --lop 12 --chuong 5
#   -> OUT/<tên>_V1/QA/SCAN.md, OXYZ_CHECK.md, EQ_CHECK.md; CFG/db.py, figplan.yaml, dung.yaml sinh sẵn
python3 tools/review_view.py OUT/<tên>_V1/main.tex [--phan 1]     # bản gọn, mỗi câu có dòng "» ID · đáp án … · cờ …"
#   ... điền CFG (mục 2–4) ...
python3 tools/onepass.py SRC.docx PRINT.pdf OUT --code <mã> --dir CFG --prefix L12_C5_<mã>   # chạy đủ, lặp tới mã 0 hoặc 2
```
- Chạy foreground (30–120 s/lượt), gọi `python3 tools/onepass.py …` (không `python3 -I`).
- Sửa bất kỳ file CFG nào (db.py, fixes.yaml, ff.py, bo_qua.yaml, figplan.yaml) → chạy onepass ĐỦ (không `--hinh`; `--hinh` sẽ dừng và báo).
- `DỪNG: gói đã bị sửa thẳng` → có người sửa trong gói, chuyển lại sẽ mất. Đưa từng câu/hình máy liệt kê vào CFG (mục 3, 4) rồi chạy LỆNH TIẾP; máy báo `CÒN THIẾU: …` → làm nốt. KHÔNG tự bỏ chỗ sửa nào: hỏi người dùng.
- `ban_giao: N câu giữ kiểu cũ — <lý do>` (dòng pack) → thường là nguồn gạch chân khác đáp án: tính lại câu đó, sửa ở `db.py`/fixes hoặc báo nhóm 2; không sửa tay bản giao.

## 1b. Nguồn chỉ có PDF
- Cùng lệnh onepass, nguồn là `SRC.pdf SRC.pdf`. Dừng lần đầu: hỏi người dùng giữ/bỏ phần ĐỀ trùng (mã 2). Dừng lần hai: viết `CFG/nguon.txt`.
- VIẾT TỪ ẢNH `OUT/_pdf_<tên>/cau/<câu>.png`, không chép dòng `%%` (chữ thô rơi chỉ số, mũi tên, căn). Xoá hết dòng `%%`.
- `QA/PDF_KIEM.md` dòng LỆCH: mở ảnh câu đó, sửa `nguon.txt`; chỉ khai `bo_qua.yaml` `"KIEM TN03": "lý do"` khi lệch là sửa nguồn A#/B# hoặc máy đọc lệch (ghi rõ lý do).

- Đề ẢNH QUÉT: dòng `CHEP …` = chỗ OCR khác bản gõ. Mở MỘT ảnh `QA/SOI.png`, xem mọi dòng (cả `mu` = số mũ, `H` = hình); chép sai → sửa; máy đọc nhầm → `bo_qua.yaml` `"CHEP <nguyên dòng>": "lý do"`. Không có cách khai cả câu.
- Chỉ gõ lại đề (không qua onepass): `so_chep.py` + `kiem_de.py`, bốn bước ở RUNBOOK 0b "Tái tạo đề". Đề có lỗi toán → giữ nguyên, BÁO người dùng, không tự sửa.

## 2. db.py — đáp án
- `GRADE`, `CHAPTER`: số (12, 5). `ID_SCHEME = 'by_kind'` giữ nguyên.
- `ANSWERS = {…}` chỉ cho câu SCAN.md liệt kê "chưa đọc được". Dạng giá trị:
  TN `'C'` (lời giải có chữ cái) hoặc `('C', 'loigiai_khop_phuong_an')` (lời giải không ghi chữ cái — thiếu tuple thì check_db CHẶN);
  DS `'a)Đ b)S c)Đ d)S'`; TLN `'-2{,}5'` (phẩy thập phân viết `{,}`).
- TỰ TÍNH LẠI mọi đáp án điền tay (Python/sympy). Lời giải sai làm ĐỔI đáp án → giữ đáp án nguồn trong `ANSWERS`
  + `SOURCE_ISSUES = {'TLN02': 'mô tả … Đề xuất: A = …; B = giữ'}` (nhóm 2). Không tự đổi đáp án.
- Người dùng "chọn A" → chạy `onepass … --chon-a`. Câu đã chọn mà có giá trị trong `ANSWERS` → máy DỪNG: tính lại theo lời giải mới,
  sửa `ANSWERS`, chạy lại KHÔNG `--chon-a`. `SOURCE_ISSUES` của câu đã chọn máy tự bỏ.

## 3. Rà toán (SKILL mục 7)
- Đọc review_view MỘT lần (dài → `--phan 1`, `--phan 2`, …).
- Lint / dot_ambiguous máy báo NHẦM → `CFG/bo_qua.yaml` `"<chuỗi con trong `…` của dòng đó>": "lý do"` (không ghi lý do vào REVIEW — số lint phải về 0).
- `QA/OXYZ_CHECK.md`, `QA/EQ_CHECK.md`: chỉ xem dòng KHÁC. Máy đọc sai → `CFG/bo_qua.yaml` `"chuỗi con của vế": "lý do"` (dùng chung cả hai).
  Dòng ghi "vô lý/loại/mâu thuẫn" máy đã tự bỏ.
- **TN: `V2/QA/PA_CHECK.md` (onepass in dòng `4a.`, trước cửa duyệt hình) so phương án A–D với kết quả lời giải — BẮT BUỘC xử lý hết dòng KHÁC trước khi giao**:
  tính lại; đáp án/phương án sai → nhóm 2 (`SOURCE_ISSUES`); lỗi in không đổi đáp án → mkfix; máy đọc sai → `CFG/bo_qua.yaml` `"PA TN15": "lý do"`.
  Câu TN máy không kiểm được (phương án chữ) → model tự đối chiếu.
- Lời giải TLN chỉ dừng ở phương trình (check_db: `dap an … khong xuat hien trong loi giai`) → mkfix thêm câu kết luận cuối lời giải (A#).
- Sửa nhóm 1 (không đổi đáp án), KHÔNG chép tay `old` vào fixes.yaml:
  `python3 tools/mkfix.py OUT/<tên>_V1/main.tex --line N --tu 'CŨ' --thanh 'MỚI' --desc 'Câu 8 (Phần I): …' --fixes CFG/fixes.yaml`
  — N = "· dòng N" của review_view; `--tu` chép từ bản gọn cũng được (máy tìm chuỗi thô và in ra); `--thanh` viết dạng thô, cùng số `\(` `\)`.
- Máy TỰ làm, KHÔNG viết luật ff.py cho: dấu nhân `\text{.}` / `\text{.(}` → `\cdot`; tiêu đề "Dạng N" trong khung 1 ô;
  dòng "Lời giải" căn giữa; ký tự Unicode toán (∽ ⇒ ∥ ⊥ …) → lệnh LaTeX. Luật trình bày riêng của file còn lại: `CFG/ff.py`
  (`RULES = [(cũ, mới, mã, số lần)]`, mẫu `tools/mau/ff_UD1B_example.py`) — onepass tự dùng.

## 4. Hình (đọc `QUY_TAC_VE_HINH.md`, 2 trang, trước khi vẽ)
Mỗi hình chỉ có MỘT trong 5 việc. Xét từ trên xuống, dòng đầu tiên khớp là việc của hình đó (22 đường vẽ trong QUY_TAC gói lại thành 5 việc này):

| # | Máy đã ghi trong `CFG/figplan.yaml` | Model làm | Kết quả |
|---|---|---|---|
| 1 | `cat: dung` | điền chỗ còn `…`/`TÍNH TỪ LỜI GIẢI` trong `CFG/dung.yaml` bằng số liệu ĐỀ (oxyz: máy đã điền tọa độ + đỉnh + cạnh, chỉ xem lại) | máy dựng theo đề |
| 1a | hình khối có hệ trục mà đề cho số đo (không cho tọa độ) | `cat: dung` + `mau_hinh: oxyz`: chép tọa độ trong LỜI GIẢI (độ dài chữ a, h lấy 1), cạnh, `khoi`, `huong_truc` nhìn gốc | máy tự lấy phép chiếu của ảnh gốc, bố cục giống gốc |
| 1b | `cat: dung`, khung `mau_hinh: phang` / `khoi_tron` | `phang`: chạy `dung.py lam`, chỉ trả lời câu máy hỏi (mục 4b); `khoi_tron`: chép ĐỀ thành các bước dựng | máy đọc ảnh, dựng, kiểm tính chất của đề |
| 1c | `cat: dung`, khung `mau_hinh: truc_so` / `so_do_cay` / `ven` / `oxy` | điền số liệu ĐỀ vào khung (cú pháp đủ: đầu `mau_don.py`); chữ của đề (a, b, m) khai kèm chỗ đặt | máy bố trí, kiểm tổng xác suất, số phần tử, tọa độ so đề; xem `QA/dung/SO_SANH_F.png` vì máy không so nét với gốc |
| 2 | `cat: null`, goi_y "loại 2/4" (bảng, biểu đồ, BBT) | bảng: `CFG/tables.py` (`tab_tex`); BBT/biểu đồ: `redraw.py` + `spec.yaml` (RUNBOOK mục 2) | công cụ riêng, máy kiểm tổng/dấu |
| 3 | `cat: null` + dòng `lenh:` | chạy đúng lệnh đó (`g0_dan.py`: máy tự ghi figplan, điền khung + điểm + nhãn từ đề; model đặt tên điểm đo, kiểm phần máy điền) | hình khối/vectơ ngoài mẫu |
| 4 | `cat: null`, goi_y "ảnh chụp/tranh màu" | ảnh chụp: `{cat: 10, khong_yeu_to_toan: true}`; tranh màu phức tạp, lớp toán đọc rõ: `{cat: 10, giu_goc: "lý do"}` (loại 7/8/9 chỉ khi người dùng yêu cầu) | ảnh giữ màu + bản in xám |
| 5 | `cat: null`, goi_y khác | `cat: tay` + `CFG/tay/FIG.tex` (mẫu `tools/mau/hinh_tay_example/`, QUY_TAC G21) | hình vẽ tay; máy kiểm nhãn + toán: khai dữ kiện đề bằng `%[kiem: ham …]`, `%[kiem: M chia A B 1/3]`, `%[kiem: khoi S.ABCD]` (đầu `tay_kiem.py`) |

Bỏ mẫu (việc 1) để vẽ tay: chạy `dung.py ve` trước, rồi figplan `giu_loai_cu: "bản dựng của hình này hỏng ở đâu"`. Chưa thử, hoặc một lý do dùng cho nhiều hình → CHẶN. Khi gửi PDF, nói rõ số hình dựng / vẽ tay và hình nào bỏ mẫu.

Lối thoát cuối — đã làm việc 3 hoặc 5 mà vẫn CHẶN: `{cat: 11, fallback: imgprint, ly_do: "…", da_thu: "<đường đã thử> — <dòng CHẶN cuối>"}`; hình để ảnh là mục CHỜ NGƯỜI DÙNG (A = vẽ lại phiên sau, B = giữ ảnh → `nguoi_dung_giu_anh: "<lời>"`).

- Máy in `KHO CÙNG DÁNG` / `KHO GẦN TRÙNG` → đọc đề TRƯỚC khi vẽ: mọi số liệu, tên điểm giống hình cũ (lệnh in sẵn nhãn của hình để so) → `python3 tools/kho_hinh.py lap GOI FIG --cfg CFG [--ma <mã sau dấu ~>]`, xong hình đó; khác dù một số → vẽ như thường. Hình lắp vẫn nằm trong PDF so sánh cho người dùng duyệt.
- Có `CFG/mau/DOC_TRUOC.md` → đọc MỘT lần trước khi vẽ: lời người dùng từng chê (tránh lặp lại) + hình đã duyệt gần nhất cho từng hình. Mẫu là hình của ĐỀ KHÁC: giữ cách dựng, nét khuất, chỗ đặt nhãn; số liệu, tên điểm, hướng nhìn theo đề và ảnh gốc đang làm. Mẫu không hợp → bỏ, vẽ như bảng trên.
- Dòng `NHÃN XA FIG…` (lúc xuất PDF so sánh) → nhìn lại hình đó, kéo nhãn về sát vật nó ghi (chật thì phóng to hình) rồi mới gửi; máy báo nhầm thì để nguyên.
- `goi_y` có "TRÙNG BYTE với FIGa" → vẽ FIGa trước, hình kia khai GIỐNG HỆT FIGa (không đo lại); `cat: tay` thì `file:` trỏ cùng một file: `FIG006: {cat: tay, file: tay/FIG002.tex}`.
- Script/tệp sinh hình tự viết đặt trong `CFG/` (không để ở /tmp — mất khi chuyển lại).
- Hình g0/sgk: mỗi `goc_vuong` trong spec → một dòng `quan_he_kiem` vuông góc lấy TỪ ĐỀ/LỜI GIẢI (không suy từ hình vừa vẽ; thiếu → CHẶN).
  Nhãn vectơ một chữ: `\mdbv{u}` (không `\vec{u}`). Gốc có màu → giữ màu (net `kieu` raw TikZ `draw={rgb,255:…}`, tô `mau: '#hex'`).
- `nhancheck` báo nhãn chạm nét → xem `QA/figflow/work/F/F_nhan.png`, dời nhãn đủ xa (gợi ý px của máy có khi quá nhỏ).
- Dòng TÓM TẮT báo `KHÁC GỐC` → mở trang so sánh các hình đó, đừng chỉ đọc dòng ĐẠT.
- Cửa CHỜ DUYỆT (mã 2): **model KHÔNG chạy `figflow.py duyet`** (máy từ chối khi thiếu `--nguoi-dung "<lời người dùng>"`). Gửi PDF so sánh
  (`OUT/<tên>_so_sanh_hinh.pdf`, hoặc `python3 tools/figflow.py sosanh OUT/<tên>_V2`) rồi dừng, báo lại.
- Công cụ in `LỖI <tên>: …` + `MODEL_CAN_LAM:` (đường dẫn sai, ảnh không đọc được, thiếu khóa…) → làm đúng dòng đó; dòng ghi "lỗi của công cụ" → DỪNG, báo người dùng kèm dòng LỖI (không sửa tools/).
- YAML của CFG sai cú pháp → máy in `LỖI CÚ PHÁP YAML: file dòng N cột M` + mấy dòng quanh đó: sửa đúng chỗ, đừng tìm-thay cả file.

## 4b. Hình học phẳng (`phang`) — MỘT lệnh, chạy lại tới khi in `XONG`
```bash
python3 tools/dung.py lam GOI --cfg CFG [FIG001,…] | grep -v "toán:\|ĐẠT ->"     # model không xem được ảnh: thêm --khong_anh
```
Máy tự đọc ảnh gốc + đề, viết khai báo, sửa, kiểm, dựng. **KHÔNG đọc `phang.py`, không đo tọa độ, không tự viết khai báo.**
1. Lệnh in `MODEL_CAN_LAM` → đọc từng cặp `QA/nhap/VIEC_nn.txt` + `VIEC_nn.png` (thẻ trả lời ở đầu tệp 01; từ tệp 02 đọc từ dòng `== `).
2. Viết mỗi hình MỘT dòng vào `CFG/TRA_LOI.txt` (`FIG012: R>P, _1>K; vach AM=MB; OK` hoặc `FIG012: OK`) → chạy lại đúng lệnh trên.
   Không có `OK` thì máy còn hỏi tiếp chỗ chưa trả lời. Nét XANH LÁ trên tờ là nét máy sẽ vẽ: soi chỗ gốc chưa phủ (thiếu) và chỗ thừa trước khi ghi `OK`.
3. Xem `QA/dung/SO_SANH_F.png` của các hình đã trả lời khác `OK` (gộp: `python3 tools/phang.py to GOI FIG001,…`, 6 hình một tờ); sai → thêm dòng cho hình đó vào `CFG/TRA_LOI.txt` (`huy; …` = bỏ các lệnh cũ, giữ tên đã đổi), chạy lại.
4. Sau 2 lượt vẫn lỗi (và khối tròn `khoi_tron`): khai tay trong `CFG/dung.yaml` — ảnh lưới + đề: `phang.py viec GOI FIG…`; cú pháp: `phang.py tra <từ khóa>` (vd `phang.py tra giao cung to`), mẫu `mau/dung_phang_example.yaml`; dựng `dung.py ve GOI --cfg CFG FIG…`.
- Hình đã khai tay trong `dung.yaml` thì `lam` không đụng tới; muốn máy làm lại → xóa khối của hình đó.
- `QA/nhap/DE_LECH.txt`: câu của đề không đúng trên hình hoặc máy không kiểm được, chỗ lệch gốc đã cho qua → chép vào báo cáo, không tự sửa đề. Đề cho rõ mà gốc vẽ lệch → `ep AB vuong CD`.
- `HÌNH CHƯA ĐÚNG TOÁN` khi khai tay: bước dựng đúng đề mà vẫn sai → để nguyên, báo "nghi đề sai" (không xóa `kiem`).

## 4c. Nạp kho hình — LUÔN làm, chỉ SAU KHI người dùng duyệt hình
```bash
git -C tools pull --ff-only
python3 tools/kho_hinh.py them OUT/<tên>_V2 --cfg CFG --nguon <mã> --duyet "<lời người dùng, chép nguyên>" [--bo FIG002,FIG005]
git -C tools add kho_hinh && git -C tools commit -m "kho hình: nạp <mã>" -m "Người dùng duyệt: <lời>" && git -C tools push origin main
```
- GOI là thư mục LÀM VIỆC `_V2` (bản đã duyệt), không phải zip giao; giữ cả `_V1` cạnh nó (máy lấy ảnh + đề từ đó).
- Hình người dùng ĐÃ DUYỆT RÕ thì vẽ bằng đường nào cũng nạp (dung, g0, sgk, tay, bảng/BBT, ảnh giữ gốc/làm sạch).
- Chưa được duyệt, hoặc hình người dùng bác → liệt kê vào `--bo`.
- Người dùng chê hình nào → TRƯỚC khi sửa, mỗi hình một lệnh: `python3 tools/kho_hinh.py bac OUT/<tên>_V2 FIG005 --cfg CFG --loai nhan|net|truc|bo_cuc|ky_hieu|mau|sai_de|khac --loi "<lời người dùng, chép nguyên>"`. Lời khen, lời duyệt thì không ghi.
  Lệnh in `CÙNG NHÓM …` → xem các hình đó: trong gói, cùng lỗi thì sửa luôn; trong kho, liệt kê cho người dùng (bản y hệt máy tự thay khi `them`).
- Dòng `bỏ qua N (…)` máy in: hình đó CHƯA vào kho → ghi vào báo cáo.
- Không push được → giữ nguyên gói + CFG, báo người dùng "hình chưa vào kho".

## 5. Không làm
Không sửa `tools/` (ngoại lệ DUY NHẤT: nạp `kho_hinh/` theo mục 4c); không duyệt hình thay người dùng; không chạy kiemthu/taomau/hoiquy (việc của phiên bảo trì công cụ);
không tự đổi đáp án nhóm 2; không chép tay `old` vào fixes.yaml (dùng mkfix). REVIEW_* trên project: xóa khi hết mục nhóm 2.

## 6. Báo cáo cuối
Dòng `TÓM TẮT:` của onepass · số câu theo loại · đáp án điền tay (ID → giá trị → căn cứ) · danh sách A# · nhóm 2 kèm phương án A/B ·
trạng thái từng hình (đường vẽ, đạt / để ảnh + lý do) · chỗ công cụ vướng (một dòng mỗi chỗ: hiện tượng | lệnh | đã làm | đề xuất).

## 7. Xuất Moodle XML — CHỈ khi người dùng yêu cầu ("đưa đề lên Moodle", "xuất XML")
Nguồn Word/PDF/ảnh: chạy onepass tới gói đạt (mã 0) → `python3 tools/moodle_xml.py OUT/<tên>_V2/main.tex -o DE.xml [--id 'L12.C5.*'] [--ten Q]`. Phải qua cửa người dùng duyệt hình trước như mọi gói. Nguồn là LaTeX tự soạn (zetafly, ex_test): chạy thẳng `moodle_xml.py main.tex -o DE.xml`, không qua onepass. Hình to/nhỏ: `--rong-anh` (mặc định 250-400 px).
- Máy tự in số câu theo loại, `CHÚ Ý` và `KIỂM XML: n LỖI, m CẢNH BÁO`. LỖI > 0 (mã 1: thiếu hình, câu bị bỏ, LaTeX sót) → KHÔNG giao, sửa nguồn (câu ghi ở dòng báo), chạy lại. CẢNH BÁO `đáp án … không phải số thuần` → TLN có đáp án chữ/biểu thức: hỏi người dùng (shortanswer chỉ so khớp chữ).
- Câu bị bỏ (không tách đủ 4 phương án/ý, thiếu đáp án, tự luận) máy liệt kê: báo người dùng, không tự thêm.
- File người dùng đưa sẵn: `python3 tools/moodle_xml.py --kiem FILE.xml` (mẫu chuẩn: `tools/mau/moodle_mau.xml`). Chỉ giao XML + một dòng số câu theo loại; không giải thích cú pháp.
