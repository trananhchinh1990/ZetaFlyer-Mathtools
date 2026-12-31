# SKILL — Word/MathType → LaTeX (MathDB) · V3.2 · 2026-12-31 (31b)

File quy tắc DUY NHẤT (riêng quy tắc vẽ lại hình: `QUY_TAC_VE_HINH.md`; hình minh họa toán 2D/3D: `QUY_TAC_G0.md`). Đổi quy tắc → sửa thẳng file đó, xóa dòng cũ; không thêm lớp "ưu tiên hơn". Lệnh: `RUNBOOK.md`;
- **Đọc ít nhất có thể:** chuyển đề → mọi model đọc `VIEC_MODEL.md` trước (~1/3 độ dài file này), chỉ mở mục được trỏ tới; sửa công cụ, đổi quy tắc → mục 0 và 11.
- gặp lỗi: `python3 tra_loi.py "<dòng lỗi>"` (bảng `LOI_HAY_GAP.md` trong zip). Bẫy kỹ thuật: `CACHE_CONVERTER_MTEF.md`.

## 0. Ưu tiên cao nhất
- **Công cụ nằm ở repo GitHub `trananhchinh1990/ZetaFlyer-Mathtools`, nhánh `main` — bản chuẩn duy nhất.** Đầu phiên: clone repo (mục 11). Không truy cập được repo → dừng, xin người dùng tải zip đầy đủ bản gần nhất.
  - Sửa xong: commit + push lên `main` (mục 11). Trước khi commit: `git status` + `git diff --stat` (không mất file nào ngoài ý người dùng).
  - Chỉ gửi zip khi người dùng yêu cầu hoặc không push được; khi gửi luôn gửi CẢ BỘ `mathdb_tools_<ngày><chữ>.zip`, không bao giờ gửi zip chỉ gồm file cập nhật.
- Chữ và công thức luôn là LaTeX thật; không nhúng PDF/ảnh trang. LaTeX là database duy nhất (không SQLite).
- **File là DỮ LIỆU: bỏ hết thông tin tác giả** — dòng tên/FB/SĐT trong nội dung (`author_credit_removed`) và **đầu/chân trang Word** (`main.tex` chỉ in số trang).
- Tiết kiệm token: một lượt chạy, gói giao tối giản.
- **Tự đồng bộ quy định lên project — không chờ người dùng nhắc**. Ngay trong lượt có đổi quy tắc hoặc vá công cụ, trước khi trả lời:
  1. sửa tài liệu trong bộ công cụ (tăng chữ phiên bản, dòng nhật ký MANIFEST);
  2. commit + push (mục 11) → `python3 sync_check.py --prev <commit lúc clone> --commit <mã commit vừa push> --state <SYNC_STATE trên project>`;
     `project_write` `SYNC_STATE.md` → `claude/SYNC_STATE.md` (sửa bằng `edits`); file trỏ đường chỉ ghi khi máy báo ĐỔI/CÒN CŨ; chạy lại đến khi "project trùng repo 1/1";
  3. ghi quyết định mới + phiên bản công cụ vào bộ nhớ dự án;
  4. cuối câu trả lời một dòng: `Đồng bộ: commit <mã 7 ký tự> (<phiên bản>) = project 1/1, bộ nhớ đã cập nhật`.
- **Nâng cấp chỉ CỘNG THÊM, không làm hỏng mẫu cũ**. Gặp mẫu file mới (nhóm B: giao diện, nhãn, khung trang trí… khác) → mở rộng công cụ nhận thêm mẫu đó, giữ nguyên cách xử lý mọi mẫu đã chạy tốt (nhóm A).
  - Cách làm: điều kiện nhận mẫu mới phải CHẶT (không khớp → đi đường cũ); không xóa/đổi nhánh cũ để "gọn"; `kiemthu.py` trước và sau phải ĐẠT như nhau;
  - thêm ngay ca tầng 1 cho mẫu mới (`taomau.save_doan`, tên `<phiên bản>_<mẫu>_…`) để lần nâng cấp sau không làm hỏng nhóm B.
- **Kiểm thử 5 tầng**, nằm sẵn trong zip: tầng 1 `kiemthu/nho/` (một câu docx cắt nhỏ → walk + format_fix; ca hàm), tầng 2 `kiemthu/hinh/` (spec + ảnh → TikZ), tầng 3 `hoiquy/` (mỗi LOẠI tài liệu — `de_thi`, `ly_thuyet`, `bai_tap` — đúng 1 đề đầy đủ; ca mới cùng loại thay ca cũ), tầng 4 biên dịch thử `mathdb.sty`, tầng 5 kịch bản model cấp thấp trên ca 4_4 (`kichban.py`: mã thoát từng bước, không traceback, `LỆNH TIẾP` không chứa `duyet`, khuôn mẫu không ghi sẵn `qa_da_bao`).
  - Tầng 1, 2 không giới hạn số ca (~20–40 KB/ca, máy bỏ ca trùng).
  - **Vá công cụ → `python3 kiemthu.py`** phải ĐẠT (thay đổi cố ý + người dùng duyệt → `--cap-nhat TÊN`, ghi lý do vào MANIFEST); chỉ sửa tài liệu `.md` → không chạy, ghi `Kiểm thử: không chạy (chỉ sửa tài liệu)`; cuối câu trả lời ghi `Kiểm thử: tầng 1 a/a, tầng 2 b/b, tầng 3 c/c, tầng 4 d/d, tầng 5 e/e` và loại tài liệu chưa có ca đầy đủ.
  - `kiemthu` in thêm dòng `KHÓA CHUẨN` (`khoa_chuan.py`, so với commit lúc clone): ca bị xóa/sửa, chuẩn ghi lại, khóa miễn mới, hằng số đổi
    → kiemthu thoát mã 2; hỏi người dùng (lý do một dòng mỗi mục) TRƯỚC khi push; thân commit ghi `Người dùng duyệt: <lời>` (thiếu → sync_check báo chưa đồng bộ);
    không duyệt → hoàn lại. Cuối trả lời chép dòng `KHÓA CHUẨN`. Làm bằng zip (không có git) → báo cáo ghi rõ `KHÓA CHUẨN: không chạy (không có git)`.
  - **Không tự mở agent thứ hai** (rà, vẽ hay việc khác — tốn token); chỉ mở khi người dùng yêu cầu cho đúng việc đó.
    Thêm luật, mẫu, cửa chặn hoặc khóa miễn mới → model đang làm tự đọc lại diff MỘT lần trước khi push: báo nhầm, bỏ lọt, mẫu cũ bị hỏng.
  - Khóa miễn mới phải khai vào `so_mien.MIEN`; báo cáo giao gói chép dòng `SỔ MIỄN: …` của onepass.
  - **Mỗi đề chuyển xong → `python3 taomau.py tudong --docx SRC --goi OUT/<tên>_V2 --ma <mã>`** (model cấp thấp bỏ qua — VIEC_MODEL mục 5; máy chọn câu có sửa nguồn/cờ lạ/nhãn nổi, câu đầu mỗi loại, mọi hình loại 6).
  - Có ca mới → tăng chữ phiên bản công cụ (chỉ thêm `kiemthu/` + dòng MANIFEST), commit + push.

