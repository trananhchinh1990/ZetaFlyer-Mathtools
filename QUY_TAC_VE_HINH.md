# QUY TẮC VẼ LẠI HÌNH — MathDB · V5.6 · 2026-12-29 (tools 29c; lịch sử thay đổi: `CHANGELOG.md`)

Bộ quy tắc DUY NHẤT cho mọi hình, bảng, ảnh trong gói MathDB, và cho hình phẳng của tài liệu học / sổ tay (G22). SKILL mục 4.2 trỏ về đây;
- `SCENE_ICON_RULES.md` cũ đã gộp vào mục 4.6. Loại 6–11 **bắt buộc chạy qua `figflow.py`** (mục 3.1): máy quy định thứ tự bước, đầu vào bắt buộc và cửa chặn — không làm tay theo trí nhớ. Công cụ con: RUNBOOK mục 2–2b. Đổi quy tắc → sửa thẳng file này, xóa dòng cũ.

## G0. Hình minh họa toán 2D/3D → **`QUY_TAC_G0.md`** (tách file; G0.1–G0.18: bố cục theo gốc (đúng đề trước), màu, mô hình 3D, nhãn, chạm/hở, kiểm kê mực, lưới, chân đường cao, chùm nét, soi trước/sau, kỷ luật quy trình)

## 0a. ĐƯỜNG MẶC ĐỊNH: dựng theo đề — `dung.py` (G20)
1. `python3 tools/dung.py goi_y GOI --cfg CFG --docx SRC.docx` (onepass `--scan` tự chạy) → máy đo cỡ in, **phân loại từng hình** (BBT/bảng/biểu đồ → công cụ loại 2–4; bài thể tích lăng trụ/hộp/chóp/chóp cụt/lều → `khoi_dd`; hình khối/vectơ khác → ngoài mẫu), **tự điền figplan** (`cat: dung`, hoặc `cat: null` + goi_y), in ĐỀ + ghi khung `CFG/dung.yaml` chỉ cho hình có mẫu.
2. Model điền tham số CỦA ĐỀ vào `CFG/dung.yaml` (hàm, cận, số đo, điểm chấm, số ghi trên trục, tên điểm) — KHÔNG đo pixel, KHÔNG viết Python. Mẫu: `mau/dung_LT02_example.yaml`. Hình không thuộc mẫu: `mau_hinh: ngoai_mau` + `ly_do` (chờ model mạnh/người dùng; khi đó mới dùng mục 0 dưới đây).
3. `figflow.py run` (hoặc `dung.py ve GOI --cfg CFG [F]`) → xem `QA/dung/SO_SANH_F.png` (gốc | bản dựng, CỠ IN THẬT) → NGƯỜI DÙNG duyệt (`figflow.py duyet … --nguoi-dung "<lời>"`).
4. Dòng `QA: GỐC KHÁC ĐỀ` → hình đã vẽ đúng đề; chép dòng QA vào REVIEW, khai `qa_da_bao: true` sau khi báo người dùng.

## 0. Thẻ nhanh cho hình NGOÀI MẪU (đọc mục này + mục 3 + mục 4.x của loại đang gặp; đọc cả file khi gate báo lỗi chưa hiểu)
1. `figflow.py plan GOI --cfg CFG` → điền `figplan.yaml` mỗi hình MỘT dòng: `FIG001: {cat: 6, cau: TN1, qa_da_bao: true, spec: geo_spec_X.yaml, rules: regularize_rules_X.py}`; loại 11: `{cat: 11, cau: …, quan_he: "…", script: redraw_X.py}`.
2. `figflow.py grid GOI FIG001,…` → xem `QA/figflow/grid/FIGnnn.png` (×4, vạch đỏ/xanh mỗi 50 px gốc): đọc tọa độ điểm + tâm nhãn MỘT lần (G5); `geo_tikz.py detect` cho nháp nét liền/đứt.
3. Loại 6: spec theo `GEO_TIKZ_SPEC_FORMAT.md` (điểm chính trước; `solid`/`dashed` dạng chuỗi `A-I-B`; `dots`; `labels` = tâm chữ; góc vuông vẽ bằng `lines` theo pixel);
  - `width_cm` = bề rộng khung điểm (px) × bề rộng in Word (pt) / bề rộng ảnh (px) / 28,45. Rules: chỉ quan hệ đề có (`cuboid`, `para`, `mid`, `on`, `vert/horiz`).
  - **Có đĩa/đáy tròn (đèn treo, trụ, nón) → vẫn loại 6**: `ellipses` + điểm `{elip: D, deg|px}` + `{offset: …}`, vectơ dọc dây bằng `t1` (mẫu `mau/geo_spec_4_3_example.yaml` FIG007); máy kiểm `ELIP_LECH`, `CANH_LECH`.
4. **Đồ thị / hình phẳng có hệ trục, miền tô, đường cong (cả hình phác) → loại `sgk` (G19)**: script dùng `sgk_tikz.Hinh` (tọa độ TOÁN), vẽ đồ thị từ hàm, `H.khop(O_px, ux, uy)` khai O/đơn vị đo trên ảnh gốc (`Src.fit`), hình phác bám nét rồi `K.tu_anh` + `khop(..., vach=False)`;
  - figplan `{cat: sgk, cau: …, quan_he: "…", script: sgk_X.py}` (mẫu `mau/sgk_UD1B_example.py`, `mau/figplan_UD1B_example.yaml`).
  - Hình phẳng không hệ trục, nón quay quanh Ox cũng là `sgk` (`ve_truc=(False, False)`, mẫu `mau/sgk_2B_example.py`).
  - Hình KHỐI (trụ, nón, cầu, lều, lăng trụ/hộp/chóp có thiết diện): figplan `g0: khoi` + `mau: toan|minh_hoa` + `quan_he_kiem`;
  - điểm DỰNG bằng `mohinh3d` (G0.10), vẽ bằng `M.px`, `H.mo(M)`;
  - tô `xam_cua='#…'` (toán) / `mau='#…'` (minh họa), cỡ chữ `H.nhan(..., co=pt)` theo `khung.py`; chỗ nét chạm dựng điểm chung (G0.11); mẫu `mau/sgk_2B_g0_example.py`. Hình phẳng minh họa có tô/gạch: `g0: phang`. `cautruc_mien` chỉ khi người dùng duyệt.
5. Loại 11 (sơ đồ/clipart không có hệ trục): script dùng `tay.py` (tọa độ pixel ảnh gốc) theo **G16b**: chỉ đo đại lượng gốc, mọi điểm khác DỰNG từ quan hệ (`tay.tren_elip`, `tay.lerp`), `assert` < 1 px, kiểm điểm dựng nằm trên nét ảnh gốc, xem so sánh ×4 (mẫu `mau/redraw_4_3_example.py`);
  - nét màu nhạt (gray!70) làm `chong_hinh` báo thiếu → dùng gray!85 trở lên; nhãn cỡ chữ đặt bằng `T.raw('\\small')`.
6. `onepass` (đủ) → dừng 4d (mã 2) → gửi PDF so sánh, chờ người dùng → `figflow.py duyet GOI --cfg CFG FIG… --nguoi-dung "<lời>"` → `onepass --hinh` (chỉ chạy hình + pack). Sửa spec/script hình → cũng chỉ `--hinh`.
7. QA "hình gốc khác đề/tọa độ" → KHÔNG sửa hình, ghi REVIEW (G13).

## 1. Mục tiêu

Hình vẽ lại phải **đúng đề**, **đọc được**, **in rõ** và **giữ bố cục hình gốc** (màu theo G0.2).
- **Thứ bậc khi xung đột — MỘT quy tắc cho MỌI hình (G13; áp cả hình ngoài mẫu): đúng đề > đọc được > bố cục theo gốc** (1–3 dưới đây). Kho dữ liệu cần hình ĐÚNG TOÁN và RÕ; ảnh gốc chỉ cho bố cục.
- Hình NGOÀI MẪU (6–11, `sgk`, `g0`) khác ở CÁCH LÀM (đo trên gốc vì chưa có mẫu dựng), không khác thứ bậc: khác gốc về pixel chỉ là QA "KHÁC GỐC" để người dùng duyệt, không chặn.

Với mọi hình:
1. **Đúng đề**: hình dựng từ dữ kiện của đề/lời giải (hàm số, số đo, quan hệ hình học).
  - Gốc khác đề → VẼ THEO ĐỀ, máy ghi QA "GỐC KHÁC ĐỀ" để người dùng biết.
  - **MỌI hình gốc khác đề, mọi đường vẽ, phải BÁO TRÊN PDF SO SÁNH**: khung đỏ đầu trang "HÌNH GỐC VẼ KHÔNG ĐÚNG, NÊN VẼ THEO NỘI DUNG TOÁN." + từng lý do ghi rõ loại lỗi (hình gốc sai toán / sai tọa độ đề / sai dữ kiện đề / sai vị trí–hình dạng …, có số liệu), trang đầu PDF liệt kê các hình đó.
  - Lý do khai `goc_sai: "…"` (dung.yaml hoặc figplan); không khai thì máy (`gocsai.py`) lấy từ QA gốc khác đề. "KHÁC GỐC" (bản vẽ lệch pixel) không phải gốc sai.
2. **Đọc được**: không có nét gần trùng, nhãn không đè, in rõ (cả bản in xám `\mdbinxam`).
3. **Bố cục theo gốc**: đủ thành phần gốc có (điểm, nhãn, nét, miền tô, kiểu gạch, ký hiệu góc), góc nhìn, hướng trục, vị trí tương đối, cỡ in như trong Word.
  - **Phương hướng như gốc**: hướng và độ dài trục, phía của khối, tên đỉnh theo gốc;
  - đề để tự do thì chọn theo gốc, gốc không có thông tin mới theo quy ước SGK; gốc tự mâu thuẫn → giữ đúng đề + QA "HƯỚNG KHÁC GỐC".
  - Nhãn phải gần điểm của mình rõ hơn mọi điểm khác (không để B′ sát h, D sát O).
  - Đề không đủ dữ kiện xác định hình → lấy tỉ lệ và góc nhìn từ gốc.
