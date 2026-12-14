"""so_mau.py — [11g] SO BẰNG MÁY cho hình minh họa CÓ MÀU (figflow loại 11): bóng vật thể + màu theo vùng.

    python3 so_mau.py GOI FIG005            # in một dòng kết quả, ghi QA/figflow/work/F/F_somau.png (gốc | mới | chỗ lệch)

Phép chồng mực tối (overlay11) không dùng được cho hình tô màu nhạt -> trước 11g model khai `chong_mien` rồi duyệt bằng mắt (lọt lỗi).
Nay: hình gốc có màu (la_mau) thì figflow BẮT BUỘC chạy phép so này, không khai miễn:
  - BÓNG: IoU giữa miền không-trắng của gốc và của bản vẽ (đã bỏ nét mảnh: trục, nhãn)  >= IOU_MIN
  - MÀU : lệch màu trung bình (RGB, sau khi làm mờ) trên phần chung của hai bóng        <= MAU_MAX
"""
import sys, pathlib, shutil, subprocess, tempfile
import numpy as np

IOU_MIN, MAU_MAX = 0.90, 34.0


def _rgb(p):
    from PIL import Image
    im = Image.open(p).convert('RGBA'); w = Image.new('RGBA', im.size, 'white'); w.alpha_composite(im)
    return np.array(w.convert('RGB'))


def la_mau(png):
    """ảnh gốc có màu thật (không phải đen trắng/xám): ≥ 4% điểm ảnh có độ bão hòa rõ"""
    a = _rgb(png).astype(int); sat = a.max(axis=2) - a.min(axis=2)
    return float((sat > 40).mean()) >= 0.04


def _bong(a):
    import cv2
    m = (a.min(axis=2) < 232).astype(np.uint8)
    k = max(3, int(round(min(a.shape[:2]) * 0.03))) | 1
    return cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((k, k), np.uint8))


def ve_anh(pkg, f, W, H, sty=None):
    """biên dịch fig/F.tex (khung = cỡ ảnh gốc) -> mảng RGB W×H"""
    pkg = pathlib.Path(pkg); td = pathlib.Path(tempfile.mkdtemp(prefix='somau_'))
    shutil.copytree(pkg / 'fig', td / 'fig')
    sty = sty or next((p for p in (pkg / 'mathdb.sty', pathlib.Path(__file__).resolve().parent / 'mathdb.sty') if p.exists()), None)
    if sty: shutil.copy(sty, td)
    (td / 'o.tex').write_text('\\documentclass[border=0pt]{standalone}\n\\usepackage{amsmath,amssymb}\\usepackage{tikz}\\usetikzlibrary{arrows.meta,calc}\n'
                              + ('\\usepackage{mathdb}\n' if sty else '') + '\\begin{document}\\input{fig/%s}\\end{document}\n' % f, encoding='utf-8')
    subprocess.run(['xelatex', '-interaction=nonstopmode', 'o.tex'], cwd=td, capture_output=True)
    if not (td / 'o.pdf').exists(): return None
    subprocess.run(['pdftoppm', '-png', '-singlefile', '-scale-to-x', str(W), '-scale-to-y', str(H), 'o.pdf', 'r'], cwd=td, capture_output=True)
    return _rgb(td / 'r.png')


def so(pkg, f, wd, sty=None):
    import cv2
    from PIL import Image
    pkg = pathlib.Path(pkg); wd = pathlib.Path(wd); wd.mkdir(parents=True, exist_ok=True)
    og = next(p for p in sorted((pkg / 'media' / 'fig').glob(f + '.*')))
    a = _rgb(og); H, W = a.shape[:2]
    b = ve_anh(pkg, f, W, H, sty)
    if b is None: return {'loi': 'so màu: biên dịch hình lỗi'}
    if b.shape != a.shape: b = cv2.resize(b, (W, H), interpolation=cv2.INTER_AREA)
    ma, mb = _bong(a), _bong(b)
    iou = float((ma & mb).sum()) / max(1, int((ma | mb).sum()))
    sg = max(1.5, 0.02 * W)
    ba = cv2.GaussianBlur(a, (0, 0), sg).astype(float); bb = cv2.GaussianBlur(b, (0, 0), sg).astype(float)
    chung = cv2.erode(ma & mb, np.ones((5, 5), np.uint8))
    d = np.abs(ba - bb).mean(axis=2)
    mau = float(d[chung > 0].mean()) if chung.sum() else 255.0
    lech = np.full_like(a, 255); lech[(ma > 0) & (mb == 0)] = (230, 40, 40); lech[(mb > 0) & (ma == 0)] = (255, 150, 0)
    lech[chung > 0] = np.clip(255 - d[chung > 0][:, None] * 3, 0, 255).astype(np.uint8)
    out = wd / f'{f}_somau.png'; Image.fromarray(np.hstack([a, b, lech])).save(out)
    dong = f'bóng trùng {iou:.1%} (ngưỡng {IOU_MIN:.0%}), lệch màu TB {mau:.0f}/255 (ngưỡng {MAU_MAX:.0f}) — {out.name}: gốc | mới | lệch (đỏ = thiếu, cam = thừa, xám đậm = sai màu)'
    r = {'iou': iou, 'mau': mau, 'png': str(out), 'dong': dong}
    if iou < IOU_MIN or mau > MAU_MAX:
        r['loi'] = (f'SO MÀU CHƯA ĐẠT: {dong}. Xem {out}. Sửa cách dựng (hình khối/tròn xoay: figplan `may:` để máy tự đo), không khai miễn.')
    return r


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    pkg = pathlib.Path(sys.argv[1])
    for f in sys.argv[2].split(','):
        r = so(pkg, f, pkg / 'QA' / 'figflow' / 'work' / f); print(f, r.get('loi') or r['dong'])
