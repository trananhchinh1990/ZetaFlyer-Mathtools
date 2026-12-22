#!/usr/bin/env python3
"""logcheck.py [22e] -- kiem GIAO DIEN sau khi bien dich (bat loi ma xelatex van rc=0).

  python3 logcheck.py <thu_muc_goi>        (can main.tex, main.log, main.pdf)

Bat:
  1. Missing character  : ky tu khong co trong font -> o trong tren PDF (vd. ⊥ ∥ γ go Unicode trong \\( \\)).
  2. Overfull \\vbox     : khoi cao hon trang (vd. khung tabular 1 o p{}) -> bi CAT MAT noi dung.
  3. Overfull \\hbox > 5pt: tran le phai thay duoc bang mat.
  4. Ky tu PUA (U+E000-F8FF, rac MathType) con trong main.tex.
  5. Tieu de mo coi cuoi trang: dong cuoi trang la "Loi giai" / PHAN / BAI TAP / A. ... (pdftotext).
Ma thoat 1 neu co loi nhom 1-4; nhom 5 chi canh bao.
"""
import re, subprocess, sys, os

def _thieu_anh(d, tex):
    t = tex + ''.join(open(os.path.join(d, 'fig', f), encoding='utf8').read() for f in (os.listdir(os.path.join(d, 'fig')) if os.path.isdir(os.path.join(d, 'fig')) else []) if f.endswith('.tex'))
    a = sorted({u for u in re.findall(r'\\includegraphics\*?(?:\[[^\]]*\])?\{([^}#\\]*)\}', t) if not any(os.path.isfile(os.path.join(d, u + e)) for e in ('', '.png', '.jpg', '.jpeg', '.pdf'))})
    return ' — thieu tep anh: ' + ', '.join(a[:6]) if a else ' (xem cuoi main.log)'


def main(d):
    log = open(os.path.join(d, 'main.log'), encoding='utf8', errors='replace').read()
    giao = os.path.join(d, 'main_giao.tex'); co_giao = os.path.exists(giao)   # [18a] log/PDF ứng với bản giao (công thức riêng dòng đã đổi)
    tex = open(giao if co_giao else os.path.join(d, 'main.tex'), encoding='utf8').read()
    if co_giao: print('so dong duoi day tinh theo main_giao.tex')
    pdf = os.path.join(d, 'main.pdf')
    err = []
    e = re.findall(r'^! .*', log, re.M)
    if e: err.append('LaTeX error: %s' % e[:3])
    miss = {}
    for ch, font in re.findall(r'Missing character: There is no (\S+).*? in font ([^/!:]+)', log):
        miss[(ch, font)] = miss.get((ch, font), 0) + 1
    for (ch, font), n in sorted(miss.items()):
        err.append('Missing character %s (font %s) x%d -> o trong tren PDF; dung lenh LaTeX (\\perp, \\parallel, \\gamma ...)' % (ch, font, n))
    for v, lines in re.findall(r'Overfull \\vbox \(([\d.]+)pt too high\)(.*)', log):
        err.append('Overfull \\vbox %spt -> khoi cao hon trang, noi dung bi cat (khung tabular 1 o? dung mdbkhung)' % v)
    # [22a-12] đủ mọi dạng: in paragraph / in alignment at lines a--b, detected at line n (\\[..\\], align*, hộp), while \\output is active
    for v, o in re.findall(r'Overfull \\hbox \(([\d.]+)pt too wide\)([^\n]*)', log):
        so = re.findall(r'\d+', o)
        if float(v) > 5: err.append('Overfull \\hbox %spt (dong %s)' % (v, '-'.join((so * 2)[:2]) if so else '?'))
    if 'Output written on' not in log: err.append('KHONG RA PDF: xelatex dung giua chung%s' % _thieu_anh(d, tex))   # [22a-12]
    for m in re.finditer('[-]', tex):
        err.append('Ky tu PUA U+%04X o dong %d' % (ord(m.group()), tex.count('\n', 0, m.start()) + 1))
    warn = []
    try:
        n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))
        for p in range(1, n + 1):
            t = subprocess.run(['pdftotext', '-layout', '-f', str(p), '-l', str(p), pdf, '-'], capture_output=True, text=True).stdout
            ls = [l.strip() for l in t.split('\n') if l.strip()]
            if len(ls) >= 2 and re.match(r'^(Lời giải|PHẦN [IV]+\.|BÀI TẬP|[A-D]\. [A-ZĐ]{3}|\d+\. [A-ZĐ])', ls[-2]) and p < n:
                warn.append('trang %d: tieu de mo coi cuoi trang "%s"' % (p, ls[-2][:40]))
    except Exception as ex:
        warn.append('khong doc duoc PDF: %s' % ex)
    for x in err: print('LOI   ', x)
    for x in warn: print('CANH BAO', x)
    print('logcheck: %d loi, %d canh bao' % (len(err), len(warn)))
    return 1 if err else 0

if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
