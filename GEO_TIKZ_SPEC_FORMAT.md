# Cú pháp spec (YAML) của geo_tikz

Tọa độ luôn là **pixel trên ảnh gốc**: x sang phải, y xuống dưới (đúng như ảnh lưới của `detect`).

```yaml
image_dir: ../reference_figures      # tương đối với file spec
figures:
  FIG033:
    image: FIG033.png                # mặc định <FIG>.png
    title: 'Hình chóp S.ABCD ...'    # tiêu đề trong module export
    width_cm: 5.2                    # bề rộng hình TikZ (theo khung các điểm)
    points:
      S: [206, 12]                   # điểm đo trực tiếp
      O: {inter: [[A, C], [B, D]], px: [199, 343]}   # giao điểm AC và BD
      E: {mid: [S, C], px: [240, 216]}               # trung điểm
      M: {on: [S, A], px: [75.7, 271.6]}             # thuộc SA, t tự tính từ px (hoặc ghi t: 0.25)
      D: {sum: [A, C, -B]}                           # D = A + C - B (hình bình hành)
      G: {centroid: [A, B, C]}                       # trọng tâm
      H: {foot: [S, [A, B]]}                         # chân đường vuông góc từ S xuống AB
      A: {elip: D, px: [62.5, 165]}                  # [31d] điểm TRÊN elip D: góc suy từ px, điểm đặt đúng trên elip
      C: {elip: D, deg: 0}                           # [31d] góc cho trước (0° = đầu mút phải, CÙNG ĐỘ CAO tâm; 90° = điểm trước nhất)
      Gd: {offset: [G, [0, 28.5]]}                   # [31d] G + (dx, dy) px — vd. đáy đĩa ngay dưới tâm
    ellipses:                        # [31d] đường tròn nằm ngang nhìn nghiêng (đáy trụ/nón, đĩa đèn); góc đo y xuống như tay.tren_elip
      D: {c: G, rx: 55.3, ry: 21.0, depth: 7.5, fill: gray!40, fill_side: gray!12}
      # front/back: solid|dashed|none (nửa trước 0..180 / nửa sau 180..360, vd. đáy nón: back: dashed)
      # depth (px): khối dày — thêm 2 cạnh đứng ở 0°/180° và nửa trước elip đáy; fill/fill_side chỉ tô ở bản final
    solid:  [S-D, S-E-C, A-B-C-D-A]  # chuỗi A-B-C = các cạnh AB, BC
    dashed: [S-A, A-O-C]
    vectors:
      - O->A                                         # rút gọn
      - {from: O, to: B, dashed: true, label: '$\overrightarrow{F}_{2}$', label_at: [104, 47]}
      - {from: O, to: C, t0: 0.3, t1: 1}             # chỉ vẽ một đoạn của OC
    angles:
      - {a: B, o: O, b: A, r_px: 11, text: '$100^{\circ}$', text_at: [71, 137]}
    right_angles: [[A, H, S]]        # ký hiệu góc vuông tại H
    ticks: [[A, M, 1], [M, B, 1]]    # vạch đoạn bằng nhau (số vạch)
    lines: [{from: [10, 20], to: P, style: thin}]    # nét tự do (pixel hoặc tên điểm)
    texts: [{at: [91, 229], text: '\textit{Hình 15}'}]
    dots: all | none | [G, I]        # chấm điểm (mặc định all)
    labels:
      S: [182, 10]                   # tâm nhãn trong ảnh gốc (khuyên dùng — detect đo sẵn)
      A1: {at: [12, 395], text: "$A'$"}
      B: {dir: 'below right'}        # hoặc hướng TikZ; bỏ trống = tự chọn hướng tránh cạnh
    no_label: [K]                    # điểm phụ không ghi nhãn
    ignore: [[0, 200, 60, 247]]      # vùng bỏ qua khi kiểm: CHỈ chữ, watermark, hoa văn (25x: che nét gốc -> chặn)
    skip_edge_check: [Q-G]           # cạnh miễn kiểm (nét màu nhạt, trang trí); 25x: figflow chặn nếu che nét gốc thật (G14). BẮT BUỘC ghi `note`
    note: 'lý do miễn kiểm'
    crop: [x0, y0, x1, y1]           # (tùy chọn) khung dùng tính tỉ lệ; mặc định = khung các điểm
    line_width: semithick            # mặc định
```

Ghi chú

