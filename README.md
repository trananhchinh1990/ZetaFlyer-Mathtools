# MathDB tools — 2027-01-02 (02a)

**Chuyển đề, mọi model: đọc `VIEC_MODEL.md` (2 trang) trước, chỉ mở SKILL/RUNBOOK/QUY_TAC khi thẻ trỏ tới.**

Chuyển Word (MathType) → LaTeX cho MathDB; nguồn chỉ có PDF (không có .docx) → cùng `onepass`, tham số nguồn là PDF (`pdf_nguon.py`, RUNBOOK mục 0b). Quy tắc: `SKILL_LATEX_MATH_DATABASE_WORD_MATHTYPE_V3_2.md`; vẽ lại hình: `QUY_TAC_VE_HINH.md` (+ `QUY_TAC_G0.md`). Lệnh: `RUNBOOK.md`. Bẫy kỹ thuật: `CACHE_CONVERTER_MTEF.md`. Danh sách file: `MANIFEST_mathdb_tools.md`. Lịch sử thay đổi: `CHANGELOG.md` (không cần đọc để làm việc).

**Ranh giới.** Repo này lo nội dung toán: chuyển đổi từ nguồn (Word, PDF, ảnh), vẽ lại hình, tính và thử toán; sản phẩm là gói MathDB, chưa trang trí. Sắp dạng, giao diện, bìa, bản học sinh, dàn trang thuộc repo [ZetaFly-Soan-thao-tai-lieu](https://github.com/trananhchinh1990/ZetaFly-Soan-thao-tai-lieu); repo đó tự đọc gói MathDB (`nhap_mathdb.py`). Repo này không phụ thuộc repo đó.
- Thêm tính năng thì hỏi: bỏ tài liệu nguồn đi, tính năng còn ý nghĩa không? Không → repo này; còn → repo Soạn thảo. Công cụ tính và thử toán luôn ở repo này.
- `de_hoc_sinh.py` giữ để in nhanh một đề, không phát triển thêm.

Thư mục: `*.py` ở gốc = công cụ · `mau/` = file mẫu CFG (chép sang `CFG/` rồi sửa; `mau/hinh_tay_example/` = TikZ vẽ tay mẫu) · `kiemthu/` (`nho/` tầng 1, `hinh/` tầng 2, `khung/` phần docx dùng chung, `chung/` file trùng của tầng 2) · `hoiquy/` tầng 3 · `models/`, `geo_tikz_toolkit/`.

## Chạy
```
python3 tools/fix_progid.py SRC.docx SRC_fixed.docx          # chỉ khi .doc đã qua LibreOffice
python3 tools/onepass.py SRC.docx PRINT.pdf OUT --code <mã> --dir CFG --prefix L12_C3_<mã> [--scan]
#   -> OUT/<tên>_V2.zip = main.tex + fig/ + media/ + main.pdf
python3 tools/onepass.py SRC.pdf SRC.pdf OUT --code D01 --dir CFG_D01 --prefix <tên>_D01 --scan ...   # nguồn chỉ có PDF: lần đầu quét, chép khung CFG/nguon.txt, model viết LaTeX
python3 tools/kiemthu.py [--jobs N]                           # sau MỖI lần sửa công cụ: 5 tầng phải ĐẠT (tầng 1, 2 chạy song song; tầng 5 = kichban.py)
```
Cần (kiểm bằng `python3 tools/deps_check.py`): python3 (bắt buộc: pypdf, Pillow, numpy, scipy, scikit-image, sympy, lxml, pdfplumber, pyyaml, `opencv-contrib-python-headless<5` ; tùy chọn, chỉ cho imgprint vector: vtracer, cairosvg), poppler, LibreOffice, XeLaTeX + TikZ. Cache (đo nhãn, phép khớp hình `bo_dem.py`): `$MATHDB_CACHE` hoặc `~/.cache/mathdb/` — ngoài gói, không đóng zip; tắt khớp-cache: `MATHDB_KHOP_DEM=0`.

## Chọn đường vẽ hình (máy chọn trước: `dung.py goi_y`, onepass `--scan` tự chạy)
1. **BBT / bảng xét dấu / bảng số liệu / biểu đồ** → `bbt_tikz` · `tab_tex` · `hist_tikz` (loại 2–4, không qua `dung`).
2. **Ảnh chụp thuần** (không yếu tố toán) → loại 10 (`imgprint`, chỉ làm sạch).
3. **Có mẫu dựng theo đề** (hình học phẳng, trụ/nón/cầu, trục số, sơ đồ cây, Ven, đường tròn/elip/hypebol Oxy, đồ thị/miền tô, khối có thiết diện ⟂ Ox, vật tròn xoay, quay quanh Ox, lăng trụ/hộp/chóp/lều, nêm cắt trụ) → `cat: dung`: model khai số liệu của đề vào `CFG/dung.yaml`, máy dựng. Thứ bậc: **đúng đề > đọc được > bố cục theo gốc**.
4. **Ngoài mẫu** → cùng thứ bậc **đúng đề > đọc được > bố cục theo gốc** (G13): hình khối/vectơ → `g0_dan.py` (G0); hình học nét theo điểm → loại 6 (`geo_tikz`); đồ thị/hình phẳng có ảnh gốc mà không có mẫu → `sgk`; ảnh có vật trong bộ icon → 7 (`scene_icons`); ảnh có hệ trục/điểm, vật ngoài bộ icon → 8 (`scene_tikz`); ảnh ghép chụp | sơ đồ → 9; sơ đồ/clipart còn lại → 11 (`tay`, `vec_tikz`). Bảng đầy đủ: QUY_TAC_HINH_TRA_CUU mục 3.
5. **Hình minh họa kiến thức trong tài liệu học, sổ tay** (không phải hình của đề) → G22, lệnh vẽ `mau/hinh_tai_lieu.sty`; không qua figflow.

Mọi hình của gói MathDB đi qua `figflow.py` (cửa `gate` chặn khi còn bước thiếu, và chặn hình có mẫu ở bước 3 mà đi đường ngoài mẫu — `loai_hinh.py`, trừ `giu_loai_cu: "lý do"` hoặc hình đã duyệt ở gói giao). Trạng thái từng đường: `python3 tools/loai_hinh.py bang`. Quy tắc ngắn: `QUY_TAC_VE_HINH.md`; tra cứu: `QUY_TAC_HINH_TRA_CUU.md`. Hình có mẫu mà vẽ tay: phải thử dựng trước; hình vẽ tay được kiểm toán bằng `tay_kiem.py`.

## Công cụ
| Việc | File |
|---|---|
| Một lệnh | `onepass.py` (`--scan`: `scan.py`) |
| Nguồn chỉ có PDF | `pdf_nguon.py` (`quet` · `khai` (đề ảnh quét) · `v1` · `kiem`; onepass tự gọi khi nguồn là .pdf; `selftest`) |
| Chuyển đổi | `run_all.py` · `walk.py` · `omml.py` · `mtef_conv.py` · `wmf_mtef.py` · `pdfclips.py` · `fix_progid.py` · `format_fix.py` |
| Sửa nguồn | `fix_source.py` · `numcheck.py` |
| Bảng | `tab_tex.py` · `tabnorm.py` |
| Đồ thị, BBT, biểu đồ | `graph_tikz.py` · `bbt_tikz.py` · `hist_tikz.py` · `labelsize.py` · `verify_fig.py` |
| **Quy trình hình (bắt buộc mọi hình)** | `figflow.py` (plan → grid → run → compare → duyet → gate → report; mẫu `mau/figplan_3_1_1_example.yaml`) |
| **Dựng theo đề (mặc định)** | `khoi_de.py` (đề → khung oxyz điền sẵn, đỉnh/cạnh bắt buộc) · `dung.py` (`goi_y`, `lam`, `ve`) · hình học phẳng: `dung.py lam` = `viec_hinh.py` (một lệnh, việc cho model) + `nhap.py` (ảnh + đề → khai báo, tự sửa) + `doc_hinh.py` (đọc nét, chữ), mẫu `phang.py` (cả khối tròn) · `do_thi` · `khoi_td` · `tron_xoay` · `quay_ox.py` · `khoi_dd.py` (+ `nem.py`) · `huong.py` (hướng theo gốc); mẫu khai `mau/dung_LT02_example.yaml` |
| Mẫu đơn giản | `mau_don.py` (qua `dung.py`): `truc_so` · `so_do_cay` · `ven` · `oxy` |
| Hình khối ngoài mẫu (G0) | `g0_dan.py` (dẫn đường) · `g0_spec.py` (khai YAML) · `mohinh3d.py` · `sgk_tikz.py` · `khung.py` · `g0check.py` · `soi_truoc.py` · `soi.py` · `kiemke.py` · `cautruc.py` · `cham.py` · `lop.py` · `hinh_trung.py` · `luoi_tamgiac.py` |
| Trạng thái đường vẽ (gỡ dần) | `loai_hinh.py` (`bang` · `kiem` · `thong_ke`) |
| Máy đo dùng chung | `khoi_td.py` · `tron_xoay.py` · `so_mau.py` · `ve_may.py` (đường CŨ loại 11 + `may:`, chỉ chạy lại gói đã giao) |
| Hình học | `geo_tikz.py` · `geo_regularize.py` · `coord_check.py` · `dukien.py` (`GEO_TIKZ_AI_PLAYBOOK.md`, `GEO_TIKZ_SPEC_FORMAT.md`, `geo_tikz_toolkit/`) |
| Vẽ tay (loại 11) | `tay.py` |
| Ảnh minh họa | `vec_tikz.py` (loại 11 → TikZ vector) · `scene_icons.py` (icon + toán như gốc, R1–R9: `QUY_TAC_HINH_TRA_CUU.md` 4.6) · `scene_tikz.py` · `imgprint.py` (+ `models/FSRCNN_x4.pb`) |
| Record, kiểm, giao | `mathdb_convert.py` · `check_db.py` · `v3_compact.py` · `v3_slim.py` · `export_records.py` · `verify_formulas.py` · `pack.py` · `logcheck.py` · `choice_wrap.py` · `de_hoc_sinh.py` (bản đề không lời giải) · `kiem_de.py` (đề đúng toán) · `so_chep.py` (bản gõ đúng như bản gốc, cả ảnh quét) · `mathdb.sty` · `approved_features.json` |
| **Xuất Moodle XML** (chỉ khi người dùng yêu cầu) | `moodle_xml.py GOI/main.tex -o DE.xml` (gói MathDB -> XML; `--kiem FILE.xml`; `--selftest`; mẫu `mau/moodle_mau.xml`; thẻ: `VIEC_MODEL.md` mục 7) |
| Nhiều gói | `mathdb_index.py` · `mathdb_get.py` |
| Đọc một câu (đề, phương án/ý, đáp án, mức độ, lời giải) | `doc_cau.py` — bộ đọc chung, công cụ mới đọc record thì dùng file này, không viết regex riêng |
| Bản giao có cấu trúc (đáp án chỉ ở `%[answer]`) | `ban_giao.py` (pack tự gọi) |
| Chặn mất bản sửa tay | `dau_goi.py` (`python3 tools/dau_goi.py GOI`: gói đã bị sửa ở câu/hình nào) |
| Công thức riêng dòng → `\[…\]`/`align*` (bản giao) | `hienthi.py` |
| Rà toán, REVIEW | `review_view.py` · `review_draft.py` · `pacheck.py` (phương án A–D ↔ lời giải) · `eqcheck.py` · `oxyz_check.py` · `nhancheck.py` · `kiem_menh_de.py` (mệnh đề ⇔, ⇒, công thức trong tài liệu lý thuyết: tìm phản ví dụ, thiếu điều kiện) |
| Kiểm thử, đồng bộ | `kiemthu.py` (5 tầng, chạy sau MỖI lần sửa; cuối in `KHÓA CHUẨN` = `khoa_chuan.py`) · `so_mien.py` (sổ miễn trừ) · `kichban.py` (tầng 5: kịch bản model cấp thấp trên 4_4) · `selftest_25w.py` · `taomau.py` · `hoiquy.py` · `deps_check.py` · `sync_check.py` · `tra_loi.py` (tra dòng lỗi trong `LOI_HAY_GAP.md`) |
| Dùng chung | `cfg_yaml.py` (đọc YAML của CFG, lỗi cú pháp báo dòng/cột) · `bao_loi.py` (lỗi chưa bắt -> `LỖI` + `MODEL_CAN_LAM`, traceback vào $TMPDIR) · `gon_tailieu.py` (tài liệu quy tắc: bỏ dấu lịch sử, tách dòng dài; sync_check tự báo) · `bo_dem.py` (cache bền phép khớp) · `bieuthuc.py` (tính biểu thức an toàn) · `ud_lib.py` · `donet.py` · `duong.py` · `thanhphan.py` |

## Mẫu cấu hình (CFG)
- `mau/*_3B_example.*`: bộ đầy đủ (`db.py` = `cfg_`, `ff_`, `fixes_`, `tables_`, `run_`, `spec_`).
- `mau/*_2_1B_example.*`: `db.py` 5 dòng (`ID_SCHEME = 'by_kind'`), `ff_`, `fixes_`, hình học `geo_spec_` + `regularize_rules_`, ảnh minh họa `scene_` + `imgprint_`.
- `mau/*_4B_OnTap_example.*`: đề ôn tập (`run_`, `ff_`, `fixes_`, `tables_`, `cfg_`).
- `mau/scene_icons_example.yaml`: 6 ảnh minh họa icon (L12_C3_3_1_1: FIG003, 007, 009, 010, 015, 016).
- `geo_tikz_toolkit/spec/spec_vector_8fig.yaml`: spec mẫu 8 hình của geo_tikz.
- `mau/redraw_3_1_1_example.py` + `mau/imgprint_3_1_1_example.yaml` (25j): vẽ lại hình ghép ảnh chụp | sơ đồ toán (FIG017), sơ đồ nét (FIG002, FIG022), lớp toán trên ảnh nền màu (FIG009); `mau/redraw_3_1_1_photo_example.py` (25l): ảnh chụp giữ + sơ đồ toán TikZ (FIG004, 006), minh họa vẽ lại toàn bộ (FIG018).
