#!/usr/bin/env python3
"""kiemke.py — [07i] KIỂM KÊ MỰC GỐC CHƯA ĐƯỢC BẢN VẼ GIẢI THÍCH (độc lập với mọi bộ nhận diện).

Vấn đề (người dùng, 2026-11-07): máy "liên tục nhận thiếu" — nhãn dính nét bị loại, cung đứt/elip không có bộ nhận, nét ngắn dưới
ngưỡng… Các kiểm cũ (soi, g0check, cautruc) chỉ kiểm cái model KHAI hoặc cái bộ nhận diện THẤY; phần không ai thấy thì không ai báo.

Cách làm — không nhận diện gì cả, chỉ trừ ảnh:
  1. mực gốc = lop.tach(gốc)['muc'] + chữ màu (định nghĩa mực DUY NHẤT của bộ công cụ);
  2. bản vẽ render ĐÚNG khung ảnh gốc (khung.render_ban_ve), mực bản vẽ cùng định nghĩa, nới `tol` px;
  3. phần mực gốc KHÔNG nằm trong mực bản vẽ nới = THẶNG DƯ; bỏ vùng gạch (kiểu gạch kiểm riêng) và `bo_vung` figplan;
  4. gom thặng dư thành cụm (nới 3 px), phân loại theo hình dạng (nét / chữ-mảnh / khối) và đo cỡ -> CHẶN hoặc QA.
Phần mực bản vẽ không có trên gốc (THỪA) chỉ báo QA.

    python3 kiemke.py GOI FIG001[,FIG..]            (cần fig/F.tex + QA/figflow/work/F/F_cautruc.json do sgk_tikz ghi)
figflow loại sgk gọi sau cautruc/g0; ảnh: QA/figflow/work/F/F_kiemke.png (xám = gốc, xanh = bản vẽ, đỏ = thặng dư, cam = thừa).
Ngưỡng hiệu chỉnh trên ca 2B_g0 (ca đúng: 0 CHẶN; ca thiếu nhãn S: CHẶN) — xem MANIFEST 07i.
"""
import json, math, pathlib, shutil, sys, tempfile

import cv2
import numpy as np
from PIL import Image

T = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(T))
import lop

TOL_MIN, TOL_FR = 3.0, 0.010        # TẦNG RỘNG (được CHẶN): max(3 px; 1% chéo) — nét gốc dày/lệch tâm vài px vẫn "được giải thích"; 0 CHẶN nhầm trên ca đúng
HEP_MIN, HEP_FR = 2.0, 0.004        # TẦNG HẸP (chỉ QA): max(2 px; 0,4% chéo) + nửa bề dày nét gốc — bắt chữ sát nét (A cạnh trục, α trên nét đứt) nhưng hay báo nhầm ở hình dày đặc
HEP_TOI = 10                        # tầng hẹp: chỉ báo cụm chữ/mảnh có ≥ 10 px thật tối (g < 130), tối đa 6 cụm/hình
CHAN_NET_FR = 0.035                  # nét thặng dư dài ≥ max(16 px; 3,5% chéo) -> CHẶN
CHAN_CHU_AR, CHAN_CHU_CAO = 24, 8    # cụm chữ-mảnh diện tích ≥ 24 px² và cao/rộng ≥ 8 px -> CHẶN (nhãn bị bỏ sót)
CHAN_TONG = 0.020                    # tổng thặng dư ≥ 2% mực gốc -> CHẶN
TOI_G, TOI_FR = 130, 0.15            # cụm chữ/khối chỉ CHẶN khi có ≥ max(6; 15%) px thật tối (g < 130): vệt bóng/viền miền tô xám nhạt (g 140–175) chỉ QA


def _muc(rgb):
    L = lop.tach(np.clip(rgb, 0, 255).astype(np.uint8))
    return L['muc'] | L['chu_mau'], L['nua']


def _gach_hop(wd, f):
    fp = pathlib.Path(wd) / f'{f}_khung.yaml'
    if not fp.exists(): return []
    import yaml
    return [g['bbox'] for g in (yaml.safe_load(fp.read_text(encoding='utf-8')) or {}).get('gach', [])]