## 1. Quy trình một lượt
0. **Nguồn chỉ có PDF (không có .docx)**: cùng `onepass`, tham số nguồn là PDF (`onepass SRC.pdf SRC.pdf …`).
  - Máy (`pdf_nguon.py`) quét cấu trúc (khối ĐỀ SỐ, PHẦN, Câu, Lời giải, bảng đáp án), cắt ảnh TỪNG CÂU 200 dpi, khung `nguon.txt` có sẵn đáp án máy đọc, khung hình.
  - **Model viết đề + lời giải bằng LaTeX khi NHÌN ảnh câu** (chữ thô pdftotext chỉ để định vị: hay rơi chỉ số, mũi tên vectơ, căn).
  - Cửa chặn chép nguồn `QA/PDF_KIEM.md` (bắt buộc): so TỪNG CÂU phần đề nguồn ↔ bản dựng theo chữ số, dấu phẩy thập phân, dấu −, ký hiệu quan hệ/tập hợp (chữ trong khung hình bị loại);
  - lệch → sửa `nguon.txt` hoặc khai `bo_qua.yaml` `"KIEM TN03": "lý do"` (sửa nguồn A#/B#, máy đọc lệch).
  - Đáp án lời giải ↔ bảng đáp án nguồn máy đối chiếu ở `QUET.md`.
  - Từ V1 trở đi giống hệt đường Word (rà toán, hình vẽ lại theo figplan, duyệt, pack).
1. `onepass --scan --id-prefix L12.C2.<mã> --lop 12 --chuong 2` → máy sinh sẵn CFG mẫu (`db.py`, `figplan.yaml`, spec nháp `nhap/`, ảnh lưới) và `QA/OXYZ_CHECK.md`; model chỉ điền chỗ `'TODO'`/`cat`.
  - Có phần ĐỀ không lời giải trùng phần có lời giải: **hỏi giữ hay bỏ, chờ trả lời** (ngoại lệ duy nhất của "không hỏi giữa chừng").
2. `onepass` → V1; đọc **`review_view.py V1/main.tex`** (bản gọn, ít hơn ~1/3 token, mỗi câu có dòng `» đáp án … · cờ …` máy đã đọc) MỘT lần, rà toán và đáp án từng câu (mục 7): số học tọa độ Oxyz máy đã kiểm (`oxyz_check.py`, chỉ cần xem dòng KHÁC), phần còn lại tính bằng Python.
  - Mục `fixes.yaml` tạo bằng **`mkfix.py`** (số dòng từ bản gọn; máy tự chép `old` nguyên văn, tự làm duy nhất) — không chép tay.
3. Viết CFG: `db.py` (đề thi PHẦN I/II/III: chỉ `ID_PREFIX`, `GRADE`, `CHAPTER`, `SOURCE_FILE`, `ID_SCHEME = 'by_kind'` + `SOURCE_ISSUES` + khối `no_solution_expected` SCAN.md in sẵn; đáp án TN/DS/TLN máy tự đọc, `answer_for` chỉ cho câu máy để trống; mẫu `mau/cfg_4_2_example.py`), `ff.py` (chỉ khi lint còn), `fixes.yaml` (bằng `mkfix.py`)/`spec.yaml`, `tables.py`, `figplan.yaml` (+ spec/script của từng hình), `run.json` (khi cần; hình theo `QUY_TAC_VE_HINH.md`).
4. Chạy lại → `<tên>_V2.zip`. Mọi lần dừng, onepass in `MODEL_CAN_LAM:` (việc phải làm) và `LỆNH TIẾP:` (chép chạy);
  - mã thoát (mọi công cụ): 0 = xong, giao được · 1 = sửa CFG rồi chạy `LỆNH TIẾP` · 2 = CHỜ NGƯỜI DÙNG (`LỆNH TIẾP` để trống; lệnh duyệt hình in ở `LỆNH_NGƯỜI_DÙNG`, chỉ chạy sau khi người dùng trả lời) · 3 = gói đã đóng nhưng còn lint/phương án KHÁC (chưa được giao).
  - Làm đúng dòng đó, không tự suy quy trình (dừng ở hình: người dùng duyệt rồi `onepass --hinh`).
  - Giao zip + PDF duyệt hình `<tên>_so_sanh_hinh.pdf` (gốc | mới, onepass tự xuất — người dùng yêu cầu; hình nào gốc khác đề đều có khung đỏ "HÌNH GỐC VẼ KHÔNG ĐÚNG, NÊN VẼ THEO NỘI DUNG TOÁN." + lý do rõ, trang đầu liệt kê — QUY_TAC_VE_HINH mục 1) + MỘT danh sách: các sửa `A#` và mục nhóm 2 kèm phương án.
5. Mục **"Máy phát hiện — CẦN XEM"** của `REVIEW_DRAFT.md` (lint `text_in_math`, `int_no_d`, `word_linebreak` (đoạn sau viết thường; đoạn sau viết HOA = `lint_thieu_dau_cau`, chỉ báo), `dot_ambiguous` còn lại, `eqcheck_KHAC`, `oxyz_KHAC`, `kiem_hong` (máy kiểm không ra kết quả = chưa kiểm), **`pacheck_KHAC` — phương án A–D so với kết quả lời giải, BẮT BUỘC kiểm trước khi giao**) phải về 0 trước khi giao: lỗi thật → `mkfix.py` (A#) hoặc luật `ff.py` (trình bày);
  - máy báo nhầm → `CFG/bo_qua.yaml` `"<chuỗi con của dòng đó>": "lý do"` (máy chuyển sang "đã xem, báo nhầm"). TÓM TẮT in `N lint cần xem`; còn lint thì onepass thoát mã 3 (chưa được giao).
6. Lưu `claude/REVIEW_<mã>_TOAN_HOC.md`: hoàn thiện bản nháp máy sinh `V2/QA/REVIEW_DRAFT.md` (chỉ thêm phương án A/B còn TODO và ghi chú toán học); câu trả lời dùng dòng `TÓM TẮT:` onepass in ra.
- Mục CHẶN (mất nội dung, cắt nhầm hình, phần tử Word lạ) tự xử lý trước khi giao. Vị trí báo theo **Câu/Bài N, trang P bản in Word**.

## 2. Lỗi nguồn
| Nhóm | Là gì | Xử lý |
|---|---|---|
| 1 chắc chắn | chính tả, nhãn lệch, ký hiệu/chữ số gõ nhầm, số học sai (tính lại bằng Python) mà **đáp án/kết luận không đổi** | tự sửa: `fixes.yaml`, `%[change A#: …]`, `%[mode: fix-source]`, cờ `source_fix_applied` |
| 2 chờ quyết | sửa sẽ đổi đáp án/kết luận; thiếu đáp án; không chắc ý tác giả | `%[source_issue: … Đề xuất: …]` (cfg `SOURCE_ISSUES`) |
| 3 trình bày | lỗi soạn thảo | format-fix (mục 3) |
- Nhóm 2 luôn kèm ≥ 2 phương án (A = đề xuất, B = giữ/khác) và hệ quả; người dùng trả lời "chọn A hết".
  - **Soạn sẵn bản sửa A ngay khi ghi `SOURCE_ISSUES`**: mục `fixes`/`regex` có `nhom2: <câu>` + `cho_duyet: true` (máy chỉ kiểm khớp, chưa áp dụng);
  - hình: `fig_a: {FIGnnn: {nhom2, cho_duyet: true, desc: "A#: …"}}` + `FIGS_A` trong `redraw.py`.
  - Người dùng chọn A → `onepass … --chon-a` (hoặc `--chon-a VD12,B07`): máy bỏ `cho_duyet`, áp dụng, tự bỏ `SOURCE_ISSUES` của câu đó, ghi `%[change]`;
  - câu đó có trong `ANSWERS` → máy DỪNG, model tính lại và sửa `ANSWERS` theo lời giải mới. Chọn B → xóa mục soạn sẵn và dòng `SOURCE_ISSUES`. Hoàn tác: thêm lại `cho_duyet: true`.
- `%[mode:]`: `strict` hoặc `fix-source`. Format-fix và vẽ lại không đổi mode. Lỗi chỉ ở nhãn/trình bày mà toán đúng → `presentation_label_issue`, người dùng quyết.

## 3. Format-fix (luôn bật, có log)
| Mã | Sửa |
|---|---|
| `math_as_text` | toán gõ chữ (`y = f(x)`, `B. 3`, `\textless{}`) → `\(… \)` |
| `space_around_math` | thêm cách giữa công thức và chữ, tách `\)\(` |
| `ds_label_bold` | Đúng/Sai: đầu mỗi ý luôn `\textbf{a)}` … `\textbf{d)}` (in đậm, chữ thường, cả đề lẫn lời giải); nhãn A./B./C./D. của nguồn → a) b) c) d), "Câu A sai" → "Câu a) sai", hàng tiêu đề bảng đáp án A B C D → a) b) c) d) |
| `ds_sai_upper` | ô đáp án bảng Đúng/Sai: `s` → `S` (viết hoa như `Đ`), chỉ ở dòng bảng trong phần Đúng/Sai |
| `part_heading` | "Phần III." → "PHẦN III." (in đậm; phần còn lại của dòng hướng dẫn giữ như nguồn) |
| `space_after_label` · `space_paren` · `space_punct` | `a) Về`, `(đơn vị`, `đổi?` |
| `dot_mul` | dấu chấm làm dấu nhân trong công thức → `\cdot` (`a.b`, `\vec a.\vec b`, `2.10.10`, `1.\vec k`, `|a|.|b|`); giữ dấu chấm cuối câu và tên khối `ABCD.A'B'C'D'`, `S.ABCD`; `0.7`, `0,7.0,8`, `0.2.0.9`, `52%.85%` đọc đúng (0.7 thập phân; sau số đã có dấu thập phân là phép nhân; `\text{\%.}` → `\%\cdot`); `37.5%`, `62.5%` (số thập phân đứng ngay trước %) giữ thập phân, `%.` trước `\left(` là phép nhân, dấu chấm có `\,` hai bên (`P(A)\,\text{.}\,P(B)`, `10\%\,\text{.}\,50`) là phép nhân, `a.b=kq` mà a·b=kq còn a.b≠kq (`6.6=36`) cũng là phép nhân (máy tính bằng số), tích vô hướng `1.4+3.2+0.3` giữ thành phần 0 là phép nhân; `số.số` (dễ là số thập phân) chỉ đổi khi công thức có phép nhân khác, vế phải là `10^` (dạng khoa học), hoặc công thức đã dùng phẩy thập phân (vế trái 0 / vế phải bắt đầu bằng 0 → giữ); không thì giữ + `dot_ambiguous` (người dùng quyết) |
| `loi_giai_bold` | (cả dòng "Lời giải" trần, căn trái/thụt lề/màu xanh) tiêu đề "Lời giải" không in đậm → `{\centering \textbf{Lời~giải}\par}` (để máy nhận mốc lời giải) |
| `list_in_math` | `x_1; \ldots; x_{40}` |
| `word_linebreak` | nối câu bị ngắt dòng cứng; máy TỰ NỐI khi dòng trước không có dấu câu và đoạn sau bắt đầu chữ thường; KHÔNG nối khi đoạn sau là nhãn ý `a)` `b)` `1)` hoặc dòng trước kết thúc bằng `;`; đoạn sau chữ hoa (tên riêng) chỉ lint → luật ff.py |
| `eval_bar` | thanh dọc gõ bằng chữ `\text{|}_{a}^{b}` → `\Big|_{a}^{b}` |
| `author_credit_removed` | xóa tên tác giả/quảng cáo (`FB tác giả`, `Biên soạn`, SĐT, web) — file là dữ liệu; `pack` chặn nếu còn |
| `unicode_nfc` | nguồn Word có đoạn gõ Unicode tổ hợp (chữ + dấu rời, NFD) → dựng sẵn (NFC) để tìm kiếm/so khớp đúng; không đổi chữ nhìn thấy |
| `unicode_math` | trong công thức gõ Unicode `Ω`, `∣` (U+2223): font toán không có glyph (ô trống trong PDF) → `\Omega`, `\text{|}` |
| `indent_normalize` | bỏ `\quad`/`~`/khoảng trắng đầu dòng (Word dùng để thụt lề): mọi đoạn đều sát lề trái; tiêu đề "Lời giải" gõ bằng ≥ 2 `\quad` → `{\centering …}` như các câu khác |
| `label_norm` | nhãn câu về một dạng: `\textbf{Câu~N.}\quad \textbf{[Mức~độ~k]}~nội dung` (từ `Câu 1:`, `Câu 1.[ Mức độ 2]`, `Bài 4.4 [ Mức độ 2]\quad`, `Bài 1: Tìm…`). Giữ số câu của nguồn; chỉ đổi dấu câu `:`→`.`, khoảng trắng trong nhãn, vị trí `[Mức độ]`; không đổi đề bài |
| `differential_upright` | trong công thức có `\int`: chữ d của vi phân viết thẳng như SGK (`\mathrm{d}x`, `\mathrm{d}t`, `\mathrm{d}u`, `\mathrm{d}\left(… \right)`) |
| `so_muc_tach` | số mục và tên mục là hai đoạn Word riêng (`\textbf{2}` + `Chia đa thức`) → `\textbf{2.~Chia đa thức}` (chỉ khi dòng số đứng một mình, tên ngắn, viết hoa đầu, không phải nhãn Câu/Bài + số) |
| `label_merge` · `option_label` · `stray_bold` | `\textbf{Câu 3.9.}\quad`, `\textbf{A.}~`, bỏ `\textbf{~}` lạc |
- Đầu ra = nguồn + đúng các format-fix đã log. Không dùng để đổi số liệu/kết luận, đổi ⟨ ⟩ thành `<` `>`, gộp/tách/đổi thứ tự. Không chắc → giữ + `needs_user_check`.

