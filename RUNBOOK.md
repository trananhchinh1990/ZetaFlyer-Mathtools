# RUNBOOK — 2026-12-31 (31a)

Quy tắc: SKILL. File này chỉ nói lệnh nào, theo thứ tự nào. Model chạy công cụ: thẻ `VIEC_MODEL.md` (2 trang) trước.

## 0. Một lượt
1. `python3 tools/onepass.py SRC.docx PRINT.pdf OUT --code <mã> --dir CFG --prefix <tên> --scan --id-prefix L12.C2.<mã> --lop 12 --chuong 2` → `OUT/<tên>_V1/QA/SCAN.md`, `QA/OXYZ_CHECK.md`;
  - CFG mẫu (`db.py`, `figplan.yaml`, `nhap/*_draft.yaml`) và ảnh lưới `V1/QA/figflow/grid/` sinh sẵn (không ghi đè file đã có).
  - Có phần ĐỀ không lời giải trùng → **hỏi giữ/bỏ, chờ** (bỏ: dán mục `D1` của SCAN.md vào `fixes.yaml`).
2. `db.py` tối thiểu: `ID_PREFIX`, `GRADE`, `CHAPTER`, `ID_SCHEME = 'by_kind'` + khối `no_solution_expected` SCAN.md in sẵn (câu lời giải rỗng) (mẫu `mau/cfg_2_1B_example.py`; đề thi PHẦN I/II/III: `mau/cfg_4_2_example.py`).
  - Máy tự nhận loại câu (tiêu đề mục có "Câu điền đáp án / điền kết quả" → TLN), đánh số, ghép bản trùng, đọc đáp án (TN gạch chân/"Chọn X"; DS từ lời giải; TLN từ dòng "Đáp án:/Trả lời:" ở đề hoặc lời giải; khớp 1 phương án → `answer_inferred`, xem lại). `answer_for` chỉ khi máy để trống.
3. `python3 tools/review_view.py OUT/<tên>_V1/main.tex` → đọc bản gọn MỘT lần, rà toán (`numcheck.py` + Python).
4. Viết CFG: `ff.py`, `fixes.yaml` (hoặc `spec.yaml` + `redraw.py` khi vẽ lại BBT/đồ thị; module vẽ lại BẮT BUỘC tên `redraw.py` trong CFG, khai `redraw: redraw.py` — tên khác thì onepass không chép vào QA/ và fix_source báo FileNotFoundError), `tables.py`, `run.json`;
  - hình: `figflow.py plan` → `figplan.yaml` + spec/script từng hình (mục 2a).
5. Chạy lại (bỏ `--scan`) → `OUT/<tên>_V2.zip`. Lệnh dừng ở bước lỗi; sửa CFG, chạy lại.
6. Giao zip + `OUT/<tên>_so_sanh_hinh.pdf` (onepass tự xuất; riêng: `figflow.py sosanh GOI`) + dòng `TÓM TẮT:` + danh sách `A#` + mục nhóm 2 kèm phương án A/B.
  - REVIEW: hoàn thiện `V2/QA/REVIEW_DRAFT.md` (`review_draft.py`, onepass tự gọi) → `claude/REVIEW_<mã>_TOAN_HOC.md` (hết nhóm 2 → xoá file này khỏi project, SKILL mục 11).
7. Sau khi giao: `python3 tools/taomau.py tudong --docx SRC.docx --goi OUT/<tên>_V2 --ma <mã>` (model cấp thấp bỏ qua) → ca nhỏ + ca hình vào `kiemthu/` (bỏ ca trùng); có ca mới → tăng chữ phiên bản, commit + push (SKILL mục 11).
8. Vá công cụ: `python3 tools/kiemthu.py` (tầng 1, 2 chạy song song theo số lõi, ~3 phút ở máy 2 lõi; tầng 3 ~45 s/ca; `--tang 1,2` khi chỉ sửa chuyển đổi chữ/hình; `--jobs 1` tuần tự) → phải ĐẠT.
  - Ca đầy đủ cho loại tài liệu chưa có (dòng "Loại tài liệu CHƯA có ca đầy đủ"): `python3 tools/hoiquy.py --them <ca> --docx SRC.docx --pdf PRINT.pdf --cfg CFG --goi OUT/<tên>_V2 --prefix <tên> --code <mã> --mo-ta '…'` (cùng loại → thay ca cũ).
8b.
  - Kiểm riêng: `python3 tools/pacheck.py GOI` (phương án A–D ↔ kết quả lời giải; onepass chạy ở bước 4a, review_draft gọi lại; bắt buộc trước khi giao), `python3 tools/eqcheck.py GOI/main.tex` (chuỗi bằng nhau), `python3 tools/nhancheck.py GOI FIG001,… [--ghi CFG]` (nhãn đè, nét mấp mô), `python3 tools/cautruc.py GOI FIG001,… --cfg CFG` (so cấu trúc hình loại sgk với gốc).
8c. `--hinh` CHỈ làm lại hình + pack. Đổi `db.py`/`fixes.yaml`/`ff.py`/`run.json`/`bo_qua.yaml` → chạy onepass ĐỦ (onepass `--hinh` thấy CFG mới hơn V2 thì DỪNG, mã 1).
8d. Ảnh giữ màu (loại 10, 11 `fallback: imgprint`, mặc định `mode: mau`): `fig/F.jpg` (ảnh chụp, q85) | `fig/F.png` (minh họa, ≤128 màu), đúng 300 dpi theo cỡ in, kèm `fig/F_xam.*` cho bản in;
  - bản in đen trắng: thêm `\mdbinxam` sau `\usepackage{mathdb}`.
  - Đề nhắc màu (đỏ, xanh…) → máy không tạo `_xam` (màu mang thông tin).
