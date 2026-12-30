#!/usr/bin/env python3
"""mkfix.py — [31h] tạo mục fixes.yaml mà KHÔNG chép tay `old` (lỗi chép tay `~`, khoảng trắng là lỗi hay gặp nhất).

Dùng:
  python3 mkfix.py MAIN.tex --line N --tu 'chuỗi cũ' --thanh 'chuỗi mới' --desc 'Câu 8 (Phần I): chính tả …' [--fixes CFG/fixes.yaml]
  MAIN.tex = <gói>_V1/main.tex (bản bước 1; số dòng N lấy từ dòng '## Câu … · dòng N' của review_view.py).
Máy làm:
  - tìm `--tu` trong dòng N..N+40 (cửa sổ một câu); gõ dấu cách thay cho `~` vẫn được (máy thử cả hai);
  - mở rộng ngữ cảnh trái/phải trên CÙNG dòng tới khi `old` xuất hiện ĐÚNG 1 lần trong cả file (không cần `count`);
  - mã A# tự lấy số tiếp theo trong fixes.yaml; `--fixes` có thì GHI THÊM vào file, không thì in khối YAML.
  - `--tat-ca`: sửa MỌI chỗ (đếm sẵn, ghi `count: N`) — chỉ dùng cho lỗi chính tả lặp.
Mã thoát: 0 = xong · 1 = không tìm thấy / không làm duy nhất được (in MODEL_CAN_LAM).
"""
import argparse, pathlib, re, sys


def die(msg, todo):
    print('LỖI:', msg); print('MODEL_CAN_LAM:', todo); sys.exit(1)


def variants(t):
    out = [t]
    if ' ' in t: out.append(t.replace(' ', '~'))
    if '~' in t: out.append(t.replace('~', ' '))
    return list(dict.fromkeys(out))


_TOK = [(r'\\text\{([;,:.])\}', None), (r'\\left\\?([(\[{|])', None), (r'\\right\\?([)\]}|.])', None), (r'\\[()]', '$'), (r'\\[,;!]', ''), (r'\\mathrm ?\{([A-Za-z]+)\}', None), (r'\^\{\\prime ?\}|\^\\prime(?![A-Za-z])', "'"), (r'\^\{([A-Za-z0-9])\}', '^'), (r'_\{([A-Za-z0-9])\}', '_'), (r'~', ''), (r'\s+', '')]


def gon(t):
    r"""[23c] dạng gọn như review_view (bỏ \left/\right, \text{;}->;, ~ và mọi khoảng trắng) + bảng vị trí về chuỗi thô."""
    out, pos, i = [], [], 0
    while i < len(t):
        for pat, rep in _TOK:
            m = re.compile(pat).match(t, i)
            if m:
                r = m.group(1) if rep is None else rep + m.group(1) if rep in ('^', '_') else rep
                if r == '.' and pat.startswith(r'\\right'): r = ''
                for ch in r: out.append(ch); pos.append((i, m.end()))
                i = m.end(); break
        else:
            out.append(t[i]); pos.append((i, i + 1)); i += 1
    return ''.join(out), pos


def tim_gon(lines, lo, hi, tu, thanh=''):
    """tìm `tu` (chép từ review_view / gõ có khoảng trắng) theo dạng gọn trong dòng lo..hi -> (i, chuỗi thô) hoặc None"""
    g, _ = gon(re.sub(r'(\\end\{array\}) \.', r'\1', tu))   # dấu . của \right. mà bản gọn còn giữ
    if not g: return None
    for i in range(lo, hi):
        if lines[i].lstrip().startswith('%'): continue
        G, P = gon(lines[i]); k = G.find(g)
        if k >= 0:
            L = lines[i]; a_, b_ = P[k][0], P[k + len(g) - 1][1]
            th = thanh.strip()   # dấu \( \) sát hai đầu: lấy kèm khi --thanh cũng mở/đóng ở đó
            if th.startswith('\\(') and L[max(0, a_ - 2):a_] == '\\(': a_ -= 2
            if th.endswith('\\)') and L[b_:b_ + 2] == '\\)': b_ += 2
            return i, L[a_:b_]
    return None


def next_code(fx):
    if not fx or not fx.exists(): return 'A1'
    ns = [int(n) for n in re.findall(r'(?m)^\s*-?\s*code:\s*A(\d+)\s*$', fx.read_text(encoding='utf-8'))]
    return 'A%d' % (max(ns) + 1 if ns else 1)