## 4. Hình, bảng
### 4.1 Lấy hình
- Ảnh raster: byte gốc vào `media/` (luôn giữ); bản dùng xử lý theo `QUY_TAC_VE_HINH.md`. Đối tượng OLE `PBrush` (ảnh Paint nhúng) là HÌNH (cắt từ bản in PDF), không phải công thức; trường Word `INCLUDEPICTURE` là liên kết ảnh, vô hại (trường khác vẫn chặn).
- Ảnh Word bị cắt (`a:srcRect` ≠ 0): byte gốc nguyên bản vào `media/goc/FIGnnn.<đuôi>`, vùng đã cắt (đúng như hiển thị trong Word) vào `media/fig/FIGnnn.png`; so khớp/chồng hình dùng bản đã cắt.
- Công thức MathType dạng ảnh (WMF/EMF có MTEF) → giải mã thành LaTeX.
- Nguồn chỉ có PDF: hình cắt từ PDF nguồn theo `hinh.yaml` (máy tự khoanh cụm nét/ảnh + nhãn sát hình; khung chưa đúng → sửa `box`/`pad`); mục `bang: true` là BẢNG → dựng `@T` (tabular), không cắt ảnh. Ảnh cắt chỉ là ẢNH GỐC cho bước vẽ lại (figplan), không phải hình giao.
- Hình vẽ Word/vector, BBT, hình có nhãn MathType → cắt từ **bản in PDF của Word** (đúng phiên bản, kiểm bằng text-diff), PNG 300 dpi, sát khối hình. Khung tay `manual_boxes` phải đúng trang (`crop_order_anomaly`). Nền màu → bỏ.
### 4.2 Vẽ lại hình, ảnh minh họa
**Kho hình đã duyệt (`kho_hinh/`) đi TRƯỚC:** `dung.py goi_y`/`lam` (onepass gọi sẵn) tự tra — ảnh gốc giống từng điểm ảnh và đề giống → lắp đúng hình đã duyệt, không vẽ lại; ảnh giống mà đề khác (`KHO GẦN TRÙNG`) → dựng lại từ khai báo cũ, đọc lại đề, người dùng duyệt lại. Ảnh cũ đã đổi cỡ/nén/cắt lề: đề giống và chỉ một hình cùng dáng → cũng lắp; đề khác chữ → `KHO CÙNG DÁNG`, model đọc đề rồi quyết (`kho_hinh.py lap`).
**Kho làm mẫu** (`mau_kho.py`, máy tự gọi): trước khi vẽ → `CFG/mau/DOC_TRUOC.md` (hình đã duyệt gần nhất + lời từng chê); trước khi gửi → cảnh báo `NHÃN XA`; chỉ gợi ý, không lắp, không chặn.
**Người dùng chê hình** → chạy `kho_hinh.py bac` TRƯỚC khi sửa (lưu bản bị chê + lời người dùng; `them` ghép bản đã duyệt vào `kho_hinh/so_loi/`); máy in hình CÙNG NHÓM trong gói và kho → sửa một lượt. Đề xuất quy tắc mới: một nguyên nhân lặp ≥ 3 lần ở ≥ 2 tài liệu (`kho_hinh.py so_loi`), thử trên toàn kho đã duyệt trước, người dùng quyết.
**Người dùng duyệt hình xong** → `python3 tools/kho_hinh.py them GOI --cfg CFG --nguon <mã> --duyet "<lời duyệt>" [--bo <hình chưa duyệt>]`, commit và push. Hình đã duyệt rõ thì **vẽ bằng đường nào cũng lưu**: `dung.py` → khai báo + TikZ; đường khác (g0, sgk, tay, bảng/BBT) → chính bản TikZ/bảng, gặp lại đúng ảnh + đề thì lắp bằng figplan `cat: kho`; ảnh giữ gốc/làm sạch → chỉ lưu quyết định. Hình trong kho bị người dùng bác → xóa/sửa mục đó (`kho_hinh/<mã ảnh>.yaml`). Kho không chứa ảnh gốc, không chứa nguyên văn đề (đề chỉ lưu mã băm); khai báo dựng hình và ghi chú `goc_sai`/`bo_qua` có nhắc lại giả thiết.
**Mặc định DỰNG THEO ĐỀ:** đọc đề, khai số liệu của đề vào `CFG/dung.yaml`, máy dựng hình (`dung.py`, QUY_TAC G20; hình học phẳng: `dung.py lam` — máy đọc ảnh + đề rồi tự khai, model chỉ trả lời câu máy hỏi; trụ/nón/cầu và hình máy không đọc nổi: model chép đề thành các bước dựng, máy kiểm tính chất của đề — `phang.py`, G20 5d); ưu tiên đúng đề > đọc được > bố cục theo gốc; gốc khác đề → vẽ theo đề + QA.
- Hình chưa có mẫu → `ngoai_mau`, theo G0. Đường vẽ chồng lấn được gỡ dần: hình có mẫu mà đi `sgk`/`g0`/11, hoặc đi đường cũ (11 + `may:`), bị `figflow gate` chặn (trừ hình đã duyệt ở gói giao, hoặc `giu_loai_cu: "lý do"`) — QUY_TAC mục 3.0.
**(chỉ cho hình NGOÀI MẪU của `dung.py`) Hình minh họa toán 2D/3D (hình phẳng/không gian, khối, hệ trục + miền tô, tích phân): theo `QUY_TAC_G0.md` (soi trước/soi sau bắt buộc, mục 16) — bố cục theo gốc, chỉ sửa khiếm khuyết, chỗ gốc trái đề thì theo đề + QA "GỐC KHÁC ĐỀ"; màu như gốc (hình minh họa: màu phẳng đơn giản hóa), nét chạm/hở như mắt người (`cham.py`), quan hệ 3D dựng trên mô hình 3D (`mohinh3d`), máy dựng khung trước (`khung.py`) và chặn (`g0check`, figplan `g0:`), model không miễn kiểm.** **Luôn vẽ lại mọi hình** (G1) — trừ ảnh chụp thuần và **tranh minh họa phức tạp có màu mà lớp toán đọc rõ trên gốc: giữ ảnh gốc** (`{cat: 10, giu_goc: "lý do"}`, độ phân giải gốc).
- Thứ tự ưu tiên: **đúng đề > đọc được > bố cục theo gốc** — gốc khác đề thì vẽ theo đề + QA "GỐC KHÁC ĐỀ" (G13, G20);
- hình NGOÀI MẪU cũng theo thứ bậc này: quan hệ toán của đề + nhãn là điều kiện chặn, khác gốc về pixel chỉ ghi QA "KHÁC GỐC" để người dùng duyệt.
- **Đồ thị, hình có hệ trục / miền tô / đường cong (kể cả phác), cung–cầu, đường tròn → loại `sgk`: kiểu vẽ SGK chung của kho (`mdb …`, `mathdb.sty` v1.6), nội dung lấy từ gốc, máy so CẤU TRÚC (`cautruc`: đủ nét, đúng đường, vạch chia, liền/đứt, miền tô) — G19.** **Mọi quy tắc vẽ lại** (nguyên tắc chung G1–G19, phân loại → công cụ, quy tắc riêng từng loại, R1–R9 ảnh minh họa, kiểm trước khi giao, báo cáo, lỗi đã gặp): **`QUY_TAC_VE_HINH.md`** — trước khi đụng tới hình: đọc mục 0 (thẻ nhanh), mục 3 và mục 4.x của loại hình đó;
- đọc cả file khi gate báo lỗi chưa hiểu. Loại 6–11 chạy bằng `figflow.py` (plan → grid → run → compare → gate → report).
- **Hình khối: chạy `g0_dan.py GOI F --cfg CFG` và làm theo `MODEL_CAN_LAM` / `LỆNH TIẾP`; hình khai bằng YAML (`g0_spec.py`), không viết Python (QUY_TAC_G0 mục 18).**
- Giữ vị trí ảnh (`wp:inline`; `wp:anchor` xử lý riêng), căn như Word; `\vec{AB}` = mũi tên dài phủ cả tên (`mathdb.sty`).

