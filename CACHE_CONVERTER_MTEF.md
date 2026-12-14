# CACHE — kỹ thuật và bẫy (không chứa quy tắc; quy tắc: SKILL)

## Đầu vào, cấu hình
- `.docx` + bản in PDF từ chính Word (A4; Letter tự tính tỉ lệ ≈ 0,94). `.doc` → `soffice --convert-to docx` + **bắt buộc** `fix_progid.py` (ProgID rỗng, `w:sym` chữ thường).
- `run.json`: `override {FIG: image/crop/width_pt}`, `manual_boxes {FIG: [trang, [x0,y0,x1,y1]]}`, `drop`, `span_patches`, `format_fix_rules: "ff.py"`.
- PDF "Save as PDF" của Word 2010 không có khung clip → lấy tọa độ bằng pdfplumber, đưa vào `manual_boxes`. Biểu đồ Word (chart) không có ảnh trong docx → `manual_boxes`.

## Word XML
- Bảng lồng trong ô (`w:tc` chứa `w:tbl`): kiểm khi thấy ô trống. Viền bảng: đọc cả kiểu bảng, `tblBorders`, `tcBorders`.
- Textbox/nhóm hình có `mc:Choice` + `mc:Fallback` → chỉ đếm Choice. Bỏ chữ ẩn `w:vanish`.
- BBT là `grpSp` lồng nhau (mỗi nhóm có `chOff`/`chExt`) → ghép phép biến đổi mới tách đúng hàng.
- Chỉ số trên/dưới gõ chữ (`w:vertAlign`) → `\textsuperscript{}`/`\textsubscript{}`. ①②③ → `\textcircled{}`, ℝ → `\mathbb{R}`.
- Ký hiệu: Wingdings F09F/009F = •, Wingdings F077 = ◆ (`\(\blacklozenge\)`, dấu đầu dòng Câu 16 d của 19.3), Wingdings 2 F096 = •, Wingdings F096/F097 = hoa văn trang trí hai bên chữ "HẾT" (bỏ, chuỗi rỗng), Webdings F03D = ●, Webdings F061 = ✓, Symbol F0B7 = •.
- NBSP (U+00A0) quanh `\textit`, sau chỉ số trên → chuỗi `old`/luật `ff.py` phải có ` `.
- Nét/mũi tên Word rời (`Straight Arrow Connector`, `wp:anchor` với `posOffset` rất lớn, lệch ra ngoài trang) không hiện trong bản in nhưng walk.py vẫn ghi dòng `[FIGnnn DRAWING: — chờ cắt từ bản in PDF]` (19.3 FIG006) → xem PDF;
  - không có hình thật thì bỏ dòng đó bằng một mục `fixes.yaml` (`new` rỗng, A#).
- Pandoc làm rơi textbox; LibreOffice không đọc DSMT4 → không dùng.

## MathType / công thức
- Mọi chỗ giải MTEF gọi `mtef_conv.mtef_to_latex` (xử lý "TeX Input Language": lấy nguyên văn TeX, cờ `tex_input`; chuỗi "0" có thể đúng).
  - Nếu MTEF còn có gạch trên/mũ gắn bằng embellishment (chuỗi TeX chỉ ghi `A`, giải mã cấu trúc ra `\overline{A}`) thì dùng giải mã cấu trúc — nhận biết bằng thân OLE dài hơn bản không gạch.
- OLE "Equation Native" có thể cũ hơn ảnh xem trước → walk.py so OLE với MTEF trong WMF cho mọi công thức, khác thì dùng ảnh (`ole_stale_preview_used`).
- OLE rỗng 4096 byte + EMF chỉ có clip = công thức rỗng → bỏ (`empty_equation_dropped`). EMF không có MTEF (Mac Word) → gõ lại bằng `span_patches` + `%[formula_image_transcribed: …]` (dòng riêng).
- Ký tự font: MathType U+EC07/EC08 = `|`, U+F8F0/F8FB = `\lfloor`/`\rfloor`, U+EF01…EF08 = khoảng trắng; ⊕ trong chữ "CĐ" font cũ → `\oplus` + cờ. Mũi tên MathType: variation 36 →, 52 ↔ (chữ trên), 40/44 chữ dưới / trên + dưới.
- `|a|·|b|` gõ trong một cặp thanh MathType → converter ra `\left| a\left| \cdot \right|b \right|` (hiển thị đúng, cấu trúc sai) → `v3_compact` tách (`abs_split`).
- Nguồn hay dùng dấu chấm làm dấu nhân (`1.4+3.2` = 1·4+3·2, `a.b`) → converter ra `\text{.}`;
  - format-fix `dot_mul` tự đổi `\cdot` (mặc định, không hỏi; không ghi A#).
  - Bẫy: `số.số` đứng một mình có thể là số thập phân gõ nhầm (4.1: 5.22 → 5,22) → `dot_ambiguous`, xem FORMAT_FIXES; tên khối `ABCD.A'B'C'D'`, `S.ABCD` giữ dấu chấm.
- LIM có chữ (",lim") → bọc `\mathop{}`; `\text{%}` nuốt dòng; `\mathscr` cần `mathrsfs`.

## Kiểm, báo động giả
- Text-diff tính cả chữ số; nối chữ khi bỏ công thức có thể tạo "từ thiếu" giả.
- "Hàng x BBT không tăng" lấy thứ tự từ XML có thể sai → xem hình. "Biến chưa định nghĩa" có thể định nghĩa trong hình.
- Đếm cực trị bằng đổi dấu trên lưới sai khi nghiệm bội cao → dùng sympy.
- `QUESTIONS.md` gán hình raster "(?)" có thể sai câu → đối chiếu vị trí trong `main.tex`. Ảnh rà soát mỗi câu tối đa 5 trang.
- Nguồn có thể bị thay nhầm công thức: "hàm số \(X\)" không chứa biến, phương án khác loại, đáp án không có trong lời giải → rà.
- Lỗi nguồn hay gặp: mất dấu ′ (`ABCD.ABCD`), góc giữa hai vectơ không chung gốc, giới hạn một phía sai dấu, `y_{CE}`/`y_{C⊕}` thay `y_{CĐ}`, kết luận chép nhầm câu khác, số lời giải không khớp đề.

## fix_source, v3_compact, mathdb_convert
- Mục `regex` chạy SAU mục thay chuỗi; regex `\vec→\overrightarrow` chạy trước regex chính tả. Base là `QA/main_formatfix.tex` (có `~`) → luôn `fix_source → v3_compact → pack`; spec mới chép `old` từ `main.tex` đã gọn.
- Ảnh `.jpeg` không được thay bằng TikZ (regex cần `.png`) → đổi đuôi bằng một mục fix. Khóa YAML có ′ đặt trong ngoặc kép; `desc` không dùng `\'`.
- Câu bắt đầu giữa dòng (sau `\leavevmode\newline`) → mathdb_convert tự ngắt (`record_split`).
- `\textbf{Câu~}\textbf{3.}\textbf{16b.}\textbf{~}` → v3_compact gộp cả dãy `\textbf` đầu dòng.
- Tìm "Hình n" để bỏ: nhớ dạng "(H.2.16)", lỗi gõ "Hìn 14".

## Vẽ lại
- `graph_tikz`: trục theo nghìn/trăm → `ymul`; nhãn tiệm cận ở đầu mút đường, sát mép ngoài khung; nhãn gần gốc dễ đè → thu hẹp khung, chuyển điểm sang `marks`. Mốc làm tròn trong nguồn (t ≈ 18) báo `approx_root`, không phải lỗi.
- `geo_tikz`: tọa độ pixel ảnh gốc; ĐẠT = 0 lỗi, thiếu/thừa < 3%, lệch TB ≤ 1,1 px; sau `snap` chạy `geo_regularize`. Preamble cần `\usepackage{tikz}\usetikzlibrary{calc,arrows.meta}`.

## Ảnh minh họa (scene_tikz, imgprint)
- OpenCV 5 không có `cv2.dnn_superres` (và `cv2.dnn` không đọc FSRCNN/EDSR) → `opencv-contrib-python-headless<5`; thiếu thì imgprint dùng Lanczos. FSRCNN ~0,04 s/ảnh (EDSR ~13 s, không hơn).
- Tự kiểm mất nét: tham chiếu không erode (mũi tên vectơ mảnh bị xóa → OK sai); so ở x4, ngưỡng tham chiếu 80, dung sai 7 px; ngưỡng vector 75 (120 mất mũi tên).
- Phân loại sau khi quy về ~96 dpi; hình ≥ 200 dpi dùng `ink` (vector hóa làm chữ đậm thành vệt).
- Trục màu mảnh trên ảnh chụp: tách theo màu không đủ → `scene_tikz`. XDoG/pencilSketch làm mất nét toán.
- `scene_tikz`: cảnh dựng "chung chung" không giống ảnh → đọc bố cục từ ảnh có lưới pixel. Đọc kỹ ảnh trước khi kết luận lỗi nguồn.
- `imgprint` chế độ `ink`/`gray` có thể làm mất nét rất nhạt của ảnh gốc (dấu − trong \(Q_1(0;-1;0)\), L12_C3_3_1_1 FIG017) mà tự kiểm vẫn OK (tham chiếu cũng không thấy nét) → luôn đọc lại tọa độ/dấu trên bản ra.
- `v3_slim` S1 đánh số tiếp (FIG024…) khi `%[figs]` không khớp thứ tự TikZ → hình vẽ lại lệch số ảnh gốc; `pack` nay cảnh báo.
- Gói `comment` (`\excludecomment`) lỗi khi `\begin{loigiai}…\end{loigiai}` cùng dòng → `mathdb.sty` 1.1 dùng `environ`.
- `imgprint --apply` dọn file không dùng: kiểm `{fig/FIGnnn` (không phải `fig/FIGnnn`, trùng với `media/fig/`); không xóa `.tex` không có chữ `imgprint` ở đầu.
- Word tách run in đậm (`\textbf{Lời}\textbf{~}\textbf{giải}`, `\textbf{[}\textbf{1}\textbf{]~}`) → format_fix `label_merge` gộp SAU luật ff.py (luật cũ viết theo dạng tách vẫn khớp); `\textbf{Lời}~\textbf{giải}` (dấu cách ngoài in đậm) mathdb_convert cũng nhận.
- Công thức MathType `position:absolute` cùng đoạn với ảnh = nhãn vẽ đè lên hình (4.4 TLN3 "O") → walk.py bỏ khỏi chữ, ghi `floating_label_dropped` (equations.csv, run_all JSON); hình vẽ lại phải có nhãn đó. cfg cũ có mục sửa tay chữ này (vd. `\(O\)\includegraphics`) sẽ khớp 0 → bỏ mục đó.
- Nhãn hình `text:` trong spec geo_tikz bọc `{…}` thì coord_check 31h vẫn đọc; chữ tọa độ rộng hơn gốc → `\footnotesize`/`\scriptsize` + `ignore` chỉ vùng chữ.
- `oxyz_check.py` cần `sympy` (`pip install sympy`). Chỉ đọc tọa độ SỐ (có chữ m, a… thì bỏ qua); phương án A./B./C./D. không được đọc làm định nghĩa; điểm định nghĩa ở đề ưu tiên hơn lời giải.
  - Báo KHÁC mà nguồn đúng thường do: tên điểm trùng giữa hai ý (định nghĩa lại M trong lời giải), hoặc vế trái là đại lượng khác cùng tên (AB là độ dài hay vectơ) — xem rồi bỏ qua.
- Nhãn "Câu n:" của đề thường do Word TỰ ĐÁNH SỐ (numPr + lvlText trong numbering.xml), không có trong chữ đoạn → taomau nhận đầu câu qua numbering.xml rồi ghép theo thứ tự với record. Docx cắt nhỏ đánh số lại từ 1 (chuẩn ghi theo đó).
  - Phần chung (styles, numbering, settings, theme ~13 KB nén) tách ra `kiemthu/khung/<băm>.zip`, dùng chung các ca cùng đề.

- Biểu thức trong YAML/cfg (`dung.yaml`, `g0_spec`, `khoi_dd`, `quay_ox`, tọa độ `coord_check`/`numcheck`/`oxyz_check`) tính bằng `bieuthuc.py`: chỉ số, tên, phép toán, gọi hàm, chỉ số `W['AB']`, thuộc tính không bắt đầu `_`;
  - cấm lambda, comprehension, tên/thuộc tính `_…` → ValueError.
  - Lũy thừa viết `**` (`^` chỉ được đổi ở `dung`/`quay_ox`/`khoi_dd`).
  - Cache đo nhãn (`labelsize`) ở `$MATHDB_CACHE` hoặc `~/.cache/mathdb/`, không nằm trong thư mục công cụ.
