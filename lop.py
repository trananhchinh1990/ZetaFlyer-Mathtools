#!/usr/bin/env python3
"""lop.py — [07g] TÁCH LỚP ảnh gốc trước mọi phép đo (người dùng duyệt 2026-11-07).

Một ngưỡng xám chung lẫn chữ màu, mũi tên màu vào "nét" (2B FIG011: chữ "a" xanh dính cạnh S0 bị đọc là chỗ chạm).
Tách theo màu + độ tối so với NỀN TẠI CHỖ (nét trên miền tô vẫn giữ):
  net      nét đen/xám: tối hơn nền tại chỗ (cực đại 9×9) ≥ TOI, ít màu — kể cả nét đi qua miền tô
  mau      mực màu (bão hòa) — tách tiếp theo mảng liền:
    net_mau  mảng màu DÀI (cạnh lớn ≥ DAI px hoặc dài/rộng ≥ 6): nét màu (cạnh thiết diện xanh FIG008)
    chu_mau  mảng màu nhỏ, gọn: chữ/ký hiệu màu (nhãn cyan, mũi tên đỏ ngắn) -> KHÔNG là nét
  to       miền tô (màu nhạt/xám phẳng, không phải nét)
    python3 tools/lop.py GOI F       -> QA/figflow/work/F/F_lop.png (4 ô) + in số điểm ảnh mỗi lớp
"""
import sys, math, pathlib
import numpy as np, cv2
from PIL import Image

TOI, DAI = 55, 60


def tach(a):
    """a: ảnh RGB uint8 -> dict mặt nạ bool"""
    a = np.clip(a, 0, 255).astype(np.uint8); hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV); S, V = hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    g = a.astype(float).mean(2)
    nen = cv2.dilate(g.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(float)
    mau = (S > 100) & (V > 60); Hh = hsv[..., 0].astype(int)
    net_mau = np.zeros_like(mau); chu_mau = np.zeros_like(mau)
    for h0, h1 in ((0, 10), (170, 180), (10, 35), (35, 80), (80, 110), (110, 140), (140, 170)):   # mỗi SẮC một lớp: chữ xanh chạm mũi tên đỏ không gộp thành "nét dài"
        mh = mau & (Hh >= h0) & (Hh < h1)
        if not mh.any(): continue
        n, lb, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(mh.astype(np.uint8), np.ones((3, 3), np.uint8)))
        dai = np.zeros(n, bool)
        for i in range(1, n):
            w, h = st[i, 2], st[i, 3]
            dai[i] = max(w, h) >= DAI or max(w, h) >= 6 * max(1, min(w, h))
        net_mau |= mh & dai[lb]; chu_mau |= mh & ~dai[lb]
    net = ((nen - g) >= TOI) & (S <= 100)
    to = (~net) & (~mau) & (g < 245) & ((S > 20) | (g < 230))
    to = cv2.morphologyEx(to.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
    # [07i] MỘT định nghĩa mực cho cả bộ công cụ: mảng màu DÀY (miền tô màu: dt lớn hơn nhiều nửa bề dày nét) KHÔNG là nét.
    # Trước 07i mảng màu dài (khối xanh FIG001) bị coi là net_mau -> xương của khối sinh nét giả, nét mảnh thật chìm.
    nua = _nua(net)
    r = int(math.ceil(3 * nua)) + 1
    thick = cv2.morphologyEx((net_mau | chu_mau).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    thick = cv2.dilate(thick, np.ones((3, 3), np.uint8)) > 0
    net_mau = net_mau & ~thick; to = to | (thick & ~net)
    # chấm màu ĐẶC (tròn, đặc, tối vừa): là chấm điểm (tâm chấm đo được), không phải chữ màu -> vào mực
    cm = (chu_mau & ~thick); cham = np.zeros_like(cm)
    n_, lb_, st_, _ = cv2.connectedComponentsWithStats(cm.astype(np.uint8))
    for i in range(1, n_):
        w_, h_, ar_ = st_[i, 2], st_[i, 3], st_[i, 4]
        if 12 <= ar_ <= 500 and 0.6 < w_ / max(1, h_) < 1.6 and ar_ >= 0.6 * w_ * h_ and g[lb_ == i].mean() < 165: cham |= lb_ == i
    return {'net': net, 'net_mau': net_mau, 'chu_mau': cm & ~cham, 'to': to, 'cham_mau': cham, 'muc': net | net_mau | cham, 'nua': nua}


def _nua(net):
    """nửa bề dày nét điển hình (px): trung vị khoảng cách tới biên trên sống nét"""
    m = net.astype(np.uint8)
    if not m.any(): return 1.0
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 3); ridge = net & (dt >= cv2.dilate(dt, np.ones((3, 3), np.uint8)) - 1e-6)
    return max(1.0, float(np.median(dt[ridge]))) if ridge.any() else 1.0


def anh(path): return np.asarray(Image.open(path).convert('RGB'))


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    pkg, f = pathlib.Path(sys.argv[1]), sys.argv[2]
    a = anh(pkg / 'media' / 'fig' / f'{f}.png'); L = tach(a)
    for k, m in L.items():
        if k not in ('nua',): print(f'{k}: {int(m.sum())} px')
    mau = {'net': (0, 0, 0), 'net_mau': (0, 90, 200), 'chu_mau': (230, 0, 0), 'to': (230, 160, 210)}
    t = [np.where(L[k][..., None], np.array(c, np.uint8), np.uint8(255)) for k, c in mau.items()]
    for im, k in zip(t, mau): cv2.putText(im, k, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, .7, (0, 140, 0), 2)
    out = pkg / 'QA' / 'figflow' / 'work' / f; out.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.vstack([np.hstack(t[:2]), np.hstack(t[2:])])).save(out / f'{f}_lop.png'); print('->', out / f'{f}_lop.png')