9. Chuyển lại đề đã giao: giải nén gói → `onepass.py SRC.docx PRINT.pdf OUT --code <mã> --dir GOI/cfg --prefix <tên>` (hình không đổi giữ checklist đã duyệt).

Các bước của onepass: run_all → tab_tex → fix_source → oxyz_check (3b, chỉ báo) → mathdb_convert → check_db → pacheck (4a, chỉ báo) → v3_compact → `{,}` → tabnorm (4c) → figflow run/compare/gate (4d) → pack.
Sau khi chạy: xem PDF (bảng không tràn lề) và `QA/figflow/SO_SANH_*.png` (chỉ có hình mới đổi), rồi NGƯỜI DÙNG duyệt: `figflow.py duyet PKG --cfg CFG FIG,.. --nguoi-dung "<lời người dùng>"` (model không chạy; compare in `máy điền sẵn …· CẦN NHÌN …`: chỉ nhìn các mục CẦN NHÌN), rồi `onepass … --hinh` (chỉ 4d + pack, checklist đã duyệt được giữ).
- Sửa spec/script hình → `--hinh`; sửa db/fixes/ff/run.json/tables → chạy đủ. Cuối lượt onepass in `thời gian:` từng công cụ.

## 0b. Nguồn chỉ có PDF (không có .docx)
1. `python3 tools/onepass.py SRC.pdf SRC.pdf OUT --code D01 --dir CFG_D01 --prefix <TÊN>_D01 --scan --id-prefix <ID>.D01 --lop 10 --chuong 1`
   → lần đầu `pdf_nguon.py quet` vào `OUT/_pdf_<tên file>/` (dùng chung cho mọi khối của file): `QUET.md` (khối, số câu mỗi loại, nhãn câu lặp, đáp án lời giải ↔ bảng đáp án), `cau/D01_TN03.png` (ảnh từng câu), `khung/D01.txt`, `hinh.yaml` + `HINH.png`.
  - Có phần ĐỀ không lời giải trùng → mã 2: hỏi giữ/bỏ, CHỜ.
2. Chạy lại → máy chép `khung/D01.txt` thành `CFG_D01/nguon.txt`, dừng (mã 1).
  - Model viết LaTeX khi NHÌN `cau/*.png`, xoá mọi dòng `%%` (cú pháp: đầu `pdf_nguon.py`: `#khoi`, `#tieude`, `#S1`…`#S4`, `@TN n ans=…`, `@A`…`@D`, `@a`…`@d`, `@FIG ten`, `@T … @/T`, `@S`). Nhãn câu lặp trong nguồn → gộp vào câu trước, ghi A#. Hình: xem `HINH.png`;
  - thiếu nhãn/thừa chữ → sửa `box`/`pad` trong `hinh.yaml`; `bang: true` → dựng `@T`.
  - Mục `anh_goc: true` = ảnh nhúng (cắt đúng khung ảnh, dpi gốc);
  - tranh màu phức tạp, lớp toán rõ → figplan `{cat: 10, giu_goc: "lý do"}` (QUY_TAC G1b).