## 5. Bảng hiển thị (`tabnorm` + `\mdtabbegin`)
Bảng bố cục chữ | hình (ô chứa hình): giữ cột `p{..}` và `\par` như Word, hình đặt ngang mép trên ô (`\raisebox{-\height}`), có đệm trên/dưới, không chuẩn hoá.
- Bảng 1 cột có viền (khung chữ nhật của Word): chỉ viền ngoài, không kẻ ngang giữa các dòng, đệm trên/dưới. Hình đứng một mình trên dòng: căn giữa.
Không đổi nội dung ô.
- **Ô chéo đầu bảng** (`diag=('nhãn trái-dưới','nhãn phải-trên')`): hàng đầu chỉ cao bằng ô chéo — mặc định cao 1,1 cm (mỗi nhãn một dòng; không đặt quá 1,3 cm), rộng = rộng hai nhãn (≈ 0,19 cm/ký tự) + 1,4 cm và không nhỏ hơn chữ dài nhất cột đầu + 0,6 cm (máy tự tính `diag_size`; khai `diag_w`/`diag_h` chỉ khi cần);
- nhãn phải-trên nâng lên 2,5 pt (`\raisebox`, máy tự làm) để sát mép trên ô, nhãn không được chạm đường chéo (xem PDF; thấp hơn 1,0 cm hoặc hẹp hơn thì nhãn đè đường chéo); các hàng dữ liệu giữ cao như bảng thường;
- **mọi trang so sánh gốc | mới phải TRÍCH bên “mới” NGUYÊN VĂN từ sản phẩm giao** (`BANG_GOC_VS_MOI.pdf` lấy khối `\mdtabbegin…\mdtabend` từ `main.tex` của gói, chạy sau pack; không tìm thấy thì dừng, không dựng bảng khác thay) — người dùng duyệt qua PDF này nên nó không được khác sản phẩm;
- ô chéo của ảnh gốc cao gần gấp đôi hàng dữ liệu, bản vẽ lại không cần theo.
- Bảng có ô chữ dài (> 60 ký tự chữ ngoài công thức; vd. bảng "Giải chi tiết" của lời giải Đúng/Sai): cột đó là cột `X` (`tabularx`, `mathdb.sty` 1.8) rộng hết dòng, chữ xuống dòng trong ô, các đoạn `\par` giữ trong ô (không tách thành hàng); cột ngắn vẫn vừa nội dung.
- Căn giữa, cột vừa nội dung, giãn dòng 1,35, đệm 6pt, cột đầu chữ căn trái/số căn giữa, viền đủ; ô chồng → tách dòng; bảng `\multicolumn`/`\multirow`/lồng → bỏ qua, báo dòng. Xem PDF: không tràn lề.

