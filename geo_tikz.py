#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""geo_tikz.py — vẽ lại hình hình học (ảnh PNG/JPG) thành TikZ, ĐO từ ảnh gốc và TỰ KIỂM bằng chồng hình.

Tọa độ lấy theo PIXEL ảnh gốc; quan hệ (trung điểm, giao điểm, hình bình hành...) khai báo trong spec;
bản vẽ lại được render cùng khung pixel và chồng lên ảnh gốc để tìm nét THIẾU / THỪA / SAI KIỂU NÉT /
LỆCH / NHÃN THIẾU. Chạy được KHÔNG CẦN LaTeX (engine py) — dùng được trong ChatGPT, Claude, máy cá nhân.
Hướng dẫn cho AI: AI_PLAYBOOK.md.

Lệnh (thứ tự dùng thường ngày):
  doctor                               kiểm môi trường, cho biết engine sẽ dùng
  detect  IMG.. [--out DIR]            ảnh lưới + spec nháp (điểm P1.., cạnh liền/đứt, vị trí nhãn)
  suggest SPEC [--fig F] [--apply NEW] dò quan hệ: trung điểm, giao điểm, hình bình hành, trọng tâm, điểm thuộc đoạn
  snap    SPEC [--fig F] [--apply NEW] tinh chỉnh tọa độ đo về đúng nét/chấm trên ảnh
  check   SPEC [--out DIR] [--fig F] [--engine auto|tex|py]
                                       -> DIR/CHECK_REPORT.md, check.json, overlay/
  build   SPEC [--out DIR] [--engine ..]   -> DIR/tikz/<FIG>.tex (+ .pdf nếu có LaTeX), DIR/png/
  sheet   SPEC [--out DIR] [--engine ..]   -> DIR/SO_SANH_GOC_TIKZ_OVERLAY.pdf
  all     SPEC [--out DIR] [--engine ..]   = build + check + sheet
  approve SPEC --fig F --reviewer TEN      ghi băm ảnh + spec + TikZ vào DIR/approvals.json
  export  SPEC -o redraw_x.py [--approved-only]   module FIGS = {fid: (title, tikz)} cho converter
  selftest [--engine ..]               tự kiểm bộ so sánh trên ảnh tổng hợp đã biết đáp án

Không lệnh nào sửa main.tex, Word, PDF nguồn hay record MathDB. Cú pháp spec: SPEC_FORMAT.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont

try:
    import cv2
except ImportError:  # pragma: no cover
    sys.exit('Cần OpenCV: pip install opencv-python-headless')

VERSION = 'geo_tikz 2.0 / V7 (2026-10-23)'
TOOL_DIR = Path(__file__).resolve().parent

# ----------------------------------------------------------------------------- ảnh

def load_rgb(path):
    im = Image.open(path)
    if im.mode in ('P', 'LA', 'L'):
        im = im.convert('RGBA')
    if im.mode == 'RGBA':
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        im = bg
    return np.array(im.convert('RGB'))


def ink_mask(rgb, thr=None):
    """Điểm mực = tối, hoặc có màu đậm (nét xanh/đỏ kiểu GeoGebra). Bỏ nền xám nhạt (watermark)."""
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    if thr is None:
        t, _ = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        thr = int(min(max(t, 120), 190))
    dark = g < thr
    colored = (hsv[..., 1] > 90) & (hsv[..., 2] < 235) & (g < 215)
    return (dark | colored).astype(np.uint8)


def light_mask(rgb):
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    return ((g < 215) | ((hsv[..., 1] > 60) & (g < 230))).astype(np.uint8)


def stroke_width(mask):
    sk = skeleton(mask)
    if sk.sum() == 0:
        return 1.5
    dt = cv2.distanceTransform(mask, cv2.DIST_L2, 3)
    w = 2 * float(np.median(dt[sk > 0]))
    return max(1.0, min(w, 6.0))


def skeleton(mask):
    try:
        from skimage.morphology import skeletonize
        return skeletonize(mask > 0).astype(np.uint8)
    except ImportError:
        pass
    if hasattr(cv2, 'ximgproc'):
        return (cv2.ximgproc.thinning((mask > 0).astype(np.uint8) * 255) > 0).astype(np.uint8)
    return zhang_suen((mask > 0).astype(np.uint8))


def zhang_suen(img):
    """Làm mảnh Zhang–Suen thuần numpy (dự phòng khi thiếu scikit-image / opencv-contrib)."""
    img = np.pad(img.copy(), 1)
    while True:
        changed = False
        for step in (0, 1):
            P2 = img[:-2, 1:-1]; P3 = img[:-2, 2:]; P4 = img[1:-1, 2:]; P5 = img[2:, 2:]
            P6 = img[2:, 1:-1]; P7 = img[2:, :-2]; P8 = img[1:-1, :-2]; P9 = img[:-2, :-2]
            nb = [P2, P3, P4, P5, P6, P7, P8, P9]
            B = sum(n.astype(int) for n in nb)
            A = sum(((nb[i] == 0) & (nb[(i + 1) % 8] == 1)).astype(int) for i in range(8))
            c = img[1:-1, 1:-1] == 1
            if step == 0:
                m = c & (B >= 2) & (B <= 6) & (A == 1) & ((P2 * P4 * P6) == 0) & ((P4 * P6 * P8) == 0)
            else:
                m = c & (B >= 2) & (B <= 6) & (A == 1) & ((P2 * P4 * P8) == 0) & ((P2 * P6 * P8) == 0)
            if m.any():
                img[1:-1, 1:-1][m] = 0
                changed = True
        if not changed:
            return img[1:-1, 1:-1].astype(np.uint8)


def components(mask):
    n, lab, st, cen = cv2.connectedComponentsWithStats(mask, 8)
    return n, lab, st, cen


def classify_components(mask, sw, light=None):
    """Tách mực thành: nét (stroke), chữ (text). Nét đứt ngắn mà mảnh/thẳng vẫn là nét.
    light: mặt nạ ngưỡng nhạt hơn để chữ nhỏ/khử răng cưa không bị vỡ thành mảnh."""
    if light is not None:
        stroke, text = classify_components(light, sw)
        text = text & cv2.dilate(mask, np.ones((3, 3), np.uint8))
        text = cv2.dilate(text, np.ones((3, 3), np.uint8)) & mask
        return (mask & (1 - text)).astype(np.uint8), text.astype(np.uint8)
    h, w = mask.shape
    diag = math.hypot(w, h)
    small = max(14, min(34, 0.075 * diag))
    n, lab, st, cen = components(mask)
    text = np.zeros_like(mask)
    # đường thẳng dài (kể cả nét đứt): mảnh nằm trên chúng là NÉT, không phải chữ
    linemask = np.zeros_like(mask)
    minlen = max(20, int(0.12 * diag))
    base = mask.copy()  # dựng Hough từ mực KHÔNG gồm các mảnh nhỏ dạng chữ (tránh chữ nối thành đường)
    for i in range(1, n):
        x, y, bw, bh, area = st[i]
        if max(bw, bh) <= small and area >= 3:
            sub = lab[y:y + bh, x:x + bw] == i
            ys, xs = np.nonzero(sub)
            if len(xs) >= 3:
                ev = np.linalg.eigvalsh(np.cov(np.stack([xs, ys], 1).T.astype(float)))
                mi, ma = math.sqrt(max(ev[0], 0)), math.sqrt(max(ev[1], 0))
                if mi > 0.45 * sw + 0.6 and ma < 2.6 * mi:
                    base[y:y + bh, x:x + bw][sub] = 0
    segs = cv2.HoughLinesP(base * 255, 1, np.pi / 360, threshold=max(15, minlen // 2),
                           minLineLength=minlen, maxLineGap=max(10, int(6 * sw)))
    if segs is not None:
        for s in np.asarray(segs).reshape(-1, 4):
            cv2.line(linemask, (int(s[0]), int(s[1])), (int(s[2]), int(s[3])), 1, max(2, int(round(sw + 2))))
    for i in range(1, n):
        x, y, bw, bh, area = st[i]
        if max(bw, bh) > small or area < 3:
            continue
        sub = lab[y:y + bh, x:x + bw] == i
        if (linemask[y:y + bh, x:x + bw][sub]).mean() > 0.8:
            continue
        ys, xs = np.nonzero(sub)
        pts = np.stack([xs, ys], 1).astype(float)
        if len(pts) < 3:
            continue
        ev = np.linalg.eigvalsh(np.cov(pts.T))
        minor = math.sqrt(max(ev[0], 0))
        major = math.sqrt(max(ev[1], 0))
        thin_line = (minor <= 0.45 * sw + 0.6 and major >= 1.2 * minor + 1.0) or major >= 2.6 * minor
        if not thin_line:
            text[lab == i] = 1
    stroke = mask & (1 - text)
    return stroke.astype(np.uint8), text.astype(np.uint8)


def text_boxes(text, sw):
    """Gom ký tự gần nhau (A + phẩy, F + mũi tên + chỉ số) thành một hộp nhãn."""
    if text.sum() == 0:
        return []
    k = max(3, int(round(2.5 * sw)) | 1)
    d = cv2.dilate(text, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k + 4, k + 4)))
    n, lab, st, cen = components(d)
    out = []
    for i in range(1, n):
        x, y, bw, bh, a = st[i]
        sub = text[y:y + bh, x:x + bw] & (lab[y:y + bh, x:x + bw] == i)
        if sub.sum() < 6:
            continue
        ys, xs = np.nonzero(sub)
        out.append({'box': [int(x + xs.min()), int(y + ys.min()), int(x + xs.max()), int(y + ys.max())],
                    'c': [float(x + xs.mean()), float(y + ys.mean())]})
    return out


def blobs(mask, sw):
    """Khối đặc (chấm điểm, đầu mũi tên): mở hình thái bằng đĩa lớn hơn bề dày nét."""
    r = max(2, int(math.ceil(sw * 1.25)))
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    op = cv2.morphologyEx(mask, cv2.MORPH_OPEN, ker)
    n, lab, st, cen = components(op)
    dots, heads = [], []
    for i in range(1, n):
        x, y, bw, bh, area = st[i]
        if area < 6:
            continue
        cnt, _ = cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        per = cv2.arcLength(cnt[0], True) or 1
        circ = 4 * math.pi * area / per ** 2
        ratio = min(bw, bh) / max(bw, bh)
        item = {'c': [float(cen[i][0]), float(cen[i][1])], 'r': float(max(bw, bh) / 2), 'circ': round(circ, 2)}
        if circ > 0.72 and ratio > 0.7:
            dots.append(item)
        else:
            heads.append(item)
    return dots, heads, op


def hollow_dots(rgb, mask, sw):
    """Chấm rỗng hoặc chấm tô màu nhạt kiểu GeoGebra (viền tối + ruột màu)."""
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    fill = ((hsv[..., 1] > 40) & (g > 90)).astype(np.uint8)
    out = []
    # lỗ trắng nhỏ, tròn, được viền mực bao kín (chấm rỗng); bỏ lỗ nằm trong chữ
    light = light_mask(rgb)
    _, text = classify_components(mask, sw, light)
    holes = (1 - mask).astype(np.uint8)
    n, lab, st, cen = components(holes)
    H, W = mask.shape
    for i in range(1, n):
        x, y, bw, bh, area = st[i]
        if x == 0 or y == 0 or x + bw >= W or y + bh >= H:
            continue
        if not (2 <= bw <= 16 and 2 <= bh <= 16) or min(bw, bh) / max(bw, bh) < 0.7:
            continue
        if area / (bw * bh) < 0.6:
            continue
        x0, y0 = max(0, x - 3), max(0, y - 3)
        if text[y0:y + bh + 3, x0:x + bw + 3].sum() > 0.3 * area:
            continue
        out.append({'c': [float(cen[i][0]), float(cen[i][1])], 'r': float(max(bw, bh) / 2 + 1)})
    n, lab, st, cen = components(fill)
    for i in range(1, n):
        x, y, bw, bh, area = st[i]
        if not (3 <= bw <= 16 and 3 <= bh <= 16) or area < 6:
            continue
        if min(bw, bh) / max(bw, bh) < 0.6 or area / (bw * bh) < 0.55:
            continue
        cx, cy = cen[i]
        ring = mask[max(0, y - 2):y + bh + 2, max(0, x - 2):x + bw + 2]
        if ring.mean() < 0.15:
            continue
        out.append({'c': [float(cx), float(cy)], 'r': float(max(bw, bh) / 2 + 1)})
    return out


# ----------------------------------------------------------------------------- đo cạnh trên ảnh

def sample_segment(stroke, p, q, sw, skip=None, step=1.0, slack=0.0, others=None):
    """Trả về mảng bool: có mực tại từng mẫu dọc PQ (bỏ 2 đầu). Dung sai vuông góc ~ sw."""
    h, w = stroke.shape
    p = np.array(p, float)
    q = np.array(q, float)
    L = float(np.linalg.norm(q - p))
    if L < 4:
        return np.array([], bool), np.array([])
    u = (q - p) / L
    nrm = np.array([-u[1], u[0]])
    skip = skip if skip is not None else max(4.0, 2.2 * sw + 2)
    ts = np.arange(skip, L - skip, step)
    tol = max(1.0, 0.8 * sw) + slack
    offs = np.arange(-tol, tol + 0.01, 0.5)
    hit = np.zeros(len(ts), bool)
    for o in offs:
        xs = np.clip(np.round(p[0] + np.outer(ts, u[0]).ravel() + o * nrm[0]).astype(int), 0, w - 1)
        ys = np.clip(np.round(p[1] + np.outer(ts, u[1]).ravel() + o * nrm[1]).astype(int), 0, h - 1)
        hit |= stroke[ys, xs] > 0
    if others:  # bỏ mẫu nằm sát một cạnh khác (giao điểm, hai cạnh gần song song)
        P = p[None, :] + ts[:, None] * u[None, :]
        keep = np.ones(len(ts), bool)
        for a, b in others:
            a = np.asarray(a, float)
            b = np.asarray(b, float)
            v = b - a
            vv = float(v @ v)
            if vv < 1e-9:
                continue
            cosang = abs(float(v @ u)) / math.sqrt(vv)
            if cosang > 0.9995 and abs(cross2(v, p - a)) / math.sqrt(vv) < 1.0:
                continue  # cùng đường thẳng (đoạn kề) -> không loại
            t = np.clip(((P - a) @ v) / vv, 0, 1)
            dist = np.linalg.norm(P - (a + t[:, None] * v), axis=1)
            keep &= dist > tol + 1.0
        hit = hit[keep]
        ts = ts[keep]
    return hit, ts / L