Ngoại lệ: số/nhãn ghi trên hình sai so với đề → G4 (báo, người dùng duyệt mới sửa).

## 2. Nguyên tắc chung (G1–G20; thứ bậc: mục 1 / G13)

- **G1 · Luôn vẽ lại.** Mọi hình, bảng, ảnh trong tài liệu đều được vẽ lại theo loại của nó (bảng mục 3), không chờ người dùng yêu cầu.
  - Ngoại lệ: (a) **ảnh chụp thuần** (không có yếu tố toán) chỉ được làm sạch cho in (`imgprint`), không vẽ thành tranh (G12);
  - (b) **tranh minh họa PHỨC TẠP có màu** — cảnh vật/đồ vật vẽ chi tiết, nền màu (biển, núi, thuyền, xe…) — mà lớp toán (điểm, đoạn, góc, số đo, nhãn) **đọc rõ trên gốc**: GIỮ ẢNH GỐC, không vẽ lại (`{cat: 10, giu_goc: "lý do"}`), giữ màu, độ phân giải gốc (nguồn PDF: `pdf_nguon` cắt ảnh nhúng ở dpi gốc).
  - Vẽ lại (loại 7/8/9) chỉ khi lớp toán mờ/thiếu, gốc sai đề, hoặc người dùng yêu cầu; gốc sai đề mà vẫn giữ ảnh → QA "GỐC KHÁC ĐỀ" + REVIEW.
  - Không vẽ được (công cụ không hỗ trợ, ảnh quá mờ để đọc) → giữ ảnh, ghi lý do trong REVIEW và báo người dùng; không im lặng bỏ qua.
  - Ảnh gốc luôn giữ ở `media/fig/`.
- **G2 · Không thêm, không bớt nội dung toán.**
  - Không đưa điểm, số, ký hiệu từ lời giải vào hình. Không thêm nhãn mà hình gốc không có, kể cả tên trục, dấu góc vuông, vạch bằng nhau.
  - Không bỏ nét, mũi tên, nhãn mà gốc có.
  - Chỉ áp cho hình CHÉP từ đề. Hình minh họa kiến thức (tài liệu học, sổ tay) theo G22: ký hiệu của khái niệm phải có.
  - Nền, vệt, đường trang trí, watermark, chú thích "Hình …" không phải nội dung → bỏ.
- **G3 · Đúng toán: nắn hình theo quan hệ.**
  - Quan hệ lấy từ đề/lời giải và hình: điểm thuộc trục/cạnh, song song, bằng nhau, trung điểm, tỉ lệ (AB = 2BC), vuông góc, đối xứng.
  - Nắn bằng công cụ (`geo_regularize`, hoặc tính trong script), không dịch tay "cho vừa mắt".
  - Nắn theo quan hệ của đề; điểm dời khỏi gốc quá max(5 px; 2% đường chéo) → QA "KHÁC GỐC" (G13). Quan hệ đề mà gốc không vẽ đúng → vẽ theo đề + QA "GỐC KHÁC ĐỀ" (khai `goc_sai`).
- **G4 · Số liệu theo đề.**
  - Tọa độ, kích thước ghi trên hình phải khớp đề/lời giải.
  - Gốc sai chính tả/số → không tự sửa trên hình. Báo "gốc ghi X, đề/lời giải là Y", người dùng duyệt thì ghi `figure_corrections` (`A#`).
- **G5 · Đo một lần, trên ảnh gốc.**
  - Tọa độ là pixel của `media/fig/FIGnnn.png` (gốc trên-trái, y xuống), đo trên ảnh phóng ×3–4 có lưới.
  - Không đo trên ảnh đã xử lý, không ước lượng.
- **G6 · Ký hiệu như văn bản của bài.**
  - Vectơ `\vec{…}`, dấu trừ thật (−), chỉ số, phẩy thập phân `{,}`.
  - Nhãn là chữ LaTeX thật, không là ảnh.
- **G7 · Số hiệu và vị trí.**
  - `fig/FIGnnn.tex` cùng số với ảnh gốc `media/fig/FIGnnn.png`. Một ảnh gốc → một file; ảnh ghép (a), b), ảnh chụp | sơ đồ) giữ trong một file.
  - Thay đúng chỗ `\includegraphics` cũ bằng `\input{fig/FIGnnn}`; cập nhật `%[figs]`/`%[images]` và cờ `figures_redrawn`/`table_redrawn`.
- **G8 · Ưu tiên công cụ có kiểm tự động** (mục 3).
  - Vẽ tay TikZ chỉ khi không có công cụ phù hợp, vd. vật ngoài bộ icon. Đĩa/elip KHÔNG còn là lý do vẽ tay (`geo_tikz ellipses`).
  - Hình vẽ tay phải tự kiểm theo mục 6 và ghi lý do "vẽ tay" trong REVIEW.
  - Vật có trong bộ icon thì không bao giờ vẽ tay.
- **G9 · Dùng lại spec có sẵn.** Trước khi đo, tìm spec/cfg của chính gói đó: `scene_*.yaml`, `mau/scene_icons_example.yaml`, `geo_spec_*.yaml`, `imgprint_*.yaml`, `redraw_*.py`, REVIEW cũ. Có thì chạy lại, không làm mới.
- **G10 · Máy là trọng tài, mắt là kiểm cuối.**
  - Công cụ báo ĐẠT/0 LỖI mới xong. Mục QA/FLAG/CẢNH BÁO còn lại phải báo người dùng.
  - Sau đó vẫn xem bảng so sánh gốc | mới cho MỌI hình, vì máy không thấy nhãn trục đảo, dấu − mất, nét thừa.
- **G11 · Không sửa tay file sinh ra** (`fig/*.tex` của công cụ). Sửa spec/cfg rồi chạy lại.
- **G12 · Không biến ảnh chụp thành tranh nét bằng xử lý ảnh/AI.** Ảnh chụp chỉ được làm sạch (giữ màu, nền trắng, đúng 300 dpi + bản in xám — R5a) hoặc thay vật bằng icon.

- **G13 · Thứ bậc (mục 1) — MỘT thứ bậc cho MỌI hình vẽ lại: (1) đúng đề > (2) đọc được > (3) bố cục theo gốc.** Kho dữ liệu cần hình ĐÚNG TOÁN và RÕ, không cần giống gốc từng nét.
  - Hình có mẫu: G20. Hình NGOÀI MẪU (6, `sgk`, G0, 11): dữ kiện và quan hệ của đề/lời giải (`dukien`, mô hình, `g0check`) + đủ nhãn, nhãn không đè nét là điều kiện CHẶN;
  - ảnh gốc chỉ cho bố cục (góc nhìn, hướng, vị trí tương đối, thành phần cần có).
  - Bản vẽ khác gốc về pixel (`cautruc`, soi sau, `kiemke`) KHÔNG chặn: figflow ghi QA "KHÁC GỐC", người dùng duyệt bằng mắt trên trang so sánh; không vá ngưỡng, không khai vùng miễn để qua máy.
  - Gốc khác đề → vẽ theo đề + QA "GỐC KHÁC ĐỀ". figplan `chan_khop_goc: true` = chặn theo gốc (chỉ khi người dùng yêu cầu chép đúng gốc). Kiểu vẽ (độ dày, màu, mũi tên, cỡ chữ, kiểu gạch) theo G19.
  - Loại `sgk`: nét vẽ theo toán lệch gốc ≤ 2% đường chéo → giữ bản theo toán + dòng QA "lệch nhỏ"; lệch hơn → QA "KHÁC GỐC" (đo lại nếu do đo sai); chính gốc vẽ sai toán → vẽ theo toán + QA "GỐC KHÁC ĐỀ" (khai `goc_sai`).
  - Loại 6: nắn theo quan hệ làm điểm dời > max(5px, 2% đường chéo), `geo_tikz check` chồng hình chưa đạt → QA "KHÁC GỐC" (không chặn). Loại 11: chồng hình > 6%, so màu → QA "KHÁC GỐC".
  - G0 (`g0check.tach`): lệch chỗ đo, soi, chùm nét, dấu vuông không trùng mực gốc, chạm/hở, chấm lệch, thừa miền tô, đậm nhạt, kiểu/mật độ gạch → QA "KHÁC GỐC";
  - vẫn CHẶN: quan hệ sai, thiếu mô hình, nét/chấm gần mà không qua điểm, dấu vuông không dựng từ mô hình, THIẾU nhãn/miền tô/vùng gạch, nét gốc giữa hai điểm có tên chưa vẽ (G15), che nét gốc (G14), màu in (G0.2).
  - Hình gốc khác dữ kiện đề (ABCD không là hbh, ABC không đều, K không đúng tỉ số, hộp méo) → VẼ THEO ĐỀ, máy ghi QA "GỐC KHÁC ĐỀ".
  - Hình G0: `mohinh3d` mặc định chiếu song song thuần (không uốn khung theo gốc, không tự giữ gốc; `giu_goc` chỉ ghi QA);
  - uốn khung theo gốc / tự giữ gốc chỉ khi `chan_khop_goc: true`.
  - Hình không vẽ được trong ngân sách phiên → giữ ảnh đã làm sạch (`imgprint`) + cờ, làm lại khi có mẫu; không dừng lô để vá công cụ. Phải khai `da_thu` (đường đã thử + dòng CHẶN cuối; thiếu → gate CHẶN) và báo người dùng (mục CHỜ NGƯỜI DÙNG tới khi `nguoi_dung_giu_anh`).
  - Gói đã giao giữ nguyên; quy tắc hiện hành áp khi sửa hình đó lần tới.
  - Ngoại lệ duy nhất (bậc 2 — đọc được): hai nét chung đầu mút tách < 8px ở đầu xa (`net_trung`) → dịch tối thiểu, khai `figplan cho_doi: {P: "lý do"}`.
