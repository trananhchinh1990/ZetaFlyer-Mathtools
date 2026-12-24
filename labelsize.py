"""Do kich thuoc THAT cua nhan (chu/cong thuc) bang XeLaTeX — dung cho bo xep nhan cua graph_tikz / bbt_tikz.
(2026-10-19 opt: thay uoc luong theo so ky tu, von sai voi phan so, can, chu co dau.)

    import labelsize
    labelsize.sizes(['$-1\\,040$', '$\\frac{3}{2}$'], font=r'\\footnotesize')   # {nhan: (rong_cm, cao_cm)}

- Mot lan bien dich cho ca lo nhan; ket qua luu cache (.labelsize_cache.json canh file nay) nen chay lai rat nhanh.
- Khong co xelatex -> tra ve {} (noi goi tu dung uoc luong cu).
- PREAMBLE co the dat lai cho khop font cua main.tex (fix_source lam viec nay tu dong).
"""
import os
import hashlib, json, pathlib, subprocess, tempfile

PREAMBLE = (r'\documentclass[12pt]{article}\usepackage{amsmath,amssymb}\usepackage{fontspec}'
            r'\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{\IfFontExistsTF{Liberation Serif}{\setmainfont{Liberation Serif}}{}}')
# [12g] cache NGOÀI thư mục công cụ (không đóng vào zip): $MATHDB_CACHE hoặc ~/.cache/mathdb
_CACHE_P = pathlib.Path(os.environ.get('MATHDB_CACHE') or pathlib.Path.home() / '.cache' / 'mathdb') / 'labelsize_cache.json'
_cache = None
PT2CM = 2.54 / 72.27


def _load():
    global _cache
    if _cache is None:
        try: _cache = json.loads(_CACHE_P.read_text(encoding='utf-8'))
        except Exception: _cache = {}
    return _cache


def _key(t, font):
    return hashlib.sha1((PREAMBLE + '\x00' + font + '\x00' + t).encode('utf-8')).hexdigest()[:20]


def sizes(texts, font=r'\footnotesize'):
    c = _load(); texts = [t for t in dict.fromkeys(texts) if t]
    need = [t for t in texts if _key(t, font) not in c]
    if need:
        body = []                                                      # [24c] ghi số đo vào m.log: TeX chạy cách ly không trả lại tệp phụ (sz.txt) -> trước đây âm thầm dùng cỡ ước lượng
        for i, t in enumerate(need):
            body.append(r'\setbox0\hbox{%s %s}\immediate\write-1{MDBSZ;%d;\the\wd0;\the\ht0;\the\dp0}' % (font, t, i))
        doc = PREAMBLE + '\n\\begin{document}\n' + '\n'.join(body) + '\n\\end{document}\n'
        try:
            with tempfile.TemporaryDirectory() as td:
                (pathlib.Path(td) / 'm.tex').write_text(doc, encoding='utf-8')
                subprocess.run(['xelatex', '-interaction=nonstopmode', 'm.tex'], cwd=td, stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, timeout=120)
                rows = [x[6:] for x in (pathlib.Path(td) / 'm.log').read_text(encoding='utf-8', errors='replace').split('\n') if x.startswith('MDBSZ;')]
            for r in rows:
                p = r.split(';')
                if len(p) != 4: continue
                w, h, d = (float(v.replace('pt', '')) * PT2CM for v in p[1:])
                c[_key(need[int(p[0])], font)] = [round(w, 4), round(h + d, 4)]
            try: _CACHE_P.parent.mkdir(parents=True, exist_ok=True); _CACHE_P.write_text(json.dumps(c), encoding='utf-8')
            except Exception: pass
        except Exception:
            return {t: tuple(c[_key(t, font)]) for t in texts if _key(t, font) in c}
    return {t: tuple(c[_key(t, font)]) for t in texts if _key(t, font) in c}