def runs(b):
    out = []
    if len(b) == 0:
        return out
    cur, start = b[0], 0
    for i in range(1, len(b)):
        if b[i] != cur:
            out.append((bool(cur), start, i))
            cur, start = b[i], i
    out.append((bool(cur), start, len(b)))
    return out


def classify_pattern(hit, sw):
    """'solid' | 'dashed' | None  (+ độ phủ)."""
    if len(hit) == 0:
        return None, 0.0
    cov = float(hit.mean())
    rs = runs(hit)
    gaps = [e - s for v, s, e in rs if not v]
    inks = [e - s for v, s, e in rs if v]
    big_gap = max(gaps) if gaps else 0
    if cov >= 0.9 and big_gap <= max(6, 3 * sw):
        return 'solid', cov
    if 0.25 <= cov < 0.95 and len(gaps) >= 2 and len(inks) >= 3:
        # nét đứt: phần lớn khoảng trống ngắn & đều (cho phép vài chỗ hở lớn do chữ/chấm che)
        mg = float(np.median(gaps))
        long_gap = sum(g for g in gaps if g > max(2.5 * mg, 6 * sw))
        if mg <= max(14, 8 * sw) and long_gap <= 0.3 * sum(gaps) and np.median(inks) <= max(30, 0.35 * len(hit)):
            return 'dashed', cov
    if cov >= 0.75:
        return 'solid', cov  # liền nhưng có chỗ ngắt (đi sau nét khác)
    return None, cov


def infer_edges(stroke, pts, sw):
    names = list(pts)
    found = {}
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            hit, _ = sample_segment(stroke, pts[a], pts[b], sw)
            style, cov = classify_pattern(hit, sw)
            if style:
                found[(a, b)] = (style, cov)
    # bỏ cạnh đi qua một điểm thứ ba khi hai cạnh con đã có (A-C qua B -> giữ A-B, B-C)
    drop = set()
    for (a, b) in found:
        pa, pb = np.array(pts[a]), np.array(pts[b])
        L = np.linalg.norm(pb - pa)
        for c in names:
            if c in (a, b):
                continue
            pc = np.array(pts[c])
            t = np.dot(pc - pa, pb - pa) / L ** 2
            dist = abs(cross2(pb - pa, pc - pa)) / L
            if 0.03 < t < 0.97 and dist < max(3, 1.5 * sw):
                k1 = tuple(sorted((a, c), key=names.index))
                k2 = tuple(sorted((c, b), key=names.index))
                if k1 in found and k2 in found:
                    drop.add((a, b))
    return {k: v for k, v in found.items() if k not in drop}


# ----------------------------------------------------------------------------- spec -> hình học

PT_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_']*$")


def tikz_id(name):
    return 'P' + re.sub(r'[^A-Za-z0-9]', lambda m: {"'": 'p', '_': 'u'}.get(m.group(0), 'x'), name)


def default_label(name):
    m = re.fullmatch(r"([A-Za-z])(\d*)('*)", name)
    if m:
        base, sub, pr = m.groups()
        return '$' + base + (('_{%s}' % sub) if sub else '') + pr + '$'
    m = re.fullmatch(r"([A-Za-z])_?(\w+?)('*)", name)
    if m:
        return '$%s_{%s}%s$' % m.groups()
    return '$' + name + '$'


class Geo:
    """Giải tọa độ pixel cho mọi điểm (gốc + suy ra) và sinh biểu thức TikZ tương ứng."""

    def __init__(self, spec):
        self.spec = spec
        self.raw = spec.get('points', {}) or {}
        self.px = {}
        self.expr = {}
        self.hint = {}
        self.order = []  # thứ tự phụ thuộc (điểm gốc trước điểm suy ra)
        for n in self.raw:
            if not PT_RE.match(str(n)):
                raise ValueError(f'Tên điểm không hợp lệ: {n!r}')
            self.resolve(n, [])

    def resolve(self, n, stack):
        if n in self.px:
            return self.px[n]
        if n not in self.raw:
            raise ValueError(f'Điểm {n!r} chưa khai báo')
        if n in stack:
            raise ValueError('Vòng lặp định nghĩa điểm: ' + ' -> '.join(stack + [n]))
        d = self.raw[n]
        R = lambda m: np.array(self.resolve(m, stack + [n]), float)
        I = tikz_id
        if isinstance(d, (list, tuple)) and len(d) == 2 and all(isinstance(v, (int, float)) for v in d):
            p = np.array(d, float)
            e = None
        elif isinstance(d, dict):
            d = dict(d)
            if True in d:  # YAML 1.1 đọc khóa `on:` thành True
                d['on'] = d.pop(True)
            if 'along' in d:
                d['on'] = d.pop('along')
            if 'px' in d:
                self.hint[n] = np.array(d['px'], float)
            if 'mid' in d:
                a, b = d['mid']
                p = (R(a) + R(b)) / 2
                e = '($(%s)!0.5!(%s)$)' % (I(a), I(b))
            elif 'on' in d:
                a, b = d['on']
                t = float(d.get('t', 0.5))
                if 'px' in d and 't' not in d:  # chiếu điểm đo lên đoạn
                    pa, pb = R(a), R(b)
                    t = float(np.dot(np.array(d['px']) - pa, pb - pa) / np.dot(pb - pa, pb - pa))
                    t = round(t, 3)
                p = R(a) + t * (R(b) - R(a))
                e = '($(%s)!%s!(%s)$)' % (I(a), fmt(t), I(b))
            elif 'inter' in d:
                (a, b), (c, dd) = d['inter']
                p = line_inter(R(a), R(b), R(c), R(dd))
                e = '(intersection of %s--%s and %s--%s)' % (I(a), I(b), I(c), I(dd))
            elif 'sum' in d:  # D = A + C - B (hình bình hành), phần tử '-B' là trừ
                p = np.zeros(2)
                parts = []
                for term in d['sum']:
                    s = -1 if str(term).startswith('-') else 1
                    m = str(term).lstrip('+-')
                    p = p + s * R(m)
                    parts.append(('-' if s < 0 else '+') + '(%s)' % I(m))
                e = '($' + ''.join(parts).lstrip('+') + '$)'
            elif 'centroid' in d:
                ms = d['centroid']
                p = sum(R(m) for m in ms) / len(ms)
                if len(ms) == 3:
                    e = '($(%s)!2/3!($(%s)!0.5!(%s)$)$)' % (I(ms[0]), I(ms[1]), I(ms[2]))
                else:
                    e = None
            elif 'foot' in d:  # chân đường vuông góc từ P xuống AB
                P, (a, b) = d['foot']
                pa, pb, pp = R(a), R(b), R(P)
                t = np.dot(pp - pa, pb - pa) / np.dot(pb - pa, pb - pa)
                p = pa + t * (pb - pa)
                e = '($(%s)!(%s)!(%s)$)' % (I(a), I(P), I(b))
            elif 'elip' in d:   # [31d] điểm trên elip E (đường tròn nằm ngang nhìn nghiêng): góc đo như tay.tren_elip (y xuống)
                E = (self.spec.get('ellipses') or {}).get(d['elip'])
                if E is None:
                    raise ValueError(f'Điểm {n}: elip {d["elip"]!r} chưa khai báo trong ellipses')
                c = R(E['c']); rx, ry = float(E['rx']), float(E['ry'])
                if 'deg' in d:
                    deg = float(d['deg'])
                elif 'px' in d:   # góc suy từ vị trí đo, điểm được đặt ĐÚNG trên elip
                    q = np.array(d['px'], float) - c
                    deg = round(math.degrees(math.atan2(q[1] / ry, q[0] / rx)) % 360, 1)
                else:
                    raise ValueError(f'Điểm {n}: cần deg hoặc px')
                p = c + np.array([rx * math.cos(math.radians(deg)), ry * math.sin(math.radians(deg))])
                self.deg = getattr(self, 'deg', {}); self.deg[n] = deg
                e = None
            elif 'offset' in d:   # [31d] P = Q + (dx, dy) pixel — vd. đáy đĩa ngay dưới tâm: {offset: [G, [0, 28.5]]}
                q, dd = d['offset']
                p = R(q) + np.array(dd, float)
                e = None
            elif 'at' in d:
                p = np.array(d['at'], float)
                e = None
            else:
                raise ValueError(f'Định nghĩa điểm {n} không hiểu: {d}')
        else:
            raise ValueError(f'Định nghĩa điểm {n} không hiểu: {d}')
        self.px[n] = p
        self.expr[n] = e
        self.order.append(n)
        return p


def cross2(u, v):
    return float(u[0] * v[1] - u[1] * v[0])