- **G14 · Không che lỗi.** `ignore` / `skip_edge_check` chỉ để bỏ chữ và trang trí. Máy chạy lại kiểm KHÔNG che: nếu vùng che chứa nét gốc thật → CHẶN (`khong_che`), trừ khi `figplan ignore_ly_do: "lý do"` (lý do hiện trong QA cho người dùng).
- **G15 · Đủ nét gốc.** Ảnh gốc có nét nối hai điểm có tên (phủ ≥ 85%) mà spec không khai → CHẶN (`net_goc`). Bắt được lỗi đọc hai nét sát nhau thành một (FIG010: A'A và A'G).
- **G16 · Hình vẽ tay (loại 11) cũng chồng hình (chỉ QA "KHÁC GỐC", không chặn).** Script dùng `tay.py` (`tay.Hinh(FIG, W, H, rong_pt)`, tọa độ = pixel ảnh gốc, có khung = cỡ ảnh). figflow render và so nét với ảnh gốc: thiếu/thừa ≤ 6% (`chong_hinh`), ảnh chồng ở `QA/figflow/work/FIG/FIG_chong.png` (đỏ = chỉ có ở gốc, xanh = chỉ có ở bản vẽ).
  - Phần bỏ theo G2 khai `bo_vung` + `bo_vung_ly_do`. Vẫn cần `quan_he` + `assert`.
- **G16b · Vẽ tay: dựng từ quan hệ, không gõ tọa độ rời (lỗi 4.3 FIG007).** Chồng hình loại 11 chỉ bắt lỗi lớn (~3 px, ≤ 6%), không bắt lỗi hướng ở nét sát nhau.
  - Bắt buộc: (1) chỉ đo đại lượng gốc (đỉnh, tâm + bán kính elip, độ dày khối, góc điểm trên elip, tỉ lệ `t` đầu mũi tên);
  - (2) mọi điểm khác DỰNG (`tay.tren_elip`, `tay.lerp`, chung hoành/tung độ); (3) `assert` mọi quan hệ < 1 px, không nới ngưỡng;
  - (4) điểm dựng nằm trên nét gốc (bán kính 2 px), ≥ 90% điểm mẫu mỗi đoạn chính trên nét gốc — sai thì đo lại đại lượng gốc; (5) màu theo G0.2, độ dày theo kho; (6) xem so sánh ×4 từng nét.
- **G17 · Nét có trên ảnh gốc thì phải có trên hình vẽ lại**, kể cả khi gốc vẽ chồng/mờ. Không thêm nét chỉ có trong lời giải (G2).
- **G18 · Nhãn không bị nét che, đường cong trơn — ưu tiên ĐỌC ĐƯỢC ở phần nhãn.**
  1. `nhancheck.py`: khối chữ đã lấp khe (0,8 chiều cao chữ); nét trong khối hoặc cách < 30% chiều cao chữ = **NHÃN ĐÈ NÉT**; hai nhãn cách < 0,5 chiều cao = **NHÃN DÍNH NHAU** (ngưỡng tuyệt đối).
  - Máy đọc nhãn đặt theo mọi cách (tọa độ số, tên điểm `at (A)`, biểu thức, `node` trong đường vẽ).
  - Hình không biên dịch được hoặc có node không đọc được = CHƯA KIỂM, không phải ĐẠT (`KHÔNG KIỂM ĐƯỢC`, mã thoát 1).
  2. Hình G0: KHÔNG tự dời (G0.6). Hình khác: máy tự dời gần (tổng ≤ 0,6 chiều cao chữ, `CFG/nhan_doi.yaml`, ≤ 3 vòng);
  - còn lỗi → CHẶN, sửa trong script (phía trống, giữa khe, cỡ ≥ 7 pt, nhiều dòng = một `\shortstack[l]{…}`); `nhan_cho_phep` chỉ khi hết chỗ, có lý do; hộp `bo_vung` của nhãn nới 1 chiều cao chữ.
  3. Nét trơn: nét bám ảnh qua `tay.tron(pts, lech=1.2–3)`; hàm đã biết → vẽ TỪ HÀM khớp O/đơn vị (kiểm tỉ lệ cực trị trước khi tin `Src.fit`, UD1B FIG005). `nhancheck.muot` CHẶN nét ≥ 12 đỉnh gãy > 18° giữa hai đoạn ngắn, hoặc LƯỢN SÓNG (hai điểm uốn cách < 45 px).

- **G19 · Kiểu SGK chung + so CẤU TRÚC với gốc.** Áp dụng cho đồ thị hàm số, hình phẳng có hệ trục, miền tô/gạch sọc, hình phác đường cong, đồ thị cung–cầu, hình tròn/vành khuyên (figflow loại `sgk`).
  1. **Kiểu vẽ là chuẩn chung của cả kho** (bộ `mdb …` trong `mathdb.sty` v1.6, không chép kiểu của gốc): trục `mdb truc` 0,5pt mũi Stealth;
  - đồ thị `mdb dothi` 0,9pt (đường thứ hai `mdb dothi2` xám 55% khi gốc không phân biệt bằng màu; gốc có màu → màu như gốc); cạnh/đường thẳng `mdb canh` 0,6pt; nét đứt `mdb phu`; vạch chia `mdb vach`;
  - tô `mdb xam` (14%) / `mdb xam2` (28%), gạch sọc `mdb soc` (45°); chấm `mdb diem`; khung công thức `mdb khung`;
  - chữ `\small` (hình trong phạm vi G0: cỡ chữ quy đổi theo gốc).
  - Màu: theo G0.2 (TÁI TẠO MÀU GỐC cho cả hình toán và minh họa — vectơ/nét màu, miền tô ΔE ≤ 20, chấm điểm); kiểu gạch giữ như gốc.
  2. **Nội dung lấy từ gốc**: hàm/dáng đường, giao điểm, miền tô, vạch chia nào có, số nào ghi, nhãn nào, nét nào liền/đứt, đoạn gióng, ô chú thích.
  - Hình phác (không công thức) bám nét gốc (`Src.trace` + `tay.tron`) rồi đổi tọa độ (`K.tu_anh`).
  - Giữ tỉ lệ hai trục như gốc (đơn vị y = đơn vị x × uy/ux) để dáng giống. Nhãn đặt bằng anchor TikZ (`below left`, …) quanh điểm neo;
  - nhãn nằm trong miền gạch như gốc → `nen=True` (nền trắng) — KHÔNG dùng nền trắng đè lên đường đồ thị/trục.
  3. **`cautruc.py` so cấu trúc (CHẶN)**: (a) mực gốc gồm cả nét nhạt, chữ gốc tự tách + `chu_vung`; (b) miền tô so riêng (mực trong ≥ 2 lần ngoài);
  - (c) nét gốc thiếu ở đầu nét → QA, giữa nét / nét thiếu hẳn / chi tiết nhỏ → LỖI;
  - (d) nét mới trong hành lang nét gốc: ≤ max(2,5 px; 0,8% chéo) khớp, ≤ max(4 px; 2%) khớp + QA, hơn → LỖI;
  - (e) đổi tọa độ chỉ co giãn từng trục + tịnh tiến (lệch > 3% → QA); (f) liền/đứt như gốc; (g) vạch chia thiếu → LỖI, thừa → QA.
  - Ảnh `FIG_cautruc.png`: xám gốc, xanh mới, đỏ thiếu, cam lệch, tím chữ.
  4. Sau `cautruc` vẫn chạy `nhancheck` (G18; khóa dời nhãn = tọa độ toán của điểm neo, `sgk_tikz` tự áp `nhan_doi.yaml`). Vạch chia ngoài trục bị bỏ tự động. Gốc không có vạch chia → chỉ ghi số (`H.nhan`), không thêm vạch.

