#!/usr/bin/env python3
"""gon_tailieu.py — [10b] giữ tài liệu quy tắc dễ đọc cho model cấp thấp.

  python3 gon_tailieu.py kiem  [file.md …]   # báo dòng > 300 ký tự, dấu lịch sử ("người dùng chốt 2026-…", "(chọn A)")
  python3 gon_tailieu.py sua   [file.md …]   # bỏ dấu lịch sử, tách dòng dài thành gạch đầu dòng con (không đổi chữ)
  python3 gon_tailieu.py selftest

Không có file -> 6 tài liệu quy tắc + VIEC_MODEL.md. Bảng (dòng bắt đầu `|`), khối ``` và tiêu đề `#` không tách.
Tách chỉ ở ranh giới câu (". " / "; ") ngoài ngoặc, ngoài `…`, ngoài **…**; mảnh < 60 ký tự gộp vào mảnh trước.
Lịch sử (ai chốt, ngày nào) nằm ở CHANGELOG.md — quy tắc chỉ ghi quy tắc hiện hành (SKILL mục 0).
"""
import pathlib
import re
import sys

T = pathlib.Path(__file__).resolve().parent
DOCS = ['VIEC_MODEL.md', 'SKILL_LATEX_MATH_DATABASE_WORD_MATHTYPE_V3_2.md', 'RUNBOOK.md', 'QUY_TAC_VE_HINH.md', 'QUY_TAC_HINH_TRA_CUU.md', 'QUY_TAC_G0.md', 'CACHE_CONVERTER_MTEF.md']
DAI = 300
_AI = r'(?:người dùng|ND)'
_VIEC = r'(?:chốt|giao|chọn(?: [AB])?|yêu cầu|duyệt[^,;)]*|quy định|góp ý[^,;)]*)'
_NGAY = r'(?:\s*,?\s*20\d\d-\d\d-\d\d)?'
LS = [  # (mẫu, thay)
    (re.compile(r'\s*\[' + _AI + r' ' + _VIEC + _NGAY + r'\]'), ''),
    (re.compile(r'\s*\(' + _AI + r' ' + _VIEC + _NGAY + r'(?:\s*[—–-]\s*phương án [AB])?(?:\s*:\s*"[^"]*")?\)'), ''),
    (re.compile(r'\(' + _AI + r' ' + _VIEC + _NGAY + r'\s*;\s*'), '('),            # "(người dùng chốt 2026-11-07; nội dung)" -> "(nội dung)"
    (re.compile(r'\s*\((?:chọn A|người dùng chọn A' + _NGAY + r')\)'), ''),
    (re.compile(r'\s*\(' + _AI + r' ' + _VIEC + r'\s+20\d\d-\d\d-\d\d:\s*'), ' ('),     # "(người dùng 2026-11-22: x)" dạng có nội dung
    (re.compile(r'\s*[—–-]\s*' + _AI + r' ' + _VIEC + r'\s+20\d\d-\d\d-\d\d(?=[:.;,])'), ''),
    (re.compile(r'\(' + _AI + r'\s+20\d\d-\d\d-\d\d:\s*'), '('),
]
NGAY_CON = re.compile(r'(?:người dùng|ND)[^.;\n]{0,25}20\d\d-\d\d-\d\d')


def bo_lich_su(s):
    for p, r in LS: s = p.sub(r, s)
    # còn sót trong ngoặc: "(G13; người dùng chốt 2026-11-12, áp …)" / '(người dùng chọn "kiểu sgk" 2026-11-06)'
    s = re.sub(r'([;,]\s*)?' + _AI + r' [^();\n]{0,30}?20\d\d-\d\d-\d\d\s*[,;:]?\s*', lambda m: m.group(1) or '', s)
    s = re.sub(r'\s*[;,]\s*\)', ')', s)
    s = re.sub(r'\s*\(\s*\)', '', s)
    s = re.sub(r'(^|\s)\*\*\s+', r'\1**', s)          # "** MỌI" -> "**MỌI" (dấu đậm mở không được có cách)
    s = re.sub(r'\(\s*[,;]\s*', '(', s)
    dau = re.match(r'[ \t]*', s).group(0)   # [10c] giữ thụt lề đầu dòng (trước: gộp cả thụt lề -> mất cấp danh sách con)
    return dau + re.sub(r'  +', ' ', s[len(dau):]).replace('( ', '(').replace(' )', ')')


def _cat(s):
    """vị trí được tách (sau '. ' hoặc '; ') ở độ sâu 0"""
    out, sau, code, dam = [], 0, False, False
    i = 0
    while i < len(s):
        c = s[i]
        if c == '`': code = not code
        elif not code and s.startswith('**', i): dam = not dam; i += 2; continue
        elif not code and c in '([{': sau += 1
        elif not code and c in ')]}': sau = max(0, sau - 1)
        elif not code and not dam and sau == 0 and c in '.;' and s[i + 1:i + 2] == ' ' and i + 2 < len(s):
            prev = s[max(0, i - 3):i]
            if c == ';' or (s[i + 2].isupper() or s[i + 2] in '`*(') and not re.search(r'(?:\bv\.v|\bvd|\bTB|\bVD|\d)$', prev):
                out.append(i + 1)
        i += 1
    return out


