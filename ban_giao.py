#!/usr/bin/env python3
r"""ban_giao.py — [30d] BẢN GIAO có cấu trúc: đáp án chỉ ghi ở %[answer], đề không còn dấu đáp án. pack.py tự gọi; bản làm việc không đổi.

  python3 ban_giao.py main.tex [-o main.tex]     # đổi gói cũ (chạy lại không đổi thêm)

  A.–D. (gạch chân nhãn đúng)   -> \mdphuongan{…}{…}{…}{…}      bản giáo viên tự gạch chân theo %[answer], bản học sinh (\mathdbhocsinh) không
  a)–d) (gạch chân nhãn đúng)   -> \mdmenhde{…}{…}{…}{…}        e)–h) đổi thành a)–d) cả đề và lời giải, ghi một dòng %[change …]
  dòng "Đáp án: …" trong đề TLN -> \mdchigv{…}
  mức độ đứng đầu đề            -> thêm %[muc_do: …] (nhãn in trong đề giữ nguyên)
KHÔNG đổi (giữ kiểu cũ, trả lý do) khi: không tách đủ 4 phương án/ý, thiếu hoặc không đọc được %[answer], nhãn nguồn gạch chân ở chỗ đáp án ghi SAI
(hai nguồn mâu thuẫn), phương án có công thức riêng dòng, hoặc đổi xong đọc lại không ra đúng nội dung cũ.
"""
import re, sys
import doc_cau as D

EX = re.compile(r'(\\begin\{ex\}\{([^}]*)\}\n)(.*?)(\\end\{ex\})', re.S)
_EH = re.compile(r'(?m)(^[ \t]*(?:\\(?:textbf|underline)\{)*|\b(?:[Ýý]|[Cc]âu|[Mm]ệnh đề)[ ~]+(?:\\textbf\{)?)([e-h])(?=\}*(?:\\textbf\{)?\s*\))')


def _gon(x): return re.sub(r'\s+', '', re.sub(r'\\(?:quad|qquad)(?![A-Za-z])', '', x or ''))


def _cau(ma, b, dau):
    """-> (nội dung mới, lý do giữ kiểu cũ | '', đã đổi e–h?)"""
    r = D.doc(ma, b, dau); eh = False
    if '\\mdphuongan' in b or '\\mdmenhde' in b: return b, '', False
    meta = re.match(r'(?:%\[[^\n]*\n)*', b)[0]; t = b[len(meta):]
    de, sep, lg = t.partition('\\begin{loigiai}')
    if r['loai'] == 'trac_nghiem_4pa':
        p = D.phuong_an(de)
        if not p: return b, 'không tách đủ 4 phương án', False
        if not re.fullmatch('[A-D]', r['dap_an']): return b, 'không có đáp án A–D ở %[answer]', False
        if p[2] and p[2] != [r['dap_an']]: return b, f'nguồn gạch chân {"".join(p[2])}, đáp án ghi {r["dap_an"]}', False
        lenh, o, dau_, du = '\\mdphuongan', p[1], p[0], p[3]
    elif r['loai'] == 'dung_sai':
        p = D.y_dung_sai(de, tho=True)
        if not p: return b, 'không tách đủ 4 ý', False
        v = D.y_dung(r['dap_an'])
        if len(v) != 4: return b, 'đáp án chưa đủ 4 ý', False
        if not all(v[c] for c in p[2]): return b, f'nguồn gạch chân ý {", ".join(p[2])}, đáp án ghi {r["dap_an"]}', False
        lenh, o, dau_, du = '\\mdmenhde', p[1], p[0], ''
        if p[3] == 'e': eh = True; lg = _EH.sub(lambda m: m[1] + 'abcd'['efgh'.index(m[2])], lg)
    else:
        lenh = None
        if r['loai'] == 'tra_loi_ngan': de = D._DAP.sub(lambda m: '\\mdchigv{' + m[0].strip() + '}' if '\\mdchigv' not in m[0] else m[0], de)
    if lenh:
        if any(re.search(r'\\\[|\\begin\{(?:align|gather|equation)|\n\s*\n', x) for x in o) and lenh == '\\mdphuongan': return b, 'phương án có công thức riêng dòng', False
        if not all(D.dong('{' + x + '}', 0) == len(x) + 2 for x in o): return b, 'phương án/ý lệch ngoặc', False
        de = dau_.rstrip() + '\n\n' + lenh + '\n' + '\n'.join('{' + x + '}' for x in o) + '\n\n' + (du + '\n\n' if du else '')
    if r['muc_do'] and '%[muc_do:' not in meta: meta += f'%[muc_do: {r["muc_do"]}]\n'
    moi = meta + de + sep + lg; q = D.doc(ma, moi, dau)
    for k in ('de', 'phuong_an', 'y', 'dap_an', 'muc_do', 'muc_do_y', 'hinh') + (() if eh else ('loi_giai',)):
        if _gon(str(q[k])) != _gon(str(r[k])): return b, f'đổi xong đọc lại khác ở phần {k}', False
    return moi, '', eh


def chuyen(tex):
    """-> (main.tex mới, {'doi': n, 'giu': [(mã, lý do)], 'eh': [mã]})"""
    kq = {'doi': 0, 'giu': [], 'eh': []}
    if '\\begin{document}' not in tex: return tex, kq
    truoc, than = tex.split('\\begin{document}', 1); dau = {m[1]: m[2] for l in truoc.split('\n') if (m := D.META.match(l))}

    def f(m):
        moi, ly, eh = _cau(m[2], m[3], dau)
        if ly: kq['giu'].append([m[2], ly])
        if moi != m[3]: kq['doi'] += 1
        if eh: kq['eh'].append(m[2])
        return m[1] + moi + m[4]
    than = EX.sub(f, than)
    if kq['eh']:
        n = max([int(x) for x in re.findall(r'(?m)^%\[change A(\d+)', truoc)] or [0]) + 1
        dong = f'%[change A{n}: nhãn ý e), f), g), h) đổi thành a), b), c), d) trong đề và lời giải, thứ tự ý giữ nguyên: {", ".join(kq["eh"])}]\n'
        i = truoc.index('\\documentclass') if '\\documentclass' in truoc else len(truoc); truoc = truoc[:i] + dong + truoc[i:]
    return truoc + '\\begin{document}' + than, kq


def ban_hoc_sinh(tex):
    """main.tex (kiểu nào cũng được) -> bản học sinh: cùng nội dung, bật \\mathdbhocsinh"""
    t = chuyen(tex)[0]
    return t.replace('\\begin{document}', '\\mathdbhocsinh\n\\begin{document}', 1)


if __name__ == '__main__':
    import bao_loi  # noqa: F401
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    s = open(sys.argv[1], encoding='utf-8').read(); t, k = chuyen(s)
    open(sys.argv[sys.argv.index('-o') + 1] if '-o' in sys.argv else sys.argv[1], 'w', encoding='utf-8').write(t)
    print(f'ban_giao: đổi {k["doi"]} câu, giữ kiểu cũ {len(k["giu"])}' + (f', e–h → a–d: {", ".join(k["eh"])}' if k['eh'] else ''))
    for i, l in k['giu']: print(f'  giữ {i}: {l}')