- **G20 · DỰNG THEO ĐỀ — đường mặc định cho mọi hình có mẫu.** Model đọc đề, KHAI tham số của đề; máy dựng hình từ mô hình toán và tự làm mọi việc đo đạc.
  1. **Model khai (CFG/dung.yaml, YAML, không Python, không đo pixel):** `mau_hinh` + số liệu của đề.
  - `do_thi`: `ham` (biểu thức theo x), `mien` (tren/duoi/x), `diem`, `giong`, `so_x`, `so_y`, `nhan_ham`, `doan`, `luoi`. `khoi_td`: `a`, `b`, `td`, `dinh`, `goc`, `dau_mut`.
  - `tron_xoay`: `R`, `x`, `kieu` (binh|thung), `elip_sinh`, `mau`.
  - `quay_ox` (khối quay quanh Ox): `ham` (bán kính theo x), `x`, `tham_so` (số = đề cho; [nhỏ, lớn] = đề không cho → máy lấy theo gốc, chỉ để vẽ + QA), `diem`, `doan`, `giong`, `cung`, `thiet_dien`, `ve_them`, `mien`, `nhan_ham`, `so_x`, `truc`.
  2. **Máy tự làm:** cỡ in từ docx (`kich_thuoc.yaml`, khớp ảnh theo mã băm);
  - tìm hệ trục + đơn vị bằng cách đặt ĐƯỜNG CỦA ĐỀ lên mực gốc; khung nhìn; kiểu/góc/bước/độ đậm gạch sọc đo trên gốc; phép chiếu khối (`khoi_td.khop`); thiết diện vẽ sẵn trên gốc; màu hình minh họa; nét khuất/nét thấy từ mô hình; đặt nhãn không đè nét (nhãn trong miền gạch → nền trắng);
  - trang so sánh cỡ in thật.
  3. **Máy tự kiểm (CHẶN):** điểm chấm/điểm gióng không thuộc đường nào của đề; R(x) ≤ 0; biên dịch lỗi. **Máy đối chiếu (in ra):** diện tích miền tô / thể tích theo đề so với `%[answer]` của câu ("KHỚP đáp án"); tỉ lệ đường của đề trùng nét gốc.
  4. **Gốc khác đề:** đường của đề trùng < 60% nét gốc, bóng khối < 90%, bóng vật tròn xoay < 85% → QA "GỐC KHÁC ĐỀ", vẫn vẽ đúng đề. Word kéo méo ảnh > 5% → giữ tỉ lệ đúng, thu vừa khung in + QA.
  5. **Màu, trang trí:** hình có hệ trục/điểm có tên → màu như gốc; vật minh họa (bình, thùng) → một màu phẳng lấy từ gốc; chi tiết trang trí không có trong đề (ván, đai) vẽ đơn giản hóa.
  5b.
  - **`khoi_dd` — bài THỂ TÍCH bằng tích phân có lăng trụ, hộp, chóp, chóp cụt, lều parabol.** Model khai `kieu` (lang_tru | chop | vom), `day` theo đề (hoặc `rong`/`dai` cho vom), `h`, `tham_so` cho chữ đề không cho số, `ten`, `thiet_dien` (một x hoặc danh sách), `nhan_td`, `nhan_truc`, `he_truc` — khung `dung.py goi_y` chú thích từng trường.
  - Máy: ghép phép chiếu song song với bóng + nét gốc (quy ước SGK khi khối đối xứng: đáy dưới, A bên trái B, trục z thẳng đứng, x về phía người xem, y sang phải);
  - lăng trụ gốc vẽ XIÊN → giữ dáng xiên + QA (`dung: true` nếu đề nói lăng trụ đứng); trục Ox lấy theo nét trục thò ra ngoài khối;
  - nét khuất theo hướng nhìn (lều: tia nhìn, đường viền = đường sinh tiếp xúc — nửa cung sau khuất vẽ đứt dù gốc vẽ liền);
  - tô mặt/thiết diện theo gốc: gạch → gạch, tô → máy đo màu trên gốc (gốc tô màu → màu đó, gốc xám → `mdb xam`/`mdb xam2`); đối chiếu thể tích S·h.
  - `kieu: nem` — nêm cắt từ trụ qua đường kính đáy (`R`, `goc` | `cao`, `tru`, `ten_td`, `nhan_goc`, `diem`, `mat_phang`): máy tìm góc nhìn theo nét gốc (z thẳng đứng), tự chọn phía nêm, tự nhận có vẽ trụ, trụ coi như vỏ trong suốt, đối chiếu (2/3)R³tanα.
  - Máy tự làm thêm: chữ đề không có số → lấy 1 để vẽ (không cần `tham_so`); thiết diện ghi bằng chữ → máy đặt đúng chỗ gốc vẽ;
  - tên đáy lăng trụ xoay theo quy ước A trước–trái (`giu_ten: true` để giữ);
  - hướng trục theo `huong_truc` (8 hướng, model nhìn gốc) + nét trục gốc, độ dài trục theo gốc.
  5c. **`oxyz` — hình trong hệ Oxyz có TỌA ĐỘ SỐ trong đề.** `goi_y` ghi khung ĐIỀN SẴN (`khoi_de.py`): tọa độ của đề, đỉnh suy được của hình hộp/lăng trụ, cạnh + `khoi` theo tên khối trong đề;
  - đề nêu khối (hộp, lập phương, lăng trụ, chóp, tứ diện) mà thiếu đỉnh/cạnh → CHẶN (`bo_khoi: "lý do"` khi gốc chỉ vẽ một phần);
  - gốc có màu → nét + chấm lấy màu gốc (máy đo, QA; `mau:` khai tay / `khong`).
  - Model khai `diem` (chép tọa độ như đề; điểm dựng `trung_diem`, `trong_tam`, `hbh`, `chan_dt`, `chan_mp`), `canh`, `vecto`, `khoi` (đỉnh khối lồi), `cham`, `huong_truc` (nhìn gốc), tùy chọn `khuat`, `nhan`, `truc`, `ti_le_x`, `mat` (tô xám mặt phẳng/sân/đáy), `tron` (đường tròn trong mặt // xy, yz, xz), `cau: [{tam, r, xich_dao: xy|yz|xz|khong}]` (MẶT CẦU: viền + đường tròn lớn, nửa sau đứt), điểm `giao_cau` (giao đường thẳng–cầu, tự chấm), `cau.cat_mp` (đường tròn giao cầu–mặt phẳng), `mat: [{dinh, vien: true}]` (viền mặt phẳng);
  - **Bố cục theo gốc là việc của máy**: hình có hệ trục, không mặt cầu → máy tự khớp phép chiếu của ảnh gốc; model chỉ khai tọa độ, cạnh, `huong_truc`. Không để ảnh vì lý do "chưa khớp bố cục". Hình khối không có hệ trục → `goc_px` 4 đỉnh không đồng phẳng + `khuat`.
  - dòng QA `GỐC VẼ LỆCH — đoạn …` = gốc đặt điểm sai chỗ: kiểm lại tọa độ khai một lần, đúng rồi thì giữ bản dựng;
  - trục: mũi tên phải ra hẳn ngoài hình, không dính đỉnh, không nằm trong khối (máy tự làm; thiếu thì `truc_dai: {z: 1.5}`);
  - `HAI NÉT GẦN TRÙNG` → điểm tùy ý (M, N…) thì đổi tỉ số, điểm cố định thì đổi hướng Ox: `huong_truc: {x: 245}` + `giu_chieu: true`; gốc vẽ y như vậy và không gây hiểu nhầm thì giữ;
  - `NHÃN SAI CHỖ` → khai `vi_tri`, hoặc ghi số đo cạnh tên điểm bằng một điểm phụ trùng tọa độ;
  - mặt phẳng tiếp xúc = `chan_mp` từ tâm — cú pháp đầu `oxyz.py`.
  - Máy: chiếu song song (trục x rút ½ như SGK) — **mặt cầu theo quy ước SGK, vẫn CHIẾU XIÊN theo `huong_truc` gốc **: viền = đường tròn lớn trong MẶT PHẲNG ĐỨNG (ảnh là đường tròn thật; tiếp điểm với mặt phẳng nằm ngang nằm đúng đáy viền), nửa cầu phía trước thấy/phía sau khuất, xích đạo vẽ elip trục ngang tiếp xúc viền (trừ khi có điểm khai nằm trên nó);
  - hình không có trục: khung `chieu: {len, phai, ti_le, goc_sau}` (`len` thẳng đứng, `phai` nằm ngang, hướng ra sau vẽ xiên co ½ — mặt phẳng nằm thành hình bình hành như gốc);
  - đề để tự do (vd. tiếp điểm Q chỉ cần thuộc một đường tròn) → chọn sao cho các điểm chính nằm trong mặt phẳng đứng như gốc (G13 mục 3).
  - (Chiếu vuông góc làm tiếp điểm rơi vào trong đĩa, sai quy ước — chỉ dùng khi khai `chieu: {kieu: vuong_goc}`.).
  - **SO HÌNH DẠNG (`hinhdang.py`), không chồng ảnh**: model khai `goc_px` (vị trí điểm có tên trên ảnh gốc);
  - máy so hướng mọi cặp điểm (cặp cùng nằm trên một nét ×3), trái/phải–trên/dưới, trong/trên/ngoài viền cầu, hướng trục, chuỗi liền/đứt từng đoạn;
  - rồi CHỈ đổi tham số PHÉP CHIẾU SONG SONG (trục xiên ±30° quanh `huong_truc`, co 0,3–0,8; khung len/phai: `ti_le`, `goc_sau`) và độ dài trục (đầu trục ló ra ngoài viền cầu) cho hình dạng giống gốc nhất — KHÔNG đổi tọa độ/số đo/quan hệ của đề, nét khuất tính lại (không sai logic toán).
  - Mục còn lệch = gốc khác đề → QA "HÌNH DẠNG khác gốc" kèm số đo (không chặn); `giu_chieu: true` = giữ phép chiếu khai.
  - Xích đạo: ảnh thật nếu lòi khỏi viền ≤ 3% (chỗ trục xuyên cầu nằm đúng elip), không thì elip quy ước. nét khuất bằng tia nhìn cắt mặt khối **và mặt cầu (đoạn trong cầu hoặc sau cầu tự đứt)**, trục Ox/Oy/Oz + nhãn, đặt nhãn không đè nét, co theo cỡ in Word.
  - CHẶN: tọa độ khai khác tọa độ ghi trong đề (máy đọc `A(1;2;3)`, `A\left(…\right)`), điểm/phép dựng sai.
  - Máy còn tự SO VỚI GỐC theo thứ bậc G13: khớp phép chiếu lên ảnh gốc, đo từng đoạn liền/đứt, so với nét khuất tính THEO ĐỀ ở hướng nhìn của gốc (`so_net`: gốc sai đề → QA GỐC KHÁC ĐỀ, giữ bản đúng đề; hướng nhìn khác → QA; chỉ CHẶN khi gốc đúng đề mà bản dựng cùng hướng nhìn khác), tìm ký hiệu gốc chưa vẽ — ô góc vuông, nhãn độ dài giữa đoạn (`ky_hieu_de`, thiếu → CHẶN, miễn `bo_ky_hieu`);
  - hình `dung` qua nhancheck. Chưa có: hình vectơ không tọa độ, hình phẳng Oxy, mặt phẳng che cầu (mặt phẳng coi như trong suốt). figflow gate CHẶN `cat: tay` khi đề có Oxyz + ≥ 2 bộ tọa độ số (`loai_hinh.oxyz_de`) — dùng `cat: dung` + `oxyz`, hoặc `giu_loai_cu: "lý do"`.
  5d. **`phang` · `khoi_tron` — hình học PHẲNG (tam giác, tứ giác, đường tròn, tiếp tuyến, đa giác đều) và khối trụ/nón/cầu THCS** (`phang.py`, cú pháp đủ ở đầu file).
  - **Hình phẳng: chạy `dung.py lam GOI --cfg CFG` trước** (`viec_hinh.py` + `nhap.py` + `doc_hinh.py`): máy đọc nét, đường tròn, chữ trên ảnh và quan hệ trong đề → tự viết khối khai, tự sửa lỗi chỉ có một cách sửa, so hai chiều với mực gốc.
    Hình không còn dòng nghi → vào `dung.yaml` luôn; còn nghi (tên mờ, chữ đề không nhắc, câu đề không đúng trên hình, mực chưa giải thích, nét gốc không có) → hỏi model qua `QA/nhap/VIEC_nn`. Các gạch dưới đây chỉ cần khi khai tay.
  - Model CHÉP ĐỀ THÀNH CÁC BƯỚC DỰNG, mỗi dòng `tên = lệnh …`: `(O) = ngoai_tiep ABC`, `H = truc_tam ABC`, `K = giao AO (O) khac A`, `B C = tiep_diem A (O)`.
    Chỉ điểm đề để TỰ DO mới đọc x y trên ảnh lưới (`phang.py xem`/`viec`), lệch ~15 px không sao; điểm đề định nghĩa được thì PHẢI dùng lệnh dựng.
  - `kiem`: tính chất đề cho / đề bắt chứng minh (`"A B C D cung_tron"`, `"AK vuong EF"`, `"AF = FC"`). Máy thử trên hình; sai → `HÌNH CHƯA ĐÚNG TOÁN` (CHẶN).
    Bước dựng đúng đề mà `kiem` vẫn sai → NGHI ĐỀ SAI: không xóa `kiem`, báo người dùng (nhóm 2). Đã bắt được: 1.2B1 Câu 14c.
  - `rang_buoc`: số đo của đề (`"AB = 6"`, `"goc BAC = 90"`, `"AB ngang"`), máy giải đúng tuyệt đối.
  - Máy: nắn điểm tự do theo nét gốc; tự khử ảnh gốc bị kéo giãn (đường tròn thành elip, QA ghi %); màu, chấm, ô vuông xám theo gốc; nhãn cùng phía với chữ gốc, không đè nét (chật → phóng ≤ 1,3 lần);
    chữ của góc luôn nằm trong góc; khối tròn: elip, nửa khuất đứt, đường sinh tiếp xúc. Khối tròn nội tiếp hộp: `elip: ["noi_tiep A'B'C'D' dut"]` + `P Q = tiep_elip O A'B'C'D'` (KHÔNG tự tính điểm của elip). Cung parabol: `parabol: ["V A B"]` + `C = tren_parabol V A B 0.5`; cây, nhà máy, cảng, kho cạnh hình: `vat`; sơ đồ chữ và khung: điểm `dat`, chữ bằng `chu`.
  - Máy so gốc (CHẶN): gốc có nét giữa hai điểm có tên mà chưa khai (`gốc CÓ nét C-F chưa khai`), liền/đứt ngược, còn nét lạ, nét khai mà gốc không có, điểm bị kéo xa chỗ khai, `kiem` luôn đúng, số đo thiếu đơn vị.
    Gốc trái đề → vẽ theo đề + `goc_sai: "gốc vẽ …, đề cho …"` (bắt buộc nêu chỗ sai; các chỗ lệch gộp thành một QA). Báo nhầm → `bo_qua: {"B-E": "lý do"}`.
  - Nhiều hình cùng cấu hình: khai một hình đầy đủ, hình sau `ke_thua: FIGnnn` + phần thêm (`bo_net`, `bo_diem` để bớt); máy tự đổi tọa độ sang ảnh mới.
  - Hình lý thuyết ngoài câu: `goi_y` chỉ ghi gợi ý vào figplan, model tự thêm khối khai. Mẫu: `mau/dung_phang_example.yaml`.
  5f. **Nhãn đúng ngữ cảnh** (mọi đường vẽ): đọc ĐỀ trước khi đặt hoặc dời nhãn. Số đo góc nằm GIỮA hai cạnh tạo góc, sát đỉnh nhất có thể mà không chạm cạnh; tên đỉnh đưa ra ngoài góc. Chữ bán kính, độ dài nằm SÁT đúng đoạn nó chỉ; bán kính bên trong khối vẽ nét đứt hoặc nét mảnh, đủ đậm để thấy trên nền tô. Chật thì phóng to hình (`phong` tới 1,5) hoặc giảm cỡ chữ, KHÔNG đẩy nhãn ra xa.
  - Mẫu `phang`: `goc: [{goc: ABC, so: 0, nhan: "$30^\\circ$"}]`, `nhan_canh: {OA: "$R$"}`; không dùng `chu`. Máy kiểm bằng `ngu_canh.py` (CHẶN); hình vẽ tay: `python3 tools/ngu_canh.py fig/F.tex`.
  5e. **`truc_so` · `so_do_cay` · `ven` · `oxy`** (`mau_don.py`, cú pháp đủ ở đầu file): model khai tập hợp / nhánh + xác suất / số từng miền rời / tọa độ + phương trình của đề, không đo ảnh.
  - CHẶN: tổng xác suất các nhánh cùng gốc khác 1, tổng số phần tử khác đề, tọa độ khai khác tọa độ trong đề, điểm không thuộc đường đã khai (`thuoc`).
  - Máy KHÔNG so nét với gốc: xem ảnh so sánh; `oxy` vẽ hai trục cùng đơn vị (đường tròn phải tròn).
  - Số trên trục (mọi mẫu có trục): số, "pi/2", "sqrt(2)", hoặc chữ `{tai: 1.5, nhan: "$a$"}`.
  6. **Ngoài mẫu:** `mau_hinh: ngoai_mau` + `ly_do` — không ép vào mẫu; hình ở trạng thái **CHỜ VẼ** (figflow không cài, gate CHẶN; vẫn phải vẽ lại, G1), chuyển model mạnh/người dùng, theo mục 0 và G0. Kiểu hình lặp lại ≥ 2 gói → thêm mẫu vào `dung.py`.

### Phần máy làm, phần model làm
Máy: `dukien.py` (dữ kiện hình → QA khi gốc khác đề), `coord_check` (a = 1), chồng hình loại 6 (`chong_hinh`, `net_goc`, `khong_che`, `geo_check`) và loại 11 (ảnh đỏ/xanh), `compare` chỉ dựng ảnh hình MỚI ĐỔI, onepass giữ checklist đã duyệt.
- Model: sửa điểm đọc sai theo thông báo, xem ảnh, gửi PDF so sánh; `figflow.py duyet --nguoi-dung` là việc của NGƯỜI DÙNG.
- `R.oblique` chỉ khi KHÔNG có ảnh gốc hoặc người dùng yêu cầu vẽ đúng đề.

## 3. Phân loại → công cụ

### 3.0 Trạng thái đường vẽ — gỡ dần đường chồng lấn
Mỗi hình đi MỘT đường; bảng trạng thái ở `loai_hinh.py` (`python3 tools/loai_hinh.py bang`).
- **chính**: `dung`, loại 1–5, 7–10. **ngoài mẫu**: 6, `sgk`, `sgk` + `g0` (khoi/phang/luoi), 11 — chỉ khi `dung.py` không có mẫu cho hình đó.
- **cũ**: loại 11 + `may:` (thiet_dien → `dung` khoi_td, thung → `dung` tron_xoay);
- mẫu `mau/figplan_may_LT02_example.yaml` (gói đã giao chạy lại bằng `cfg/` của chính gói).
- `figflow gate` CHẶN hình đi đường cũ, và hình `sgk`/`g0`/11 mà máy (`dung.de_xuat`, cùng logic `goi_y`) tìm được mẫu bằng TỪ KHÓA của đề. Loại 6 không bị xét (hình theo điểm/Oxyz chưa có mẫu).
- Không chặn (chỉ QA, chép vào REVIEW): hình đã duyệt trong gói giao (`CFG/CHECKLIST_duyet.yaml`) — sửa hình đó lần tới thì chuyển đường; figplan `giu_loai_cu: "lý do"` (vd. đồ thị phác, đề không cho hàm; mẫu dựng không khớp).
- Gỡ mã một đường cũ khi `loai_hinh.py thong_ke <kho gói giao>` báo 0 hình dùng và ca kiemthu của đường đó đã chuyển/bỏ.

Mỗi loại là một trường hợp riêng, có công cụ, skill hướng dẫn và cửa chặn riêng. Xét theo thứ tự, gặp dòng nào khớp trước thì dùng dòng đó. Skill chỉ là hướng dẫn dùng công cụ cho đúng dòng của nó; nguyên tắc chung (mục 2), kiểm (mục 6) và báo cáo (mục 7) luôn theo file này.

| # | Loại hình | Công cụ | Skill hướng dẫn | Cửa chặn |
|---|---|---|---|---|
| 1 | Công thức là ảnh (WMF/EMF có MTEF) | giải MTEF → LaTeX (không vẽ) | `mathtype-docx-latex-convert` | so ảnh Word \| LaTeX |
| 2 | Bảng số liệu | `tab_tex` → `tabular` (không TikZ) | `mathdb-ve-bang-bieu-do-cot` | tổng tần số = n, tích lũy |
| 3 | Biểu đồ cột / theo hạng mục | `hist_tikz` | `mathdb-ve-bang-bieu-do-cot` | tổng = n |
| 4 | Bảng biến thiên, bảng xét dấu | `bbt_tikz` (luôn khai `fn=`) | `mathdb-bang-bien-thien` | dấu, giá trị, mũi tên |
| 5 | Đồ thị hàm số chỉ có công thức (không ảnh gốc, vd. dựng từ đề) | `graph_tikz` | `mathdb-ve-do-thi-tikz` | tick, điểm thuộc đồ thị, tiệm cận |
| 6 | Hình học nét không gian (hệ trục, khối; cả đĩa/đáy tròn: `ellipses`); hình phẳng → `dung` mẫu `phang` | `geo_tikz` → **bắt buộc** `geo_regularize` | `GEO_TIKZ_AI_PLAYBOOK.md` | CHECK ĐẠT, FIG_CHECK 0 LỖI |
| 7 | Ảnh chụp/clipart ĐƠN GIẢN có **vật trong bộ icon** + yếu tố toán (tranh phức tạp, lớp toán rõ → loại 10 `giu_goc`, G1b) | `scene_icons` (mục 4.6) | mục 4.6 file này | 0 QA hoặc QA đã báo |
| 8 | Ảnh chụp/clipart có hệ trục, điểm, kích thước; vật ngoài bộ icon | `scene_tikz` (bố cục theo ảnh, số liệu theo đề) | mục 4.7, RUNBOOK 2b | điểm khớp lời giải |
| 9 | Ảnh ghép "ảnh chụp \| sơ đồ toán" | ảnh chụp: `imgprint`; sơ đồ: theo loại của nó (6/7/8) hoặc TikZ theo mẫu `redraw_3_1_1_*` | mục 4.8 | như loại của sơ đồ |
| 10 | Ảnh chụp thuần (không yếu tố toán, `khong_yeu_to_toan: true`); tranh minh họa phức tạp có lớp toán đọc rõ (`giu_goc: "lý do"`, G1b) | `imgprint` (mặc định `mau`: giữ màu + bản in xám; `gray`/`fade` khi người dùng muốn bỏ màu) — chỉ làm sạch (ngoại lệ G1) | mục 4.9 | FLAG = giữ gốc, báo |
| sgk | Đồ thị hàm số, hình phẳng có hệ trục / miền tô / đường cong phác, cung–cầu, đường tròn (có ảnh gốc) | `sgk_tikz` (tọa độ toán, kiểu `mdb`) → `cautruc` → `nhancheck` | G19, mẫu `mau/sgk_UD1B_example.py` | cautruc 0 LỖI, nhancheck ĐẠT |
| dung | **MẶC ĐỊNH: hình có mẫu dựng theo đề** — đồ thị + miền tô/gạch, khối đáy elip có thiết diện, vật tròn xoay R(x) trục đứng, khối quay quanh Ox, khối đa diện/lều có thiết diện S(x), hình Oxyz có tọa độ số, **hình học phẳng (`phang`), khối trụ/nón/cầu THCS (`khoi_tron`)**, trục số, sơ đồ cây, Ven, đường tròn/elip/hypebol Oxy | `dung.py` (khai `CFG/dung.yaml`) | G20, mẫu `mau/dung_LT02_example.yaml` | điểm không thuộc đường của đề; QA gốc khác đề phải báo |
| 11 | Sơ đồ/clipart không thuộc các loại trên | vẽ lại TikZ theo pixel gốc (G8: tự kiểm, ghi "vẽ tay"); `imgprint` (`vector`/`ink`/`flat`) chỉ khi không vẽ được, ghi lý do | mục 6 | như hình vẽ tay |

### 3.1 Thực thi: `figflow.py` (bắt buộc cho loại 6–11, ghi nhận cả 1–5)
Thứ tự lệnh cố định; `gate` chặn giao gói (`pack.py` tự gọi; `onepass` chạy `run → compare → gate` khi CFG có `figplan.yaml`).
```
python3 tools/figflow.py plan    GOI --cfg CFG        # 1. liệt kê MỌI ảnh gốc, tìm spec có sẵn của gói (G9), gợi ý loại -> CFG/figplan.yaml
python3 tools/figflow.py grid    GOI FIG013,FIG022    # 2. ảnh gốc ×4 có lưới -> QA/figflow/grid/ (đo MỘT lần, G5)
python3 tools/figflow.py run     GOI --cfg CFG        # 3. bước cố định theo loại (bảng dưới), các hình chạy song song (--jobs N), cài fig/FIG.*, sửa main.tex
python3 tools/figflow.py compare GOI --cfg CFG        # 4. QA/figflow/SO_SANH_*.png + CHECKLIST.yaml (mục 6)
python3 tools/figflow.py gate    GOI --cfg CFG        # 5. cửa chặn
python3 tools/figflow.py report  GOI --cfg CFG        # 6. dòng REVIEW (mục 7)
```
| Loại | Bắt buộc khai trong `figplan.yaml` | Bước máy chạy (theo thứ tự) | Máy chặn khi |
|---|---|---|---|
| 6 | `spec` (geo_tikz), `rules` (geo_regularize) | regularize audit → regularize apply → **toa_do** (`coord_check`) → geo_tikz check → build → cài | check chưa ĐẠT; thiếu rules; tọa độ LỖI mà không có `toa_do_mien` |
| 7 | `spec` (scene_icons, có khóa FIG) | scene_icons → ghi mọi dòng QA R3/R7/R9 → cài | còn QA mà chưa `qa_da_bao: true` |
| 8 | `spec` (scene_tikz) | scene_tikz → ghi dòng `diem:` → cài | chưa `diem_khop_loi_giai: true` |
| 9 | `photo: [x0,y0,x1,y1]`, `script` | imgprint gray → máy cắt vùng ảnh chụp → `fig/F_bg.png` → script vẽ sơ đồ + ghép → cài | fig/F.tex không dùng F_bg.png |
| 10 | `khong_yeu_to_toan: true` hoặc `giu_goc: "lý do"` (G1b) (`mode` tùy chọn, mặc định `mau`) | imgprint → fig/F.jpg + F_xam.jpg | thiếu cả hai khai |
| sgk | `script` (sgk_tikz, gọi `H.khop` trước `H.ghi`), `quan_he`, `assert` trong script; tùy chọn `chu_vung`, `cautruc_mien: "lý do"` (hình không đo được) | script → **cautruc** → **nhancheck** (tự dời ≤ 3 vòng) → cài | cautruc LỖI; thiếu `H.khop`; nhãn đè/dính; nét mấp mô |
| 11 | `script` (TikZ tay) — hoặc `fallback: imgprint` + `ly_do` + `da_thu` (đường đã thử + dòng CHẶN cuối; hình có yếu tố toán) | script → cài | fallback thiếu `da_thu`; hình để ảnh = mục CHỜ NGƯỜI DÙNG tới khi có `nguoi_dung_giu_anh: "<lời>"` |
| dung | hình có trong `CFG/dung.yaml` | dung.py ve (dựng + tự kiểm + so đề–gốc + trang so sánh cỡ in thật) → cài | dung.py dừng; còn QA chưa `qa_da_bao` |
| tay | `file` (CFG/tay/F.tex), tùy chọn `kem`, `nhan_cho_phep`, `tay_cho_phep` | chép vào fig/ → **taylint** → **nhancheck** → cài (mỗi lượt) | thiếu file; trình bày (ô trắng to, thiếu vạch chia, chữ to, nhãn điểm xa); nhãn đè/dính (G18, G21) |
| co_san | `loai_goc` | không chạy lại (hình từ lượt trước) | — (report ghi "chưa qua figflow") |
| bo | `ly_do` | chỉ kiểm main.tex không còn dùng ảnh (phần bị bỏ đã duyệt, vd. ĐỀ trùng D1); không vẽ, không so sánh; ảnh gốc giữ ở `media/fig/` | main.tex còn dùng ảnh |
Với MỌI hình, `gate` còn chặn khi: chưa phân loại; thiếu bước; `fig/F.*` bị sửa tay sau `run` (G11); `figplan` đổi sau `run`; chưa `compare` sau lần chạy cuối; checklist chưa điền hoặc có `false` không `ghi_chu`; `main.tex` còn chèn ảnh thay vì `\input{fig/F}`;
- file TikZ không có ảnh gốc cùng số (G7).
Script (loại 9, 11): `python3 script.py GOI FIG` chỉ ghi `fig/FIG.tex` (+ ảnh phụ), không sửa `main.tex`;
- mẫu `mau/redraw_3_1_1_example.py`, `mau/redraw_3_1_1_photo_example.py`. Mẫu plan: `mau/figplan_3_1_1_example.yaml`;
- mẫu loại 6: `mau/geo_spec_3_1_1_example.yaml` + `mau/regularize_rules_3_1_1_example.py`.

## 4. Quy tắc riêng theo loại

### 4.1 Bảng số liệu
- `tabular`, mỗi ô là chữ/công thức đọc được. Khoảng `\left[ a;b \right)`, thập phân `{,}`.
- Không đổi nội dung ô. Kiểu hiển thị theo `tabnorm` (SKILL mục 5).
- Số đọc từ ảnh phải khớp lời giải. Lệch → báo người dùng, không tự sửa.

### 4.2 Biểu đồ cột
- Chiều cao cột theo tần số khai báo, cột liền nhau, nhãn trục hoành ở đầu mút (kiểu SGK), tần số trên cột.
- Giữ tiêu đề, nhãn trục, dòng "(Theo …)".

### 4.3 Bảng biến thiên / xét dấu
- Đọc từng ô: mốc x, dấu y′ (`0`, `||`, trống), giá trị/giới hạn, chiều mũi tên.
- Khai `fn=` để máy tính lại. Máy báo khác → đối chiếu gốc, báo người dùng, không sửa theo máy.
- Mốc làm tròn trong nguồn (t ≈ 18) là `approx_root`, không phải lỗi.
- **Không kẻ bảng xét dấu bằng `tabular`/`longtable`** (kể cả trong tài liệu học, sổ tay): kẻ dọc chia cột biến −∞, nghiệm, +∞ và các khoảng thành những "ô" rời, sai logic toán.
  - Chỉ một đường dọc sau cột nhãn; không kẻ giữa −∞, +∞ và khoảng cạnh nó. Ngoại lệ: `||` tại điểm hàm số không xác định (`bars=`).
  - Gói MathDB: `bbt_tikz` (tại nghiệm ghi số 0, không kẻ vạch). Sổ tay công thức: `\stxetdau` (repo ZetaFly-Soan-thao-tai-lieu), tại nghiệm có vạch mảnh đi qua số 0 ở hàng f(x).

### 4.4 Đồ thị hàm số
- Giữ đúng khung, vạch có số/không số, điểm chấm, đường gióng, tiệm cận và nhãn như gốc. Không thêm lưới, không thêm tên trục.
- Trục theo nghìn/trăm → `xmul`/`ymul`. Nhãn tiệm cận ở đầu mút đường, sát mép ngoài.
- Nhãn chữ (S(r), y = f′(x)) máy không kiểm → đối chiếu bằng mắt.

### 4.5 Hình học
- Đặt tên điểm như ảnh (`A'`, `A1`). Cạnh liền/đứt đúng như gốc (nét khuất).
- Quan hệ của đề luôn được nắn (G3); điểm dời khỏi gốc > max(5px, 2% đường chéo) → QA "KHÁC GỐC" (G13):
  - Điểm thuộc trục/cạnh. \(\vec i,\vec j,\vec k\) và đầu trục nằm trên trục.
  - Hình hộp đủ 12 cạnh song song từng nhóm. Lăng trụ có cạnh bên song song và bằng nhau.
  - Hình bình hành, trung điểm, trọng tâm. Hình chiếu song song với trục.
- Chấm điểm và cung góc như gốc. Không tự thêm ký hiệu góc vuông.
- **Đối chiếu tọa độ (`coord_check.py`, bước `toa_do`):** lấy tọa độ số của điểm có tên từ đề + lời giải, khớp phép chiếu song song với hình đã nắn, đo lệch: ≤ 1,5% đường chéo ĐẠT · ≤ 3% CẢNH BÁO · > 3% "hình gốc khác tọa độ đề" (chỉ QA, kèm điểm nghi sai).
  - Cần ≥ 5 điểm không đồng phẳng (≥ 4 nếu đồng phẳng), thiếu → KHÔNG ÁP DỤNG. Máy không đọc được → `toa_do: {B': [120, 450, 300]}`; bỏ điểm đọc nhầm `toa_do: {X: null}`. Gốc khác tọa độ đề → QA "GỐC KHÁC ĐỀ" + khai `goc_sai`;
  - hình có tọa độ số trong đề phải đi mẫu `oxyz` (dựng đúng tọa độ, G20 5c) — loại 6 không nắn theo tọa độ.

### 4.6 Ảnh minh họa có vật (`scene_icons`) — R1–R9
- **R1.** Vật → `icon` (plane, submarine, boat, drone_box, rig, cloud, bird, fish; script loại 9/11: `scene_icons.icon_px`), đúng vị trí và cỡ vật gốc. **R2.** Toán (trục, vectơ, điểm, nhãn) → `varrow`/`seg`/`point` theo pixel gốc, giữ hướng và chiều.
- **R3.** Hướng vật: `orig_heading` = phương vật gốc, chiều theo vectơ chuyển động (`heading_px`);
  - lệch ≤ 15° → nắn song song vectơ, > 15° → giữ phương gốc + QA; không có vectơ → như gốc. **R4.** `a: icon` → gốc vectơ tại tâm vật;
  - được dịch/phóng nhưng giữ hướng và tỉ lệ giữa các vectơ cùng đơn vị; ghi QA.
- **R5a. Ảnh giữ lại (imgprint loại 10, 11 fallback) GIỮ MÀU trong kho** (`mode: mau`, mặc định): kho phục vụ cả bản in, SCORM, web, Moodle — bỏ màu thì dễ, mất màu thì không lấy lại được.
  - Bản in đen trắng = tệp kèm `F_xam.*`, chọn bằng `\mdbinxam`. Đề nhắc màu → không có bản xám. Hình VẼ LẠI cũng giữ màu gốc (G0.2).
  - **R5.** Mặc định GIỮ MÀU (G0.2): nền/biển/trời theo màu spec;
  - mỗi icon tô màu chủ đạo của vật trên ảnh gốc (máy đo, trừ màu nền; figflow tự truyền `--anh`; spec icon `mau: '#rrggbb'` thắng), giữ thứ tự đậm nhạt của icon; vật gốc không màu → icon xám 30–60%. Bản in xám: `\mdbinxam`;
  - `scene_icons.py --in-xam` chỉ khi người dùng muốn bỏ màu (vectơ phụ `,PD` thành nét đứt). **R6.** Đo một lần trên ảnh ×3 có lưới; spec ≤ 15 dòng/hình. **R7.** Nhãn không nền: máy tìm chỗ trống bán kính ≈ 12 px; hết chỗ → nền cùng màu nền tại đó + QA. **R8.** Thứ tự: nền → vật → trục/vectơ → nhãn;
  - vectơ 1,6pt đen, trục 1,0pt, viền vật 0,6pt xám 65%, chi tiết 0,4pt xám 50%.
- **R9.** Vectơ gắn vật: phần ngoài vật ≥ 60%, đầu mũi cách vật ≥ 3 mm; không đạt → thu nhỏ vật (bước 10%, ≥ 75%);
  - **R9b** vẫn không → kéo dài vectơ (bước 2%, ≤ 8%, giữ gốc/hướng) chỉ khi `vec_len: free` (`data` → không kéo; không khai → QA), vectơ nối đuôi/tổng chỉ kéo khi khai `group:`; REVIEW ghi "vectơ … kéo dài …%". Trục tọa độ không kiểm R9.
- Vật ngoài bộ icon: icon TikZ tự vẽ, khối đơn giản màu phẳng như vật gốc (R5), theo R1–R9, tự kiểm (mục 6); vật lặp lại → đề nghị thêm vào `scene_icons.py`.

### 4.7 Ảnh chụp có hệ trục/kích thước (`scene_tikz`)
- Bố cục theo ảnh gốc: phần hình, góc nhìn, hướng trục, vị trí vật và nhãn; phối cảnh dùng `px: true`.
- Số liệu theo đề: điểm, kích thước, hình chiếu tính từ dữ kiện. In dòng `diem:` và so với lời giải.
- Gộp/tách phần hình a)/b) hoặc đổi câu dẫn → người dùng chọn phương án, ghi `A#`.

