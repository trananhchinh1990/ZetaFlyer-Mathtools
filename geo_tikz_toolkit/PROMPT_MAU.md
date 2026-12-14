# Prompt mẫu — dán vào ChatGPT (có chạy code) hoặc Claude

Đính kèm: `mathdb_tools_<phiên bản>.zip` + ảnh cần vẽ lại (`FIGnnn.png`) + đoạn đề/lời giải liên quan.

---
Giải nén zip. Đọc `GEO_TIKZ_AI_PLAYBOOK.md` và làm đúng từng bước cho: FIG___, FIG___.
- Tọa độ theo pixel ảnh (lệnh `detect`, ảnh lưới); không ước lượng.
- Giữ đúng nét, điểm, nhãn của ảnh gốc; không sửa nội dung toán.
- Khai quan hệ bằng `suggest`, đối chiếu với đề; sau `snap` chạy `geo_regularize.py` (điểm trên trục/cạnh, hình hộp song song).
- Chạy `check` sau mỗi lần sửa; dừng khi mọi hình ĐẠT hoặc sau 6 vòng. Không sửa tay `.tex`; không chạy `approve`.
- Gửi lại: spec YAML, `out/SO_SANH_GOC_TIKZ_OVERLAY.pdf`, `out/CHECK_REPORT.md`, `out/redraw_*.py`, báo cáo ngắn (hình ĐẠT, quan hệ cần kiểm, cảnh báo).
---
Không có LaTeX (ChatGPT): công cụ dùng engine `py`; biên dịch `.tex` ở máy bạn để xem bản thật. Thiếu `cv2`: `pip install opencv-python-headless numpy pyyaml pillow`.