- Tên điểm ghi như ảnh: `A'`, `A1` (= A₁), `A1'` (= A₁′). Tên có `'` phải để trong ngoặc kép khi là KHÓA (`"A'": [12, 395]`); trong danh sách cạnh viết thẳng (`[A-A', A'-B']`). Nhãn mặc định suy từ tên: `A1'` → `$A_{1}'$`.
- **Thứ tự điểm**: điểm chính (tự do) trước, điểm phụ (suy ra) sau — `suggest` chỉ định nghĩa điểm sau từ điểm trước.
- Khóa `on:` bị YAML đọc thành `True`; công cụ đã xử lý, hoặc dùng `along:`.
- `px` ở điểm suy ra = vị trí đo trên ảnh; `check` so điểm tính theo quan hệ với `px`, lệch > 4px báo `DIEM_LECH`.
- Thứ tự khai báo điểm tùy ý; công cụ tự sắp theo phụ thuộc.
- [31d] Cạnh nằm TRONG vùng tô màu của ảnh gốc (nét đứt trên mặt đĩa): kiểu nét đọc trên mực đậm (vùng tô không bị coi là nét liền).
- [31d] Hình có đĩa/đáy tròn + dây/cạnh (đèn treo, trụ, nón): dùng `ellipses` — điểm chạm mép là `{elip: D, …}`, vectơ dọc dây dùng `t1` trên đoạn O→A (không khai đầu mũi tên rời). Mẫu `mau/geo_spec_4_3_example.yaml` FIG007.

## Mã lỗi của `check`

| Mã | Ý nghĩa |
|---|---|
| `NET_THIEU` | ảnh gốc có nét mà TikZ không có (khung đỏ trên overlay) |
| `NET_THUA` | TikZ có nét mà ảnh gốc không có (khung cam) |
| `SAI_KIEU_NET` | spec nói liền mà ảnh đứt (hoặc ngược lại) |
| `CANH_KHONG_CO` | cạnh khai báo nhưng ảnh gốc không có nét ở đó |
| `DIEM_LECH` | điểm khai báo bằng quan hệ lệch khỏi vị trí đo |
| `NHAN_THIEU` | ảnh gốc có chữ ở một chỗ mà TikZ không đặt nhãn |
| `MUI_TEN`, `VECTO_YEU` | không thấy đầu mũi tên / nét vectơ yếu trong ảnh gốc |
| `ELIP_LECH` | [31d] cung elip (nửa trước/sau/đáy) không nằm trên nét ĐẬM ảnh gốc — đo lại tâm, rx, ry, depth |
| `CANH_LECH` | [31d] một phần ba cạnh lệch > max(1,6px; 0,8 nét) khỏi TÂM nét gốc (đo theo pháp tuyến, chỉ lấy vệt gần nhất) — đầu mút đặt sai (vd. C cao hơn tâm làm nét đứt xiên). LỖI; chỉ CẢNH BÁO khi đầu mút là điểm nắn theo quan hệ (hbh, giao…) |
| `LECH_TB` | đường tâm nét TikZ lệch trung bình > ~1.1px so với ảnh — tọa độ đọc chưa chuẩn, chạy `snap` |

ĐẠT = 0 lỗi, nét thiếu và nét thừa đều < 3%, lệch TB ≤ ngưỡng (~1.1px). XEM LẠI = 0 lỗi nhưng vượt 3%. CHƯA ĐẠT = có lỗi.

## Engine kiểm tra

`--engine tex` render bằng XeLaTeX (chuẩn nhất). `--engine py` vẽ nét bằng OpenCV, không cần LaTeX — chênh lệch so với `tex` ≤ 0.1% trên 8 hình mẫu, bắt cùng các lỗi. `auto` (mặc định) chọn `tex` nếu có XeLaTeX + pdftoppm. Biến môi trường `GEO_TIKZ_NO_TEX=1` buộc dùng `py`.

## suggest / snap

- `suggest SPEC --fig F [--apply NEW.yaml]`: với mỗi điểm đang là tọa độ, tìm trung điểm, hình bình hành (cần ≥ 2 cạnh làm bằng chứng), trọng tâm, giao điểm hai cạnh, điểm thuộc cạnh (gợi ý phân số 1/2, 1/3, 1/4… nếu khớp). Dung sai ≈ 0.6% đường chéo ảnh (≥ 2px). Ghi kèm `px` để `check` đối chiếu.
- `snap SPEC --fig F [--apply NEW.yaml] [--radius R]`: dời điểm tọa độ tới tâm chấm gần nhất, hoặc vị trí khớp nét các cạnh nối với nó (điểm nằm giữa một đường thẳng chỉ được dời vuông góc). Chỉ tác động điểm tọa độ, không đụng điểm khai báo bằng quan hệ.
- `--apply` ghi file YAML mới (mất chú thích `#`). Nên ghi sang file khác rồi so.