### 4.8 Ảnh ghép "ảnh chụp | sơ đồ toán"
- Giữ phần ảnh chụp (cắt từ bản `imgprint`, chỉ vùng ảnh chụp).
- Phần sơ đồ vẽ lại theo loại của nó; vật trong sơ đồ → icon. Nhãn a), b) là chữ thật.
- Vết lạ ở mép vùng cắt (vạch, chữ thừa) → xóa trong bản cắt.

### 4.9 `imgprint`
- Tự kiểm của `imgprint` **không thấy nét nhạt của gốc** (dấu − mảnh, chỉ số, nhãn màu nhạt). Phải đọc lại mọi số/dấu trên bản ra.
- Mất nét toán → chuyển sang lớp toán TikZ (`overlay`) hoặc loại 7/8.
- Ảnh nền màu có nét toán màu → `mode: fade` + `overlay` (mẫu `mau/imgprint_3_1_1_example.yaml`).

## 5. Trình bày chung
- Bỏ chú thích "Hình …" của hình vẽ lại; chữ nhắc hình đổi thành "hình dưới đây" (hình sau câu), "hình trên" (hình trước câu), "hình đã cho" (lời giải nhắc hình của đề). Chú thích "Bảng" giữ.
- Giữ vị trí và căn lề như Word; nhiều hình kèm a), b) → `minipage` hoặc một hình ghép; các hình cùng hàng căn theo mốc (G22.5).
- Bề rộng in theo bề rộng ảnh gốc trong Word (`width_pt`); nhãn cỡ `\small`–`\footnotesize` khi hình in nhỏ.
- Nhãn không đè nét, không chồng nhau, không chạm mép; ưu tiên chỗ của nhãn trên hình gốc.
- `\vec{AB}` là mũi tên dài phủ cả tên (`mathdb.sty`).

