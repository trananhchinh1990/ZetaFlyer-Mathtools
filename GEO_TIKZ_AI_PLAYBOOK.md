# AI_PLAYBOOK — quy trình vẽ lại hình bằng geo_tikz (dành cho AI: Claude Sonnet/Opus, ChatGPT)

**Đường vẽ chính của kho là `dung.py` (dựng theo đề, VIEC_MODEL); geo_tikz trong file này chỉ dùng cho hình `dung.py` không có mẫu.**

Đọc hết file này trước khi làm. Làm ĐÚNG THỨ TỰ. Không bỏ bước. Không tự sáng tác tọa độ.

## Nguyên tắc bắt buộc

1. **Tọa độ là PIXEL trên ảnh gốc** (x sang phải, y xuống dưới). Không bao giờ gõ tọa độ cm.
2. **Bám ảnh gốc về NỘI DUNG, nhưng hình phải ĐÚNG TOÁN.** Không thêm nét, điểm, ký hiệu mà ảnh không có (ví dụ dấu góc vuông). Không bỏ nét ảnh có. Nhưng sai số đo (điểm lệch khỏi trục 1px, cạnh hình hộp lệch song song 0,5°) **phải sửa** ở bước 4b — người đọc thấy ngay "A không nằm trên By", "\(\vec i\) lệch khỏi Ox".
3. **Máy là trọng tài.** Chỉ báo "xong" khi `check` ra **ĐẠT**. Không tự tuyên bố hình đúng.
4. **Không sửa tay file sinh ra** (`out/tikz/*.tex`, `redraw_*.py`). Chỉ sửa spec YAML rồi chạy lại.
5. **Không chạy `approve`** — việc đó của người dùng sau khi xem PDF.
6. Mỗi vòng sửa chỉ sửa đúng mục mà CHECK_REPORT báo. Tối đa 6 vòng; quá thì dừng và báo người dùng mục còn lỗi.

## Bước 0 — môi trường

```bash
python3 geo_tikz.py doctor
python3 geo_tikz.py selftest
```
- `selftest` phải ra `SELFTEST ĐẠT`. Nếu không → dừng, báo người dùng.
- Có XeLaTeX → engine `tex`. Không có (ChatGPT) → engine `py`: vẫn kiểm được đầy đủ; file `.tex` vẫn sinh ra, người dùng biên dịch trên máy họ.

## Bước 1 — detect (đo tự động)

```bash
python3 geo_tikz.py detect anh/FIG007.png --out detect
```
Mở **xem ảnh** `detect/FIG007_detect.png`: lưới có số pixel; chấm đỏ = điểm ứng viên `P1 (x,y)`; xanh lá = cạnh liền; cam = cạnh đứt; khung tím = chữ nhãn.
Mở `detect/FIG007_draft.yaml`.

Nếu cần đọc tọa độ kỹ hơn, cắt + phóng ảnh (Python/PIL) quanh vùng cần đọc rồi xem.

## Bước 2 — viết spec (phần duy nhất cần suy nghĩ)

Sao phần `FIG007:` của bản nháp vào spec chung (ví dụ `spec/spec_xxx.yaml`), rồi:

1. **Đặt tên** đúng như ảnh: `A'` → `"A'"`, `A₁` → `A1`, `A₁'` → `"A1'"` (tên có dấu phẩy phải đặt trong ngoặc kép trong YAML). Nhãn tự sinh đúng ($A'$, $A_{1}$, $A_{1}'$), không cần ghi `text`.
2. **Xóa điểm thừa** (detect với hình không chấm sinh nhiều giao điểm giả). **Thêm điểm thiếu** bằng tọa độ đọc trên lưới.
3. **Xếp điểm chính lên đầu** `points:` (đỉnh đáy, gốc O...), điểm phụ (trung điểm, giao điểm, đỉnh suy ra) xuống cuối.
4. **Cạnh**: so ảnh, sửa danh sách `solid:` / `dashed:`. Chuỗi `A-B-C` = cạnh AB và BC. Cạnh đi qua điểm giữa viết thành chuỗi `S-M-A`.
5. **Vectơ** (có mũi tên): chuyển cạnh đó sang `vectors:` dạng `O->A`, hoặc `{from: O, to: A, dashed: true, label: '$\overrightarrow{F}_{1}$', label_at: [x, y]}`.
6. **Góc** có cung: `angles: [{a: B, o: O, b: A, r_px: 11, text: '$100^{\circ}$', text_at: [x, y]}]`.
7. **Chấm**: `dots: all` nếu ảnh có chấm ở mọi điểm; `none` nếu không; hoặc danh sách.
8. **Nhãn**: giữ `labels` từ detect nếu đúng; hộp chữ không đúng thì đọc lại tâm chữ trên lưới.
9. Chữ chú thích như "Hình 12": `texts: [{at: [x, y], text: '\textit{Hình 12}'}]`.
10. `width_cm`: 4–6 (hình cao/hẹp 3.5–4).