## 6. Cấu trúc và MathType
- Giữ 100% nội dung và thứ tự (đề, lời giải, đáp án, mục, nhãn). MathType → LaTeX **tương đương ngữ nghĩa**, không biến đổi đại số.
- Đúng/Sai: lời giải phải nói rõ ý đúng/sai (đáp án `a)Đ b)S …` từ lời giải); thiếu → `dung_sai_thieu_ket_luan`.
- Câu trùng = số liệu GIỐNG HỆT (chỉ thay số là câu khác, không đánh dấu trùng).
  - Giữ mọi bản, `duplicate_of`, bản ĐÁP ÁN là `canonical: yes`; xóa chỉ khi duyệt (`REMOVED_IDS`). Số câu Word đánh tiếp sai → báo, chỉ đánh lại khi duyệt.
  - Câu không đứng riêng → `depends_on`: `db.py` khai `DEPENDS_ON = {'TN04': 'LT02 (dữ kiện chung 6.15–6.17)'}` (đuôi ID; máy thêm ID_PREFIX, ghi `%[depends_on: …]`);
  - đoạn dữ kiện chung nằm GIỮA các câu (không có tiêu đề mục) → khai `HEADING`/`heading_text`/`heading_level` trong `db.py` để máy tách thành khối `lythuyet`, đừng để nó rơi vào lời giải câu trước (mẫu: gói OT6_1).
