"""bo_dem.py — [25g] BỘ NHỚ ĐỆM BỀN cho các phép khớp tốn thời gian (oxyz.so_net, nem.khop, khoi_dd.khop).

Vì sao: onepass xóa V1/V2 mỗi lượt đầy đủ, nên cache đặt trong gói mất sau mỗi lượt -> hình không đổi vẫn khớp lại 25–60 s.
Cache nằm NGOÀI gói và ngoài thư mục công cụ: $MATHDB_CACHE/khop/ (mặc định ~/.cache/mathdb/khop/), không đóng vào zip.
Khóa = mã băm của MỌI đầu vào (ảnh gốc, mô hình, tham số) + mã nguồn hàm khớp -> đổi ảnh, đổi đề hay vá công cụ thì tự khớp lại.
Kết quả lấy từ cache GIỐNG HỆT kết quả tính mới (chỉ lưu tham số tối ưu; các số đo sau đó tính lại).
Tắt: MATHDB_KHOP_DEM=0 (kiemthu.py tắt mặc định để luôn kiểm đúng đường tính).
"""
import hashlib, inspect, json, os, pathlib


def bat():
    return os.environ.get('MATHDB_KHOP_DEM', '1') != '0'


def _thu_muc():
    return pathlib.Path(os.environ.get('MATHDB_CACHE') or pathlib.Path.home() / '.cache' / 'mathdb') / 'khop'


def _nap(h, x):
    import numpy as np
    if isinstance(x, np.ndarray):
        h.update(b'nd' + str((x.shape, str(x.dtype))).encode()); h.update(np.ascontiguousarray(x).tobytes())
    elif isinstance(x, dict):
        h.update(b'{')
        for k in sorted(x, key=str): _nap(h, str(k)); _nap(h, x[k])
        h.update(b'}')
    elif isinstance(x, (list, tuple)):
        h.update(b'[')
        for y in x: _nap(h, y)
        h.update(b']')
    elif isinstance(x, (set, frozenset)):
        _nap(h, sorted(x, key=repr))
    elif isinstance(x, (np.floating, np.integer, np.bool_)):
        h.update(repr(x.item()).encode())
    else:
        h.update(repr(x).encode())


def khoa(ham, *phan):
    """khóa = sha1(mã nguồn của `ham` + mọi phần đầu vào)"""
    h = hashlib.sha1()
    try: h.update(inspect.getsource(ham).encode())
    except (OSError, TypeError): h.update(repr(ham).encode())
    for p in phan: _nap(h, p)
    return h.hexdigest()[:24]


def doc(loai, k):
    if not bat(): return None
    try: return json.loads((_thu_muc() / loai / f'{k}.json').read_text(encoding='utf-8'))
    except Exception: return None


def ghi(loai, k, data):
    if not bat(): return
    try:
        d = _thu_muc() / loai; d.mkdir(parents=True, exist_ok=True)
        t = d / f'{k}.json.tmp'; t.write_text(json.dumps(data), encoding='utf-8'); t.replace(d / f'{k}.json')   # ghi nguyên tử (figflow chạy song song)
    except Exception:
        pass
