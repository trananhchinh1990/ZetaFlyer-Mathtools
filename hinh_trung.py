#!/usr/bin/env python3
"""hinh_trung.py [11a] — TÌM HÌNH ĐÃ CÓ SCRIPT trước khi đo lại (QUY_TAC G9). Lỗi 2026-11-08: hình lăng trụ S(x) đã có script đúng
(chân H dưới cạnh đáy) nhưng ảnh gửi lại khác cỡ nên bị đo lại từ đầu và lặp lỗi cũ.

  python3 hinh_trung.py PKG FIG KHO [KHO ...]
      KHO = thư mục gói đã giao / thư mục chứa nhiều gói / thư mục kiemthu/hinh (tìm đệ quy mọi FIG*.png).
In 3 hình giống nhất (điểm 0–1 trên mặt nạ mực đã cắt sát và chuẩn hóa cỡ; ≥ 0,80 = rất có thể cùng hình, 0,60–0,80 = cùng dạng) kèm PHÉP QUY ĐỔI tọa độ
    x_mới = ax·x_cũ + bx ;  y_mới = ay·y_cũ + by        (px ảnh cũ -> px ảnh mới, theo khung mực)
và các script trong gói cũ có nhắc tới hình đó. Dùng lại script cũ: nhân mọi số đo `do=` theo phép này, RỒI vẫn soi trước (soi_truoc.py)
để máy kiểm số đã quy đổi nằm đúng trên mực — không đo lại bằng mắt."""
import pathlib, sys
import numpy as np, cv2
T = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(T))
import soi_truoc as S


def khung(p):
    im = cv2.imread(str(p))
    if im is None: return None
    m = S.muc(im).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if max(st[i, 2], st[i, 3]) >= 0.08 * max(m.shape): keep |= (lab == i).astype(np.uint8)   # chỉ nét lớn: chữ/nhãn đổi phông không ảnh hưởng
    if keep.sum() < 50: return None
    ys, xs = np.nonzero(keep); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    c = cv2.resize(keep[y0:y1, x0:x1] * 255, (128, 128), interpolation=cv2.INTER_AREA)
    c = cv2.GaussianBlur(cv2.dilate(c, np.ones((3, 3), np.uint8)), (0, 0), 2).astype(np.float32) / 255
    return c, (x0, y0, x1, y1), (x1 - x0) / (y1 - y0)


def main():
    pkg, F = pathlib.Path(sys.argv[1]), sys.argv[2]
    a = khung(pkg / 'media' / 'fig' / f'{F}.png')
    if a is None: sys.exit(f'{F}: không đọc được ảnh / không có nét')
    kq = []; da = set(); ar = sys.argv[3:]; cfg = None
    if '--cfg' in ar: i = ar.index('--cfg'); cfg = pathlib.Path(ar[i + 1]); ar = ar[:i] + ar[i + 2:]   # [12i] hình trùng TRONG gói đang làm: chỉ file khai CFG/g0/F.yaml đã có
    for kho in ar:
        for p in sorted(pathlib.Path(kho).rglob('FIG*.png')):
            if p.resolve() == (pkg / 'media' / 'fig' / f'{F}.png').resolve() or 'QA' in p.parts or p.parent.name == 'goc': continue
            hb = hash(p.read_bytes())
            if hb in da: continue                                               # cùng một file ảnh ở nhiều thư mục: chỉ in một lần
            da.add(hb); b = khung(p)
            if b is None or not (0.8 < a[2] / b[2] < 1.25): continue                 # tỉ lệ khung mực khác > 25%: không cùng hình
            d = 2 * float((a[0] * b[0]).sum()) / float((a[0] ** 2).sum() + (b[0] ** 2).sum())
            kq.append((d, p, b[1]))
    kq.sort(key=lambda t: -t[0])
    if not kq or kq[0][0] < 0.45: print(f'{F}: không thấy hình giống trong kho ({len(kq)} ảnh đã so) -> hình mới, soi trước rồi viết script'); return
    x0, y0, x1, y1 = a[1]
    for d, p, (u0, v0, u1, v1) in [k for k in kq[:3] if k[0] >= 0.45]:
        ax, ay = (x1 - x0) / (u1 - u0), (y1 - y0) / (v1 - v0)
        print(f'{d:.2f}  {p}' + ('   <- RẤT CÓ THỂ CÙNG HÌNH' if d >= 0.80 else ('   <- cùng DẠNG (khung giống, có thể khác hình) — xem ảnh trước khi dùng lại' if d >= 0.60 else '')))   # [12i] hình trùng thật 0,80–0,96; cùng dạng khác hình (hai hình lập phương) ~0,68
        if cfg and (cfg / 'g0' / f'{p.stem}.yaml').exists() and p.parent.resolve() == (pkg / 'media' / 'fig').resolve():
            print(f'      file khai SẴN của hình cùng gói: {cfg / "g0" / (p.stem + ".yaml")} + {cfg / "soi" / (p.stem + "_diem.yaml")} — chép rồi quy đổi số đo')
        print(f'      x_mới = {ax:.4f}·x_cũ + {x0 - ax * u0:.1f} ;  y_mới = {ay:.4f}·y_cũ + {y0 - ay * v0:.1f}')
        goi = next((q for q in p.parents if (q / 'cfg').is_dir() or (q / 'CFG').is_dir()), None)
        if goi:
            sc = [str(s) for c in ('cfg', 'CFG') if (goi / c).is_dir() for s in (goi / c).glob('*.py') if p.stem in s.read_text(encoding='utf-8', errors='ignore')]
            if sc: print('      script nhắc tới ' + p.stem + ': ' + ', '.join(sc))


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