- Đếm công thức: OLE + WMF(MTEF) + OMML; chuyển thành công + lỗi = phát hiện. Phần tử Word lạ → chặn (`unknown_element`). `.doc` → LibreOffice + bắt buộc `fix_progid.py`.
- Chuẩn hóa được: khoảng trắng, ngoặc thừa, Unicode → lệnh, `\lim`/`\ln`…, `\left…\right`. Không được: sửa ngoài nhóm 1, đổi ⟨ ⟩, đổi ký hiệu "cho đúng ý", đổi thứ tự dòng hệ/ma trận. Ký tự font lạ chỉ giải mã khi xác nhận bằng ảnh (`font_char_decoded`/`font_char_unknown`).
- Nghi lỗi → so preview OLE: khác LaTeX = lỗi converter (`converter_fixed`); giống = lỗi nguồn (`suspected_source_error`); không dựng được = `needs_user_check`.

## 7. Rà toán từng câu
Đơn vị là một câu (đề + mọi lời giải + hình).
- **`eqcheck.py`** (onepass bước 3c, sympy) tính lại MỌI chuỗi bằng nhau có số (phân số, căn, lũy thừa, ln/sin/e, |..|, tích phân xác định, `\left. F \right|_a^b`, chuỗi viết nhiều dòng `=` trong lời giải) → `V1/QA/EQ_CHECK.md`, dòng KHÁC vào "Máy phát hiện";
- đẳng thức có biến trong LỜI GIẢI (`eqbien.py`, eqcheck tự gọi): nguyên hàm (đạo hàm hai vế), `f(x) = A = B`, nghiệm thế ngược vào hệ/phương trình; phần đề (ý cố ý sai) không kiểm;
- vế có ký hiệu lạ (S, x₀, f′) → bỏ qua (không đoán), nên model vẫn phải đọc từng câu; máy đọc sai → `CFG/bo_qua.yaml {"chuỗi con": "lý do"}`.
- Máy không bắt được số liệu vô lý mà vẫn tự nhất quán (Bài 4.16: hệ số 1723) → vẫn phải xem đề.
- `oxyz_check.py` (sympy) tính lại mọi đẳng thức có vế trái là vectơ/điểm đã biết tọa độ (`\vec{AB}`, tổ hợp, `[\vec a,\vec b]`, tích vô hướng, độ dài) → dòng KHÁC phải xử lý trước khi giao (`oxyz_KHAC`); dòng KHỚP không cần tính lại.
- **Câu TN: `pacheck.py` (review_draft tự gọi) so 4 phương án với kết quả lời giải (chuỗi, phương trình tương đương bằng sympy, số) → `QA/PA_CHECK.md`; KHÁC (đáp án ≠ phương án lời giải ra, hoặc lời giải ra kết quả khác cả 4 phương án) phải tính lại và xử lý (nhóm 1/2) trước khi giao; câu máy không kiểm được (phương án chữ) model tự đối chiếu.** Tính lại đại số, giá trị đọc từ hình, BBT (x tăng, dấu f′ khớp mũi tên), đáp án khớp lời giải (`numcheck` + Python).
- **Chưa xem hình thì chưa kết luận lỗi.**

## 8. `main.tex` và record
- Không `~` làm cách; `{,}` thập phân (tập hợp có từ hai dấu phẩy `\{1,2,3\}` và dãy số nguyên tăng `i=1,2,3` là liệt kê: giữ dấu phẩy thường, onepass in dòng `4b. dấu phẩy liệt kê`); `;` trong khoảng và danh sách; nhãn `\textbf{Câu 3.9.}\quad`, `\textbf{A.}~`. Công thức trong câu `\(\)`; công thức đứng riêng theo gạch đầu dòng kế. XeLaTeX. Đường dẫn tương đối. TikZ ở `fig/FIGnnn.tex` (kết thúc `%`), `main.tex` chỉ `\input{fig/FIGnnn}`.
- Công thức đứng riêng một dòng (đoạn Word căn giữa chỉ có MỘT công thức, kể cả công thức Word dạng khối và kiểu đoạn căn giữa) → `\[…\]`; nhiều dòng liền nhau → một `align*`, thẳng hàng tại dấu quan hệ đầu tiên (tối đa 6 dòng mỗi cụm vì `align*` không ngắt trang).
  - Máy làm (`hienthi.py`, `pack.py` tự gọi) trên BẢN GIAO; `main.tex` trong thư mục làm việc giữ `{\centering \(…\)\par}` vì các bước kiểm toán đọc dạng đó — không sửa tay, không đổi sớm hơn.
  - Giữ dạng cũ khi: dài hơn dòng (`\[…\]` không tự xuống hàng), nhiều công thức trên một dòng, nằm trong bảng/danh sách. Đoạn Word căn trái giữ căn trái.
  - Dòng `GỘP align*` của onepass chép vào báo cáo để người dùng duyệt (hai công thức không liên quan đứng liền nhau cũng bị gộp).