Mẫu: `mau/geo_spec_2_1B_example.yaml` (17 hình, có `mau/regularize_rules_2_1B_example.py`), `geo_tikz_toolkit/spec/spec_vector_8fig.yaml` (8 hình, ảnh ở `geo_tikz_toolkit/reference_figures/`). Cú pháp: `GEO_TIKZ_SPEC_FORMAT.md`.

## Bước 3 — suggest (máy dò quan hệ toán học)

```bash
python3 geo_tikz.py suggest spec/spec_xxx.yaml --fig FIG007
python3 geo_tikz.py suggest spec/spec_xxx.yaml --fig FIG007 --apply spec/spec_xxx_s.yaml
```
- Đọc từng dòng gợi ý. **Đối chiếu với đề bài/lời giải nếu có**: đề nói "M là trung điểm" thì nhận; đề không nói và gợi ý là `t ≈ 0.333 (kiểm lại đề)` thì vẫn nhận được (bám ảnh), nhưng ghi chú khi báo cáo.
- Gợi ý vô lý (ví dụ "hình bình hành" giữa 4 điểm không liên quan) → mở file `_s.yaml`, trả điểm đó về `[x, y]`.
- Từ đây dùng file `_s.yaml`.

## Bước 4 — snap (máy tinh chỉnh tọa độ)

```bash
python3 geo_tikz.py snap spec/spec_xxx_s.yaml --fig FIG007 --apply spec/spec_xxx_s.yaml
```
Điểm nào bị dời > 5px → xem lại ảnh: có thể bạn đặt nhầm điểm hoặc thiếu/thừa cạnh nối với nó.

## Bước 4b — regularize (BẮT BUỘC: hình đúng toán)

`suggest`/`snap` chỉ tinh chỉnh từng điểm theo ảnh; chúng **không** bảo đảm điểm nằm đúng trên trục, đầu trục/vectơ đơn vị thẳng hàng với cạnh, hay hình hộp có 12 cạnh song song. Viết `rules.py` (mẫu `mau/regularize_rules_2_1B_example.py`) rồi:

```bash
python3 geo_regularize.py audit spec/spec_xxx_s.yaml                      # tìm điểm gần-thuộc-đường, cạnh gần-song-song
python3 geo_regularize.py apply spec/spec_xxx_s.yaml rules.py -o spec/spec_xxx_r.yaml
python3 geo_regularize.py audit spec/spec_xxx_r.yaml                      # chỉ còn cặp không liên quan
```
Quan hệ lấy từ **đề/lời giải + hình** (gốc tọa độ, điểm thuộc trục nào, đáy là hình gì). Hàm: `on` (điểm thuộc đường), `tips` (đầu trục/vectơ đơn vị trên trục), `cuboid` (hình hộp, thứ tự đỉnh 000,100,010,110,001,101,011,111), `prism` (lăng trụ), `para` (hình bình hành), `mid` (trung điểm), `vert`/`horiz`. Thứ tự: dựng khối trước, `vert/horiz` sau, `on/tips` cuối. Có điểm dời > 5px → xem lại luật (25x: figflow chặn khi dời > max(5px, 2% đường chéo) — chồng hình là chuẩn, gốc khác đề chỉ báo QA). Từ đây dùng `_r.yaml`.

## Bước 5 — check (trọng tài)

