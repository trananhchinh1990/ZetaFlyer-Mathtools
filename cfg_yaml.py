"""cfg_yaml.py — [10a] đọc file YAML của CFG (figplan, dung, fixes, spec, bo_qua, g0/…) với thông báo lỗi cho model.

YAML sai cú pháp (thường do tìm-thay tay, thụt lề lệch, chuỗi có `:`/`#` không đặt trong nháy) -> in
  LỖI CÚ PHÁP YAML: <file> dòng N cột M — <lỗi>
  MODEL_CAN_LAM: …   LỆNH TIẾP: (chạy lại lệnh vừa chạy)
và thoát mã 1 (trước: traceback 20 dòng + gợi ý sai).

  import cfg_yaml; d = cfg_yaml.doc(path)            # file thiếu -> {}
"""
import pathlib, sys

import yaml


def doc(path, mac_dinh=None):
    p = pathlib.Path(path)
    if not p.exists(): return {} if mac_dinh is None else mac_dinh
    try:
        d = yaml.safe_load(p.read_text(encoding='utf-8'))
    except yaml.YAMLError as e:
        m = getattr(e, 'problem_mark', None) or getattr(e, 'context_mark', None)
        vt = ('dòng %d cột %d' % (m.line + 1, m.column + 1)) if m else 'không rõ dòng'
        ly = (getattr(e, 'problem', None) or str(e).split('\n')[0]).strip()
        dong = ''
        if m:
            L = p.read_text(encoding='utf-8').split('\n')
            dong = '\n'.join('  %4d| %s' % (i + 1, L[i]) for i in range(max(0, m.line - 2), min(len(L), m.line + 2)))
        print('LỖI CÚ PHÁP YAML: %s %s — %s' % (p, vt, ly))
        if dong: print(dong)
        print('MODEL_CAN_LAM: sửa %s quanh %s (thụt lề 2 dấu cách; chuỗi có `:` `#` `{` đặt trong nháy; không để mẩu dòng sót sau tìm-thay); rồi chạy lại lệnh vừa chạy' % (p.name, vt))
        sys.exit(1)
    return (d if d is not None else ({} if mac_dinh is None else mac_dinh))