## 6. Kiểm trước khi giao (mọi hình, kể cả hình công cụ đã ĐẠT)
`figflow.py compare` dựng trang so sánh + `QA/figflow/CHECKLIST.yaml` (`du_noi_dung`, `khong_thua`, `truc_nhan_dung`, `vecto_chieu_dung`, `dau_chi_so`, `quan_he_toan`, `nhan_khong_de`, `so_hieu`, + `huong_vat` loại 7, 9);
- xem ảnh rồi điền true/false (hình đổi sau so sánh → checklist bị xóa). Máy điền sẵn mục đo được; compare in `CẦN NHÌN: …`.
1. Xem bảng **gốc | mới** cho MỌI hình đã đụng tới. 2. Đối chiếu: đủ điểm, nhãn, nét, mũi tên, không thừa; nhãn trục đúng trục, chiều vectơ đúng; dấu −, chỉ số, phân số, đơn vị, phẩy thập phân;
  - chồng khít gốc (G13), chỗ gốc khác đề có QA, số liệu khớp (G4); hướng vật R3, nhãn không đè;
  - số hiệu = số ảnh gốc (G7). 3. Công cụ: CHECK ĐẠT / `FIG_CHECK` 0 LỖI / `scene_icons` 0 QA (hoặc QA đã báo). 4. Biên dịch, xem trang có hình: không tràn lề, không tách khỏi câu hỏi.