3. Chạy lại → `pdf_nguon.py v1` dựng `V1` (định dạng walk.py, `media/fig/FIGnnn.png` 300 dpi — ảnh nhúng ở dpi gốc, `QA/fig_crops.json`), biên dịch, chạy `kiem` → `V1/QA/PDF_KIEM.md`.
  - CHẶN: còn dòng `%%`, thiếu phương án/ans, DS kết luận ≠ ans, lỗi biên dịch, câu lệch PDF_KIEM chưa khai.
  - Lệch do sửa nguồn (A#/B#) hoặc máy đọc lệch → `CFG/bo_qua.yaml` `"KIEM TN03": "lý do"`.
- **Đề ảnh quét** (không tách được câu nào): bước 1 xuất `OUT/_pdf_<tên>/anh/Pnn.png` + `khai_anh.mau.yaml` rồi dừng. Model viết `khai_anh.yaml` (vị trí câu, khung hình), chạy `python3 tools/pdf_nguon.py khai SRC.pdf OUT/_pdf_<tên>`, chạy lại onepass. `kiem` tự so bằng OCR (`so_chep.py`) → `QA/SOI.png`; khai TỪNG chỗ máy đọc nhầm `"CHEP <dòng LỆCH>": "lý do"`, không khai cả câu.
- **Tái tạo đề (gõ lại PDF/ảnh thành LaTeX)** — bốn bước, ít token nhất:
  1. Chép ĐÚNG NHƯ GỐC: số, chữ, tên điểm, ký hiệu, thứ tự ý, điểm số; không thêm ý, không sửa toán. Lỗi chính tả rõ ràng thì sửa và báo.
  2. `python3 tools/so_chep.py GOC.pdf BANGO.pdf [--trang 1-2] --out QA_CHEP` (chạy trên PDF bản gõ; lời giải tự bỏ). Mở MỘT ảnh `QA_CHEP/SOI.png` (gốc | bản gõ: chỗ lệch, số mũ, mọi hình). Chép sai → sửa; máy đọc nhầm → khai đúng dòng đó vào `chep.yaml`, chạy lại `--khai chep.yaml` tới khi 0 LỆCH.
  3. `kiem_de.py` giải lại đề. Đề có LỖI TOÁN → GIỮ NGUYÊN chữ của gốc, báo người dùng: câu nào, sai gì, đề xuất sửa; chỉ sửa khi được duyệt.
  4. Báo cáo ngắn: số chỗ lệch đã xem, lỗi toán của đề (hoặc "không thấy"), phần máy không kết luận (số mũ, hình: nhìn bằng mắt).
- **Đề đúng toán** (đề mới/đề đã sửa, tiết kiệm token): viết `CFG/kiem_de.yaml` (cú pháp: đầu `kiem_de.py`), chạy `python3 tools/kiem_de.py CFG/kiem_de.yaml --goi OUT/<gói>`; chỉ đọc lại câu báo LỖI. Máy không so với bản gốc.
- **Mệnh đề lý thuyết** (tài liệu lý thuyết, sổ tay): chép đúng câu "khi và chỉ khi", điều kiện, công thức vào `CFG/menh_de.yaml` (cú pháp: đầu `kiem_menh_de.py`, mẫu `mau/menh_de_example.yaml`), chạy `python3 tools/kiem_menh_de.py CFG/menh_de.yaml`. SAI, THIẾU ĐIỀU KIỆN → tính tay lại phản ví dụ rồi mới báo; ĐẠT chỉ là không gặp phản ví dụ; CHƯA ĐỦ → tham số hóa hoặc tính tay.
- Đổi gói đã giao sang kiểu mới (tùy chọn, gói cũ vẫn dùng được): giải nén, `python3 tools/pack.py GOI`; chỉ có `main.tex`: `python3 tools/ban_giao.py main.tex`. Giữ kiểu cũ: `pack --kieu-cu`.
- **Bản đề cho học sinh** (khi người dùng yêu cầu): `python3 tools/de_hoc_sinh.py OUT/<gói> [--ma-de 3112] [-o DE.pdf]`.

4. Từ đây như mục 0 bước 2–9 (db.py, rà toán, figplan vẽ lại hình, duyệt, pack). `kiem` gọi riêng: `python3 tools/pdf_nguon.py kiem SRC.pdf OUT/<tên>_V1 --khoi 01 --work OUT/_pdf_<tên> [--bo-qua CFG/bo_qua.yaml]`.

## 1. run_all
`python3 tools/run_all.py SRC.docx PRINT.pdf OUT --name <tên>_V1 [--config run.json]`
Cửa chặn: `QA/REPORT.md` không còn CHẶN, 0 lỗi công thức, text-diff 0 thiếu. Hình vectơ tự tìm (`auto_stroke_box`) nằm sai thứ tự trang → khai `manual_boxes` (đo mực bằng ảnh trang); khung tay đã khai chặn khoảng trang cho các hình tự tìm kế bên. `run.json`: `manual_boxes`, `span_patches`, `"format_fix_rules": "ff.py"`.

## 2. Vẽ lại (quy tắc: `QUY_TAC_VE_HINH.md`; chọn công cụ theo bảng mục 3, kiểm theo mục 6)
- Bảng: `tab_tex.py tables.py OUT/<gói>_V1 [--ocr]` — khai `header`, `rows`, tổng tần số n; máy kiểm tổng, tích lũy; xem `QA/BANG_GOC_VS_MOI.pdf`.
- Biểu đồ cột: `hist_tikz.hist_src(bars=[(a, b, tần số)…], n=…)`; theo hạng mục: `hist_tikz.bars_src(cats, series, n, style='excel'|'sgk')`.
- BBT: `bbt_tikz.table(xs, [sign(...), var(...)], fn=<hàm>)`. Đồ thị: `graph_tikz.graph_src(f, ...)` (`ymul=1000` khi trục ghi theo nghìn). Gọi trong `redraw.py`, khai ở `spec.yaml` (`redraw:`, `figure_corrections`, `fig_allow`).
- Hình học (loại 6): viết spec bằng `geo_tikz.py detect` (+ `snap` khi lệch TB > 1,15px) và `rules.py`, rồi để figflow chạy regularize → check → build (mẫu `mau/geo_spec_3_1_1_example.yaml`, `mau/regularize_rules_3_1_1_example.py`; cú pháp `GEO_TIKZ_SPEC_FORMAT.md`).
  - Mọi hình theo đề trước (QUY_TAC G13): rules nắn theo quan hệ của đề;
  - điểm dời khỏi gốc, chồng hình chưa khớp → QA "KHÁC GỐC" (không chặn); gốc khác đề → vẽ theo đề + QA.
  - `ignore`/`skip_edge_check` chỉ cho chữ/trang trí (máy chặn nếu che nét gốc).
- Cửa chặn: `QA/FIG_CHECK.md` 0 LỖI; xem `QA/GOC_VS_VELAI.pdf`. `tick_flipped` → tăng `width`.

## 2·0. MẶC ĐỊNH — dựng hình theo ĐỀ (`dung.py`, QUY_TAC G20)
```
python3 tools/dung.py goi_y GOI --cfg CFG --docx SRC.docx   # (onepass --scan tự chạy) máy: cỡ in, phân loại, tự điền figplan, khung CFG/dung.yaml
#   model: điền dấu … trong CFG/dung.yaml bằng số liệu CỦA ĐỀ (oxyz: máy đã điền sẵn); figplan `cat: null` có `lenh:` -> chạy lệnh đó, không có -> điền theo dòng goi_y
python3 tools/figflow.py run GOI --cfg CFG                  # hoặc: dung.py ve GOI --cfg CFG FIG003  (sửa một hình)
#   xem QA/dung/SO_SANH_F.png (cỡ in thật) -> figflow.py compare -> (người dùng) duyet --nguoi-dung -> gate
```
Hình gặp lại: `dung.py goi_y`/`lam` tự lắp từ `kho_hinh/`. Người dùng duyệt hình xong (mọi đường vẽ; `--bo` hình chưa duyệt; bản lắp lại không qua `dung.py` mang figplan `cat: kho`): `python3 tools/kho_hinh.py them GOI --cfg CFG --nguon <mã> --duyet "<lời duyệt>"` rồi commit.
Hình học phẳng → `dung.py lam GOI --cfg CFG`, chạy lại tới khi in `XONG`: máy đọc ảnh + đề, tự khai, tự sửa; model chỉ trả lời `QA/nhap/VIEC_nn` vào `CFG/TRA_LOI.txt` (dùng được cả ChatGPT/DeepSeek trên web: gửi cặp tệp VIEC, chép lại câu trả lời) — VIEC_MODEL mục 4b.
Hình máy không đọc nổi, trụ/nón/cầu THCS (`khoi_tron`): khai tay — `phang.py viec` (đề + ảnh lưới) → bước dựng (`phang.py tra <từ khóa>`) → `dung.py ve` → `phang.py to` — QUY_TAC G20 5d.
Đề Oxyz có tọa độ điểm → mẫu `oxyz` (goi_y tự chọn khi đề có "Oxyz" + ≥ 2 điểm có tọa độ): `khoi_de.py` ĐIỀN SẴN tọa độ của đề, đỉnh suy được (hình hộp, lăng trụ), cạnh + `khoi` theo tên khối của đề (hộp, lập phương, lăng trụ, chóp, tứ diện);
- model xem lại, điền dòng `TÍNH TỪ LỜI GIẢI`, khai `huong_truc` (nhìn gốc) — không đo pixel;
- thiếu đỉnh/cạnh của khối đề nêu → CHẶN `THIẾU ĐỈNH/CẠNH` (gốc chỉ vẽ một phần: `bo_khoi: "lý do"`);
- gốc có màu → máy tô nét/chấm màu gốc + QA (`mau: {net: '#hex', cham: '#hex'}` | `mau: khong`); `tọa độ khác ĐỀ` → sửa dung.yaml cho đúng đề. Nêm cắt trụ → `khoi_dd` `kieu: nem`;
- chép CHỮ của đề (không cần `tham_so`), thiết diện ghi chữ thì máy tự đặt; có trục → khai `huong_truc` (nhìn gốc);
- `QA: HƯỚNG KHÁC GỐC` → gốc tự mâu thuẫn hoặc khai sai, xem ảnh.
- Bài thể tích lăng trụ/hộp/chóp/lều → `khoi_dd` (khung chú thích từng trường; QA lăng trụ XIÊN → đề nói đứng thì `dung: true`; tên đỉnh lệch → xoay vòng `ten`).
- Máy dừng → đọc đúng dòng `dung: …` (điểm không thuộc đường của đề → sửa số trong dung.yaml). `QA: GỐC KHÁC ĐỀ` → báo người dùng, `qa_da_bao: true`.
- Máy tự phân loại: BBT/bảng/biểu đồ (câu dẫn ngay trước hình, dáng bảng kẻ) → `cat: null` + goi_y công cụ riêng (loại 2–4);
- hình khối/vectơ → `cat: null` + goi_y "NGOÀI MẪU" (đi mục 2a, `g0_dan.py`); ảnh chụp/tranh màu → goi_y loại 10 (hoặc 7/8/9);
- bài "quay … quanh trục Ox" có khối trên gốc → mẫu `quay_ox` (hình phẳng chưa quay → ngoài mẫu).
- Hình khai `mau_hinh: ngoai_mau` mà figplan `cat: dung` → figflow/gate báo **CHỜ VẼ** (không cài, không coi là xong) tới khi đổi `cat`.

## 2·0a. Mẫu `oxyz` — tọa độ, mặt cầu, so với gốc
- Chép MỌI ký hiệu của gốc: `goc_vuong: [[P, Đỉnh, Q]]`, `nhan_canh: {O-A: "$a$"}`; nhãn đè nét → `nhan: {A: {chu: "…", vi_tri: above left, nen: true}}` (nhancheck chạy cho mọi hình `dung`). Chấm điểm mặc định 1,6 pt như SGK; khác gốc → `co_cham: <pt>`.
- Mặt cầu: `cau: [{tam: I, r: 3}]`, KHÔNG vẽ tay (gate chặn `cat: tay` khi đề có tọa độ).
  - Giao đường–cầu: `B: {giao_cau: [A, I], huong: [..], r: .., thu_tu: 1}`;
  - mặt phẳng tiếp xúc: `Q: {chan_mp: [I, E, F, G]}` + `mat: [{dinh: [E, F, G, H], vien: true}]`.
  - Nhãn mặt phẳng: một điểm trong mặt phẳng gần góc (`Pp`) + `nhan: {Pp: "$(P)$"}`.
  - Mẫu: `kiemthu/hinh/dung_oxyz_cau_FIG00{2,7}/goi/cfg/dung.yaml`.
- Chiếu XIÊN như SGK: có trục → `huong_truc` nhìn gốc; không có trục → `chieu: {len: <pháp tuyến hiện thẳng đứng>, phai: <hướng hiện nằm ngang, vd. A→Q>}`. Viền cầu = đường tròn trong mặt phẳng đứng: điểm gốc vẽ TRÊN VIỀN phải nằm trong mặt phẳng (len, phai) qua tâm — đề để tự do thì chọn theo đó.
- Luôn khai `goc_px: {A: [x, y], …}` (≥ 3 điểm có tên, px đọc trên lưới `figflow.py grid`): máy so HÌNH DẠNG, tự chỉnh phép chiếu (in `hình dạng: chi phí … -> …`). QA `HÌNH DẠNG khác gốc` → chép vào REVIEW, báo người dùng; không sửa tọa độ cho giống gốc.
- Nét liền/đứt so với gốc theo thứ bậc đúng đề > gốc: `BẢN DỰNG SAI NÉT KHUẤT` (gốc đúng đề, cùng hướng nhìn) → bỏ `khuat`/`thay` khai ngược, khai `khoi` đúng;
  - còn sai thì tạm `khuat`/`thay` như gợi ý và báo vá `bi_che`.
  - `QA: GỐC KHÁC ĐỀ` / `QA: HƯỚNG NHÌN KHÁC GỐC` → giữ bản đúng đề, chép QA vào REVIEW (muốn giống gốc: chỉnh `huong_truc`); miễn: `net_cho_phep: {A-B: "lý do"}`.
  - `GỐC CÓ KÝ HIỆU CHƯA VẼ` → khai `goc_vuong` / `nhan_canh` như gợi ý (mực ấy không phải ký hiệu: `bo_ky_hieu: {C: "lý do"}` / `{OA: "lý do"}`). Ảnh: `QA/dung/F_net.png`.
  - Phép khớp phép chiếu lưu cache bền (`bo_dem.py`, `$MATHDB_CACHE/khop/`): hình không đổi thì lượt sau không khớp lại.
- Gốc vẽ sai so với đề (mọi đường vẽ) → khai `goc_sai: "Hình gốc sai toán/sai tọa độ đề: lý do có số liệu"` (hình dung: trong dung.yaml; loại khác: dòng figplan).
  - PDF so sánh tự in khung đỏ "HÌNH GỐC VẼ KHÔNG ĐÚNG, NÊN VẼ THEO NỘI DUNG TOÁN." + lý do, trang đầu liệt kê mọi hình gốc sai (không khai thì máy lấy từ QA, `gocsai.py`).
  - Khi gửi PDF, chép dòng `sosanh: N hình GỐC VẼ KHÔNG ĐÚNG …` vào tin nhắn.
- `oxyz_check`: đẳng thức lệch ở dòng lời giải kết luận "Sai:" không tính KHÁC (đếm riêng).
- Trước khi gửi duyệt: mở từng trang so sánh ở ≥ 100 dpi, đối chiếu nét đứt từng cạnh và từng ký hiệu (góc vuông, độ dài, chấm điểm) với gốc. Không chạy `onepass --hinh` cho hình `dung` (mất cỡ in docx → hình to gấp nhiều lần); chạy lượt đầy đủ.

## 2a. Hình loại 6–11: figflow (bắt buộc) — chỉ còn cho hình NGOÀI MẪU
```
python3 tools/figflow.py plan OUT/<gói>_V1 --cfg CFG          # tạo CFG/figplan.yaml, điền cat + tham số (mẫu mau/figplan_3_1_1_example.yaml)
python3 tools/figflow.py grid OUT/<gói>_V1 FIGnnn,...         # đo trên ảnh lưới, viết spec/script
```
Rồi chạy lại onepass (4d tự `run → compare → gate`); dừng ở 4d → xem `QA/figflow/SO_SANH_*.png` (hình mới đổi), gửi PDF so sánh, chờ người dùng: `figflow.py duyet PKG --cfg CFG FIG,.. --nguoi-dung "<lời người dùng>"` (NGƯỜI DÙNG duyệt; model không chạy), rồi `onepass … --hinh`.
- Đồ thị / hình có hệ trục, miền tô, đường cong (kể cả phác), cung–cầu, đường tròn → **loại `sgk`** (QUY_TAC G19): script `sgk_X.py` theo mẫu `mau/sgk_UD1B_example.py` (không trục / nón quay quanh Ox có trục z xiên, elip đáy, nét đứt chồng trục: `mau/sgk_2B_example.py`; hình khối: `cat: dung` hoặc G0 bên dưới) — `K.Hinh`/`moi(...)` tọa độ toán, vẽ từ hàm, `H.khop(O_px, ux, uy)` (đo bằng `Src.fit`; hình phác `vach=False`), `assert` dữ kiện, `H.ghi(GOI, FIG)`. figflow tự chạy `cautruc` (ảnh `QA/figflow/work/FIG/FIG_cautruc.png`) rồi `nhancheck`.
  - Chữ gốc máy không tự tách (công thức, ô chú thích tô, "Hình …") → figplan `chu_vung: [[x0,y0,x1,y1],…]`.
- Hình minh họa 2D/3D (G0): mỗi hình — (1) `python3 tools/khung.py GOI F` (mã màu, chấm, nhãn + cỡ pt; chỉ phóng mục CHƯA CHẮC) + `figflow.py grid` xem MỘT lần;
  - (2) figplan `g0: khoi|phang`, `mau: toan|minh_hoa`, `quan_he_kiem` (cú pháp đầu `g0check.py`; quan hệ đề + quan hệ thấy trên gốc);
  - (3) đo gốc bằng máy `donet.py` (`canh` đường tâm nét + `giao` → đỉnh; `hop_hop` khớp hình hộp từ 8 đỉnh; `elip_khop` elip vào mực; `vien` biên miền tô (vật thể, thiết diện) không đổi dáng; `cham_mau` chấm màu; `cat_dung`) — không đọc tọa độ bằng mắt;
  - script theo `mau/sgk_2B_g0_example.py` (2B FIG001–006): khung trực chuẩn, dựng điểm bằng `mohinh3d`, vẽ bằng `M.px`, `H.mo(M)`, tô `xam_cua=` (toán) / `mau=` (minh họa), cỡ `co=`, chỗ nét chạm = điểm chung dựng;
  - `print(M.bang)` (một dòng/điểm: cách dựng + lệch gốc) thay cho xem lại ảnh; (4) `figflow.py run GOI --cfg CFG --fig F` (một hình);
  - (5) xem `QA/figflow/work/F/F_soi.png` (kính lúp ×8 mọi điểm có tên, ô lệch trước; `python3 tools/soi.py GOI F` chạy riêng) rồi SO_SANH một hình/trang. Không cắt nét, không khai miễn, không nới `assert`;
  - gốc sai thật → `quan_he_goc_sai` / `M.giu_goc` (máy kiểm lại trên gốc).
- **File khai g0 — thêm:** vectơ `{mui_ten: [A, C], kieu: dut}` (lien | dut | truc; `mui: 1.8` cỡ đầu mũi mm; vectơ màu ở gốc máy tự vẽ đậm, `dam: false` tắt); hình phẳng `khung: phang` + `- {ten: O}`; lưới mặt tọa độ `{luoi: [O, X4, Z4], n: [4, 4]}`;
  - chú thích "Hình …" trong ảnh → figplan `bo_chu: {vung: [[x0,y0,x1,y1]], ly_do: "chú thích Hình …"}`.
  - Xem một hình: `figflow.py compare GOI --cfg CFG --fig F` → `QA/figflow/SO_SANH_F.png`.
  - Ảnh chụp loại 10: figplan `{cat: 10, khong_yeu_to_toan: true}` (mặc định `mode: mau`, mục 0 bước 8d).
- **Thêm:** lưới gốc lệch ở góc thứ tư → `{luoi: [O, A, C, B]}` (4 góc ĐO, lưới song tuyến);
  - ẢNH GHÉP "ảnh chụp | sơ đồ" (QUY_TAC 4.8) → dòng đầu `ve:` `{anh: [x0,y0,x1,y1]}` (máy cắt + làm sạch vùng ảnh chụp, tự bỏ vùng đó khỏi mọi phép so);
  - vật minh họa vẽ đơn giản hóa (xe, bàn, cần cẩu…) hoặc tranh trang trí (robot) → figplan `bo_minh_hoa: {vung: [[…]], ly_do: "…"}` (≤ 60% ảnh; chỉ khoanh thân vật, không trùm vectơ/nhãn/trục);
  - hình `g0: phang` dùng `goc_vuong` được (dấu theo hai cạnh như gốc).
  - Hình TRÙNG trong chính gói (g0_dan bước 2, ≥ 0,80): máy tự quy đổi file điểm, file khai, dòng figplan từ hình đã làm. figplan: chuỗi có dấu ′ viết trong nháy kép.
- **Hình khối — CÁCH NGẮN NHẤT, không viết Python:** `python3 tools/g0_dan.py GOI F --cfg CFG [--kho <gói cũ>]`, làm đúng dòng `MODEL_CAN_LAM:` rồi chạy đúng `LỆNH TIẾP:`, lặp tới khi in `XONG PHẦN MÁY` (mã thoát 0).
  - Model chỉ sửa 3 file: `CFG/figplan.yaml` (một dòng), `CFG/soi/F_diem.yaml` (tên + tọa độ điểm), `CFG/g0/F.yaml` (file khai: `khung`, `diem`, `ve` — cú pháp ở đầu `g0_spec.py`, mẫu `mau/g0_spec_2B_FIG003_example.yaml`, `mau/g0_spec_2B_FIG006_example.yaml`).
  - Chạy riêng từng phần: `soi_truoc.py GOI F --cfg CFG --tim` (máy tìm điểm), `MATHDB_CFG=CFG python3 tools/g0_spec.py GOI F` (dựng thử, in bảng liền/đứt + bảng điểm).
- Hình `g0` — thứ tự bắt buộc (QUY_TAC_G0 mục 14–17): (0) `python3 tools/hinh_trung.py GOI F <kho gói cũ> tools/kiemthu/hinh` — hình đã có script thì quy đổi số đo, không đo lại; (1) đo điểm bằng `donet`/`duong`;
  - (2) `python3 tools/soi_truoc.py GOI F --cfg CFG --diem "A=x,y B=x,y …"` → xem `F_soi_truoc_*.png` (×6) + DANH SÁCH NÉT / CHÙM NÉT; biên bản `CFG/soi/F_truoc.txt` (thiếu → figflow CHẶN); (3) viết script chỉ nối nét trong danh sách; (4) `figflow.py run --fig F` → soi sau tự chạy;
  - ô khớp nét < 0,85: xem đúng ô đó trong `F_soi_sau_*.png`, sai → sửa script, đúng → figplan `soi_ghi_chu: {"<tên ô>": "đã soi: …"}` (mẫu `mau/figplan_2B_soi_example.yaml`). Thử script sai chỉ trong bản sao gói.
- Loại 11 (sơ đồ/clipart không hệ trục): script dùng `tay.py` (pixel ảnh gốc, có khung) — figflow tự chồng hình, ảnh lệch ở `QA/figflow/work/FIG/FIG_chong.png`.
- Tra dữ kiện hình: `python3 tools/dukien.py MAIN.tex FIG --spec SPEC.yaml`. `figflow.py report` → dòng REVIEW.
Gói đã giao (sửa hình lẻ): `figflow.py run/compare/gate GOI --cfg CFG` rồi `pack.py GOI`.

- Hình sgk/g0/tay: mọi `goc_vuong` phải có quan hệ vuông góc tương ứng trong `quan_he_kiem` (viết theo ĐỀ);
  - vectơ MỘT chữ `\mdbv{u}` (taylint VEC_DAI_1_CHU chặn `\vec{u}`; hai chữ trở lên tự thành mũi tên dài); gốc có màu → bản vẽ có màu (taylint MAU_GOC, chặn).
  - Dòng TÓM TẮT đếm hình KHÁC GỐC — mở trang so sánh các hình đó trước khi gửi duyệt.
- Biểu ngữ ngắn "6 | Góc" thành tiêu đề `\textbf{6.~Góc}` (walk.banner_heading), không tính là hình: số FIG sau nó không cộng biểu ngữ.

## 2c. Lưới mắt cáo / gạch dày 
Hình G0 có lưới (`khung.py` in `gạch … nét ∠… cách … px`): (1) đo trục, elip đáy, nhãn như thường (`donet`);
- (2) thử giả thuyết lưới = ảnh cạnh thiết diện: `luoi_tamgiac.khop(png, p0)` — độ lệch TB ≤ ~0,6 px là đúng, lệch lớn → mô hình sai, đừng chỉnh tay; (3) vẽ theo `sgk_2B_g0.py` FIG016;
- (4) figplan `{cat: sgk, g0: luoi, mau: toan, …}` (`mau/figplan_2B_example.yaml`) → `figflow.py run GOI --cfg CFG --fig F` chạy script → cautruc → g0 (khung + so kiểu/mật độ lưới) → nhan → kiemke;
- (5) `python3 tools/chonghinh_do.py GOI FIG WPT` (≥ 90% ở 1 px là tốt).
- Lỗi `KIỂU GẠCH/LƯỚI … họ nét chính … không có trên bản vẽ` / `MẬT ĐỘ GẠCH/LƯỚI` → chỉnh số nét/pha lưới (`ns`, `nc`) cho khớp chu kỳ gốc.

## 3. fix-source
`mkfix.py` chạy trên `V1/main.tex` — file này bị `fix_source` GHI ĐÈ mỗi lượt onepass (mục đã khai đã áp dụng nên `old` không còn).
- Tạo mục mới: `mv fixes.yaml fixes.yaml.bak` → chạy onepass một lượt → mkfix toàn bộ danh sách (cửa sổ tìm `--line N` chỉ N..N+40: câu dài thì lấy số dòng gần chỗ sửa) → chạy lại.
Tạo mục bằng máy: `python3 tools/mkfix.py OUT/<tên>_V1/main.tex --line N --tu 'cũ' --thanh 'mới' --desc 'Câu 8 (Phần I): …' --fixes CFG/fixes.yaml` (N = "· dòng N" của review_view; gõ dấu cách thay `~` được; `--tu` chép từ bản gọn review_view cũng được — máy tìm chuỗi THÔ (bỏ qua `\left`/`\right`, `\text{;}`, `~`, khoảng trắng) và in ra; `--thanh` viết dạng thô, cùng số `\(` `\)`; `--tat-ca` = mọi chỗ, tự ghi `count`).
- Viết tay chỉ khi mkfix báo lỗi: `old`/`new` chép nguyên văn từ `main.tex` (khối `|-`), lặp thì `count: N`.
`fix_source.py SPEC OUT/<gói> --dry-run` (kiểm, không ghi) → `--build`.
Bỏ câu trùng (đã duyệt): `pattern` regex xóa cả record, `repl: ''`, khai `REMOVED_IDS` trong `db.py`.
Thứ tự: Mục `fixes.yaml` áp dụng THEO THỨ TỰ trong file; mục nhóm 2 `cho_duyet` kiểm khớp trên bản đã qua các mục A# đứng trước → `old` của B phải viết theo chuỗi SAU các A# chồng lên nó (vd. A4 đổi `0\cdot 2^{2}` thì B2c dùng `0\text{,}2^{2}`). `--chon-a` chỉ đổi dòng cho_duyet;
- `SOURCE_ISSUES` của câu đã chọn máy tự bỏ; câu đã chọn có trong `ANSWERS` → onepass DỪNG: tính lại, sửa `ANSWERS`, chạy lại không `--chon-a`.
- Hình vẽ tay ngoài mẫu: QUY_TAC G21 — `CFG/tay/F.tex` + figplan `cat: tay` (máy chép, nhancheck, cài mỗi lượt);
- `NHÃN ĐÈ NÉT` ở hình tay/BBT → dời nhãn hoặc nền trắng, xem `QA/figflow/work/F/F_nhan.png`.

- Rà đáp án: onepass chạy `pacheck` ở bước 4a (sau check_db, TRƯỚC cửa duyệt hình);
  - nhận hai phương trình đường thẳng cùng một đường (khác điểm/tham số, cả dạng chính tắc).
  - Báo nhầm → `bo_qua.yaml` khóa `"PA TN09"` (đuôi ID; khóa so sau khi bỏ khoảng trắng; khóa không khớp câu nào bị báo).
  - `nhom2:` có/không dấu nháy đều được. dot_mul: phương trình có nghiệm ghi sau `⇔ a=4` → thế nghiệm để quyết nhân/thập phân. Lint: đoạn sau viết HOA → `lint_thieu_dau_cau` (chỉ báo).

## 4. Record
Câu dùng chung dữ kiện: `DEPENDS_ON` trong db.py (SKILL mục 6). `mathdb_convert.py QA/cfg_<mã>.py` → `check_db.py OUT/<gói>` (phải ĐẠT) → `v3_compact.py main.tex --log QA/compact_log.json` (kèm `v3_slim`) → `tabnorm.py main.tex`.
Mục `lint` trong log sửa tay; thêm `%[depends_on: <id> (lý do)]` khi cần.
- Tài liệu lý thuyết (0 record): scan báo `Lý thuyết: 0 khối` khi tiêu đề chương in đậm VIẾT HOA không căn giữa -> khai lớp `HEADING` trong db.py (mẫu: CFG lý thuyết L11_LT/L12_LT, `match` trả True cho dòng `\textbf{…}` toàn chữ hoa ≥ 4 ký tự). Lỗi nguồn nhóm 2 của khối lý thuyết: mục `cho_duyet` + `nhom2` trong fixes.yaml (SOURCE_ISSUES chỉ gắn vào record). Câu ghi nhớ VIẾT HOA trong ngoặc kép không phải tiêu đề (`HEADING` trả None, mẫu CFG L10_LT).

## 5. Giao
`python3 tools/pack.py OUT/<gói>` (`--no-pdf`; `--no-originals` chỉ khi người dùng yêu cầu; `--no-clean` không dọn `main.tex`). Không zip tay. Gói đã giao (chỉ có `main.tex`, `fig/`, `media/`) đóng lại được: `pack` giữ các dòng `%[change A#: …]`.
`pack.py` đổi công thức riêng dòng sang `\[…\]`/`align*` trên bản giao (`hienthi.py`). Gói cũ: giải nén, `python3 tools/pack.py GOI` là xong; chỉ có `main.tex`: `python3 tools/hienthi.py main.tex --thu` (xem trước), bỏ `--thu` để ghi.
`pack.py` nén ảnh gốc media/*.png (≤ 64 màu, nhỏ ≥ 20%, sai khác ≤ 3/255; `--khong-nen` tắt).
onepass tự chạy `logcheck.py` sau pack (dòng `5a. logcheck`, mỗi lỗi một dòng `LOGCHECK`; còn lỗi -> mã 3) — phải `0 lỗi` (Missing character = ký hiệu thành ô trống; Overfull \vbox = nội dung bị cắt). Overfull \hbox (tràn lề phải): bảng/ảnh trong ô tabnorm tự xử lý; còn lại thường là MỘT công thức dài liệt kê nhiều đối tượng -> luật ff.py tách thành nhiều công thức nối bằng dấu phẩy (mẫu CFG L12_LT). Cảnh báo tiêu đề mồ côi: xem ảnh trang. Phương án thẳng cột (tùy chọn): `python3 tools/choice_wrap.py OUT/<gói>/main.tex` trước pack.

## 5a. Đồng bộ project (mỗi lần đổi quy tắc / vá công cụ — SKILL mục 0; project chỉ có file trỏ về repo)
```
# trước: kiemthu in `KHÓA CHUẨN … CẦN NGƯỜI DÙNG DUYỆT` -> hỏi người dùng, được duyệt mới push (SKILL mục 0)
git -C tools add -A && git -C tools commit -m "<ngày><chữ>: <tóm tắt>" && git -C tools push origin main
python3 tools/sync_check.py --prev <commit lúc clone> --commit $(git -C tools rev-parse --short HEAD) --state SYNC_STATE_project.md
```
project_write `SYNC_STATE.md` → `claude/SYNC_STATE.md` bằng `edits` (vài dòng). KHÔNG chép SKILL hay tài liệu quy tắc nào khác lên project; `PROJECT_TRO_VE_REPO.md` chỉ ghi khi máy báo ĐỔI/CÒN CŨ.
- chạy lại đến khi "project trùng repo 1/1"; ghi bộ nhớ dự án. `--prev` nhận commit/nhánh git hoặc zip/thư mục cũ.

## 6. Nhiều gói
```
python3 tools/mathdb_index.py KHO.zip --out idx                # INDEX.tsv, ISSUES.tsv, PREVIEW.tsv
python3 tools/mathdb_get.py KHO.zip --type dung_sai --fields id,answer
python3 tools/mathdb_get.py edit GOI/ --id <ID> --old '…' --new '…'   # sửa thẳng gói: chuyển lại sẽ bị onepass chặn (SKILL mục 10)
python3 tools/dau_goi.py GOI                                   # gói đã bị sửa tay ở câu/hình nào
python3 tools/doc_cau.py GOI --id '<mẫu>'                      # máy hiểu câu thế nào (JSON)
```

## Gặp thông báo lỗi
`python3 tools/tra_loi.py "<dán dòng lỗi>"` → in đúng các dòng cách xử lý trong `LOI_HAY_GAP.md` (bảng đầy đủ nằm trong zip, không cần đọc cả bảng).
