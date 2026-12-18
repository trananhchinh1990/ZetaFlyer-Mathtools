# mathdb_tools_2026-12-18c

> **Bản chuẩn: repo GitHub `trananhchinh1990/ZetaFlyer-Mathtools`, nhánh `main`. Khi gửi zip: luôn CẢ BỘ, không bao giờ zip chỉ gồm file cập nhật** (SKILL mục 0).

Repo là bản chuẩn duy nhất (bản 14b). Project chỉ giữ `claude/SKILL_…_V3_2.md` (bản sao, cùng nội dung với repo), `claude/SYNC_STATE.md` (mã băm, sinh bằng `sync_check.py`) và `claude/REVIEW_*`. File nhị phân: `models/FSRCNN_x4.pb` (nguồn: github.com/Saafke/FSRCNN_Tensorflow), ảnh `geo_tikz_toolkit/reference_figures/*.png`.

## Nội dung
- Tài liệu: `VIEC_MODEL.md` (thẻ 2 trang cho model chạy công cụ, 22c), `SKILL_…_V3_2.md`, `README.md`, `CHANGELOG.md` (nhật ký, không bắt buộc đọc), `RUNBOOK.md`, `MANIFEST_mathdb_tools.md`, `CACHE_CONVERTER_MTEF.md`, `GEO_TIKZ_AI_PLAYBOOK.md`, `GEO_TIKZ_SPEC_FORMAT.md`, `QUY_TAC_VE_HINH.md` (quy tắc vẽ lại hình; đã gộp `SCENE_ICON_RULES.md`).
- Mã: mọi `*.py` ở thư mục gốc, `mathdb.sty`, `approved_features.json`, `models/`.
- Mẫu: `mau/*_3B_example.*`, `mau/*_2_1B_example.*`, `mau/*_4B_OnTap_example.*`, `mau/imgprint_2_1_example.yaml`, `mau/scene_icons_example.yaml`, `mau/redraw_3_1_1_example.py`, `mau/redraw_3_1_1_photo_example.py`, `mau/imgprint_3_1_1_example.yaml`, `mau/figplan_3_1_1_example.yaml`, `mau/geo_spec_3_1_1_example.yaml`, `mau/regularize_rules_3_1_1_example.py`, `mau/*_4_1_example.*` (hình loại 6, 9, 11), `mau/cfg_4_2_example.py` (cfg đề thi tối giản), `mau/*_4_3_example.*` (đề thi 4.3: loại 6 có elip, loại 11 theo G16b), `mau/sgk_UD1B_example.py` + `mau/figplan_UD1B_example.yaml` (loại sgk), `mau/sgk_2B_example.py` (06m: sgk không trục, nón quay quanh Ox), `mau/sgk_2B_g0_example.py` (06p: mẫu G0, mô hình 3D).
- `geo_tikz_toolkit/`: README_START_HERE, PROMPT_MAU, requirements, `spec/spec_vector_8fig.yaml`, `reference_figures/` (dùng `geo_tikz.py` ở thư mục gốc).

## Đóng zip
Mỗi lần sửa: tăng chữ cuối (…25e → …25f) ở dòng đầu file này → `python3 taomau.py gon` (giữ dữ liệu kiểm thử gọn) → `kiemthu.py` → `git diff --stat` → commit + push (SKILL mục 11) → `sync_check.py` (bắt cả khung/file dùng chung thiếu) → `project_write` tài liệu đổi.
Zip (chỉ khi người dùng yêu cầu hoặc không push được): `git archive --prefix=mathdb_tools_<ngày><chữ>/ -o mathdb_tools_<ngày><chữ>.zip HEAD` — luôn cả bộ.

## Nhật ký (chi tiết: `CHANGELOG.md`)

18c (2026-12-18): +12 ca tầng 1 `18c_*` (ca hàm `ve_so_lieu` trong kiemthu): bảng tab_tex (2 bộ bảng mẫu 3B, 4B_OnTap + bảng ô chéo sai tổng/tích lũy), biểu đồ cột hist_tikz (đúng; sai n + hở cột + vượt trục; cột hai dãy sai n), đồ thị graph_tikz (bậc 3, hữu tỉ có tiệm cận, bám gốc đúng / điểm chấm lệch đồ thị), BBT bbt_tikz (đúng / sai dấu f′). Độ phủ: graph_tikz 3% → 79%, hist_tikz 0% → 64%, tab_tex 0% → 40%, bbt_tikz → 82%. Không đổi mã công cụ.
18b (2026-12-18): rà soát repo, người dùng chọn A/A — (1) onepass tự chạy `logcheck.py` sau pack (`5a. logcheck` + dòng `LOGCHECK`), lỗi bản in (ký hiệu thành ô trống, nội dung bị cắt, tràn lề > 5pt) -> mã 3 chưa được giao (trước: pack báo ok dù PDF mất ký hiệu); (2) gỡ tên tác giả trong thuộc tính 27 tệp Word mẫu, tên trong 24 dòng ghi công ở ca kiểm -> `Nguyễn Văn A` (vẫn kiểm việc xóa ghi công), số điện thoại mẫu -> `0900 000 000`; (3) kiểm thử nhanh hơn: tầng 5 dùng bộ nhớ khớp riêng trong lượt và chạy song song với tầng 3, hình nêm chỉ tinh chỉnh 3 ứng viên tốt nhất; (4) MANIFEST chỉ giữ 3 bản gần nhất (6 mục chưa có được chuyển sang CHANGELOG).
18a (2026-12-18): công thức đứng riêng một dòng là công thức hiển thị thật — `hienthi.py` (mới, `pack.py` gọi trên bản giao: `\[…\]`, cụm liền nhau `align*`; `ve_dong` đưa ngược cho eqcheck/mathdb_index); `walk.py` nhận thêm công thức khối `m:oMathPara` và đoạn căn giữa qua kiểu. SKILL mục 8.

Các bản trước: `CHANGELOG.md`.
