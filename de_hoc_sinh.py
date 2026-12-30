#!/usr/bin/env python3
r"""de_hoc_sinh.py [23b] -- gói đã đóng -> bản ĐỀ cho học sinh làm (không lời giải, không đánh dấu đáp án).

  python3 de_hoc_sinh.py GOI [-o DE.pdf] [--ma-de 3112]

GOI = thư mục có main.tex, mathdb.sty, fig/, media/ (không bị sửa). Bỏ: \begin{loigiai}…, gạch chân nhãn A.–D. / a)–d), dòng ghi chú %,
mã record. Thêm: dòng họ tên + SBD (+ mã đề), phương án xếp cột (choice_wrap), mỗi câu không bị ngắt trang, dòng HẾT.
Còn dấu hiệu lộ đáp án (lời giải, gạch chân, "Đáp án", "KQ", "Chọn A") -> CHẶN, không xuất PDF.
"""
import argparse, pathlib, re, shutil, subprocess, sys, tempfile

LO = [('lời giải', r'\\begin\{loigiai\}|Lời giải|Hướng dẫn giải'),
      ('gạch chân', r'\\(?:underline|uline)\{(?:\\textbf\{)?[A-Da-d][.)}]|\\textbf\{\\underline\{[A-Da-d]\}'),
      ('tô màu nhãn', r'\\(?:textcolor|colorbox)\{[^{}]*\}\{(?:\\textbf\{)?[A-Da-d][.)]'),
      ('đáp án', r'Đáp (?:án|số)\s*[:=]?\s*(?:[-$\d\\]|[A-D]\b)|Đáp số|\bĐS\s*:|Trả lời\s*:\s*\}?\s*[-$\d\\]|\bKQ\b|Chọn\s+(?:đáp án\s+)?[A-D]\b'),
      ('Đúng/Sai', r'(?m)^(?:\\textbf\{)?[a-d]\)\}?.*\b(?:Đúng|Sai)\b\.?\s*$')]
MOC = r'(?m)^(?=\\textbf\{(?:Câu|Bài)~?\s?[\d.]+\}|\\textbf\{PHẦN)'


def tao(t, ma_de=''):
    """main.tex -> (tex bản đề, danh sách dấu hiệu lộ đáp án)"""
    from choice_wrap import wrap
    import ban_giao, doc_cau; t = doc_cau.bo_lenh(ban_giao.chuyen(t)[0], 'mdchigv')   # [30d] gói cũ, mới: bỏ dấu đáp án theo %[answer]
    pre, body = t.split('\\begin{document}', 1)
    body = body.split('\\end{document}')[0]
    pre = '\n'.join(l for l in pre.split('\n') if not l.startswith('%'))
    body = re.sub(r'\\begin\{loigiai\}.*?\\end\{loigiai\}\n?', '', body, flags=re.S)
    body = re.sub(r'\\underline\{\\textbf\{([A-D])\}\}\\textbf\{\.\}', r'\\textbf{\1.}', body)
    body = re.sub(r'\\underline\{(\\textbf\{(?:[A-D]\.|[a-d]\))\})\}', r'\1', body)
    body = '\n'.join(l for l in body.split('\n') if not l.startswith('%') and not re.match(r'\\(begin|end)\{(ex|lythuyet)\}', l))
    body = wrap(re.sub(r'\n{3,}', '\n\n', body))[0].strip()
    loi = [ten for ten, rx in LO if re.search(rx, body)]
    parts = re.split(MOC, body)
    head, out, cho = parts[0].strip(), [], ''
    for p in parts[1:]:
        if p.startswith('\\textbf{PHẦN'): cho += p.strip() + '\n\n'; continue
        out.append('\\noindent\\begin{minipage}{\\linewidth}\\setlength{\\parskip}{5pt}\n' + cho + p.strip() + '\n\\end{minipage}\\par\\smallskip'); cho = ''
    ten = ('\\noindent Họ và tên thí sinh: \\makebox[6.2cm]{\\dotfill}\\ SBD: \\makebox[2.2cm]{\\dotfill}'
           + ('\\hfill\\fbox{\\textbf{Mã đề %s}}' % ma_de if ma_de else '') + '\\par')
    if cho: out.append(cho.strip())
    doc = [head, ten] + out + ['{\\centering -------- \\textbf{HẾT} --------\\par}']
    return pre + '\\begin{document}\n' + '\n\n'.join(x for x in doc if x) + '\n\\end{document}\n', loi


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('goi'); ap.add_argument('-o', '--out'); ap.add_argument('--ma-de', default='')
    a = ap.parse_args(); g = pathlib.Path(a.goi).resolve()
    out = pathlib.Path(a.out) if a.out else g.parent / (re.sub(r'_V\d+$', '', g.name) + '_de_hoc_sinh.pdf')
    t, loi = tao((g / 'main.tex').read_text(encoding='utf-8'), a.ma_de)
    if loi: sys.exit('CHẶN de_hoc_sinh: còn dấu hiệu lộ đáp án (%s)\nMODEL_CAN_LAM: xem main.tex, sửa chỗ đó rồi chạy lại' % ', '.join(loi))
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        for d in ('fig', 'media'):
            if (g / d).is_dir(): shutil.copytree(g / d, td / d)
        shutil.copy(pathlib.Path(__file__).resolve().parent / 'mathdb.sty', td / 'mathdb.sty')   # [30d] bản của công cụ: gói cũ chưa có lệnh \mdphuongan
        (td / 'de.tex').write_text(t, encoding='utf-8')
        for _ in range(2): subprocess.run(['xelatex', '-interaction=nonstopmode', 'de.tex'], cwd=td, capture_output=True, timeout=600)
        log = (td / 'de.log').read_text(errors='ignore') if (td / 'de.log').exists() else ''
        if not (td / 'de.pdf').exists() or '\n!' in log or 'Missing character' in log or 'Overfull \\vbox' in log:
            sys.exit('CHẶN de_hoc_sinh: lỗi biên dịch / mất ký tự / câu dài quá một trang')
        shutil.copy(td / 'de.pdf', out)
    print('de_hoc_sinh -> %s' % out)


if __name__ == '__main__':
    import bao_loi  # noqa: F401
    main()