## 7. Báo cáo (REVIEW mục "Hình")
Thực thi: `figflow.py report` in sẵn các dòng; chép vào REVIEW. Mỗi hình một dòng: `FIGnnn` · câu · công cụ (hoặc "vẽ tay" + lý do) · nắn nhỏ gì · chỗ gốc khác đề (QA) · QA còn lại. Hình giữ ảnh → ghi lý do. Sửa số liệu so với gốc → `A#` trong `figure_corrections`.

## 8. Lỗi đã gặp
Bảng lỗi hình đã gặp (2B FIG001–016…) nằm trong zip: `LOI_HAY_GAP.md` mục "Lỗi hình đã gặp (G0)" — tra bằng `python3 tools/tra_loi.py "<từ khóa>"`. Quy tắc tương ứng đã có ở G0 (QUY_TAC_G0.md).

## G21. Nét khuất và hình vẽ tay khi chưa có mẫu
- **Nét khuất luôn nét đứt**, kể cả: nửa sau elip đáy của vật có mái/vòm, dây thiết diện nằm trên mặt đáy dưới vật, và đoạn trục tọa độ nằm TRONG vật (từ gốc tới chỗ ló ra; đoạn ló ra ngoài nét liền, có mũi tên).
  - Vật 3D phải có đường viền (silhouette) — tính bằng `mau/hinh_tay_example/sil_ellipsoid.py`, không vẽ Bézier đoán.