```bash
python3 geo_tikz.py check spec/spec_xxx_s.yaml --fig FIG007 --out out
```
Đọc `out/CHECK_REPORT.md`, xem ảnh `out/overlay/FIG007_overlay.png` (hồng = chỉ ảnh gốc có, xanh = chỉ bản vẽ có, đen = trùng).

### Bảng sửa lỗi

| Mã | Ý nghĩa | Cách sửa |
|---|---|---|
| `NET_THIEU` vùng [x0,y0,x1,y1] | ảnh gốc có nét ở đó, spec chưa có | xem vùng đó trên ảnh; thêm cạnh/vectơ/góc; nếu là mảnh chữ hoặc hoa văn thì thêm `ignore: [[x0,y0,x1,y1]]` |
| `NET_THUA` vùng .. | spec vẽ nét ảnh không có | xóa cạnh đó, hoặc nối sai điểm |
| `SAI_KIEU_NET` AB: spec=solid, ảnh gốc=dashed | sai liền/đứt | chuyển AB sang danh sách kia |
| `CANH_KHONG_CO` AB | không có nét AB trong ảnh | xóa AB, hoặc tọa độ A/B sai → snap |
| `DIEM_LECH` M lệch Npx | quan hệ khai báo không khớp ảnh | quan hệ sai → trả M về `[x, y]` hoặc chọn quan hệ khác |
| `LECH_TB` | tọa độ đọc chưa chuẩn | chạy `snap` (bước 4) |
| `NHAN_THIEU` tại [x,y] | ảnh có chữ ở đó, spec không đặt nhãn | thêm nhãn/`label_at`/`texts` tại đúng tọa độ |
| `MUI_TEN` | không thấy đầu mũi tên trong ảnh ở đầu vectơ | đảo `from`/`to`, hoặc đó không phải vectơ |
| `NET_THIEU` sát ký hiệu góc vuông | ký hiệu góc vuông của ảnh gốc to hơn mặc định (0.16 cm) | đặt `right_angle_size: 0.2–0.26` cho hình đó (trong `rules.py`: `R.spec[f]['right_angle_size']=…`) |
| `EXCEPTION` | spec sai cú pháp | đọc thông báo: thường là tên điểm chưa khai báo |

Lặp bước 5 (và 4 khi cần) đến khi **ĐẠT**.

## Bước 6 — xuất bản đối chiếu và báo cáo

```bash
python3 geo_tikz.py sheet spec/spec_xxx_s.yaml --out out
python3 geo_tikz.py export spec/spec_xxx_s.yaml -o out/redraw_xxx.py --out out
```
Gửi người dùng: `out/SO_SANH_GOC_TIKZ_OVERLAY.pdf`, `out/CHECK_REPORT.md`, spec, `out/redraw_xxx.py`, `out/tikz/*.tex`.
Báo cáo ngắn: hình nào ĐẠT, quan hệ đã dùng (đặc biệt những cái "kiểm lại đề"), điểm khác ảnh gốc nếu có, cảnh báo còn lại.
Nếu engine là `py`: nói rõ "ảnh giữa trong PDF là bản xem trước; biên dịch .tex trên máy có LaTeX để xem bản cuối".

## Những lỗi AI hay mắc (đừng làm)

- Gõ tọa độ ước lượng "cho đẹp" rồi tuyên bố xong → luôn đo trên lưới, luôn chạy check.
- Thêm ký hiệu không có trong ảnh (góc vuông, vạch bằng nhau, tên điểm) vì "đúng về toán".
- Sửa số trong `out/tikz/*.tex` thay vì sửa spec.
- Bỏ bước 4b: check vẫn ĐẠT (lệch < 1px) nhưng hình sai toán — điểm A lệch khỏi trục By, \(\vec i\) lệch khỏi Ox, cạnh hình hộp không song song. Người dùng sẽ thấy.
- Khai báo hình bình hành/trung điểm khi ảnh không cho thấy → để `suggest` quyết, rồi tự đối chiếu đề.
- Dùng khóa `on:` mà không biết YAML đọc thành `True` — công cụ đã xử lý; có thể dùng `along:`.
- Tên điểm có ký tự ngoài chữ/số/dấu phẩy trên (`A_1`, `A^*`) — viết `A1`, và nếu cần nhãn khác thì `labels: {X: {at: [x,y], text: '...'}}`.
