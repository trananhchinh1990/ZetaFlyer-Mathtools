"""bao_loi.py — [10c] lỗi chưa bắt của công cụ -> thông báo cho model (không traceback dài).

Mỗi công cụ dòng lệnh `import bao_loi` (một dòng, đầu file): lỗi không bắt được in
  LỖI <công cụ>: <loại>: <nội dung> (tại <file>:<dòng>)
  MODEL_CAN_LAM: <việc theo loại lỗi>
và thoát mã 1. Traceback đầy đủ ghi vào $TMPDIR/mathdb_loi_<công cụ>.txt (người sửa công cụ xem).
Loại lỗi có việc riêng: thiếu file/thư mục, ảnh không đọc được (cv2 !_src.empty()), YAML sai, thiếu khóa FIG/điểm, thiếu gói Python.
MATHDB_TRACEBACK=1 -> in traceback như cũ (gỡ lỗi công cụ).
"""
import os
import pathlib
import sys
import tempfile
import traceback

_cu = sys.excepthook


def _viec(e):
    ten = type(e).__name__; s = str(e)
    if isinstance(e, FileNotFoundError) or isinstance(e, NotADirectoryError):
        f = getattr(e, 'filename', None) or s
        return f'không thấy {f}: kiểm đường dẫn trong lệnh (gói V1 = OUT/<tên>_V1, CFG = thư mục cấu hình) hoặc chạy bước trước đã sinh file này; rồi chạy lại'
    if isinstance(e, IsADirectoryError) or (isinstance(e, ImportError) and "__main__' module" in s):
        return f'đường dẫn {getattr(e, "filename", None) or s} là thư mục hoặc không phải file cần đưa (vd. file cấu hình CFG/tables.py, main.tex): kiểm thứ tự tham số theo dòng usage của công cụ; rồi chạy lại'
    if '!_src.empty()' in s or ('cv2' in ten.lower() and 'empty' in s):
        return 'không đọc được ảnh (đường dẫn gói/FIG sai, hoặc thiếu media/fig/FIGnnn.png): kiểm tên gói và mã hình trong lệnh; rồi chạy lại'
    if ten in ('ScannerError', 'ParserError', 'ComposerError', 'ConstructorError'):
        return 'file YAML sai cú pháp (dòng/cột ở trên): sửa đúng chỗ đó, không tìm-thay cả file; rồi chạy lại'
    if isinstance(e, ModuleNotFoundError):
        return f'thiếu gói Python {getattr(e, "name", s)}: chạy `python3 tools/deps_check.py` và làm theo LỆNH TIẾP của nó'
    if isinstance(e, KeyError):
        return f'thiếu khóa {s} (mã hình FIGnnn / tên điểm / tên mục chưa khai trong CFG): kiểm mã trong lệnh và file khai; rồi chạy lại'
    return ('lỗi của công cụ (không phải lỗi CFG): chép dòng LỖI này, thử `python3 tools/tra_loi.py "<dòng LỖI>"`; '
            'không có cách xử lý thì DỪNG và báo người dùng kèm dòng LỖI (đừng sửa file trong tools/)')


def _hook(t, e, tb):
    if issubclass(t, (KeyboardInterrupt, SystemExit)) or os.environ.get('MATHDB_TRACEBACK'):
        return _cu(t, e, tb)
    cong_cu = pathlib.Path(sys.argv[0]).stem or 'python'
    fr = traceback.extract_tb(tb); cuoi = fr[-1] if fr else None
    noi = f' (tại {pathlib.Path(cuoi.filename).name}:{cuoi.lineno})' if cuoi else ''
    try:
        p = pathlib.Path(tempfile.gettempdir()) / f'mathdb_loi_{cong_cu}.txt'
        p.write_text(''.join(traceback.format_exception(t, e, tb)), encoding='utf-8'); ghi = f' — traceback đủ: {p}'
    except Exception:
        ghi = ''
    msg = str(e).strip().split('\n')
    print(f'LỖI {cong_cu}: {t.__name__}: {msg[-1][:300] if msg and msg[-1] else ""}{noi}{ghi}', file=sys.stderr)
    print(f'MODEL_CAN_LAM: {_viec(e)}', file=sys.stderr)
    sys.stdout.flush(); sys.stderr.flush()   # trình thông dịch tự thoát mã 1 sau hook


if sys.excepthook is _cu: sys.excepthook = _hook
try:   # [30c] công cụ sửa gói thì dấu của gói đi theo; chỗ người sửa tay vẫn bị báo
    import dau_goi; dau_goi.theo_doi()
except ImportError: pass