def fmt(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    return s if s not in ('-0', '') else '0'


def line_inter(a, b, c, d):
    r, s = b - a, d - c
    den = r[0] * s[1] - r[1] * s[0]
    if abs(den) < 1e-9:
        raise ValueError('Hai đường thẳng song song, không có giao điểm')
    t = ((c - a)[0] * s[1] - (c - a)[1] * s[0]) / den
    return a + t * r


def parse_edges(lst):
    """'A-B-C' -> [(A,B),(B,C)]; dict {path:[...], ...} giữ thuộc tính."""
    out = []
    for item in lst or []:
        if isinstance(item, str):
            names = [x.strip() for x in item.split('-') if x.strip()]
            for a, b in zip(names, names[1:]):
                out.append({'a': a, 'b': b})
        elif isinstance(item, dict):
            names = item.get('path') or [item['from'], item['to']]
            if isinstance(names, str):
                names = [x.strip() for x in names.split('-')]
            for a, b in zip(names, names[1:]):
                e = dict(item)
                e.pop('path', None)
                e['a'], e['b'] = a, b
                out.append(e)
        else:
            raise ValueError(f'Cạnh không hiểu: {item}')
    return out


def parse_vectors(lst):
    out = []
    for item in lst or []:
        if isinstance(item, str):
            a, b = [x.strip() for x in item.split('->')]
            out.append({'from': a, 'to': b})
        else:
            out.append(dict(item))
    return out


# ----------------------------------------------------------------------------- sinh TikZ

LIBS = r'\usetikzlibrary{calc,arrows.meta}'
ANCHORS = {0: 'west', 45: 'south west', 90: 'south', 135: 'south east', 180: 'east',
           225: 'north east', 270: 'north', 315: 'north west'}



def parse_ellipses(d, geo, fid):
    """[31d] ellipses: {E: {c: G, rx, ry, front: solid|dashed|none, back: solid|dashed|none, depth: px,
    fill: <màu mặt trên>, fill_side: <màu thành>, style: <bề dày>}} — đường tròn nằm ngang nhìn nghiêng (đáy trụ, nón, đĩa).
    Nửa trước = góc 0..180 (y xuống, phía dưới tâm), nửa sau = 180..360. depth > 0: khối dày (đĩa/hộp tròn) —
    thêm hai cạnh đứng ở 0°/180° và nửa trước của elip đáy dời xuống depth px."""
    out = {}
    for k, e in (d or {}).items():
        e = dict(e)
        if e.get('c') not in geo.px:
            raise ValueError(f'{fid}: elip {k}: tâm {e.get("c")!r} chưa khai báo trong points')
        e['rx'], e['ry'] = float(e['rx']), float(e['ry'])
        e.setdefault('front', 'solid'); e.setdefault('back', 'solid'); e['depth'] = float(e.get('depth', 0) or 0)
        out[k] = e
    return out


def ell_pts(c, rx, ry, d0, d1, dz=0.0, n=72):
    """điểm pixel trên elip từ góc d0 đến d1 (độ, y xuống), dời xuống dz px."""
    ks = np.linspace(math.radians(d0), math.radians(d1), max(2, int(n * abs(d1 - d0) / 360) + 2))
    return [np.array([c[0] + rx * math.cos(k), c[1] + ry * math.sin(k) + dz]) for k in ks]


def ell_strokes(F):
    """[(danh sách điểm, kiểu nét)] của mọi elip — dùng chung cho py_render và check."""
    out = []
    lw = F.spec.get('line_width', 'semithick')
    for k, e in F.ellipses.items():
        c = F.geo.px[e['c']]; st = e.get('style', lw)
        for part, d0, d1 in (('front', 0, 180), ('back', 180, 360)):
            if e[part] != 'none':
                out.append((ell_pts(c, e['rx'], e['ry'], d0, d1), st + (',dashed' if e[part] == 'dashed' else '')))
        if e['depth']:
            dz = e['depth']
            out.append((ell_pts(c, e['rx'], e['ry'], 0, 180, dz), st))
            for s in (1, -1):
                out.append(([c + np.array([s * e['rx'], 0]), c + np.array([s * e['rx'], dz])], st))
    return out


class Fig:
    def __init__(self, fid, spec, image_dir):
        self.fid = fid
        self.spec = spec
        img = spec.get('image', f'{fid}.png')
        self.image = (Path(image_dir) / img).resolve()
        if not self.image.is_file():
            raise FileNotFoundError(f'{fid}: không thấy ảnh {self.image}')
        self.rgb = load_rgb(self.image)
        self.H, self.W = self.rgb.shape[:2]
        self.geo = Geo(spec)
        self.solid = parse_edges(spec.get('solid'))
        self.dashed = parse_edges(spec.get('dashed'))
        for e in self.dashed:
            e['style'] = 'dashed'
        self.vectors = parse_vectors(spec.get('vectors'))
        for e in self.solid + self.dashed:
            for k in ('a', 'b'):
                if e[k] not in self.geo.px:
                    raise ValueError(f'{fid}: cạnh {e["a"]}-{e["b"]} dùng điểm chưa khai báo {e[k]!r}')
        for v in self.vectors:
            for k in ('from', 'to'):
                if v[k] not in self.geo.px:
                    raise ValueError(f'{fid}: vectơ dùng điểm chưa khai báo {v[k]!r}')
        self.ellipses = parse_ellipses(spec.get('ellipses'), self.geo, fid)
        width_cm = float(spec.get('width_cm', 5.0))
        crop = self.content_box()
        self.crop = crop
        self.s = width_cm / max(1, crop[2] - crop[0])  # cm / px

    # vùng có nội dung (dùng để đặt tỉ lệ)
    def content_box(self):
        if 'crop' in self.spec:
            return [float(v) for v in self.spec['crop']]
        ps = list(self.geo.px.values())
        for e in getattr(self, 'ellipses', {}).values():
            c = self.geo.px[e['c']]
            ps += [c + np.array([-e['rx'], -e['ry']]), c + np.array([e['rx'], e['ry'] + e['depth']])]
        ps = np.array(ps)
        x0, y0 = ps.min(0)
        x1, y1 = ps.max(0)
        return [x0, y0, x1, y1]

    def cm(self, p):
        """pixel -> cm, gốc (0,0) ở góc dưới-trái vùng nội dung."""
        p = np.asarray(p, float)
        return (p[0] - self.crop[0]) * self.s, (self.crop[3] - p[1]) * self.s

    def cstr(self, p):
        x, y = self.cm(p)
        return '(%s,%s)' % (fmt(x), fmt(y))

    def ref(self, n):
        return '(%s)' % tikz_id(n)

    def pt(self, v):
        """tham chiếu điểm: tên điểm hoặc [x,y] pixel."""
        if isinstance(v, str):
            return self.ref(v), self.geo.px[v]
        return self.cstr(v), np.array(v, float)

    def incident_dirs(self, n):
        dirs = []
        P = self.geo.px[n]
        for e in self.solid + self.dashed + [{'a': v['from'], 'b': v['to']} for v in self.vectors]:
            for a, b in ((e['a'], e['b']), (e['b'], e['a'])):
                if a == n:
                    d = self.geo.px[b] - P
                    dirs.append(math.degrees(math.atan2(-d[1], d[0])) % 360)
                elif b != n:
                    # điểm nằm giữa cạnh
                    pa, pb = self.geo.px[a], self.geo.px[b]
                    L = np.linalg.norm(pb - pa)
                    if L > 0:
                        t = np.dot(P - pa, pb - pa) / L ** 2
                        if 0.02 < t < 0.98 and abs(cross2(pb - pa, P - pa)) / L < 2:
                            d = pb - pa
                            dirs.append(math.degrees(math.atan2(-d[1], d[0])) % 360)
        return dirs

    def auto_dir(self, n):
        dirs = self.incident_dirs(n)
        if not dirs:
            return 45
        best, bestv = 45, -1
        for cand in range(0, 360, 15):
            m = min(min(abs(cand - d) % 360, 360 - abs(cand - d) % 360) for d in dirs)
            # ưu tiên hướng ra ngoài hình
            c = np.array(list(self.geo.px.values())).mean(0)
            out = self.geo.px[n] - c
            outang = math.degrees(math.atan2(-out[1], out[0])) % 360
            bonus = 10 * math.cos(math.radians(cand - outang))
            if m + bonus > bestv:
                best, bestv = cand, m + bonus
        return best

    def tikz(self, mode='final'):
        """mode: final (đầy đủ) | strokes (chỉ nét, để chồng hình) — cùng khung pixel khi check."""
        sp = self.spec
        lw = sp.get('line_width', 'semithick')
        L = []
        opts = 'line cap=round,line join=round,>={Latex[length=%s]}' % sp.get('arrow_len', '2.2mm')
        if sp.get('font'):
            opts += ',font=' + sp['font']
        L.append(r'\begin{tikzpicture}[%s]' % opts)
        if mode == 'strokes':
            x0, y0 = self.cm([0, 0])
            x1, y1 = self.cm([self.W, self.H])
            L.append(r'\useasboundingbox (%s,%s) rectangle (%s,%s);' % (fmt(x0), fmt(y1), fmt(x1), fmt(y0)))
        # điểm: gốc trước, suy ra sau theo thứ tự khai báo
        for n in self.geo.order:
            e = self.geo.expr[n]
            if e is None:
                L.append(r'\coordinate (%s) at %s;' % (tikz_id(n), self.cstr(self.geo.px[n])))
            else:
                L.append(r'\coordinate (%s) at %s; %% %s' % (tikz_id(n), e, n))
        # nét
        def seg_cmd(e, style):
            a, b = self.ref(e['a']), self.ref(e['b'])
            parts = e.get('parts')  # [[t0,t1,'dashed'|'solid'|'none'], ...]
            if not parts:
                return [r'\draw[%s] %s--%s;' % (style, a, b)]
            out = []
            for t0, t1, st in parts:
                if st == 'none':
                    continue
                s2 = lw + (',dashed' if st == 'dashed' else '')
                out.append(r'\draw[%s] ($%s!%s!%s$)--($%s!%s!%s$);' % (s2, a, fmt(t0), b, a, fmt(t1), b))
            return out
        L += self.ellipse_cmds(mode, lw)
        for e in self.dashed:
            L += seg_cmd(e, lw + ',dashed')
        for e in self.solid:
            L += seg_cmd(e, lw)
        for ln in sp.get('lines', []) or []:
            (a, _), (b, _) = self.pt(ln['from']), self.pt(ln['to'])
            L.append(r'\draw[%s] %s--%s;' % (ln.get('style', lw), a, b))
        for v in self.vectors:
            a, b = self.ref(v['from']), self.ref(v['to'])
            t0, t1 = v.get('t0', 0), v.get('t1', 1)
            st = v.get('style', lw)
            if v.get('dashed'):
                st += ',dashed'
            if t0 or t1 != 1:
                src = '($%s!%s!%s$)' % (a, fmt(t0), b)
                dst = '($%s!%s!%s$)' % (a, fmt(t1), b)
            else:
                src, dst = a, b
            L.append(r'\draw[->,%s] %s--%s;' % (st, src, dst))
        for ang in sp.get('angles', []) or []:
            L += self.angle_cmd(ang, mode)
        for ra in sp.get('right_angles', []) or []:
            a, o, b = ra
            size = fmt(float(sp.get('right_angle_size', 0.16)))
            O, A, B = self.ref(o), self.ref(a), self.ref(b)
            pa = '($%s!%scm!%s$)' % (O, size, A)
            pb = '($%s!%scm!%s$)' % (O, size, B)
            L.append(r'\draw[thin] %s--($%s+%s-%s$)--%s;' % (pa, pa, pb, O, pb))
        for m in sp.get('ticks', []) or []:  # ký hiệu đoạn bằng nhau
            a, b = m[0], m[1]
            k = int(m[2]) if len(m) > 2 else 1
            for i in range(k):
                off = (i - (k - 1) / 2) * 0.06
                L.append(r'\draw[thin] ($($%s!%s!%s$)!0.09cm!90:%s$)--($($%s!%s!%s$)!0.09cm!-90:%s$);'
                         % (self.ref(a), fmt(0.5 + off), self.ref(b), self.ref(b),
                            self.ref(a), fmt(0.5 + off), self.ref(b), self.ref(b)))
        if mode == 'strokes':
            L.append(r'\end{tikzpicture}')
            return '\n'.join(L) + '\n'
        # chấm
        dots = sp.get('dots', 'all')
        if dots == 'all':
            dots = [n for n in self.geo.raw]
        elif dots in (None, 'none', False):
            dots = []
        r = sp.get('dot_radius', '1.1pt')
        if dots:
            L.append(r'\foreach \p in {%s} \fill (\p) circle (%s);' % (','.join(tikz_id(n) for n in dots), r))
        # nhãn điểm
        labels = sp.get('labels', {}) or {}
        hide = set(sp.get('no_label', []) or [])
        for n in self.geo.raw:
            if n in hide:
                continue
            lab = labels.get(n, {})
            if isinstance(lab, str):
                lab = {'text': lab}
            elif isinstance(lab, list):
                lab = {'at': lab}
            text = lab.get('text', default_label(n))
            if 'at' in lab:  # vị trí nhãn đo trên ảnh gốc (tâm hộp chữ)
                L.append(r'\node at %s {%s};' % (self.cstr(lab['at']), text))
            else:
                d = lab.get('dir', self.auto_dir(n))
                if isinstance(d, str):
                    L.append(r'\node[%s] at %s {%s};' % (d, self.ref(n), text))
                else:
                    L.append(r'\node[inner sep=1.5pt,anchor=%s] at %s {%s};'
                             % (nearest_anchor(d), self.ref(n), text))
        for v in self.vectors:
            if v.get('label'):
                if 'label_at' in v:
                    L.append(r'\node at %s {%s};' % (self.cstr(v['label_at']), v['label']))
                else:
                    a, b = self.ref(v['from']), self.ref(v['to'])
                    L.append(r'\path %s--%s node[midway,%s] {%s};' % (a, b, v.get('label_pos', 'above'), v['label']))
        for t in sp.get('texts', []) or []:
            L.append(r'\node%s at %s {%s};' % ('[%s]' % t['style'] if t.get('style') else '', self.cstr(t['at']), t['text']))
        L.append(r'\end{tikzpicture}')
        return '\n'.join(L) + '\n'

    def ellipse_cmds(self, mode, lw):
        """[31d] elip (nửa trước/sau, khối dày, tô màu) — TikZ chính xác (ellipse/arc), cùng hình học với ell_strokes."""
        out = []
        for k, e in self.ellipses.items():
            C = self.ref(e['c']); X, Y = fmt(e['rx'] * self.s), fmt(e['ry'] * self.s); D = fmt(e['depth'] * self.s)
            rad = 'x radius=%scm,y radius=%scm' % (X, Y); st = e.get('style', lw)
            if mode != 'strokes':
                if e['depth'] and e.get('fill_side'):
                    out.append(r'\fill[%s] ($%s+(%s,0)$) -- ++(0,-%s) arc[start angle=0,end angle=-180,%s] -- ++(0,%s) '
                               r'arc[start angle=180,end angle=360,%s] -- cycle;' % (e['fill_side'], C, X, D, rad, D, rad))
                if e.get('fill'):
                    out.append(r'\fill[%s] %s ellipse[%s];' % (e['fill'], C, rad))
            for part, a0, a1 in (('front', 0, -180), ('back', 0, 180)):
                if e[part] != 'none':
                    out.append(r'\draw[%s] ($%s+(%s,0)$) arc[start angle=%d,end angle=%d,%s];'
                               % (st + (',dashed' if e[part] == 'dashed' else ''), C, X, a0, a1, rad))
            if e['depth']:
                out.append(r'\draw[%s] ($%s+(%s,0)$) -- ++(0,-%s) arc[start angle=0,end angle=-180,%s] -- ++(0,%s);'
                           % (st, C, X, D, rad, D))
        return out

    def angle_cmd(self, ang, mode):
        a, o, b = ang['a'], ang['o'], ang['b']
        P, A, B = self.geo.px[o], self.geo.px[a], self.geo.px[b]
        t1 = math.degrees(math.atan2(-(A - P)[1], (A - P)[0]))
        t2 = math.degrees(math.atan2(-(B - P)[1], (B - P)[0]))
        d = (t2 - t1) % 360
        if ang.get('reflex') or (d > 180 and not ang.get('ccw')):
            if d > 180:
                t1, t2 = t2, t1
                d = 360 - d
        r = float(ang['r_px']) * self.s if 'r_px' in ang else float(ang.get('r', 0.35))
        out = [r'\draw[thin] ([shift={(%s:%scm)}]%s) arc[start angle=%s,end angle=%s,radius=%scm];'
               % (fmt(t1), fmt(r), tikz_id(o), fmt(t1), fmt(t1 + d), fmt(r))]
        if mode != 'strokes' and ang.get('text'):
            if 'text_at' in ang:
                out.append(r'\node at %s {%s};' % (self.cstr(ang['text_at']), ang['text']))
            else:
                mid = t1 + d / 2
                out.append(r'\node at ([shift={(%s:%scm)}]%s) {%s};' % (fmt(mid), fmt(r + 0.3), tikz_id(o), ang['text']))
        return out


def nearest_anchor(deg):
    deg = deg % 360
    k = min(ANCHORS, key=lambda a: min(abs(a - deg), 360 - abs(a - deg)))
    return ANCHORS[k]


# ----------------------------------------------------------------------------- biên dịch

PREAMBLE = r'''\documentclass[border=%s]{standalone}
\usepackage{amsmath,amssymb}
\usepackage{tikz}
''' + LIBS + '\n'


def compile_tex(body, out_pdf, border='2pt', engine='xelatex'):
    doc = PREAMBLE % border + '\\begin{document}\n' + body + '\\end{document}\n'
    with tempfile.TemporaryDirectory(prefix='geotikz-') as td:
        td = Path(td)
        (td / 'f.tex').write_text(doc, encoding='utf8')
        r = subprocess.run([engine, '-interaction=nonstopmode', '-halt-on-error', 'f.tex'], cwd=td,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        if r.returncode or not (td / 'f.pdf').exists():
            log = r.stdout.decode(errors='replace')
            err = [l for l in log.splitlines() if l.startswith('!')][:3]
            raise RuntimeError('Biên dịch TikZ lỗi: ' + ' | '.join(err) + '\n' + log[-600:])
        shutil.copy2(td / 'f.pdf', out_pdf)


def pdf_to_png(pdf, png, w=None, h=None, dpi=300):
    args = ['pdftoppm', '-png', '-singlefile', '-r', str(dpi)]
    if w and h:
        args += ['-scale-to-x', str(w), '-scale-to-y', str(h)]
    args += [str(pdf), str(png)[:-4]]
    subprocess.run(args, check=True)


# ----------------------------------------------------------------------------- spec IO

def load_spec(path):
    path = Path(path)
    data = yaml.safe_load(path.read_text(encoding='utf8'))
    if not isinstance(data, dict) or 'figures' not in data:
        raise ValueError('Spec phải có khóa figures:')
    img_dir = Path(data.get('image_dir', '.'))
    if not img_dir.is_absolute():
        img_dir = (path.parent / img_dir).resolve()
    return data, img_dir


def select(data, figs):
    ids = list(data['figures'])
    if figs:
        want = figs.split(',')
        bad = [f for f in want if f not in ids]
        if bad:
            raise ValueError('Không có trong spec: ' + ','.join(bad))
        ids = want
    return ids


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def sha_obj(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


# ----------------------------------------------------------------------------- detect

def cmd_detect(a):
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for img in a.images:
        img = Path(img)
        fid = img.stem
        rgb = load_rgb(img)
        H, W = rgb.shape[:2]
        mask = ink_mask(rgb)
        sw = stroke_width(mask)
        stroke, text = classify_components(mask, sw, light_mask(rgb))
        dots, heads, _ = blobs(mask, sw)
        for hd in hollow_dots(rgb, mask, sw):
            if all(math.dist(hd['c'], e['c']) > 5 for e in dots):
                dots.append(hd)
        boxes = text_boxes(text, sw)
        # điểm ứng viên = chấm; nếu không có chấm -> đầu mút & giao điểm của đoạn thẳng (LSD/Hough)
        cands = [d['c'] for d in dots]
        src = 'dot'
        if len(cands) < 3:
            cands = corner_candidates(stroke, sw)
            src = 'corner'
        pts = {f'P{i + 1}': [round(c[0], 1), round(c[1], 1)] for i, c in enumerate(cands)}
        # gán hộp chữ gần nhất cho mỗi điểm
        labels = {}
        used = set()
        for n, c in sorted(pts.items(), key=lambda kv: min([math.dist(kv[1], b['c']) for b in boxes] or [1e9])):
            best = None
            for k, b in enumerate(boxes):
                if k in used:
                    continue
                d = math.dist(c, b['c'])
                if d < max(40, 0.12 * math.hypot(W, H)) and (best is None or d < best[0]):
                    best = (d, k)
            if best:
                used.add(best[1])
                labels[n] = {'at': [round(v, 1) for v in boxes[best[1]]['c']]}
        stroke_wo = stroke.copy()
        edges = infer_edges(stroke_wo, pts, sw)
        solid = [f'{x}-{y}' for (x, y), (s, c) in edges.items() if s == 'solid']
        dashed = [f'{x}-{y}' for (x, y), (s, c) in edges.items() if s == 'dashed']
        arrows = []
        for hd in heads:
            near = min(pts, key=lambda n: math.dist(pts[n], hd['c'])) if pts else None
            if near and math.dist(pts[near], hd['c']) < 14:
                arrows.append(near)
        spec = {'image': img.name, 'title': fid, 'width_cm': 5.0,
                'points': pts, 'solid': solid, 'dashed': dashed, 'labels': labels,
                'dots': 'all' if src == 'dot' else 'none'}
        draft = {'image_dir': str(img.parent.resolve()), 'figures': {fid: spec}}
        txt = ('# NHÁP do detect sinh (%s). Đổi tên P1.. theo nhãn thật trong ảnh, xóa/thêm cạnh,\n'
               '# đánh dấu vectơ/góc. Xếp ĐIỂM CHÍNH lên đầu danh sách points (suggest chỉ định nghĩa điểm sau từ điểm trước).\n'
               '# Rồi chạy: suggest -> snap -> check (xem AI_PLAYBOOK.md)\n'
               '# stroke_width=%.1fpx; ứng viên điểm lấy từ: %s; đầu mũi tên gần: %s\n'
               % (VERSION, sw, src, ','.join(sorted(set(arrows))) or '-'))
        (out / f'{fid}_draft.yaml').write_text(txt + yaml.safe_dump(draft, allow_unicode=True, sort_keys=False, width=120), encoding='utf8')
        draw_detect(rgb, pts, labels, boxes, edges, heads, out / f'{fid}_detect.png')
        print(f'{fid}: {len(pts)} điểm ({src}), {len(solid)} cạnh liền, {len(dashed)} cạnh đứt, '
              f'{len(boxes)} hộp chữ -> {out / (fid + "_draft.yaml")}')
    return 0


def corner_candidates(stroke, sw):
    """Đầu mút + giao điểm các đoạn thẳng dài (Hough xác suất), gom cụm."""
    h, w = stroke.shape
    minlen = max(12, int(0.08 * math.hypot(w, h)))
    segs = cv2.HoughLinesP(stroke * 255, 1, np.pi / 360, threshold=max(10, minlen // 2),
                           minLineLength=minlen, maxLineGap=max(4, int(4 * sw)))
    pts = []
    if segs is None:
        return pts
    segs = [s.astype(float) for s in np.asarray(segs).reshape(-1, 4)]
    for s in segs:
        pts += [s[:2], s[2:]]
    for i in range(len(segs)):
        for j in range(i + 1, len(segs)):
            a, b = segs[i][:2], segs[i][2:]
            c, d = segs[j][:2], segs[j][2:]
            u, v = b - a, d - c
            cosang = abs(np.dot(u, v)) / (np.linalg.norm(u) * np.linalg.norm(v))
            if cosang > 0.97:
                continue
            try:
                p = line_inter(a, b, c, d)
            except ValueError:
                continue
            def near(p, a, b):
                t = np.dot(p - a, b - a) / np.dot(b - a, b - a)
                return -0.08 <= t <= 1.08
            if near(p, a, b) and near(p, c, d) and 0 <= p[0] < w and 0 <= p[1] < h:
                pts.append(p)
    # gom cụm
    pts = np.array(pts)
    tol = max(6, 3 * sw)
    out = []
    used = np.zeros(len(pts), bool)
    for i in range(len(pts)):
        if used[i]:
            continue
        m = np.linalg.norm(pts - pts[i], axis=1) < tol
        used |= m
        if m.sum() >= 2:
            out.append(pts[m].mean(0).tolist())
    return out


def font(size=12):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def draw_detect(rgb, pts, labels, boxes, edges, heads, path):
    k = max(2, int(math.ceil(700 / max(rgb.shape[:2]))))
    H, W = rgb.shape[:2]
    im = Image.fromarray(rgb).resize((W * k, H * k), Image.NEAREST).convert('RGB')
    im = Image.blend(im, Image.new('RGB', im.size, 'white'), 0.45)
    d = ImageDraw.Draw(im)
    f = font(11)
    step = 10 if max(W, H) < 300 else 25
    for x in range(0, W, step):
        d.line([(x * k, 0), (x * k, H * k)], fill=(225, 225, 225) if x % (step * 5) else (180, 180, 180))
        if x % (step * 5) == 0:
            d.text((x * k + 2, 2), str(x), fill=(120, 120, 120), font=f)
    for y in range(0, H, step):
        d.line([(0, y * k), (W * k, y * k)], fill=(225, 225, 225) if y % (step * 5) else (180, 180, 180))
        if y % (step * 5) == 0:
            d.text((2, y * k + 2), str(y), fill=(120, 120, 120), font=f)
    for (a, b), (s, c) in edges.items():
        pa, pb = pts[a], pts[b]
        d.line([(pa[0] * k, pa[1] * k), (pb[0] * k, pb[1] * k)], fill=(0, 150, 0) if s == 'solid' else (230, 140, 0), width=2)
    for bx in boxes:
        x0, y0, x1, y1 = bx['box']
        d.rectangle([x0 * k - 2, y0 * k - 2, x1 * k + 2, y1 * k + 2], outline=(160, 0, 160))
    for hd in heads:
        c = hd['c']
        d.ellipse([c[0] * k - 6, c[1] * k - 6, c[0] * k + 6, c[1] * k + 6], outline=(255, 120, 0), width=2)
    for n, c in pts.items():
        d.ellipse([c[0] * k - 4, c[1] * k - 4, c[0] * k + 4, c[1] * k + 4], fill=(220, 0, 0))
        d.text((c[0] * k + 6, c[1] * k - 14), f'{n} ({c[0]:.0f},{c[1]:.0f})', fill=(200, 0, 0), font=font(12))
        if n in labels:
            l = labels[n]['at']
            d.line([(c[0] * k, c[1] * k), (l[0] * k, l[1] * k)], fill=(160, 0, 160))
    im.save(path)


# ----------------------------------------------------------------------------- build

def cmd_build(a, quiet=False):
    data, img_dir = load_spec(a.spec)
    out = Path(a.out)
    (out / 'tikz').mkdir(parents=True, exist_ok=True)
    (out / 'png').mkdir(parents=True, exist_ok=True)
    ok = 0
    for fid in select(data, a.fig):
        try:
            F = Fig(fid, data['figures'][fid], img_dir)
            t = F.tikz()
            (out / 'tikz' / f'{fid}.tex').write_text(t, encoding='utf8')
            if pick_engine(a) == 'tex':
                pdf = out / 'tikz' / f'{fid}.pdf'
                compile_tex(t, pdf)
                pdf_to_png(pdf, out / 'png' / f'{fid}.png', dpi=200)
                note = ''
            else:  # không có LaTeX: ảnh xem trước vẽ bằng Python (nhãn xấp xỉ); .tex vẫn là bản chính
                Image.fromarray(py_render(F, 'preview')).save(out / 'png' / f'{fid}.png')
                note = ' (xem trước bằng Python — chưa biên dịch LaTeX)'
            ok += 1
            if not quiet:
                print(f'{fid}: OK -> {out / "tikz" / (fid + ".tex")}{note}')
        except Exception as ex:
            print(f'{fid}: LỖI {ex}', file=sys.stderr)
    return 0 if ok == len(select(data, a.fig)) else 2


# ----------------------------------------------------------------------------- vẽ nét bằng Python (không cần LaTeX)

LW_PT = {'ultra thin': 0.1, 'very thin': 0.2, 'thin': 0.4, 'semithick': 0.6, 'thick': 0.8,
         'very thick': 1.2, 'ultra thick': 1.6}
PT_PER_CM = 28.4528


def style_info(style):
    """Từ chuỗi style TikZ -> (bề dày pt, mẫu nét đứt (on,off) pt hoặc None)."""
    st = str(style or '')
    w = 0.4
    for k in sorted(LW_PT, key=len, reverse=True):
        if re.search(r'(^|,)\s*' + re.escape(k) + r'\s*(,|$)', st):
            w = LW_PT[k]
            break
    m = re.search(r'line width\s*=\s*([\d.]+)\s*pt', st)
    if m:
        w = float(m.group(1))
    dash = None
    if 'densely dashed' in st:
        dash = (3.0, 2.0)
    elif 'loosely dashed' in st:
        dash = (3.0, 6.0)
    elif 'dashed' in st:
        dash = (3.0, 3.0)
    elif 'densely dotted' in st or 'dotted' in st:
        dash = (0.4, 2.0)
    return w, dash


class PyCanvas:
    """Vẽ trên khung pixel ảnh gốc, phóng K lần rồi thu nhỏ (khử răng cưa) — mô phỏng bản TikZ."""

    def __init__(self, W, H, s, K=4):
        self.K, self.W, self.H = K, W, H
        self.ppx = 1.0 / (s * PT_PER_CM)  # pixel trên mỗi pt
        self.cpx = 1.0 / s                # pixel trên mỗi cm
        self.img = np.full((H * K, W * K), 255, np.uint8)

    def P(self, p):
        return (int(round(p[0] * self.K)), int(round(p[1] * self.K)))

    def seg(self, a, b, style):
        w, dash = style_info(style)
        th = max(1, int(round(w * self.ppx * self.K)))
        a = np.asarray(a, float)
        b = np.asarray(b, float)
        if dash is None:
            cv2.line(self.img, self.P(a), self.P(b), 0, th, cv2.LINE_AA)
            return
        on, off = dash[0] * self.ppx, dash[1] * self.ppx
        L = float(np.linalg.norm(b - a))
        if L <= 0:
            return
        u = (b - a) / L
        t = 0.0
        while t < L:
            t1 = min(L, t + on)
            cv2.line(self.img, self.P(a + t * u), self.P(a + t1 * u), 0, th, cv2.LINE_AA)
            t = t1 + off

    def arrow_head(self, tail, tip, length_cm=0.22):
        tail = np.asarray(tail, float)
        tip = np.asarray(tip, float)
        d = tip - tail
        L = float(np.linalg.norm(d))
        if L == 0:
            return
        u = d / L
        n = np.array([-u[1], u[0]])
        hl = length_cm * self.cpx
        hw = 0.75 * hl / 2 * 1.6
        base = tip - hl * u
        pts = np.array([self.P(tip), self.P(base + hw * n), self.P(tip - 0.75 * hl * u), self.P(base - hw * n)], np.int32)
        cv2.fillPoly(self.img, [pts], 0, cv2.LINE_AA)

    def poly(self, pts, style):
        for a, b in zip(pts, pts[1:]):
            self.seg(a, b, style)

    def dot(self, p, r_pt=1.1):
        cv2.circle(self.img, self.P(p), max(1, int(round(r_pt * self.ppx * self.K))), 0, -1, cv2.LINE_AA)

    def text(self, p, txt, size_pt=10):
        """Nhãn xấp xỉ (chỉ để xem trước): bỏ lệnh LaTeX, giữ chữ."""
        t = re.sub(r'\\(overrightarrow|vec|textit|mathrm|text)\{([^{}]*)\}', r'\2', txt)
        t = t.replace('^{\\circ}', '°').replace('\\circ', '°')
        t = re.sub(r'[${}_^\\]', '', t)
        im = Image.fromarray(self.img)
        d = ImageDraw.Draw(im)
        f = font(max(8, int(round(size_pt * self.ppx * self.K * 0.9))))
        x, y = self.P(p)
        bb = d.textbbox((0, 0), t, font=f)
        d.text((x - (bb[2] - bb[0]) / 2, y - (bb[3] - bb[1]) / 2 - bb[1]), t, fill=0, font=f)
        self.img = np.array(im)

    def result(self):
        return cv2.resize(self.img, (self.W, self.H), interpolation=cv2.INTER_AREA)


def py_render(F, mode='strokes'):
    """Vẽ lại hình từ spec bằng OpenCV, cùng khung pixel ảnh gốc. mode: strokes | preview."""
    sp = F.spec
    s = F.s
    C = PyCanvas(F.W, F.H, s)
    X = F.geo.px
    lw = sp.get('line_width', 'semithick')

    def along(a, b, t):
        return X[a] + t * (X[b] - X[a])

    def draw_edge(e, style):
        parts = e.get('parts')
        if not parts:
            C.seg(X[e['a']], X[e['b']], style)
            return
        for t0, t1, st in parts:
            if st != 'none':
                C.seg(along(e['a'], e['b'], t0), along(e['a'], e['b'], t1), lw + (',dashed' if st == 'dashed' else ''))
    for pts, st in ell_strokes(F):   # [31d]
        C.poly(pts, st)
    for e in F.dashed:
        draw_edge(e, lw + ',dashed')
    for e in F.solid:
        draw_edge(e, lw)
    for ln in sp.get('lines', []) or []:
        a = X[ln['from']] if isinstance(ln['from'], str) else np.array(ln['from'], float)
        b = X[ln['to']] if isinstance(ln['to'], str) else np.array(ln['to'], float)
        C.seg(a, b, ln.get('style', lw))
    alen = sp.get('arrow_len', '2.2mm')
    m = re.match(r'([\d.]+)\s*(mm|cm|pt)', str(alen))
    alen_cm = float(m.group(1)) * {'mm': 0.1, 'cm': 1, 'pt': 1 / PT_PER_CM}[m.group(2)] if m else 0.22
    for v in F.vectors:
        t0, t1 = v.get('t0', 0), v.get('t1', 1)
        a, b = along(v['from'], v['to'], t0), along(v['from'], v['to'], t1)
        st = v.get('style', lw) + (',dashed' if v.get('dashed') else '')
        u = (b - a) / max(1e-9, np.linalg.norm(b - a))
        C.seg(a, b - 0.5 * alen_cm / s * u, st)
        C.arrow_head(a, b, alen_cm)
    for ang in sp.get('angles', []) or []:
        o = X[ang['o']]
        A, B = X[ang['a']], X[ang['b']]
        t1 = math.degrees(math.atan2(-(A - o)[1], (A - o)[0]))
        t2 = math.degrees(math.atan2(-(B - o)[1], (B - o)[0]))
        d = (t2 - t1) % 360
        if ang.get('reflex') or (d > 180 and not ang.get('ccw')):
            if d > 180:
                t1, d = t2, 360 - d
        r = float(ang['r_px']) if 'r_px' in ang else float(ang.get('r', 0.35)) / s
        pts = [o + r * np.array([math.cos(math.radians(t1 + k * d / 40)), -math.sin(math.radians(t1 + k * d / 40))]) for k in range(41)]
        C.poly(pts, 'thin')
    for ra in sp.get('right_angles', []) or []:
        a, o, b = ra
        size = float(sp.get('right_angle_size', 0.16)) / s
        ua = (X[a] - X[o]) / np.linalg.norm(X[a] - X[o])
        ub = (X[b] - X[o]) / np.linalg.norm(X[b] - X[o])
        C.poly([X[o] + size * ua, X[o] + size * (ua + ub), X[o] + size * ub], 'thin')
    for mk in sp.get('ticks', []) or []:
        a, b = mk[0], mk[1]
        k = int(mk[2]) if len(mk) > 2 else 1
        u = (X[b] - X[a]) / np.linalg.norm(X[b] - X[a])
        n = np.array([-u[1], u[0]])
        for i in range(k):
            c = along(a, b, 0.5 + (i - (k - 1) / 2) * 0.06)
            C.seg(c - 0.09 / s * n, c + 0.09 / s * n, 'thin')
    if mode == 'strokes':
        return (C.result() < 200).astype(np.uint8)
    dots = sp.get('dots', 'all')
    dots = list(F.geo.raw) if dots == 'all' else ([] if dots in (None, 'none', False) else dots)
    for n in dots:
        C.dot(X[n])
    for p, txt in label_items(F):
        C.text(p, txt)
    return C.result()


def label_items(F):
    """[(vị trí pixel, chữ LaTeX)] của mọi nhãn — dùng cho bản xem trước."""
    sp = F.spec
    out = []
    labels = sp.get('labels', {}) or {}
    hide = set(sp.get('no_label', []) or [])
    pos = label_positions(F)
    names = [n for n in F.geo.raw if n not in hide]
    for n, p in zip(names, pos):
        lab = labels.get(n, {})
        txt = lab if isinstance(lab, str) else (lab.get('text') if isinstance(lab, dict) else None)
        out.append((p, txt or default_label(n)))
    rest = pos[len(names):]
    extra = [v['label'] for v in F.vectors if v.get('label')] + [t['text'] for t in sp.get('texts', []) or []] + \
            [g['text'] for g in sp.get('angles', []) or [] if g.get('text')]
    out += list(zip(rest, extra))
    return out


def have_tex():
    return bool(shutil.which('xelatex') and shutil.which('pdftoppm')) and not os.environ.get('GEO_TIKZ_NO_TEX')


def pick_engine(a):
    e = getattr(a, 'engine', 'auto') or 'auto'
    if e == 'auto':
        return 'tex' if have_tex() else 'py'
    if e == 'tex' and not have_tex():
        raise RuntimeError('Không có XeLaTeX/pdftoppm — dùng --engine py')
    return e


# ----------------------------------------------------------------------------- check

def render_strokes(F, workdir, engine='tex'):
    if engine == 'py':
        return py_render(F, 'strokes')
    t = F.tikz('strokes')
    pdf = Path(workdir) / f'{F.fid}_strokes.pdf'
    compile_tex(t, pdf, border='0pt')
    png = Path(workdir) / f'{F.fid}_strokes.png'
    pdf_to_png(pdf, png, F.W, F.H)
    r = load_rgb(png)
    if r.shape[:2] != (F.H, F.W):
        r = cv2.resize(r, (F.W, F.H), interpolation=cv2.INTER_AREA)
    return (cv2.cvtColor(r, cv2.COLOR_RGB2GRAY) < 200).astype(np.uint8)


def clusters(pix, group, minlen):
    """Gom pixel lỗi (trên khung xương) thành cụm; group = bán kính gom (đủ nối các gạch của nét đứt).
    len = số pixel xương lỗi thực trong cụm (không tính phần nở)."""
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * group + 1, 2 * group + 1))
    g = cv2.dilate(pix.astype(np.uint8), k)
    n, lab, st, cen = components(g)
    out = []
    for i in range(1, n):
        ln = int(pix[lab == i].sum())
        if ln >= minlen:
            ys, xs = np.nonzero((lab == i) & (pix > 0))
            out.append({'box': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], 'len': ln})
    return sorted(out, key=lambda c: -c['len'])


def check_fig(F, workdir, engine='tex'):
    sp = F.spec
    mask = ink_mask(F.rgb)
    sw = stroke_width(mask)
    stroke, text = classify_components(mask, sw, light_mask(F.rgb))
    dots, heads, opened = blobs(mask, sw)
    boxes = text_boxes(text, sw)
    diag = math.hypot(F.W, F.H)
    tol = max(3.0, 1.5 * sw + 1.0, 0.006 * diag)
    # bỏ chấm/đầu mũi tên khỏi so sánh (khác cỡ giữa hai bản)
    blobmask = cv2.dilate(opened, np.ones((5, 5), np.uint8))
    ignore = blobmask.copy()
    rads = [d['r'] for d in dots + hollow_dots(F.rgb, mask, sw)]
    rdot = int(round(max(5, 3 * sw, (max(rads) + 2.5) if rads else 0)))
    for P in F.geo.px.values():  # chấm điểm (đặc/rỗng) khác cỡ giữa hai bản -> không so
        cv2.circle(ignore, (int(round(P[0])), int(round(P[1]))), rdot, 1, -1)
    for z in sp.get('ignore', []) or []:  # vùng bỏ qua: [x0,y0,x1,y1] (watermark, chữ chồng nét)
        x0, y0, x1, y1 = map(int, z)
        ignore[y0:y1, x0:x1] = 1
    src = stroke & (1 - ignore)
    red = render_strokes(F, workdir, engine)
    red_s = red & (1 - ignore)
    src_sk = skeleton(src) & (1 - ignore)
    red_sk = skeleton(red_s)
    d_red = cv2.distanceTransform((1 - red).astype(np.uint8), cv2.DIST_L2, 3)
    d_src = cv2.distanceTransform((1 - light_mask(F.rgb)).astype(np.uint8), cv2.DIST_L2, 3)
    lab_pos = label_positions(F)
    near_lab = np.zeros_like(mask)
    rl = int(max(7, 0.03 * diag))
    for p in lab_pos:  # mảnh chữ còn sót quanh nhãn không tính là nét thiếu
        cv2.circle(near_lab, (int(p[0]), int(p[1])), rl, 1, -1)
    for t in sp.get('texts', []) or []:  # chú thích dài (Hình 12...)
        n = len(re.sub(r'\\[a-zA-Z]+|[{}$]', '', t['text']))
        hw = int(max(rl, 0.6 * n * rl))
        x, y = int(t['at'][0]), int(t['at'][1])
        cv2.rectangle(near_lab, (x - hw, y - rl), (x + hw, y + rl), 1, -1)
    miss = (src_sk > 0) & (d_red > tol) & (near_lab == 0)
    extra = (red_sk > 0) & (d_src > tol)
    miss_frac = float(miss.sum()) / max(1, src_sk.sum())
    # độ lệch trung bình: đường tâm nét TikZ -> đường tâm nét gốc (chỉ trên phần đã khớp)
    d_sk = cv2.distanceTransform((1 - skeleton(src)).astype(np.uint8), cv2.DIST_L2, 5)
    on = (red_sk > 0) & (d_sk <= tol)
    mean_dev = float(d_sk[on].mean()) if on.any() else 0.0
    extra_frac = float(extra.sum()) / max(1, red_sk.sum())
    group = int(max(5, 5 * sw))
    warn_len = max(6, int(0.012 * diag))
    err_len = max(14, int(0.04 * diag))
    miss_cl = clusters(miss, group, warn_len)
    extra_cl = clusters(extra, group, warn_len)
    issues = []
    for c in miss_cl[:8]:
        issues.append(('LỖI' if c['len'] >= err_len else 'CẢNH BÁO', 'NET_THIEU',
                       'ảnh gốc có nét chưa vẽ (~%dpx) tại vùng %s' % (c['len'], c['box'])))
    for c in extra_cl[:8]:
        issues.append(('LỖI' if c['len'] >= err_len else 'CẢNH BÁO', 'NET_THUA',
                       'TikZ có nét không thấy trong ảnh gốc (~%dpx) tại vùng %s' % (c['len'], c['box'])))
    # kiểu nét từng cạnh: đo trên mực nhạt (nét mảnh khử răng cưa không bị đứt giả),
    # mảnh "chữ" nằm trên nét TikZ (chỗ giao nét) được tính là nét
    lm_all = light_mask(F.rgb)
    text_l = cv2.dilate(text, np.ones((3, 3), np.uint8))
    edge_ink = ((lm_all > 0) & ((text_l == 0) | (d_red <= tol))).astype(np.uint8)
    allsegs = [(F.geo.px[e['a']], F.geo.px[e['b']]) for e in F.solid + F.dashed] + \
              [(F.geo.px[v['from']], F.geo.px[v['to']]) for v in F.vectors]
    def others(a, b):
        A, B = F.geo.px[a], F.geo.px[b]
        return [sg for sg in allsegs if not (np.allclose(sg[0], A) and np.allclose(sg[1], B))]
    dark_ink = (mask > 0).astype(np.uint8)
    def in_fill(A, B):
        """[31d] hai bên cạnh AB (cách 3 nét) vẫn là mực nhạt -> cạnh nằm trong vùng tô màu."""
        A, B = np.asarray(A, float), np.asarray(B, float); L = np.linalg.norm(B - A)
        if L < 1: return False
        u = (B - A) / L; nrm = np.array([-u[1], u[0]]); off = max(4.0, 3 * sw); n_in = n_all = 0
        for k in np.linspace(0.2, 0.8, 13):
            for s in (1, -1):
                q = A + k * (B - A) + s * off * nrm; x, y = int(round(q[0])), int(round(q[1]))
                if 0 <= x < F.W and 0 <= y < F.H:
                    n_all += 1; n_in += bool(lm_all[y, x])
        return n_all > 0 and n_in / n_all > 0.8
    edge_rep = []
    skip = {s.replace('-', '') for s in (sp.get('skip_edge_check') or [])}   # [25q] cạnh miễn kiểm kiểu nét (ghi lý do ở `note`)
    for e in F.solid + F.dashed:
        if e.get('parts'):
            continue
        if f"{e['a']}{e['b']}" in skip or f"{e['b']}{e['a']}" in skip:
            edge_rep.append((e['a'], e['b'], e.get('style', 'solid'), 'miễn kiểm', None))
            continue
        hit, _ = sample_segment(edge_ink, F.geo.px[e['a']], F.geo.px[e['b']], sw, slack=1.5, others=others(e['a'], e['b']))
        full, _ = sample_segment(edge_ink, F.geo.px[e['a']], F.geo.px[e['b']], sw)
        style, cov = classify_pattern(hit, sw)
        if style == 'solid' and in_fill(F.geo.px[e['a']], F.geo.px[e['b']]):   # [31d] cạnh nằm trong vùng tô màu: đọc kiểu nét trên mực ĐẬM
            hd, _ = sample_segment(dark_ink, F.geo.px[e['a']], F.geo.px[e['b']], sw, slack=1.5, others=others(e['a'], e['b']))
            if len(hd) >= max(12, 0.5 * len(full)):
                style, cov = classify_pattern(hd, sw)
        want = e.get('style', 'solid')
        if len(hit) < max(12, 0.5 * len(full)):  # cạnh gần như trùng/sát cạnh khác: không đủ mẫu để phán
            edge_rep.append((e['a'], e['b'], want, 'không đo được', cov))
            continue
        edge_rep.append((e['a'], e['b'], want, style, cov))
        if style is None and cov < 0.25:
            issues.append(('LỖI', 'CANH_KHONG_CO', f'{e["a"]}{e["b"]}: ảnh gốc gần như không có nét (phủ {cov:.0%})'))
        elif style and style != want:
            issues.append(('LỖI', 'SAI_KIEU_NET', f'{e["a"]}{e["b"]}: spec={want}, ảnh gốc={style} (phủ {cov:.0%})'))
    # [31d] cạnh lệch cục bộ: đo khoảng cách tới nét ĐẬM gốc theo từng phần ba cạnh (bắt đầu mút lệch vài px,
    # vd. nét đứt tâm–C xiên vì C đặt cao hơn tâm) — chồng hình tổng thể không thấy lỗi này
    d_dk = cv2.distanceTransform((1 - dark_ink).astype(np.uint8), cv2.DIST_L2, 3)
    lim = max(1.6, 0.8 * sw)
    for e in F.solid + F.dashed:
        if e.get('parts') or f"{e['a']}{e['b']}" in skip or f"{e['b']}{e['a']}" in skip:
            continue
        A, B = F.geo.px[e['a']], F.geo.px[e['b']]
        if np.linalg.norm(B - A) < 20:
            continue
        u = (B - A) / np.linalg.norm(B - A); nrm = np.array([-u[1], u[0]]); R6 = int(max(6, 3 * sw))
        worst = 0.0
        for k0 in (0.05, 0.37, 0.69):
            offs = []
            for k in np.linspace(k0, k0 + 0.26, 14):
                q = A + k * (B - A); x, y = int(round(q[0])), int(round(q[1]))
                if not (0 <= x < F.W and 0 <= y < F.H) or ignore[y, x] or near_lab[y, x]:
                    continue
                prof = []   # mặt cắt theo pháp tuyến, bước 0,5 px
                for s in np.arange(-R6, R6 + 0.01, 0.5):
                    z = q + s * nrm; zx, zy = int(round(z[0])), int(round(z[1]))
                    on_ = 0 <= zx < F.W and 0 <= zy < F.H and dark_ink[zy, zx]
                    prof.append((s, (255.0 - float(F.rgb[zy, zx].mean())) if on_ else 0.0))
                runs_, cur = [], []
                for s, w in prof:   # các vệt nét liền nhau; lấy vệt GẦN cạnh nhất (hai nét sát nhau không kéo lệch tâm)
                    if w > 0: cur.append((s, w))
                    elif cur: runs_.append(cur); cur = []
                if cur: runs_.append(cur)
                if runs_:
                    cs = [sum(s * w for s, w in r) / sum(w for _, w in r) for r in runs_]
                    offs.append(min(cs, key=abs))
            if len(offs) >= 4:
                worst = max(worst, abs(float(np.median(offs))))
        def _nan(n):   # điểm NẮN theo quan hệ (hbh, giao, trung điểm...) có px đo: lệch là chủ ý, DIEM_LECH đã báo
            r = F.geo.raw.get(n)
            return isinstance(r, dict) and not ({'elip', 'offset'} & set(map(str, r))) and (n in F.geo.hint or F.geo.expr.get(n))
        if worst > lim and (_nan(e['a']) or _nan(e['b'])):
            issues.append(('CẢNH BÁO', 'CANH_LECH', f'{e["a"]}{e["b"]}: một đoạn cạnh lệch {worst:.1f}px khỏi nét gốc (điểm nắn theo quan hệ — kiểm lại quan hệ)'))
        elif worst > lim:
            issues.append(('LỖI', 'CANH_LECH', f'{e["a"]}{e["b"]}: một đoạn cạnh lệch {worst:.1f}px khỏi nét gốc (ngưỡng {lim:.1f}) — đầu mút đặt sai'))
    for v in F.vectors:
        hit, _ = sample_segment(edge_ink, F.geo.px[v['from']], F.geo.px[v['to']], sw, slack=1.5, others=others(v['from'], v['to']))
        style, cov = classify_pattern(hit, sw)
        if cov < 0.5 and not v.get('t0') and v.get('t1', 1) == 1:
            issues.append(('CẢNH BÁO', 'VECTO_YEU', f'{v["from"]}->{v["to"]}: ảnh gốc phủ {cov:.0%}'))
        tip = F.geo.px[v['to']] if v.get('t1', 1) == 1 else F.geo.px[v['from']] + v['t1'] * (F.geo.px[v['to']] - F.geo.px[v['from']])
        if heads and min(math.dist(tip, h['c']) for h in heads) > max(14, 0.05 * diag):
            issues.append(('CẢNH BÁO', 'MUI_TEN', f'{v["from"]}->{v["to"]}: không thấy đầu mũi tên gần mút {tip.round(0).tolist()}'))
    # [31d] elip: mỗi cung/cạnh của elip phải nằm trên nét ảnh gốc
    d_ink = cv2.distanceTransform((1 - dark_ink).astype(np.uint8), cv2.DIST_L2, 3)
    for k, e in F.ellipses.items():
        c = F.geo.px[e['c']]
        parts = [('nửa trước', ell_pts(c, e['rx'], e['ry'], 0, 180), e['front']), ('nửa sau', ell_pts(c, e['rx'], e['ry'], 180, 360), e['back'])]
        if e['depth']:
            parts.append(('đáy (nửa trước)', ell_pts(c, e['rx'], e['ry'], 0, 180, e['depth']), 'solid'))
        for nm, pts, kind in parts:
            if kind == 'none':
                continue
            vals = [d_ink[int(round(q[1])), int(round(q[0]))] for q in pts if 0 <= q[0] < F.W and 0 <= q[1] < F.H]
            near = [v <= max(1.5, 0.8 * sw) for v in vals]
            cov = float(np.mean(near)) if near else 0.0
            need = 0.35 if kind == 'dashed' else 0.75
            if cov < need:
                issues.append(('LỖI', 'ELIP_LECH', f'elip {k} {nm}: chỉ {cov:.0%} nằm trên nét ảnh gốc (cần ≥ {need:.0%}) — đo lại tâm/rx/ry/depth'))
            edge_rep.append((k, nm, kind, 'elip', round(cov, 2)))
    # điểm suy ra (trung điểm, giao điểm...) so với vị trí đo trên ảnh
    for n, hpx in F.geo.hint.items():
        dev = float(np.linalg.norm(F.geo.px[n] - hpx))
        if dev > max(4, 0.02 * diag):
            issues.append(('CẢNH BÁO', 'DIEM_LECH', f'{n}: định nghĩa toán học lệch {dev:.1f}px so với ảnh — kiểm tra lại quan hệ'))
    # nhãn: mỗi hộp chữ trong ảnh gốc phải có nhãn TikZ gần đó
    ign = sp.get('ignore', []) or []
    for b in boxes:
        c = b['c']
        if any(z[0] <= c[0] <= z[2] and z[1] <= c[1] <= z[3] for z in ign):
            continue
        x0, y0, x1, y1 = b['box']
        tb = text[y0:y1 + 1, x0:x1 + 1] > 0
        if tb.sum() and (d_red[y0:y1 + 1, x0:x1 + 1][tb] <= tol).mean() > 0.6:
            continue  # thực ra là chỗ giao các nét (đã vẽ), không phải chữ
        if not lab_pos or min(math.dist(c, p) for p in lab_pos) > max(18, 0.06 * diag):
            issues.append(('CẢNH BÁO', 'NHAN_THIEU', f'ảnh gốc có chữ tại {[round(v) for v in c]} chưa có nhãn tương ứng'))
    dev_thr = max(1.0, 0.6 * sw)
    if mean_dev > dev_thr:
        issues.append(('CẢNH BÁO', 'LECH_TB', f'nét TikZ lệch trung bình {mean_dev:.2f}px so với tâm nét gốc (ngưỡng {dev_thr:.2f}) '
                                              f'— tọa độ đọc chưa chuẩn, chạy: geo_tikz.py snap SPEC --fig {F.fid} --apply ...'))
    nerr = sum(1 for i in issues if i[0] == 'LỖI')
    status = 'ĐẠT' if nerr == 0 and miss_frac < 0.03 and extra_frac < 0.03 and mean_dev <= dev_thr \
        else ('XEM LẠI' if nerr == 0 else 'CHƯA ĐẠT')
    # overlay
    ov = np.full((F.H, F.W, 3), 255, np.uint8)
    lm = light_mask(F.rgb)
    ov[lm > 0] = (255, 170, 170)
    ov[red > 0] = (90, 120, 255)
    ov[(lm > 0) & (red > 0)] = (40, 40, 40)
    big = Image.fromarray(ov)
    kz = max(1, int(math.ceil(500 / max(F.W, F.H))))
    big = big.resize((F.W * kz, F.H * kz), Image.NEAREST)
    d = ImageDraw.Draw(big)
    for c in miss_cl[:8]:
        x0, y0, x1, y1 = c['box']
        d.rectangle([x0 * kz - 3, y0 * kz - 3, x1 * kz + 3, y1 * kz + 3], outline=(230, 0, 0), width=3)
    for c in extra_cl[:8]:
        x0, y0, x1, y1 = c['box']
        d.rectangle([x0 * kz - 3, y0 * kz - 3, x1 * kz + 3, y1 * kz + 3], outline=(255, 140, 0), width=3)
    for p in lab_pos:
        d.ellipse([p[0] * kz - 3, p[1] * kz - 3, p[0] * kz + 3, p[1] * kz + 3], outline=(0, 140, 0), width=2)
    return {'fig': F.fid, 'status': status, 'mean_dev_px': round(mean_dev, 2), 'missing_pct': round(100 * miss_frac, 1),
            'extra_pct': round(100 * extra_frac, 1), 'tol_px': round(tol, 1), 'stroke_px': round(sw, 1),
            'issues': [{'level': l, 'code': c, 'msg': m} for l, c, m in issues],
            'edges': [{'edge': f'{a}{b}', 'spec': w, 'source': s, 'coverage': (round(c, 2) if c is not None else None)} for a, b, w, s, c in edge_rep]}, big


def label_positions(F):
    """Vị trí (pixel) của mọi nhãn sẽ in — để đối chiếu với hộp chữ trong ảnh."""
    sp = F.spec
    out = []
    labels = sp.get('labels', {}) or {}
    hide = set(sp.get('no_label', []) or [])
    for n in F.geo.raw:
        if n in hide:
            continue
        lab = labels.get(n, {})
        if isinstance(lab, list):
            out.append(lab)
        elif isinstance(lab, dict) and 'at' in lab:
            out.append(lab['at'])
        else:
            d = lab.get('dir', F.auto_dir(n)) if isinstance(lab, dict) else F.auto_dir(n)
            if isinstance(d, str):
                d = {'above': 90, 'below': 270, 'left': 180, 'right': 0, 'above left': 135, 'above right': 45,
                     'below left': 225, 'below right': 315}.get(d.split(',')[0].strip(), 45)
            r = 0.3 / F.s
            P = F.geo.px[n]
            out.append([P[0] + r * math.cos(math.radians(d)), P[1] - r * math.sin(math.radians(d))])
    for v in F.vectors:
        if v.get('label'):
            if 'label_at' in v:
                out.append(v['label_at'])
            else:
                out.append(((F.geo.px[v['from']] + F.geo.px[v['to']]) / 2).tolist())
    for t in sp.get('texts', []) or []:
        out.append(t['at'])
    for g in sp.get('angles', []) or []:
        if g.get('text'):
            out.append(g.get('text_at', F.geo.px[g['o']].tolist()))
    return out


def cmd_check(a, quiet=False):
    data, img_dir = load_spec(a.spec)
    out = Path(a.out)
    (out / 'overlay').mkdir(parents=True, exist_ok=True)
    res = []
    engine = pick_engine(a)
    if not quiet:
        print(f'[engine: {engine}]' + ('' if engine == 'tex' else ' — vẽ nét bằng Python, không cần LaTeX'))
    with tempfile.TemporaryDirectory(prefix='geotikz-chk-') as td:
        for fid in select(data, a.fig):
            try:
                F = Fig(fid, data['figures'][fid], img_dir)
                r, ov = check_fig(F, td, engine)
                r['engine'] = engine
                ov.save(out / 'overlay' / f'{fid}_overlay.png')
            except Exception as ex:
                r = {'fig': fid, 'status': 'LỖI CHẠY', 'missing_pct': None, 'extra_pct': None,
                     'issues': [{'level': 'LỖI', 'code': 'EXCEPTION', 'msg': str(ex)[:400]}], 'edges': []}
            res.append(r)
            if not quiet:
                print(f"{fid}: {r['status']}  lệch {r.get('mean_dev_px')}px  thiếu {r['missing_pct']}%  thừa {r['extra_pct']}%  "
                      f"({sum(i['level'] == 'LỖI' for i in r['issues'])} lỗi, "
                      f"{sum(i['level'] == 'CẢNH BÁO' for i in r['issues'])} cảnh báo)")
    prev = {}
    if (out / 'check.json').exists():
        try:
            prev = {r['fig']: r for r in json.loads((out / 'check.json').read_text())['results']}
        except Exception:
            prev = {}
    for r in res:
        prev[r['fig']] = r
    allr = [prev[k] for k in sorted(prev)]
    (out / 'check.json').write_text(json.dumps({'version': VERSION, 'results': allr}, ensure_ascii=False, indent=1), encoding='utf8')
    write_report(allr, out / 'CHECK_REPORT.md')
    return 0 if all(r['status'] == 'ĐẠT' for r in res) else 3


def write_report(res, path):
    L = ['# CHECK_REPORT — geo_tikz', '',
         'Máy so sánh nét TikZ (render cùng khung pixel) với ảnh gốc. **ĐẠT** = không lỗi, nét thiếu và nét thừa < 3%, lệch TB ≤ ~1.1px. ',
         'Đây là sàng lọc tự động: người duyệt vẫn xem overlay (đỏ nhạt = chỉ có ở ảnh gốc, xanh = chỉ có ở TikZ, '
         'đen = trùng; khung đỏ = nét thiếu, khung cam = nét thừa; vòng xanh lá = vị trí nhãn TikZ).', '',
         '| Hình | Kết quả | Lệch TB | Nét thiếu | Nét thừa | Lỗi | Cảnh báo |', '|---|---|---|---|---|---|---|']
    for r in res:
        L.append(f"| {r['fig']} | {r['status']} | {r.get('mean_dev_px', '-')}px | {r['missing_pct']}% | {r['extra_pct']}% | "
                 f"{sum(i['level'] == 'LỖI' for i in r['issues'])} | {sum(i['level'] == 'CẢNH BÁO' for i in r['issues'])} |")
    L.append('')
    for r in res:
        if r['issues']:
            L.append(f"## {r['fig']}")
            for i in r['issues']:
                L.append(f"- **{i['level']}** `{i['code']}` {i['msg']}")
            L.append('')
    Path(path).write_text('\n'.join(L) + '\n', encoding='utf8')


# ----------------------------------------------------------------------------- sheet

def tex_escape(s):
    return (str(s).replace('\\', r'\textbackslash{}').replace('_', r'\_').replace('%', r'\%')
            .replace('&', r'\&').replace('#', r'\#').replace('$', r'\$').replace('{', r'\{').replace('}', r'\}'))


def cmd_sheet(a):
    data, img_dir = load_spec(a.spec)
    out = Path(a.out).resolve()
    a.fig = getattr(a, 'fig', None)
    cmd_build(a, quiet=True)
    cmd_check(a, quiet=True)
    res = {r['fig']: r for r in json.loads((out / 'check.json').read_text())['results']}
    if pick_engine(a) == 'py':
        return sheet_py(a, data, img_dir, out, res)
    body = [r'''\documentclass[a4paper,10pt]{article}
\usepackage[margin=12mm,landscape]{geometry}
\usepackage{fontspec}\setmainfont{DejaVu Serif}
\usepackage{amsmath,amssymb,graphicx,xcolor,tikz,adjustbox}''' + LIBS + r'''
\pagestyle{empty}\setlength{\parindent}{0pt}
\begin{document}
{\Large\bfseries So sánh ảnh gốc — TikZ — chồng hình}\par\smallskip
Overlay: \textcolor{red!50}{hồng = chỉ ảnh gốc}, \textcolor{blue!70}{xanh = chỉ TikZ}, đen = trùng khớp;
khung đỏ = nét thiếu, khung cam = nét thừa. Kết quả máy là sàng lọc, người duyệt quyết định.\par\bigskip
''']
    for fid in select(data, a.fig):
        sp = data['figures'][fid]
        F = Fig(fid, sp, img_dir)
        r = res.get(fid, {})
        col = {'ĐẠT': 'green!50!black', 'XEM LẠI': 'orange!80!black'}.get(r.get('status'), 'red!70!black')
        iss = r.get('issues', [])[:6]
        isstxt = r'\\'.join(r'\footnotesize ' + tex_escape(i['level'] + ' ' + i['code'] + ': ' + i['msg']) for i in iss) or r'\footnotesize Máy không phát hiện sai lệch.'
        tikzsrc = (out / 'tikz' / f'{fid}.tex').read_text(encoding='utf8')
        body.append(r'''\begin{minipage}{\linewidth}
{\bfseries %s} — %s \hfill \textcolor{%s}{\bfseries %s} \; thiếu %s\%%, thừa %s\%%\par\smallskip
\begin{minipage}[c]{.31\linewidth}\centering\includegraphics[width=\linewidth,height=6.2cm,keepaspectratio]{%s}\\\footnotesize ẢNH GỐC\end{minipage}\hfill
\begin{minipage}[c]{.31\linewidth}\centering\adjustbox{max width=\linewidth,max height=6.2cm}{%s}\\\footnotesize TIKZ\end{minipage}\hfill
\begin{minipage}[c]{.31\linewidth}\centering\includegraphics[width=\linewidth,height=6.2cm,keepaspectratio]{%s}\\\footnotesize CHỒNG HÌNH\end{minipage}
\par\smallskip\parbox{\linewidth}{%s}
\end{minipage}\par\vspace{4mm}\hrule\vspace{4mm}
''' % (fid, tex_escape(sp.get('title', '')), col, r.get('status', '?'), r.get('missing_pct'), r.get('extra_pct'),
       str(F.image), tikzsrc.strip(), str(out / 'overlay' / f'{fid}_overlay.png'), isstxt))
        body.append(r'\clearpage' if len(body) % 2 == 1 else '')
    body.append(r'\end{document}')
    tex = '\n'.join(body)
    with tempfile.TemporaryDirectory(prefix='geotikz-sheet-') as td:
        (Path(td) / 's.tex').write_text(tex, encoding='utf8')
        r = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', 's.tex'], cwd=td,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        if r.returncode:
            print(r.stdout.decode(errors='replace')[-1500:], file=sys.stderr)
            raise RuntimeError('Không biên dịch được sheet')
        shutil.copy2(Path(td) / 's.pdf', out / 'SO_SANH_GOC_TIKZ_OVERLAY.pdf')
    print('->', out / 'SO_SANH_GOC_TIKZ_OVERLAY.pdf')
    return 0


def sheet_py(a, data, img_dir, out, res):
    """PDF đối chiếu không cần LaTeX: mỗi trang = ảnh gốc | xem trước | chồng hình + lỗi."""
    pages = []
    f_t, f_s = font(26), font(18)
    for fid in select(data, a.fig):
        F = Fig(fid, data['figures'][fid], img_dir)
        r = res.get(fid, {})
        page = Image.new('RGB', (1754, 1240), 'white')
        d = ImageDraw.Draw(page)
        col = {'ĐẠT': (0, 120, 0), 'XEM LẠI': (200, 120, 0)}.get(r.get('status'), (190, 0, 0))
        d.text((60, 40), f"{fid} — {F.spec.get('title', '')}", fill=0, font=f_t)
        d.text((60, 85), f"{r.get('status')}   thiếu {r.get('missing_pct')}%   thừa {r.get('extra_pct')}%   "
                         f"(engine {r.get('engine', '?')})", fill=col, font=f_t)
        ims = [Image.fromarray(F.rgb), Image.open(out / 'png' / f'{fid}.png').convert('RGB'),
               Image.open(out / 'overlay' / f'{fid}_overlay.png').convert('RGB')]
        caps = ['ẢNH GỐC', 'BẢN VẼ LẠI (xem trước)', 'CHỒNG HÌNH']
        for i, (im, cap) in enumerate(zip(ims, caps)):
            k = min(520 / im.width, 760 / im.height)
            im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
            x = 60 + i * 560
            page.paste(im, (x + (520 - im.width) // 2, 150))
            d.text((x + 200, 930), cap, fill=(80, 80, 80), font=f_s)
        y = 980
        for it in (r.get('issues') or [])[:8]:
            d.text((60, y), f"{it['level']} {it['code']}: {it['msg']}"[:150], fill=(150, 0, 0) if it['level'] == 'LỖI' else (160, 100, 0), font=f_s)
            y += 28
        if not r.get('issues'):
            d.text((60, y), 'Máy không phát hiện sai lệch. Người duyệt vẫn cần xem.', fill=(0, 100, 0), font=f_s)
        pages.append(page)
    pdf = out / 'SO_SANH_GOC_TIKZ_OVERLAY.pdf'
    pages[0].save(pdf, save_all=True, append_images=pages[1:], resolution=150)
    print('->', pdf, '(bản không LaTeX: hình giữa là xem trước bằng Python; biên dịch .tex trên máy có LaTeX để xem bản cuối)')
    return 0


# ----------------------------------------------------------------------------- suggest / snap

def spec_pairs(F):
    """Tập cặp điểm được nối (cạnh, vectơ) — dùng làm 'bằng chứng' cho quan hệ."""
    pr = set()
    for e in F.solid + F.dashed:
        pr.add(frozenset((e['a'], e['b'])))
    for v in F.vectors:
        pr.add(frozenset((v['from'], v['to'])))
    return pr


def edge_lines(F):
    """Các đường thẳng của spec, gộp chuỗi thẳng hàng: [(A,B), ...] dùng tên điểm mút."""
    out = []
    for e in F.solid + F.dashed:
        out.append((e['a'], e['b']))
    for v in F.vectors:
        out.append((v['from'], v['to']))
    return out


def find_relations(F, tol=None):
    """Dò quan hệ cho từng điểm đo trực tiếp. Trả về {điểm: [(sai số px, định nghĩa, mô tả), ...]} xếp theo sai số."""
    X = {n: (F.geo.hint.get(n, F.geo.px[n])) for n in F.geo.raw}
    names = list(X)
    diag = math.hypot(F.W, F.H)
    tol = tol or max(2.0, 0.006 * diag)
    pairs = spec_pairs(F)
    lines = edge_lines(F)
    raw = [n for n in names if isinstance(F.geo.raw[n], (list, tuple))]
    out = {}
    for P in raw:
        p = np.asarray(X[P], float)
        cand = []
        others = [n for n in names if n != P]
        for i, A in enumerate(others):
            for B in others[i + 1:]:
                a, b = np.asarray(X[A]), np.asarray(X[B])
                err = float(np.linalg.norm(p - (a + b) / 2))
                if err < tol:
                    cand.append((err, {'mid': [A, B]}, f'trung điểm {A}{B}'))
                for C in others:
                    if C in (A, B):
                        continue
                    c = np.asarray(X[C])
                    err = float(np.linalg.norm(p - (a + b - c)))
                    support = sum(frozenset(q) in pairs for q in ((P, A), (P, B), (C, A), (C, B)))
                    if err < tol and support >= 2:
                        cand.append((err + 0.3 * (4 - support), {'sum': [A, B, '-' + C]},
                                     f'hình bình hành {C}{A}{P}{B} ({P} = {A} + {B} - {C})'))
                    if B < C:
                        err = float(np.linalg.norm(p - (a + b + c) / 3))
                        if err < tol:
                            cand.append((err + 0.5, {'centroid': [A, B, C]}, f'trọng tâm tam giác {A}{B}{C}'))
        # giao điểm của hai đường trong spec / điểm thuộc một đường
        through = []
        for A, B in lines:
            if P in (A, B):
                continue
            a, b = np.asarray(X[A]), np.asarray(X[B])
            L = np.linalg.norm(b - a)
            t = float(np.dot(p - a, b - a) / L ** 2)
            dist = abs(cross2(b - a, p - a)) / L
            if 0.02 < t < 0.98 and dist < tol:
                through.append((A, B, t, dist))
        # chuỗi thẳng hàng: A-P và P-B cùng có trong spec
        for A in others:
            for B in others:
                if A < B and frozenset((P, A)) in pairs and frozenset((P, B)) in pairs:
                    a, b = np.asarray(X[A]), np.asarray(X[B])
                    L = np.linalg.norm(b - a)
                    t = float(np.dot(p - a, b - a) / L ** 2)
                    dist = abs(cross2(b - a, p - a)) / L
                    if 0.02 < t < 0.98 and dist < tol:
                        through.append((A, B, t, dist))
        seen = set()
        uniq = []
        for A, B, t, dist in through:
            k = frozenset((A, B))
            if k not in seen:
                seen.add(k)
                uniq.append((A, B, t, dist))
        for i, (A, B, t, d1) in enumerate(uniq):
            for C, D, t2, d2 in uniq[i + 1:]:
                u = np.asarray(X[B]) - np.asarray(X[A])
                v = np.asarray(X[D]) - np.asarray(X[C])
                if abs(cross2(u, v)) / (np.linalg.norm(u) * np.linalg.norm(v)) < 0.1:
                    continue
                q = line_inter(np.asarray(X[A]), np.asarray(X[B]), np.asarray(X[C]), np.asarray(X[D]))
                err = float(np.linalg.norm(p - q))
                if err < tol:
                    cand.append((err, {'inter': [[A, B], [C, D]]}, f'giao điểm {A}{B} và {C}{D}'))
            frac = next((fr for fr in (1 / 2, 1 / 3, 2 / 3, 1 / 4, 3 / 4) if abs(t - fr) < 0.012), None)
            if frac is not None:
                cand.append((d1 + 0.8, {'on': [A, B], 't': round(frac, 4)}, f'{P} thuộc {A}{B}, t ≈ {round(frac, 3)} (kiểm lại đề)'))
            else:
                cand.append((d1 + 1.5, {'on': [A, B]}, f'{P} thuộc đoạn {A}{B} (t lấy theo ảnh = {t:.3f})'))
        if cand:
            cand.sort(key=lambda c: c[0])
            out[P] = cand
    return out


def depends_on(raw, n, target, seen=None):
    seen = seen or set()
    d = raw.get(n)
    if not isinstance(d, dict) or n in seen:
        return False
    seen.add(n)
    refs = []
    for k, v in d.items():
        if k in ('mid', 'on', 'along', True, 'centroid'):
            refs += list(v)
        elif k == 'sum':
            refs += [str(x).lstrip('+-') for x in v]
        elif k == 'inter':
            refs += list(v[0]) + list(v[1])
        elif k == 'foot':
            refs += [v[0]] + list(v[1])
    return target in refs or any(depends_on(raw, r, target, seen) for r in refs)


def cmd_suggest(a):
    data, img_dir = load_spec(a.spec)
    changed = 0
    for fid in select(data, a.fig):
        sp = data['figures'][fid]
        F = Fig(fid, sp, img_dir)
        rel = find_relations(F)
        print(f'== {fid}')
        if not rel:
            print('   (không thấy quan hệ nào trong dung sai)')
            continue
        raw = sp['points']
        idx = {n: i for i, n in enumerate(raw)}
        for P in [n for n in raw if n in rel]:  # theo thứ tự khai báo
            best = None
            ok_list = []
            for err, d, desc in rel[P]:
                deps = d.get('mid') or d.get('centroid') or d.get('on') or [str(x).lstrip('+-') for x in d.get('sum', [])] \
                    or (d['inter'][0] + d['inter'][1] if 'inter' in d else [])
                # quy tắc: chỉ dùng điểm KHAI BÁO TRƯỚC P (giữ điểm chính là điểm tự do, tránh vòng)
                if any(idx.get(x, 1e9) >= idx[P] or depends_on(raw, x, P) for x in deps):
                    continue
                ok_list.append((err, d, desc))
            if not ok_list:
                continue
            best = ok_list[0]
            alts = '; '.join(c[2] for c in ok_list[1:3])
            print(f'   {P}: {best[2]}  (lệch {best[0]:.1f}px)' + (f'   | khác: {alts}' if alts else ''))
            if a.apply:
                d = dict(best[1])
                d['px'] = [round(float(v), 1) for v in F.geo.px[P]]
                raw[P] = d
                changed += 1
    if a.apply:
        Path(a.apply).write_text('# Sinh bởi geo_tikz suggest — KIỂM LẠI từng quan hệ với đề bài trước khi dùng\n' +
                                 yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=140), encoding='utf8')
        print(f'Đã ghi {changed} quan hệ -> {a.apply}. Chạy check trên file mới; quan hệ nào sai đề thì trả lại tọa độ.')
    else:
        print('Chỉ gợi ý. Thêm --apply SPEC_MOI.yaml để ghi (giữ px để máy đối chiếu).')
    return 0


def snap_point(F, P, dt, ink, others_px, R, dots):
    """Dời điểm P (tọa độ đo) tới vị trí khớp nét nhất trong bán kính R."""
    p0 = np.asarray(F.geo.px[P], float)
    for dct in dots:  # có chấm điểm gần -> lấy tâm chấm
        if math.dist(dct['c'], p0) <= R:
            return np.array(dct['c']), 'chấm'
    nbr = []
    for e in F.solid + F.dashed:
        if P == e['a']:
            nbr.append(e['b'])
        elif P == e['b']:
            nbr.append(e['a'])
    for v in F.vectors:
        if P == v['from']:
            nbr.append(v['to'])
        elif P == v['to']:
            nbr.append(v['from'])
    if not nbr:
        return p0, 'không có cạnh'
    H, W = dt.shape
    sig = 1.2

    def score(q):
        sc = 0.0
        for n in nbr:
            x = others_px[n]
            L = np.linalg.norm(x - q)
            if L < 6:
                continue
            ts = np.linspace(0, min(0.5, 40 / L), 30)  # đoạn gần P quyết định vị trí P
            pts = q[None, :] + ts[:, None] * (x - q)[None, :]
            xs = np.clip(np.round(pts[:, 0]).astype(int), 0, W - 1)
            ys = np.clip(np.round(pts[:, 1]).astype(int), 0, H - 1)
            sc += float(np.exp(-(dt[ys, xs] / sig) ** 2).mean())
            u = (q - x) / L  # mực kéo dài quá đầu mút -> đầu mút phải xa hơn
            for k in (2, 3, 4):
                bx, by = q + k * u
                bx, by = int(round(bx)), int(round(by))
                if 0 <= bx < W and 0 <= by < H and len(nbr) == 1:
                    sc -= 0.15 * float(ink[by, bx])
        return sc
    best, bs = p0, score(p0)
    # các cạnh qua P cùng phương (P nằm giữa một đường thẳng): chỉ cho dời VUÔNG GÓC, không trượt dọc
    dirs = [(others_px[n] - p0) / max(1e-9, np.linalg.norm(others_px[n] - p0)) for n in nbr]
    collinear = all(abs(cross2(dirs[0], d)) < 0.17 for d in dirs)
    if collinear and len(nbr) >= 2:
        nrm = np.array([-dirs[0][1], dirs[0][0]])
        grid = [p0 + t * nrm for t in np.arange(-R, R + 0.01, 0.25)]
    elif len(nbr) == 1 or collinear:
        grid = [p0 + (dx, dy) for dx in np.arange(-R, R + 0.01, 0.5) for dy in np.arange(-R, R + 0.01, 0.5) if dx * dx + dy * dy <= R * R]
    else:
        grid = [p0 + (dx, dy) for dx in np.arange(-R, R + 0.01, 0.5) for dy in np.arange(-R, R + 0.01, 0.5) if dx * dx + dy * dy <= R * R]
    for q in grid:
        v = score(q)
        if v > bs + 1e-6:
            best, bs = q, v
    return best, 'nét'


def cmd_snap(a):
    data, img_dir = load_spec(a.spec)
    for fid in select(data, a.fig):
        sp = data['figures'][fid]
        F = Fig(fid, sp, img_dir)
        lm = light_mask(F.rgb)
        sw = stroke_width(ink_mask(F.rgb))
        stroke, text = classify_components(ink_mask(F.rgb), sw, lm)
        line = (lm & (1 - cv2.dilate(text, np.ones((3, 3), np.uint8)))).astype(np.uint8)
        dt = cv2.distanceTransform((1 - line).astype(np.uint8), cv2.DIST_L2, 3)
        dots, _, _ = blobs(ink_mask(F.rgb), sw)
        dots += hollow_dots(F.rgb, ink_mask(F.rgb), sw)
        R = float(a.radius) if a.radius else max(3.0, 0.02 * math.hypot(F.W, F.H))
        raw = [n for n in F.geo.raw if isinstance(F.geo.raw[n], (list, tuple))]
        cur = {n: np.asarray(v, float).copy() for n, v in F.geo.px.items()}
        print(f'== {fid}  (bán kính tìm {R:.1f}px)')
        for _ in range(3):  # lặp vì điểm kề cũng dịch
            for P in raw:
                F.geo.px[P] = cur[P]
                q, how = snap_point(F, P, dt, line, cur, R, dots)
                cur[P] = q
        moved = 0
        for P in raw:
            old = np.asarray(sp['points'][P], float)
            d = float(np.linalg.norm(cur[P] - old))
            if d >= 0.5:
                moved += 1
                print(f'   {P}: {old.round(1).tolist()} -> {cur[P].round(1).tolist()}  (dời {d:.1f}px)')
                sp['points'][P] = [round(float(cur[P][0]), 1), round(float(cur[P][1]), 1)]
        if not moved:
            print('   không điểm nào cần dời')
    if a.apply:
        Path(a.apply).write_text('# Sinh bởi geo_tikz snap — tọa độ đã tinh chỉnh theo nét ảnh gốc\n' +
                                 yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=140), encoding='utf8')
        print('->', a.apply)
    else:
        print('Chỉ báo. Thêm --apply SPEC_MOI.yaml để ghi.')
    return 0


# ----------------------------------------------------------------------------- approve / export

def cmd_approve(a):
    data, img_dir = load_spec(a.spec)
    out = Path(a.out)
    F = Fig(a.fig, data['figures'][a.fig], img_dir)
    chk = {}
    if (out / 'check.json').exists():
        chk = {r['fig']: r for r in json.loads((out / 'check.json').read_text())['results']}
    r = chk.get(a.fig)
    if not r:
        raise SystemExit('Chạy check trước khi duyệt.')
    if r['status'] == 'CHƯA ĐẠT' and not a.force:
        raise SystemExit('Hình còn LỖI theo check; sửa spec hoặc dùng --force kèm --note giải thích.')
    ap_path = out / 'approvals.json'
    ap = json.loads(ap_path.read_text()) if ap_path.exists() else {}
    ap[a.fig] = {'reviewer': a.reviewer, 'note': a.note or '', 'image_sha256': sha_file(F.image),
                 'spec_sha256': sha_obj(data['figures'][a.fig]), 'tikz_sha256': hashlib.sha256(F.tikz().encode()).hexdigest(),
                 'check_status': r['status'], 'tool': VERSION}
    ap_path.write_text(json.dumps(ap, ensure_ascii=False, indent=1), encoding='utf8')
    print(f'Đã ghi duyệt {a.fig} ({a.reviewer}). Sửa spec/ảnh sau đó sẽ làm mất hiệu lực duyệt.')
    return 0


def cmd_export(a):
    data, img_dir = load_spec(a.spec)
    out = Path(a.out)
    ap_path = out / 'approvals.json'
    ap = json.loads(ap_path.read_text()) if ap_path.exists() else {}
    figs = {}
    skipped = []
    for fid in select(data, a.fig):
        F = Fig(fid, data['figures'][fid], img_dir)
        t = F.tikz()
        if a.approved_only:
            x = ap.get(fid)
            if not x or x['image_sha256'] != sha_file(F.image) or x['spec_sha256'] != sha_obj(data['figures'][fid]) \
                    or x['tikz_sha256'] != hashlib.sha256(t.encode()).hexdigest():
                skipped.append(fid)
                continue
        figs[fid] = (data['figures'][fid].get('title', fid), t)
    src = ['# -*- coding: utf-8 -*-', f'r"""Sinh tự động bởi {VERSION} từ {Path(a.spec).name}. KHÔNG sửa tay — sửa spec rồi export lại.',
           'Định dạng FIGS = {fid: (tiêu đề, mã TikZ)} như redraw_*.py của converter MathDB.',
           'Preamble cần: \\usepackage{tikz}\\usetikzlibrary{calc,arrows.meta}"""', '', 'FIGS = {']
    for fid, (title, t) in figs.items():
        src.append(f' {fid!r}: ({title!r},\n  r"""{t}"""),')
    src.append('}')
    Path(a.output).write_text('\n'.join(src) + '\n', encoding='utf8')
    print(f'Xuất {len(figs)} hình -> {a.output}' + (f'; bỏ qua (chưa duyệt / đã đổi): {",".join(skipped)}' if skipped else ''))
    return 0


def cmd_selftest(a):
    """Tạo ảnh tổng hợp đã biết đáp án, kiểm tra: spec đúng -> ĐẠT; thiếu cạnh / sai nét / lệch điểm -> CHƯA ĐẠT."""
    with tempfile.TemporaryDirectory(prefix='geotikz-self-') as td:
        td = Path(td)
        im = Image.new('RGB', (300, 260), 'white')
        d = ImageDraw.Draw(im)
        P = {'A': (40, 220), 'B': (200, 220), 'C': (260, 150), 'S': (130, 20)}
        for a_, b_ in (('A', 'B'), ('B', 'C'), ('S', 'A'), ('S', 'B'), ('S', 'C')):
            d.line([P[a_], P[b_]], fill='black', width=2)
        ax, ay = P['A']; cx, cy = P['C']
        for i in range(0, 20, 2):  # AC nét đứt
            t0, t1 = i / 20, (i + 1) / 20
            d.line([(ax + t0 * (cx - ax), ay + t0 * (cy - ay)), (ax + t1 * (cx - ax), ay + t1 * (cy - ay))], fill='black', width=2)
        im.save(td / 'T.png')
        good = {'points': {k: list(v) for k, v in P.items()}, 'solid': ['A-B-C', 'S-A', 'S-B', 'S-C'], 'dashed': ['A-C'],
                'labels': {k: {'dir': 'above'} for k in P}, 'dots': 'none'}
        cases = {'T_DUNG': good,
                 'T_THIEU_CANH': dict(good, solid=['A-B-C', 'S-A', 'S-B']),
                 'T_SAI_NET': dict(good, solid=['A-B-C', 'S-A', 'S-B', 'S-C', 'A-C'], dashed=[]),
                 'T_LECH_DIEM': dict(good, points=dict(good['points'], C=[240, 120]))}
        spec = {'image_dir': str(td), 'figures': {k: dict(v, image='T.png') for k, v in cases.items()}}
        (td / 's.yaml').write_text(yaml.safe_dump(spec, allow_unicode=True), encoding='utf8')
        res = {}
        for fid in cases:
            F = Fig(fid, spec['figures'][fid], td)
            r, _ = check_fig(F, td, pick_engine(a))
            res[fid] = r['status']
        want = {'T_DUNG': 'ĐẠT', 'T_THIEU_CANH': 'CHƯA ĐẠT', 'T_SAI_NET': 'CHƯA ĐẠT', 'T_LECH_DIEM': 'CHƯA ĐẠT'}
        ok = all(res[k] == v for k, v in want.items())
        for k in cases:
            print(f'  {k:14s} -> {res[k]:9s} (mong đợi {want[k]})')
        # quan hệ điểm
        g = Geo({'points': {'A': [0, 0], 'B': [4, 0], 'C': [0, 4], 'M': {'mid': ['A', 'B']},
                            'G': {'centroid': ['A', 'B', 'C']}, 'D': {'sum': ['B', 'C', '-A']},
                            'O': {'inter': [['A', 'D'], ['B', 'C']]}, 'E': {True: ['A', 'C'], 't': 0.25}}})
        exp = {'M': (2, 0), 'G': (4 / 3, 4 / 3), 'D': (4, 4), 'O': (2, 2), 'E': (0, 1)}
        ok2 = all(np.allclose(g.px[k], v) for k, v in exp.items())
        print('  quan hệ điểm (mid/centroid/sum/inter/on):', 'OK' if ok2 else 'SAI')
        print('SELFTEST', 'ĐẠT' if ok and ok2 else 'KHÔNG ĐẠT')
        return 0 if ok and ok2 else 1


def cmd_doctor(a):
    """Kiểm môi trường: lệnh nào chạy được."""
    def has(mod):
        try:
            __import__(mod)
            return True
        except ImportError:
            return False
    rows = [('numpy', has('numpy')), ('opencv (cv2)', has('cv2')), ('pyyaml', has('yaml')), ('Pillow', has('PIL')),
            ('scikit-image (tùy chọn)', has('skimage')), ('xelatex (tùy chọn)', bool(shutil.which('xelatex'))),
            ('pdftoppm (tùy chọn)', bool(shutil.which('pdftoppm')))]
    for n, ok in rows:
        print(f'  {"OK " if ok else "-- "} {n}')
    eng = 'tex' if have_tex() else 'py'
    print(f'Engine kiểm tra: {eng}.', 'Đủ cho detect/suggest/snap/check/build/sheet/export.' if eng == 'py' else 'Đủ mọi lệnh, PDF TikZ thật.')
    if eng == 'py':
        print('Không có LaTeX: build chỉ ghi .tex + ảnh xem trước; hãy biên dịch .tex trên máy có LaTeX trước khi duyệt cuối.')
    return 0


def cmd_all(a):
    cmd_build(a)
    rc = cmd_check(a)
    cmd_sheet(a)
    return rc


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest='cmd', required=True)
    q = s.add_parser('detect'); q.add_argument('images', nargs='+'); q.add_argument('--out', default='detect'); q.set_defaults(fn=cmd_detect)
    for name, fn in (('build', cmd_build), ('check', cmd_check), ('sheet', cmd_sheet), ('all', cmd_all)):
        q = s.add_parser(name); q.add_argument('spec'); q.add_argument('--out', default='out'); q.add_argument('--fig')
        q.add_argument('--engine', choices=['auto', 'tex', 'py'], default='auto',
                       help='tex = XeLaTeX (chuẩn); py = vẽ nét bằng Python (không cần LaTeX); auto = tex nếu có')
        q.set_defaults(fn=fn)
    q = s.add_parser('approve'); q.add_argument('spec'); q.add_argument('--fig', required=True); q.add_argument('--reviewer', required=True)
    q.add_argument('--note'); q.add_argument('--force', action='store_true'); q.add_argument('--out', default='out'); q.set_defaults(fn=cmd_approve)
    q = s.add_parser('export'); q.add_argument('spec'); q.add_argument('-o', '--output', required=True); q.add_argument('--fig')
    q.add_argument('--approved-only', action='store_true'); q.add_argument('--out', default='out'); q.set_defaults(fn=cmd_export)
    q = s.add_parser('selftest'); q.add_argument('--engine', choices=['auto', 'tex', 'py'], default='auto'); q.set_defaults(fn=cmd_selftest)
    q = s.add_parser('doctor'); q.set_defaults(fn=cmd_doctor)
    q = s.add_parser('suggest'); q.add_argument('spec'); q.add_argument('--fig'); q.add_argument('--apply', metavar='SPEC_MOI.yaml')
    q.set_defaults(fn=cmd_suggest)
    q = s.add_parser('snap'); q.add_argument('spec'); q.add_argument('--fig'); q.add_argument('--apply', metavar='SPEC_MOI.yaml')
    q.add_argument('--radius', type=float); q.set_defaults(fn=cmd_snap)
    a = p.parse_args()
    try:
        return a.fn(a) or 0
    except (ValueError, FileNotFoundError, RuntimeError) as ex:
        print('LỖI:', ex, file=sys.stderr)
        return 2


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    raise SystemExit(main())
