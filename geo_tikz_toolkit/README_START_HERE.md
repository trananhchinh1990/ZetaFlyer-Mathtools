# geo_tikz — vẽ lại hình học bằng TikZ, đo từ ảnh, tự kiểm

Dùng `geo_tikz.py` và `geo_regularize.py` ở thư mục gốc bộ tool. Quy trình cho AI: `GEO_TIKZ_AI_PLAYBOOK.md`; cú pháp spec: `GEO_TIKZ_SPEC_FORMAT.md`; prompt cho ChatGPT/Claude khác: `PROMPT_MAU.md`.

```bash
pip install -r requirements.txt
python3 geo_tikz.py doctor && python3 geo_tikz.py selftest
python3 geo_tikz.py detect anh/FIG007.png --out detect                    # 1. đo (ảnh lưới + spec nháp)
python3 geo_tikz.py suggest SPEC --fig FIG007 --apply SPEC_S.yaml          # 2. quan hệ hình học
python3 geo_tikz.py snap SPEC_S.yaml --fig FIG007 --apply SPEC_S.yaml      # 3. kéo điểm về nét
python3 geo_regularize.py apply SPEC_S.yaml rules.py -o SPEC_R.yaml        # 4. bắt buộc: đúng toán
python3 geo_tikz.py all SPEC_R.yaml --out out                              # 5. dựng + kiểm + PDF so sánh
python3 geo_tikz.py export SPEC_R.yaml -o redraw_x.py --out out            # 6. nạp vào fix_source (redraw:)
```
Mẫu: `spec/spec_vector_8fig.yaml` + `reference_figures/`. Máy so nét và vị trí nhãn, không đọc chữ: "ĐẠT" là sàng lọc, vẫn phải xem PDF. Chưa vẽ đường cong (dùng `graph_tikz`/`bbt_tikz`).
