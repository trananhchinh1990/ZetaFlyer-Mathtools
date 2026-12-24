# mathdb_tools_2026-12-24a

> **Bản chuẩn: repo GitHub `trananhchinh1990/ZetaFlyer-Mathtools`, nhánh `main`. Khi gửi zip: luôn CẢ BỘ, không bao giờ zip chỉ gồm file cập nhật** (SKILL mục 0).

Repo là bản chuẩn duy nhất (bản 14b). Project chỉ giữ `claude/SKILL_…_V3_2.md` (bản sao, cùng nội dung với repo), `claude/SYNC_STATE.md` (mã băm, sinh bằng `sync_check.py`) và `claude/REVIEW_*`. File nhị phân: `models/FSRCNN_x4.pb` (nguồn: github.com/Saafke/FSRCNN_Tensorflow), ảnh `geo_tikz_toolkit/reference_figures/*.png`.

## Nội dung
- Tài liệu: `VIEC_MODEL.md` (thẻ 2 trang cho model chạy công cụ, 22c), `SKILL_…_V3_2.md`, `README.md`, `CHANGELOG.md` (nhật ký, không bắt buộc đọc), `RUNBOOK.md`, `MANIFEST_mathdb_tools.md`, `CACHE_CONVERTER_MTEF.md`, `GEO_TIKZ_AI_PLAYBOOK.md`, `GEO_TIKZ_SPEC_FORMAT.md`, `QUY_TAC_VE_HINH.md` (quy tắc vẽ lại hình; đã gộp `SCENE_ICON_RULES.md`).
- Mã: mọi `*.py` ở thư mục gốc, `mathdb.sty`, `approved_features.json`, `models/`.
- Mẫu: `mau/*_3B_example.*`, `mau/*_2_1B_example.*`, `mau/*_4B_OnTap_example.*`, `mau/imgprint_2_1_example.yaml`, `mau/scene_icons_example.yaml`, `mau/redraw_3_1_1_example.py`, `mau/redraw_3_1_1_photo_example.py`, `mau/imgprint_3_1_1_example.yaml`, `mau/figplan_3_1_1_example.yaml`, `mau/geo_spec_3_1_1_example.yaml`, `mau/regularize_rules_3_1_1_example.py`, `mau/*_4_1_example.*` (hình loại 6, 9, 11), `mau/cfg_4_2_example.py` (cfg đề thi tối giản), `mau/*_4_3_example.*` (đề thi 4.3: loại 6 có elip, loại 11 theo G16b), `mau/sgk_UD1B_example.py` + `mau/figplan_UD1B_example.yaml` (loại sgk), `mau/sgk_2B_example.py` (06m: sgk không trục, nón quay quanh Ox), `mau/sgk_2B_g0_example.py` (06p: mẫu G0, mô hình 3D), `mau/hinh_tai_lieu.sty` + `mau/hinh_tai_lieu_example.tex` (23a: hình phẳng tài liệu học, G22).
- `geo_tikz_toolkit/`: README_START_HERE, PROMPT_MAU, requirements, `spec/spec_vector_8fig.yaml`, `reference_figures/` (dùng `geo_tikz.py` ở thư mục gốc).

## Đóng zip
Mỗi lần sửa: tăng chữ cuối (…25e → …25f) ở dòng đầu file này → `python3 taomau.py gon` (giữ dữ liệu kiểm thử gọn) → `kiemthu.py` → `git diff --stat` → commit + push (SKILL mục 11) → `sync_check.py` (bắt cả khung/file dùng chung thiếu) → `project_write` tài liệu đổi.
Zip (chỉ khi người dùng yêu cầu hoặc không push được): `git archive --prefix=mathdb_tools_<ngày><chữ>/ -o mathdb_tools_<ngày><chữ>.zip HEAD` — luôn cả bộ.

## Nhật ký (chi tiết: `CHANGELOG.md`)

24a (2026-12-24): rút từ Sổ tay công thức Toán 10 — (1) `kiem_menh_de.py` (mới): mệnh đề ⇔, ⇒, công thức trong tài liệu lý thuyết; model chép câu trong tài liệu, máy thử số cả giá trị đặc biệt (0, bằng nhau, cùng phương, mốc suy từ hằng số), in phản ví dụ đã tính lại ở 400 chữ số hoặc chỗ thiếu điều kiện; rà độc lập tìm 18 lỗ ở bản đầu, đã viết lại lõi và đưa vào ca kiểm; mẫu `mau/menh_de_example.yaml` (bắt lại được 3 lỗi thật: Menelaus, dấu tích vô hướng, tỉ số hai đường thẳng); (2) QUY_TAC_VE_HINH 4.3: không kẻ bảng xét dấu bằng `tabular`; G22.3, G22.7: chiều vectơ theo tọa độ, phần gạch của miền nghiệm, mặt phẳng cắt mặt cầu, tính thử công thức trên hình; (3) LOI_HAY_GAP: 3 lỗi hình, mục "Lỗi mệnh đề lý thuyết"; ca `24a_menh_de_*`.
23b (2026-12-23): vướng ở đề THPT Việt Đức (PDF đề là ảnh quét) — (1) PDF so sánh hình không ra khi xelatex chạy cách ly (liên kết tắt) → chép thư mục thật; (2) `pdf_nguon.py`: đề ảnh quét (không tách được câu nào) → xuất ảnh trang + mẫu `khai_anh.yaml`, lệnh mới `khai`; chữ đề vẫn do model chép theo ảnh, máy không đối chiếu được, mỗi câu khai `bo_qua` KIEM; (3) `de_hoc_sinh.py` (mới): gói → PDF đề không lời giải, không đánh dấu đáp án, còn lộ thì chặn; (4) `kiem_de.py` (mới): đề đúng toán — model khai dữ kiện từng câu trong YAML, máy giải, kiểm dữ kiện khớp nhau, đúng một phương án, so đáp án in trong đề; ca `23b_*`.
23a (2026-12-23): rà soát quy tắc hình sau khi làm Sổ tay Hình học THCS — (1) `nhancheck`: biểu thức đọc nhãn cũ chỉ khớp tọa độ số nên hình đặt nhãn theo tên điểm (`at (A)`) bị bỏ qua mà vẫn báo ĐẠT (sổ tay: 60/129 hình không đọc được nhãn nào, 37 hình đọc thiếu); thay bằng bộ quét ngoặc `tach_node`, hình không biên dịch được / node không đọc được → `KHÔNG KIỂM ĐƯỢC`, mã thoát 1; chép mọi `.sty` của gói; chạy được khi không có ảnh gốc; (2) QUY_TAC_VE_HINH: thêm G22 (hình phẳng tài liệu học, sổ tay), G2 ghi rõ phạm vi, G18.1; (3) README bước 4 ghi thứ bậc ngoài mẫu ngược với G13 → sửa theo G13; (4) mẫu `mau/hinh_tai_lieu.sty` + `mau/hinh_tai_lieu_example.tex`; (5) LOI_HAY_GAP: mục lỗi hình tài liệu học; ca `23a_tach_node_*`.

Các bản trước: `CHANGELOG.md`.
