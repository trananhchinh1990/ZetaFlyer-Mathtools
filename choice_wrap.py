#!/usr/bin/env python3
r"""choice_wrap.py [22e] -- boc phuong an trac nghiem A-D vao \choice{A}{B}{C}{D} (mathdb.sty >= 1.9).

  python3 choice_wrap.py main.tex [-o main.tex]

- Chi doi BO CUC: moi tham so giu nguyen nhan (\textbf{A.} / \underline{\textbf{A}}\textbf{.}) va noi dung phuong an,
  chi bo \quad / khoang trang ngan cach -> converter, pacheck, mathdb_index doc dap an nhu cu.
- Nhan dien: cac dong lien nhau bat dau bang nhan A..D (1, 2 hoac 4 dong), du 4 nhan theo dung thu tu A B C D.
  Khoi khong du A-D theo thu tu -> GIU NGUYEN, in so dong de xem tay.
- Idempotent: dong da la \choice{ khong dong lai.
TUY CHON (chua bat trong onepass): ap dung khi nguoi dung muon phuong an thang cot.
"""
import re, sys, argparse

LAB = r'(?:\\underline\{\\textbf\{[A-D]\}\}\\textbf\{\.\}|\\underline\{\\textbf\{[A-D]\.\}\}|\\textbf\{[A-D]\.\})'
START = re.compile('^' + LAB)
IS_A = re.compile(r'^(?:\\underline\{\\textbf\{A\.?\}\}|\\textbf\{A\.\})')


def wrap(t):
    L = t.split('\n'); out = []; i = 0; n = 0; skipped = []
    while i < len(L):
        if IS_A.match(L[i]):
            j = i; blk = []
            while j < len(L) and (START.match(L[j]) and (j == i or not IS_A.match(L[j]))
                                  or (L[j].strip() == '' and j + 1 < len(L) and START.match(L[j + 1]) and not IS_A.match(L[j + 1]))):
                if L[j].strip(): blk.append(L[j])
                j += 1
            parts = [x for x in re.split('(?=' + LAB + ')', ' '.join(blk)) if x.strip()]
            labs = ''.join(re.search(r'([A-D])', p).group(1) for p in parts)
            if labs == 'ABCD':
                parts = [re.sub(r'(?:\s|\\quad|~)+$', '', p).strip() for p in parts]
                out.append('\\choice{' + '}\n{'.join(parts) + '}'); n += 1; i = j; continue
            skipped.append(i + 1)
        out.append(L[i]); i += 1
    return '\n'.join(out), n, skipped


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    ap = argparse.ArgumentParser(); ap.add_argument('tex'); ap.add_argument('-o')
    a = ap.parse_args()
    s = open(a.tex, encoding='utf8').read()
    out, n, sk = wrap(s)
    open(a.o or a.tex, 'w', encoding='utf8').write(out)
    print('choice_wrap: %d khoi phuong an -> \\choice%s' % (n, ('; GIU NGUYEN (khong du A-D) o dong %s' % sk) if sk else ''))