- Vẽ tay KHÔNG có kiểm hình học (chỉ kiểm nhãn): lỗi quan hệ/nét khuất lọt qua (L12_C5_3_3 FIG002 trục không cắt elip, FIG007 M, N lệch đường tròn, cạnh sau không đứt). Hình có tọa độ trong đề → `oxyz`; gate chặn.
- Hình ngoài mẫu mà chưa vẽ được bằng `dung.py`/figflow: viết TikZ tay vào `CFG/tay/FIGnnn.tex`, figplan `{cat: tay, file: tay/FIGnnn.tex, kem: [tay/…jpg]}` — figflow chép vào `fig/` mỗi lượt (chạy lại đầy đủ không mất hình), tự đổi `\includegraphics` → `\input`, chạy `nhancheck` (nhãn đè nét / dính nhau CHẶN; nhãn trục nền trắng, vẽ sau nét; chỉ khi bắt buộc: `nhan_cho_phep`).
  - Kích thước theo cỡ in Word (`\resizebox{<rong_pt>pt}{!}{…}`), màu như gốc (taylint `MAU_GOC`), mẫu ở `mau/hinh_tay_example/`; REVIEW ghi "vẽ tay (G21)".
  - Không chép tay vào `fig/` và không dùng `co_san` cho hình vẽ tay mới.
  - Hình thiết diện minh họa trong hình hệ trục chỉ thêm khi người dùng yêu cầu (G2).
- **(góp ý người dùng đề 4DE3) Trình bày hình vẽ tay — máy chặn bằng `taylint.py` (figflow `cat: tay`):** ô trắng sau nhãn (S₁, S₂) đệm ≤ 1,5pt và chữ nhỏ (`\scriptsize`), không che miền gạch (`NEN_TRANG_TO`); trục có số thì phải có vạch chia tại mỗi số (`THIEU_VACH`);
  - số trục cỡ nhỏ như gốc (`every node/.style={font=\footnotesize}`, `CO_CHU_TO`);
  - tên điểm (A, B, O, O′…) đặt sát giao điểm/điểm neo như gốc: `anchor=…, inner sep=1pt`, dời ≤ 2pt (`NHAN_DIEM_XA`, ngưỡng 4pt);
  - nhãn đường (`y=g(x)`) đặt sát chân nhánh đường cong như gốc. Bắt buộc giữ: figplan `tay_cho_phep: {MÃ: "lý do"}`. Mẫu: các file `.tex` trong `mau/hinh_tay_example/`.
- Bẫy TikZ: `\foreach \p in {(x,y),…}` phải bọc từng điểm `{(x,y)}` (dấu phẩy trong tọa độ làm vỡ danh sách); `ellipse ({\a} and {\b})` khi dùng macro; nhãn kích thước (30 cm…) đặt `fill=white` sát mũi tên.

## G22. Hình phẳng trong tài liệu học, sổ tay (minh họa kiến thức)
Dùng cho hình đi kèm định nghĩa, tính chất, dấu hiệu, công thức; TikZ viết thẳng trong file nội dung, không qua figflow. Hình của đề bài vẫn theo G1–G21.
Lệnh vẽ dùng chung: `mau/hinh_tai_lieu.sty`; mẫu chạy được: `mau/hinh_tai_lieu_example.tex`.
1. **Nguồn.** Ý nào SGK có hình thì chép hình SGK; mỗi hình ghi dòng chú thích nguồn ngay trên mã: `% SGK Toan 9 T2, H.9.22, tr.76`.
  - SGK không có hình → vẽ theo quy ước chung, ghi `% Hinh ve them (…)` và liệt kê trong báo cáo cho người dùng duyệt. Không ghi nguồn SGK cho hình tự vẽ.
  - Mở đúng trang SGK rồi mới vẽ; không vẽ theo trí nhớ.
2. **Giống SGK về hình dạng.** Giữ tỉ lệ các cạnh, hướng, thứ tự tên đỉnh, nét liền/đứt.
  - Kiến thức cho hình bất kì → vẽ hình không đặc biệt (tam giác không cân, không vuông), trừ khi SGK vẽ khác.
  - Hình chỉ chứa yếu tố của ý đang nói; không lấy hình của ví dụ, của phần chứng minh trong SGK làm hình định lí.
    Ví dụ: dấu hiệu nhận biết tiếp tuyến → một tiếp tuyến; định lí Pythagore → tam giác vuông không kẻ đường cao.
  - Đường thẳng phải kéo dài qua các giao điểm; chỉ đoạn thẳng mới dừng ở đầu mút.
3. **Ký hiệu phải làm nổi đúng ý đang nói.** Đọc câu chữ cạnh hình: mỗi yếu tố được nhắc phải thấy được trên hình.

| Kiến thức | Hình bắt buộc có |
|---|---|
| Góc (nội tiếp, ở tâm, so le trong, đồng vị, kề nhau) | cung góc ở đúng góc đó; cặp góc bằng nhau cùng kiểu cung, khác nhau thì cung đơn / cung kép |
| Các cạnh, đoạn bằng nhau (tam giác đều, trung điểm, trung trực) | vạch bằng nhau trên MỌI cạnh bằng nhau |
| Vuông góc (đường cao, tiếp tuyến, khoảng cách) | dấu góc vuông tại mọi chân |
| Ba đường đồng quy, tâm ngoại tiếp, tâm nội tiếp | đủ cả ba đường; trung trực kèm dấu vuông + vạch; tâm nội tiếp kèm ba đoạn vuông góc tới cạnh |
| Tổng hai góc đối bằng 180° | cung ở cả hai góc đối |
| Vectơ ghi tọa độ bằng chữ | chiều đúng với tọa độ: n = (a; b) vẽ hướng nào thì u = (−b; a) là n quay 90° ngược chiều kim đồng hồ, u = (b; −a) là n quay 90° cùng chiều kim đồng hồ (Ox sang phải, Oy lên trên) |
| Miền nghiệm | câu chữ hoặc chú thích nói rõ phần gạch là phần BỎ hay phần lấy; cả tài liệu một quy ước |
| Mặt phẳng và mặt cầu tâm I (H là hình chiếu của I lên mặt phẳng) | không cắt: IH > R; tiếp xúc: IH = R, H trên mặt cầu; cắt: IH < R, H là tâm đường tròn giao tuyến (IH = 0 thì H trùng I) |
| Công thức có chữ (a, h, R, l…) | mọi chữ trong công thức ghi trên hình |

4. **Cỡ ký hiệu** (đo trên giấy, không co theo hình): dấu góc vuông 1,4 mm, hình lớn 2 mm; cung góc bán kính 2,4–4 mm và không quá 1/4 cạnh ngắn hơn của góc; vạch bằng nhau dài 1,7 mm (hai vạch cách nhau 0,8 mm; dấu × 1,5 mm); số đo góc trong hình ≥ `\scriptsize`, không đủ chỗ thì chỉ vẽ cung.
5. **Hình cùng hàng phải ngang nhau.** Căn theo MỐC toán học, không căn theo khung bao (khung bao tính cả nhãn nên hình có nhãn dưới bị đẩy lên).
  - Mốc: đa giác, tam giác, hình khối → đáy; đường tròn → tâm; tam giác trong đường tròn → cạnh đáy tam giác; hình khai triển, hàng lẫn nhiều loại → giữa chiều cao.
  - Chú thích của cả hàng nằm trên một dòng. Hình cùng loại trong hàng dùng cùng tỉ lệ. Lệnh: `\begin{hv}[tỉ lệ][mốc y]` đặt mốc; xếp hàng bằng `\hanghinh{\hc{…}{…}…}` của `hang_hinh.sty` (repo ZetaFly-Soan-thao-tai-lieu).
6. **Đủ hình, không thừa hình.** Rà từng ý: ý nào học sinh phải hình dung mới nhớ được mà chỉ có chữ → thêm hình.
  - Không thêm hình của ví dụ, bài tập vào tài liệu tóm tắt lý thuyết; hai hình cùng một ý thì giữ một.
  - Trang còn trống → tìm ý thiếu hình để bổ sung; không lấp bằng dòng ghi chú, không phóng to hình.
7. **Kiểm trước khi giao.** (a) `nhancheck` cho MỌI hình: tách mỗi hình ra `fig/F.tex` trong gói tạm (kèm `main.tex` và các `.sty`; không cần ảnh gốc), 0 lỗi và 0 hình KHÔNG KIỂM ĐƯỢC.
  - (b) Đọc lại công thức cạnh hình rồi tính thử trên hình: chiều vectơ, dấu, thứ tự điểm, bên nào của đường thẳng.
  - (c) PDF đối chiếu: hình vẽ bên trái, ảnh cắt từ SGK bên phải, xem từng cặp theo mục 2, 3; hình tự vẽ ghi rõ "không có trong SGK".
  - (d) Xem từng trang in: hàng hình ngang nhau, tiêu đề không nằm trơ cuối trang.