def kiem(pkg, f, wd, bo_vung=None, ve=None):
    """-> dict(loi, qa, png, cum). `ve` = ảnh RGB bản vẽ đúng khung gốc (None: tự render từ fig/F.tex theo map của H.khop)"""
    pkg, wd = pathlib.Path(pkg), pathlib.Path(wd)
    a = np.asarray(Image.open(pkg / 'media' / 'fig' / f'{f}.png').convert('RGB')); Hh, Ww = a.shape[:2]; diag = math.hypot(Ww, Hh)
    if ve is None:
        import khung
        mp = json.loads((wd / f'{f}_cautruc.json').read_text(encoding='utf-8'))['map']
        td = pathlib.Path(tempfile.mkdtemp(prefix='kk_'))
        try: ve = khung.render_ban_ve(pkg, f, mp, Ww, Hh, td, 1)
        finally: shutil.rmtree(td, ignore_errors=True)
    d = np.asarray(ve.convert('RGB') if hasattr(ve, 'convert') else ve)
    mo, nua = _muc(a); md, _ = _muc(d); gry = a.mean(2)
    tol = max(TOL_MIN, TOL_FR * diag); r = int(math.ceil(tol))
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    md_n = cv2.dilate(md.astype(np.uint8), ker) > 0
    mo_n = cv2.dilate(mo.astype(np.uint8), ker) > 0
    _hao = cv2.dilate(md.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0       # viền khử răng cưa quanh nét/chữ đậm không phải lưới
    _gl = ((d.mean(2) >= 150) & (d.mean(2) < 235) & ~_hao).astype(np.uint8)
    _gl = (_gl > 0) & ~(cv2.morphologyEx(_gl, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0)   # chỉ nét MẢNH (lưới); miền tô xám là mảng -> bỏ
    lg_ = (cv2.dilate(_gl.astype(np.uint8), ker) > 0) if _gl.sum() >= 40 else np.zeros_like(md)   # [12i] nét LƯỚI xám nhạt của bản vẽ (g0_spec `luoi`) giải thích mực gốc dưới nó
    thang = mo & ~md_n & ~lg_                                  # mực gốc không có trong bản vẽ
    thua = md & ~mo_n                                          # mực bản vẽ không có trên gốc
    r2 = int(math.ceil(max(HEP_MIN, HEP_FR * diag) + nua))
    thang_h = mo & ~lg_ & ~(cv2.dilate(md.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r2 + 1, 2 * r2 + 1))) > 0)
    bo = np.zeros_like(mo)
    for x0, y0, x1, y1 in list(_gach_hop(wd, f)) + list(bo_vung or []): bo[max(0, int(y0)):int(y1) + 1, max(0, int(x0)):int(x1) + 1] = True
    thang &= ~bo; thua &= ~bo; thang_h &= ~bo
    loi, qa, cum = [], [], []

    def phan_cum(m, ten, gop=1):
        out = []     # gop: số lần nới 3×3 để gộp các vạch nét đứt (khe 4–8 px) thành MỘT cụm nét
        n, lb, st, cc = cv2.connectedComponentsWithStats((cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=gop) > 0).astype(np.uint8), connectivity=8)
        for i in range(1, n):
            ys, xs = np.nonzero((lb == i) & m)
            if len(xs) < 5: continue
            P = np.column_stack([xs, ys]).astype(np.float32); (cx, cy), (ra, rb), _ = cv2.minAreaRect(P)
            dai, rong = max(ra, rb), min(ra, rb); x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
            if dai >= 14 and rong <= 4 * nua + 2: kind = 'nét'
            elif max(x1 - x0, y1 - y0) <= 60: kind = 'chữ/mảnh'
            else: kind = 'khối'
            out.append({'ten': ten, 'x': round(float(xs.mean()), 1), 'y': round(float(ys.mean()), 1), 'bbox': [x0, y0, x1, y1],
                        'dien_tich': int(len(xs)), 'dai': round(float(dai), 1), 'kind': kind, 'toi': int((gry[ys, xs] < TOI_G).sum())})
        return out

    cum = phan_cum(thang, 'thieu', gop=3); cth = phan_cum(thua, 'thua')
    chep = [c for c in phan_cum(thang_h & ~(cv2.dilate(thang.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0), 'hep', gop=3)
            if (c['kind'] == 'chữ/mảnh' and c['toi'] >= HEP_TOI) or (c['kind'] == 'nét' and c['dai'] >= 24 and c['dien_tich'] >= 24)]
    chep = sorted(chep, key=lambda c: -c['toi'])[:6]
    tong = int(thang.sum()); n_mo = max(1, int(mo.sum()))
    ngNet = max(16.0, CHAN_NET_FR * diag); mep_px = 0
    for c in sorted(cum, key=lambda c: -c['dien_tich']):
        w, h = c['bbox'][2] - c['bbox'][0] + 1, c['bbox'][3] - c['bbox'][1] + 1
        # [07k] viền MÉP ẢNH: dải mực mảnh chạy dọc sát mép (rìa nền xám/đổ bóng bị cắt, đường viền khung ảnh) — không phải nét của hình
        x0_, y0_, x1_, y1_ = c['bbox']; sat = max(6, int(0.012 * diag))
        doc_mep = (min(x0_, Ww - 1 - x1_) <= sat and w <= 8 and h >= 3 * w) or (min(y0_, Hh - 1 - y1_) <= sat and h <= 8 and w >= 3 * h)
        if c['kind'] == 'nét' and doc_mep:
            mep_px += c['dien_tich']
            qa.append(f"KIỂM KÊ: bỏ dải mực sát mép ảnh gốc tại ({c['x']:.0f}; {c['y']:.0f}) {w}×{h} px (rìa nền/viền ảnh, không phải nét của hình)"); continue
        mo_ta = f"tại ({c['x']:.0f}; {c['y']:.0f}) {w}×{h} px, {c['dien_tich']} px mực"
        toi_ok = c['toi'] >= max(6, TOI_FR * c['dien_tich'])
        nang = (c['kind'] == 'nét' and c['dai'] >= ngNet and (toi_ok or c['dai'] >= 2 * ngNet)) \
            or (c['kind'] == 'chữ/mảnh' and c['dien_tich'] >= CHAN_CHU_AR and max(w, h) >= CHAN_CHU_CAO and toi_ok) \
            or (c['kind'] == 'khối' and c['dien_tich'] >= 60 and toi_ok)
        if not nang: mo_ta += f', mực nhạt/nhỏ ({c["toi"]} px tối)'
        (loi if nang else qa).append(f"KIỂM KÊ: mực gốc chưa có trong bản vẽ — {c['kind']} {mo_ta}"
                                     + (' (nhãn/ký hiệu bị bỏ sót? nét/cung thiếu?)' if nang else ''))
    tong -= mep_px
    if tong >= CHAN_TONG * n_mo and not loi: loi.append(f'KIỂM KÊ: tổng mực gốc chưa có trong bản vẽ {tong} px = {tong / n_mo:.1%} mực gốc (ngưỡng {CHAN_TONG:.0%})')
    for c in chep:
        qa.append(f"KIỂM KÊ (dung sai hẹp): nghi THIẾU {'nét sát nét khác' if c['kind'] == 'nét' else 'chữ/ký hiệu sát nét'} tại ({c['x']:.0f}; {c['y']:.0f}) {c['bbox'][2] - c['bbox'][0] + 1}×{c['bbox'][3] - c['bbox'][1] + 1} px, "
                  f"{c['toi']} px tối — nhãn dính nét (như A cạnh trục) máy dò nhãn dễ bỏ sót: xem {f}_kiemke.png")
    for c in cth:
        if c['dien_tich'] >= 25: qa.append(f"KIỂM KÊ: mực bản vẽ không có trên gốc — {c['kind']} tại ({c['x']:.0f}; {c['y']:.0f}), {c['dien_tich']} px (thừa nét/nhãn?)")
    # ảnh minh họa
    g = (255 - (255 - a.mean(2)) * .35).astype(np.uint8); im = np.stack([g] * 3, 2)
    im[md] = (90, 140, 255); im[thua] = (255, 160, 0); im[thang_h] = (255, 150, 150); im[thang] = (230, 0, 0)
    for k, c in enumerate(sorted(cum, key=lambda c: -c['dien_tich'])):
        x0, y0, x1, y1 = c['bbox']; cv2.rectangle(im, (x0 - 3, y0 - 3), (x1 + 3, y1 + 3), (200, 0, 0), 1)
    out = wd / f'{f}_kiemke.png'; Image.fromarray(im).resize((Ww * 2, Hh * 2), Image.NEAREST).save(out)
    return {'loi': loi, 'qa': qa, 'png': str(out), 'cum': cum, 'hep': chep, 'tong': tong, 'ty_le': tong / n_mo, 'tol': tol}


def main():
    pkg = pathlib.Path(sys.argv[1]); figs = sys.argv[2].split(',')
    for f in figs:
        wd = pkg / 'QA' / 'figflow' / 'work' / f
        r = kiem(pkg, f, wd)
        print(f'{f}: thặng dư {r["tong"]} px ({r["ty_le"]:.2%}), nới {r["tol"]:.1f} px, {len(r["cum"])} cụm -> {r["png"]}')
        for l in r['loi']: print('  LỖI', l)
        for q in r['qa']: print('  QA ', q)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