def tach(dong):
    """một dòng dài -> [dòng đầu, '  - mảnh', …] (giữ nguyên chữ)"""
    if len(dong) <= DAI or dong.lstrip().startswith(('|', '#', '```')): return [dong]
    m = re.match(r'(\s*)((?:[-*]|\d+[a-z]?\.)\s+)?', dong)
    lui = m.group(1) + ('  ' if m.group(2) else '')
    if m.group(2) and re.match(r'\d', m.group(2)): lui = m.group(1) + ' ' * len(m.group(2))
    cuts = _cat(dong)
    if not cuts: return [dong]
    manh, dau = [], 0
    for c in cuts + [len(dong)]:
        manh.append(dong[dau:c].strip()); dau = c
    gop = []
    for x in manh:
        if gop and (len(x) < 60 or len(gop[-1]) < 60) and len(gop[-1]) + len(x) < DAI: gop[-1] += ' ' + x
        else: gop.append(x)
    if len(gop) == 1: return [dong]
    return [m.group(1) + gop[0]] + [lui + '- ' + x for x in gop[1:]]


def sua_text(t):
    out, code = [], False
    for d in t.split('\n'):
        if d.lstrip().startswith('```'): code = not code; out.append(d); continue
        if code: out.append(d); continue
        d = bo_lich_su(d)
        out += tach(d) if not d.lstrip().startswith('|') else [d]
    return '\n'.join(out)


def kiem_text(t, ten=''):
    loi, code = [], False
    for i, d in enumerate(t.split('\n'), 1):
        if d.lstrip().startswith('```'): code = not code; continue
        if code or d.lstrip().startswith('|'): continue
        if len(d) > DAI: loi.append(f'{ten}:{i}: dòng dài {len(d)} ký tự')
        if NGAY_CON.search(d) or re.search(r'\((?:chọn A|người dùng chọn [AB])', d): loi.append(f'{ten}:{i}: dấu lịch sử: {NGAY_CON.search(d).group(0) if NGAY_CON.search(d) else "(chọn A)"}')
    return loi


def selftest():
    ca = [("- **G1 · X** (người dùng chốt 2026-11-12) quy tắc.", "- **G1 · X** quy tắc."),
          ("a (người dùng chốt 2026-11-07; figplan `mau`) b", "a (figplan `mau`) b"),
          ("x (chọn A) Hình y", "x Hình y"),
          ("**[người dùng chốt 2026-11-12] Mặc định:** z", "**Mặc định:** z"),
          ("(G13; người dùng chốt 2026-11-12, áp cả ngoài mẫu)", "(G13; áp cả ngoài mẫu)"),
          ('G19 (người dùng chọn "kiểu sgk" 2026-11-06).', 'G19.')]
    ok = True
    for a, b in ca:
        g = bo_lich_su(a); ok &= g == b
        print(('ĐẠT ' if g == b else 'SAI ') + repr(g) + ('' if g == b else ' ≠ ' + repr(b)))
    d = '- ' + 'Câu một dài ' * 20 + 'xong. ' + 'Câu hai `a. B` vẫn dài ' * 10 + 'xong; ' + 'câu ba (có. Dấu) ' * 8 + 'hết.'
    r = tach(d); ok &= ''.join(x.strip().lstrip('- ') for x in r).replace(' ', '') == d.lstrip('- ').replace(' ', '') and len(r) > 1
    print(('ĐẠT' if ok else 'SAI') + ' tách:', len(r), 'dòng')
    print('KẾT QUẢ:', 'ĐẠT' if ok else 'SAI'); return 0 if ok else 1


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    a = sys.argv[1:]
    if not a or a[0] not in ('kiem', 'sua', 'selftest'): print(__doc__); sys.exit(1)
    if a[0] == 'selftest': sys.exit(selftest())
    fs = [pathlib.Path(x) for x in a[1:]] or [T / x for x in DOCS]
    tong = []
    for f in fs:
        t = f.read_text(encoding='utf-8')
        if a[0] == 'sua':
            n = sua_text(t)
            if n != t: f.write_text(n, encoding='utf-8'); print('sửa', f.name)
            t = n
        tong += kiem_text(t, f.name)
    print('\n'.join(tong[:60]) + (f'\n… còn {len(tong) - 60}' if len(tong) > 60 else ''))
    print(f'gon_tailieu: {len(tong)} dòng cần xem')
    sys.exit(1 if tong and a[0] == 'kiem' else 0)