- Hiển thị (mathdb.sty 1.5): công thức trong dòng (`\(\)`) đặt `\displaystyle` — phân số a/b, tích phân có cỡ đầy đủ như công thức rời (số mũ/chỉ số vẫn tự thu nhỏ); giãn dòng 1,18;
  - dấu `\int` luôn xếp cận trên/cận dưới trên–dưới dấu (`\limits`); không có khe giữa tên hàm và ngoặc lớn (`f(x)`). Không dùng `\dfrac` rời.
- Xuống hàng công thức: công thức dòng NGẮN (rộng < nửa dòng) là một khối không ngắt (`f(-3)+f(3)` luôn trên một hàng; không đủ chỗ thì cả khối xuống hàng);
  - công thức DÀI chỉ được ngắt ở dấu quan hệ (`=`, `⇔`, `⇒`…), không bao giờ ngắt sau `+ − · ×` (`\binoppenalty=10000`).
  - Công thức ngắn đóng hộp luôn nằm TRONG đoạn (`\leavevmode` ở `\mdb@m`): công thức đứng đầu đoạn đi liền dấu câu sau nó — không bao giờ để dấu chấm/phẩy rơi xuống một hàng riêng (lỗi cũ: `\(h'(x)=…\).` đầu đoạn ra hai hàng). Kiểm bằng `kiemthu.py` tầng 4.
- Ảnh giữ lại (mathdb.sty 2.0): ảnh chụp/minh họa không vẽ lại GIỮ MÀU trong kho (`mode: mau`), kèm bản in xám `fig/F_xam.*`; in đen trắng bằng `\mdbinxam`. Hình vẽ lại (TikZ) cũng TÁI TẠO MÀU GỐC (G0.2).
  - Nhãn vectơ trong hình: một chữ cái dùng `\mdbv{u}` (mũi tên ngắn đầu nhọn), hai chữ cái trở lên tự thành mũi tên dài. Ảnh gốc giữ trong media/ được nén (pack nen_anh).
- Giao diện (mathdb.sty 2.2): khung nội dung (Word: bảng 1 ô rộng hết dòng) là `\begin{mdbkhung}[tiêu đề]` — tách được qua trang, `tabnorm` tự chuyển;
  - KHÔNG dùng tabular 1 ô p{} cho khung (không ngắt trang → mất nội dung).
  - Ký hiệu trong `\(\)` luôn là lệnh (`\perp`, `\parallel`, `\gamma`…), không ký tự Unicode thô.
  - **Đáp án chỉ ghi ở `%[answer]`** (bản giao; `ban_giao.py`, pack tự gọi): phương án → `\mdphuongan{…}{…}{…}{…}` (tự chia 4/2/1 cột), ý Đúng/Sai → `\mdmenhde{…}{…}{…}{…}`, dòng "Đáp án:" trong đề TLN → `\mdchigv{…}`;
    không viết nhãn A.–D., a)–d), không gạch chân trong bản giao. Bản giáo viên tự gạch chân phương án đúng và MỌI ý đúng; `\mathdbhocsinh` (đặt trước `\begin{document}`) ẩn đáp án và lời giải.
  - Nguồn đánh ý e)–h) → a)–d) cả đề và lời giải, ghi một dòng `%[change A#]`. Mức độ đứng đầu đề ghi thêm `%[muc_do: …]` đúng như nguồn (không quy 1–4 ra NB–VDC), nhãn in trong đề giữ nguyên.
  - Câu máy không đổi được (dòng `ban_giao: … giữ kiểu cũ` của pack: nguồn gạch chân khác đáp án, không tách đủ phương án/ý…) → xem lại đáp án, không đổi tay.
  - Bản LÀM VIỆC `_V2/main.tex` vẫn giữ nhãn gạch chân: các bước kiểm (pacheck…) đọc dạng đó. `loigiai` tự giữ "Lời giải" cùng khối sau.
- Đánh số câu (tùy chọn cfg): `db.py` định nghĩa `renumber_label(line, seq, section)` → máy đánh lại nhãn `Câu 1.` … `Câu N.` toàn tài liệu (log `renumber`), nhãn gốc giữ ở `%[source_label: Bài 4.5]`; câu thuộc SGK ghi chú ngay sau mức độ: `\textit{(4.5 sgk KNTT)}` (mẫu `mau/cfg_01B_example.py`).
- Metadata chung khai một lần đầu file (kế thừa); record chỉ ghi phần riêng ngay sau `\begin{ex}{ID}`, mỗi dòng ở cột 1, bỏ trường trống:
```latex
\begin{ex}{L12.C3.OnTap.C13}
%[source_label: Câu 3.13]
%[question_type: trac_nghiem_4pa]
%[answer: A]
%[answer_from: loigiai]
%[figs: FIG021]
\textbf{Câu 3.13.}\quad … \begin{loigiai} … \end{loigiai}
\end{ex}
```
- ID `L<lớp>.C<chương>.<mã>.<loại><số>` (VD, B, TN, DS, TLN), không đổi sau khi nhập. `question_type`: `tu_luan`, `trac_nghiem_4pa`, `dung_sai`, `tra_loi_ngan`. `answer_from`: `underline`, `loigiai`, `bold`, `none`. `grade`/`question_type`/`topic` là suy luận.
- Sửa nội dung ghi đầu file, **mỗi mã một dòng** `%[change A12: Bài 46b: 119 → 116]` (không gồm format-fix, vẽ lại); không nối bằng `|` (lẫn với \(|AB|\)). Mọi `A#` trong REVIEW phải có dòng `change`, kể cả xóa câu trùng.
- Không ghi `%[id]` (mã đã ở `\begin{ex}{ID}`); trường giống nhau ở mọi record (`source_file`, `grade`, `chapter`, `status`, `canonical`…) chỉ khai đầu file (`v3_compact`).
- `\mathdbshowidtrue` in mã; `\mathdbhidesoltrue` ẩn lời giải.

## 9. Gói giao
`main.tex` · `mathdb.sty` · `fig/` (TikZ, ảnh đã xử lý) · `media/` (ảnh gốc, luôn giữ) · `cfg/` (db.py, fixes.yaml, figplan, spec, rules, checklist hình đã duyệt — vài KB, không ảnh hưởng biên dịch; chuyển lại đề cũ: `onepass … --dir GOI/cfg`, hình không đổi giữ duyệt cũ; `pack --khong-cfg` để bỏ) · `main.pdf` (tùy chọn).
- Không có QA/, REPORT, tools/, lib/, records.json, bản phụ. Giao bằng `pack.py` (lint, biên dịch, thử giải nén biên dịch lại), không zip tay. Giao zip trong chat, không ghi vào máy người dùng. `main.tex` dùng `\usepackage{mathdb}`;
- `pack` chép `mathdb.sty` (bản chuẩn ở tools) vào gói → giải nén là biên dịch được.
- Đóng lại gói đã giao (không còn `QA/`): `pack` giữ nguyên các dòng `change`/`mode`.