def block(code, desc, old, new, count=None):
    ind = lambda t: '\n'.join('      ' + l for l in t.split('\n'))
    s = '  - code: %s\n    desc: |-\n%s\n    old: |-\n%s\n    new: |-\n%s\n' % (code, ind(desc), ind(old), ind(new))
    return s + ('    count: %d\n' % count if count else '')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('main'); ap.add_argument('--line', type=int, default=0)
    ap.add_argument('--tu', required=True); ap.add_argument('--thanh', required=True)
    ap.add_argument('--desc', default=''); ap.add_argument('--fixes'); ap.add_argument('--code')
    ap.add_argument('--tat-ca', action='store_true')
    a = ap.parse_args()
    txt = pathlib.Path(a.main).read_text(encoding='utf-8'); lines = txt.split('\n')
    lo = max(a.line - 1, 0) if a.line else 0
    hi = min(lo + 41, len(lines)) if a.line else len(lines)
    def mo(t):   # [30g] $…$ (chép từ bản gọn) -> \\( … \\)
        k = iter(range(10 ** 6)); return re.sub(r'(?<!\\)\$', lambda _: '\\(' if next(k) % 2 == 0 else '\\)', t) if t.count('$') % 2 == 0 else t
    a.thanh = mo(a.thanh)
    hit = None
    for v in variants(a.tu):
        for i in range(lo, hi):
            if v in lines[i] and not lines[i].lstrip().startswith('%'): hit = (i, v); break
        if hit: break
    if not hit:   # [23c] chuỗi chép từ bản gọn review_view (thiếu \left/\right, \text{;}, ~) -> tìm theo dạng gọn, lấy chuỗi THÔ
        hit = tim_gon(lines, lo, hi, a.tu, a.thanh)
        if hit: print('mkfix: khớp theo dạng gọn -> chuỗi thô %r' % hit[1])
        if hit and (hit[1].count('\\(') - hit[1].count('\\)')) != (a.thanh.count('\\(') - a.thanh.count('\\)')):
            die('chuỗi thô %r và --thanh lệch số dấu \\( \\)' % hit[1], 'chạy lại với --tu = chuỗi thô in ở trên (chép nguyên) và --thanh cùng số \\( \\)')
    if not hit:
        die('không thấy %r ở dòng %d–%d' % (a.tu, lo + 1, hi), 'kiểm lại số dòng (review_view in "· dòng N") hoặc chuỗi --tu (chép đúng chữ, dấu)')
    i, v = hit
    if '\\mathrm{d}' in v and '\\mathrm{d}' not in a.thanh: a.thanh = re.sub(r'(?<![A-Za-z\\])d(?=[a-z](?![A-Za-z]))', r'\\mathrm{d}', a.thanh)   # [30g] bản gọn viết dx -> giữ \mathrm{d}x như file
    new_v = re.sub(r'(\\\(.*?\\\))| ', lambda m: m.group(1) or '~', a.thanh) if v != a.tu and '~' in v else a.thanh   # chỉ thay dấu cách NGOÀI công thức
    fx = pathlib.Path(a.fixes) if a.fixes else None
    code = a.code or next_code(fx)
    desc = a.desc or 'dòng %d: %s → %s' % (i + 1, a.tu, a.thanh)
    if a.tat_ca:
        n = txt.count(v)
        out = block(code, desc, v, new_v, n if n > 1 else None)
    else:
        L = lines[i]; s = L.index(v); e = s + len(v)
        while txt.count(L[s:e]) > 1:
            if s == 0 and e == len(L):
                die('dòng %d lặp nguyên văn ở chỗ khác — không làm duy nhất được' % (i + 1),
                    'dùng --tat-ca nếu muốn sửa mọi chỗ, hoặc sửa tay với count')
            s = max(0, s - 6); e = min(len(L), e + 6)
        old = L[s:e]; new = L[s:L.index(v, s)] + new_v + L[L.index(v, s) + len(v):e]
        out = block(code, desc, old, new)
    if fx:
        if not fx.exists(): fx.write_text('fixes:\n', encoding='utf-8')
        t = fx.read_text(encoding='utf-8').rstrip('\n') + '\n'
        keys = re.findall(r'(?m)^([A-Za-z_]+):', t)
        if keys and keys[-1] != 'fixes':
            die('%s: khóa cuối là %r, không phải fixes:' % (fx, keys[-1]), 'chuyển khối fixes: xuống cuối file rồi chạy lại')
        if not keys: t += 'fixes:\n'
        fx.write_text(t + out, encoding='utf-8')
        print('mkfix: thêm %s vào %s (dòng %d)' % (code, fx, i + 1))
    else:
        sys.stdout.write(out)


if __name__ == '__main__': main()
