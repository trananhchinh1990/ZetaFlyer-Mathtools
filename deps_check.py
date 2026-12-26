#!/usr/bin/env python3
"""deps_check.py — [11d] kiểm môi trường TRƯỚC khi chạy (onepass gọi đầu lượt): thiếu gì in MỘT lệnh cài, mã thoát 1.
  python3 deps_check.py"""
import importlib.util, shutil, sys
PY = {'numpy': 'numpy', 'PIL': 'Pillow', 'yaml': 'pyyaml', 'lxml': 'lxml', 'pypdf': 'pypdf', 'pdfplumber': 'pdfplumber', 'cv2': '"opencv-contrib-python-headless<5"',
      'scipy': 'scipy', 'skimage': 'scikit-image', 'sympy': 'sympy'}
TUY = {'vtracer': 'vtracer', 'cairosvg': 'cairosvg'}   # chỉ imgprint chế độ vector cần
BIN = {'xelatex': 'XeLaTeX + TikZ (texlive-xetex, texlive-pictures)', 'pdftoppm': 'poppler-utils', 'pdfinfo': 'poppler-utils', 'soffice': 'LibreOffice'}


def thieu():
    return [pip for mod, pip in PY.items() if importlib.util.find_spec(mod) is None], sorted({v for b, v in BIN.items() if not shutil.which(b)})


def main():
    py, bn = thieu()
    if py: print('THIẾU gói Python -> LỆNH TIẾP: pip install --break-system-packages ' + ' '.join(py))
    if bn: print('THIẾU chương trình: ' + '; '.join(bn))
    tuy = [pip for mod, pip in TUY.items() if importlib.util.find_spec(mod) is None]
    if tuy: print('deps_check: chưa có (chỉ cần cho imgprint vector): ' + ' '.join(tuy))
    if not shutil.which('tesseract'): print('deps_check: chưa có tesseract (chỉ cần cho so_chep.py): apt install tesseract-ocr tesseract-ocr-vie')   # [26b]
    if not py and not bn: print('deps_check: đủ')
    return 1 if py or bn else 0


if __name__ == '__main__': sys.exit(main())