## 10. Nhiều gói, database
- Nhiều gói: không đọc từng `main.tex`; dùng `mathdb_index` → `grep` → `mathdb_get`.
- **Sửa ở đâu:** còn chuyển lại → sửa trong CFG (mkfix, db.py, khai hình), vì onepass dựng `main.tex` từ nguồn + CFG. Sửa thẳng `main.tex`/`fig/` (kể cả `mathdb_get edit`) chỉ khi không chuyển lại nữa;
  - gói mang dấu (`cfg/DAU_GOI.json`, `dau_goi.py`): chuyển lại gói đã sửa thẳng → onepass DỪNG, liệt kê câu/hình; đưa vào CFG rồi chạy lại với `--cho-ghi-de`. Bỏ chỗ sửa là quyết định của người dùng.
- Công cụ mới cần đọc record → dùng `doc_cau.py`, không viết regex riêng.
- `main.tex` đã giao là nguồn chuẩn; `records.json`, index là dẫn xuất (không sửa tay).
- Converter không giải lại bài, không đổi đáp án/ký hiệu, không thêm/bớt dữ liệu, không tự sửa nhóm 2.

## 11. Trong chat
- **Repo GitHub là bản chuẩn DUY NHẤT của công cụ**: project chỉ giữ file trỏ về repo (`PROJECT_TRO_VE_REPO.md`, nằm ở tên SKILL cũ), `SYNC_STATE.md`, `REVIEW_*`; SKILL, RUNBOOK, QUY_TAC_VE_HINH, QUY_TAC_G0, CACHE_CONVERTER_MTEF và code/mẫu cfg chỉ có trong repo (không chép lên project — trùng lặp).
- **`REVIEW_*` chỉ giữ trên project tới khi hết mục nhóm 2 chờ quyết** (kho project được nạp vào mọi chat, càng gọn càng đỡ token): người dùng chọn xong hết (hoặc đề không có nhóm 2) và gói đã giao → `project_delete` file REVIEW đó ngay trong lượt (xóa hẳn, không ghi thêm mục "Đã sửa" vào REVIEW); các sửa vẫn còn ở dòng `%[change A#]` của gói.
  - Không lưu tài liệu bàn giao/kế hoạch lên project quá thời gian thực hiện.
  - **Câu chốt của người dùng: "công việc phiên này đã xong"** = mọi mục chờ quyết của các tài liệu làm TRONG PHIÊN ĐÓ đã được người dùng xử lý: không hỏi lại từng mục, `project_delete` các file REVIEW của chúng, chạy `sync_check` (1/1), cuối trả lời một dòng liệt kê file đã xóa. File REVIEW của phiên khác không xóa theo câu này — hỏi riêng.
- Đầu chat: `git clone --depth 1 https://github.com/trananhchinh1990/ZetaFlyer-Mathtools tools` (lệnh trong RUNBOOK gọi `tools/…`), ghi lại `git -C tools rev-parse --short HEAD` (commit lúc clone). Không truy cập được repo → xin người dùng tải zip (không dựng lại công cụ từ project).
- Vá công cụ: tăng chữ cuối phiên bản, một lần mỗi phiên (`mathdb_tools_2026-10-31l` → `…31m`; ngày mới → `<ngày>a`) ở dòng đầu MANIFEST + tiêu đề SKILL/RUNBOOK, commit + push, đồng bộ project theo mục 0 (`sync_check.py`).
- **Công cụ làm, model chỉ khai:** việc lặp lại (đo ảnh, khớp mô hình, so sánh, dựng hình) phải nằm trong công cụ để model cấp thấp chạy được;
  - model chỉ suy luận ở chỗ công cụ không quyết được (đọc đề lấy a, b; chọn kiểu; vị trí nhãn) và khai bằng YAML.
  - Gặp hình/việc mới phải viết script tay → bổ sung thành mẫu `dung.py` (không thêm kiểu `may:` mới — đường cũ) hoặc công cụ, không lặp lại script tay ở đề sau. Hình có màu: so bằng máy (`so_mau`), không duyệt miễn.
- **Một phiên bản mỗi phiên làm việc:** gom mọi thay đổi của một lượt, chạy `kiemthu.py`, commit + push + đồng bộ project MỘT lần ngay trước khi trả lời; lượt sau cùng phiên giữ nguyên chữ phiên bản.
  - Commit: tiêu đề `<ngày><chữ>: <tóm tắt một dòng>` (vd. `2026-12-14a: dot_mul nhận x.0; +6 ca 19_4`), tác giả `ZetaFlyer`.
  - Mỗi lần push dưới ~4 MB (5,9 MB bị chặn) → nhiều ca kiểm thử mới thì chia nhiều commit theo thư mục.
  - Không `push --force`, không viết lại lịch sử đã push. Push lỗi sau 2 lần → gửi zip cả bộ, báo người dùng.
  - Phiên bản ghi ở dòng đầu MANIFEST và tiêu đề commit (không dùng tag).
- Đổi quy tắc: sửa file này, xóa dòng cũ, đồng bộ theo mục 0.
- Tốc độ: một lượt `onepass` ~30 s, `--hinh` ~10 s → chạy foreground, không chạy nền rồi chờ. Ảnh lưới hình chỉ xem MỘT lần/hình; không đọc lại file công cụ dài khi đã có trong RUNBOOK/thẻ nhanh.

## 12. Hoàn thành khi
Không mất chữ/công thức/hình (text-diff sạch); `logcheck.py` 0 lỗi (onepass tự chạy; không Missing character / Overfull \vbox / tràn lề > 5pt); không còn CHẶN; công thức tương đương; mọi sửa nội dung có `A#` hoặc đã được chọn; format-fix có log, lint sạch; hình theo `QUY_TAC_VE_HINH.md` (mục 6 đã kiểm hết); không còn tên tác giả;
- ảnh gốc trong `media/`; `check_db` ĐẠT; `pack.py` biên dịch được từ gói giao;
- nếu lượt có đổi quy tắc/công cụ: `sync_check` báo project trùng repo 1/1.
