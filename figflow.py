#!/usr/bin/env python3
r"""figflow.py — quy trình CỨNG vẽ lại hình (QUY_TAC_HINH_TRA_CUU.md mục 3, loại 6–11). Mỗi hình đi đúng các bước của loại
của nó; máy ghi trạng thái; `gate` chặn giao gói khi còn bước bị bỏ, hình bị sửa sau khi kiểm, hoặc checklist chưa xong.

Thứ tự lệnh (KHÔNG đảo):
  1. plan    PKG --cfg CFG          liệt kê mọi ảnh gốc media/fig/*, tìm spec có sẵn (G9), gợi ý loại -> CFG/figplan.yaml
                                    (chỉ thêm hình mới; không ghi đè). Người/AI điền `cat` cho từng hình.
  2. grid    PKG FIG[,FIG..]        ảnh gốc phóng ×4 có lưới pixel -> QA/figflow/grid/FIG.png (đo MỘT lần, G5)
  3. run     PKG --cfg CFG [--fig F,..]   chạy các bước cố định của loại (bảng dưới), cài fig/FIG.*, sửa main.tex
  4. compare PKG --cfg CFG [--tat-ca]   trang so sánh gốc | mới cho hình MỚI ĐỔI -> QA/figflow/SO_SANH_*.png + CHECKLIST.yaml
  4b. duyet  PKG FIG,..|all --cfg CFG --nguoi-dung "<lời>" [--sai FIG:muc:ghi_chu]   NGƯỜI DÙNG duyệt (model không chạy)
  5. gate    PKG --cfg CFG          cửa chặn (mã thoát 1 nếu chưa đạt). pack.py gọi lệnh này khi có QA/figflow.
  6. report  PKG --cfg CFG          dòng REVIEW mục "Hình" (QUY_TAC mục 7)

Loại (cat) và bước cố định trong `run`:
  6  hình học     spec geo_tikz + rules.py BẮT BUỘC -> regularize audit -> regularize apply
                  -> toa_do (coord_check) + dukien (dữ kiện đề) — gốc khác đề chỉ ghi QA [25x]
                  -> chong_hinh (điểm bị nắn dời > max(5px, 2% đường chéo) = CHẶN; figplan cho_doi: {P: "lý do"})
                  -> net_goc (nét gốc nối 2 điểm có tên chưa khai = CHẶN) -> net_trung (nét chung đầu mút tách < 8px = CHẶN)
                  -> khong_che (ignore/skip che nét gốc = CHẶN; figplan ignore_ly_do) -> geo_tikz check (ĐẠT) -> build -> cài
  11 vẽ tay       script dùng tay.py (pixel ảnh gốc + khung) + `quan_he` + assert -> render -> chồng hình với ảnh gốc
                  (thiếu/thừa <= 6%; bo_vung + bo_vung_ly_do cho phần bỏ theo G2; ảnh lệch FIG_chong.png)
  7  icon         spec scene_icons BẮT BUỘC (khóa F) -> scene_icons -> ghi mọi dòng QA (R3/R7/R9) -> cài fig/F.tex
  8  scene_tikz   spec scene_tikz BẮT BUỘC -> scene_tikz -> ghi dòng `diem:` (gate đòi `diem_khop_loi_giai: true`)
  9  ảnh ghép     `photo: [x0,y0,x1,y1]` + `script:` BẮT BUỘC -> imgprint gray (làm sạch) -> figflow cắt vùng ảnh chụp
                  -> fig/F_bg.png -> `script PKG F` vẽ sơ đồ + đặt ảnh (đọc box ở biến môi trường FIGFLOW_PHOTO_BOX)
                  -> fig/F.tex phải dùng fig/F_bg.png
  Script (loại 9, 11): `python3 script.py PKG FIG` chỉ ghi fig/FIG.tex (+ ảnh phụ fig/FIG_*.png), không sửa main.tex.
  10 ảnh chụp     `khong_yeu_to_toan: true` hoặc `giu_goc: "lý do"` (tranh màu phức tạp, lớp toán rõ — 09b) BẮT BUỘC -> imgprint (mặc định mau) -> fig/F.*
  sgk  [06l] đồ thị/hình phẳng KIỂU SGK: `script:` dùng sgk_tikz.Hinh (tọa độ toán) + H.khop(O, ux, uy) + `quan_he` + assert
                  -> cautruc (so CẤU TRÚC với gốc: đủ nét, đúng đường, đủ vạch chia, liền/đứt, miền tô; CHẶN) -> nhancheck -> cài
                  (`chu_vung: [[x0,y0,x1,y1],..]` = vùng chữ gốc máy chưa tự tách; `cautruc_mien: "lý do"` = không hệ trục;
                  [06n] `nen_xam: "lý do"` = nền trang trí xám nhạt không màu của gốc coi là nền, QA ghi lý do)
  11 sơ đồ khác   `script:` (TikZ tay) -> fig/F.tex ; hoặc `fallback: imgprint` + `ly_do:` BẮT BUỘC
  bo              [02e] ảnh không còn trong main.tex (phần bị bỏ đã duyệt): khai `ly_do`; không vẽ/so sánh, ảnh gốc giữ ở media/fig/
  tay             [14c] TikZ vẽ tay (QUY_TAC G21) lưu ở CFG: `file: tay/F.tex` (+ `kem: [tay/F_anh.jpg]` file đi kèm)
                  -> máy chép vào fig/ MỖI lượt (chạy lại đầy đủ không mất hình), nhancheck (CHẶN; `nhan_cho_phep`), cài \input
  kho             bản người dùng đã duyệt, lấy từ kho_hinh/ (`file: kho/F.tex`, máy ghi) -> chép vào fig/ -> cài \input; gate vẫn đòi so sánh
  co_san          hình đã vẽ ở lượt trước (fig/F.tex có sẵn): KHÔNG chạy lại; gate vẫn đòi so sánh + checklist,
                  report ghi "chưa qua figflow". `loai_goc:` ghi loại thật (1–11).
  1–5             bảng/BBT/đồ thị/công thức: làm bằng tab_tex/bbt_tikz/graph_tikz qua fix_source; figflow chỉ kiểm
                  file kết quả có, rồi so sánh + checklist như mọi hình.

figplan.yaml (đường dẫn tương đối theo CFG):
  FIG013: {cat: 6, spec: geo_spec_3_1_1.yaml, rules: regularize_rules_3_1_1.py}
  FIG003: {cat: 7, spec: scene_icons_3_1_1.yaml}
  FIG004: {cat: 9, photo: [16, 18, 561, 305], script: redraw_photo_3_1_1.py}
  FIG018: {cat: 11, script: redraw_photo_3_1_1.py}
  FIG0xx: {cat: 10, mode: gray, khong_yeu_to_toan: true}
  FIG020: {cat: co_san, loai_goc: 4}
  Tùy chọn mọi hình: qa_da_bao: true (đã báo người dùng các dòng QA của công cụ), ghi_chu: "...".
CHECKLIST.yaml: mỗi hình các mục du_noi_dung, khong_thua, truc_nhan_dung, vecto_chieu_dung, dau_chi_so, quan_he_toan,
  nhan_khong_de, huong_vat (loại 7, 9), so_hieu — true / false; false phải có `ghi_chu`.
"""
import argparse, hashlib, json, math, os, pathlib, re, shutil, subprocess, sys, tempfile, time

import yaml

T = pathlib.Path(__file__).resolve().parent
PY = sys.executable
CATS = {'6', '7', '8', '9', '10', '11', 'sgk', 'dung', 'co_san', 'tay', 'bo', 'kho', '1', '2', '3', '4', '5'}
CHECK_ITEMS = ['du_noi_dung', 'khong_thua', 'truc_nhan_dung', 'vecto_chieu_dung', 'dau_chi_so', 'quan_he_toan',
               'nhan_khong_de', 'so_hieu']
ICON_SPEC_GLOBS = ('scene_icons*.yaml',)
SCENE_SPEC_GLOBS = ('scene_*.yaml',)
GEO_SPEC_GLOBS = ('geo_spec*.yaml', 'spec_*.yaml')


# ------------------------------------------------------------------ tiện ích


OV_MAX = 0.06


def _sty(pkg):
    """[11d] mathdb.sty của gói; gói V1 chưa có -> chép bản chuẩn của tools vào gói (kiểu `mdb …` của hình cần nó)"""
    p = pathlib.Path(pkg) / 'mathdb.sty'
    if not p.exists(): shutil.copy(pathlib.Path(__file__).resolve().parent / 'mathdb.sty', p)
    return p


def overlay11(pkg, f, wd, bo_vung):
    """[25x] render fig/F.tex (khung = cỡ ảnh gốc, tay.Hinh) -> W×H px, so nét với ảnh gốc. Trả thiếu/thừa (tỉ lệ) + ảnh chồng."""
    import numpy as np, cv2, geo_tikz
    from PIL import Image
    og = next(p for p in originals(pkg) if p.stem == f)
    im = Image.open(og).convert('RGBA'); w = Image.new('RGBA', im.size, 'white'); w.alpha_composite(im)
    rgb = np.array(w.convert('RGB')); H, W = rgb.shape[:2]
    pre = (pkg / 'main.tex').read_text(encoding='utf-8').split('\\begin{document}')[0].split('\n')
    keep = [l for l in pre if not l.startswith('%[') and not l.startswith('\\documentclass') and not re.search(r'fancy|geometry|pagestyle|setlength|titleformat', l)]
    if not any('{tikz}' in l for l in keep): keep.append('\\usepackage{tikz}\\usetikzlibrary{arrows.meta,calc}')
    if not any('mathdb' in l for l in keep): keep.append('\\usepackage{mathdb}')   # [11d]
    td = wd / 'ov'; shutil.rmtree(td, ignore_errors=True); td.mkdir(parents=True)
    for d in ('fig', 'media'): shutil.copytree(pkg / d, td / d)
    shutil.copy(_sty(pkg), td)
    (td / 'o.tex').write_text('\\documentclass[border=0pt]{standalone}\n' + '\n'.join(keep) + '\n\\begin{document}\\input{fig/%s}\\end{document}\n' % f,
                              encoding='utf-8')
    rc, o = sh(['xelatex', '-interaction=nonstopmode', 'o.tex'], cwd=td)
    if not (td / 'o.pdf').exists(): return {'loi': 'biên dịch hình lỗi: ' + o[-400:]}
    o2 = sh(['pdfinfo', 'o.pdf'], cwd=td)[1]; m = re.search(r'Page size:\s*([\d.]+) x ([\d.]+)', o2)
    if m and abs(float(m.group(1)) / float(m.group(2)) - W / H) > 0.02 * W / H:
        return {'loi': f'khung hình {m.group(1)}x{m.group(2)}pt không cùng tỉ lệ ảnh gốc {W}x{H} — script phải dùng tay.Hinh (G16)'}
    sh(['pdftoppm', '-r', '600', '-scale-to-x', str(W), '-scale-to-y', str(H), '-png', '-singlefile', 'o.pdf', 'r'], cwd=td)
    red = np.array(Image.open(td / 'r.png').convert('L').resize((W, H))) < 150
    src = np.array(Image.fromarray(rgb).convert('L')) < 125          # nét đậm (bỏ mảng tô nhạt/màu nền)
    for z in bo_vung: src[int(z[1]):int(z[3]) + 1, int(z[0]):int(z[2]) + 1] = False; red[int(z[1]):int(z[3]) + 1, int(z[0]):int(z[2]) + 1] = False
    sw = geo_tikz.stroke_width(src.astype(np.uint8)); tol = max(3.0, 1.5 * sw)
    ssk = geo_tikz.skeleton(src.astype(np.uint8)) > 0; rsk = geo_tikz.skeleton(red.astype(np.uint8)) > 0
    dr = cv2.distanceTransform((~red).astype(np.uint8), cv2.DIST_L2, 3); ds = cv2.distanceTransform((~src).astype(np.uint8), cv2.DIST_L2, 3)
    miss = ssk & (dr > tol); extra = rsk & (ds > tol)
    ov = np.full((H, W, 3), 255, np.uint8); ov[src] = (255, 170, 170); ov[red] = (120, 140, 255); ov[src & red] = (40, 40, 40)
    ov[cv2.dilate(miss.astype(np.uint8), None) > 0] = (220, 0, 0); ov[cv2.dilate(extra.astype(np.uint8), None) > 0] = (0, 90, 255)
    png = wd / f'{f}_chong.png'; Image.fromarray(ov).resize((W * 3, H * 3), Image.NEAREST).save(png)
    return {'thieu': miss.sum() / max(1, ssk.sum()), 'thua': extra.sum() / max(1, rsk.sum()), 'png': str(png)}

def drift_thr(diag): return max(5.0, 0.02 * diag)


def drift_points(spec_path, f, rsp, diag):
    """[25x] điểm (kể cả điểm suy ra) bị nắn dời > ngưỡng so với vị trí đọc trên ảnh gốc."""
    import geo_tikz
    d0 = yaml.safe_load(pathlib.Path(spec_path).read_text(encoding='utf-8')); f0 = (d0['figures'] if 'figures' in d0 else d0)[f]
    d1 = yaml.safe_load(pathlib.Path(rsp).read_text(encoding='utf-8')); f1 = (d1['figures'] if 'figures' in d1 else d1)[f]
    p0, p1 = geo_tikz.Geo(f0).px, geo_tikz.Geo(f1).px; thr = drift_thr(diag)
    return sorted(((k, float(math.hypot(*(p1[k] - p0[k])))) for k in p1 if k in p0 and math.hypot(*(p1[k] - p0[k])) > thr),
                  key=lambda x: -x[1])


def _fig_obj(rsp, f):
    import geo_tikz
    data, idir = geo_tikz.load_spec(rsp)
    return geo_tikz, geo_tikz.Fig(f, data['figures'][f], idir)


def _edges(fd):
    out = set()
    for key in ('solid', 'dashed'):
        for e in fd.get(key) or []:
            ns = [x for x in str(e).split('-') if x]
            out |= {frozenset(p) for p in zip(ns, ns[1:])}
            if len(ns) > 2: out.add(frozenset((ns[0], ns[-1])))
    for e in fd.get('vectors') or []:
        a, _, b = (str(e).partition('->') if isinstance(e, str) else (e['from'], '', e['to'])); out.add(frozenset((a, b)))
    return out


def missing_edges(rsp, f, cov_min=0.85, min_len=30):
    """[25x] cặp điểm CÓ NHÃN mà ảnh gốc có nét nối (phủ >= 85%) nhưng spec không vẽ. Bỏ cặp có điểm thứ ba nằm giữa."""
    try: G, F = _fig_obj(rsp, f)
    except Exception as e: chua_kiem(f, 'nét gốc chưa vẽ (G15, net_goc)', e); return []
    import numpy as np
    fd = F.spec; labs = fd.get('labels') or {}; px = F.geo.px
    named = [k for k in px if k in labs and k not in (fd.get('no_label') or [])]
    mask = G.ink_mask(F.rgb); sw = G.stroke_width(mask); E = _edges(fd); out = []
    segs = [(px[a], px[b]) for a, b in (tuple(e) for e in E if len(e) == 2) if a in px and b in px]
    for i, a in enumerate(named):
        for b in named[i + 1:]:
            if frozenset((a, b)) in E: continue
            P, Q = px[a], px[b]; L = float(np.hypot(*(Q - P)))
            if L < min_len: continue
            mid = any(c not in (a, b) and abs(float((Q - P)[0] * (px[c] - P)[1] - (Q - P)[1] * (px[c] - P)[0])) / L < 2.5
                      and 0.03 < float(np.dot(px[c] - P, Q - P)) / L ** 2 < 0.97 for c in px)
            if mid: continue
            def _on(X, c, d):
                v = d - c; LL = float(np.hypot(*v))
                return LL > 1 and abs(float(v[0] * (X - c)[1] - v[1] * (X - c)[0])) / LL < 2.5 and -0.02 < float(np.dot(X - c, v)) / LL ** 2 < 1.02
            if any(_on(P, c, d) and _on(Q, c, d) for c, d in segs): continue      # đoạn con của nét đã khai (I ∈ AC, G ∈ BD)
            hit = G.sample_segment(mask, P, Q, sw, others=segs)       # bỏ mẫu sát nét đã khai (hai nét sát nhau vẫn tách được)
            hit = hit[0] if isinstance(hit, tuple) else hit
            if len(hit) < 12: continue
            style, cov = G.classify_pattern(hit, sw)
            if (style == 'solid' and cov >= cov_min) or (style == 'dashed' and cov >= 0.45):
                out.append(f'{a}{b} ({style}, phủ {cov:.0%})')
    return out


def hidden_by_ignore(rsp, f, wd):
    """[25x] chạy check KHÔNG ignore/skip; nét thiếu/sai nằm trong vùng ignore hoặc trên cạnh skip -> liệt kê."""
    d = yaml.safe_load(pathlib.Path(rsp).read_text(encoding='utf-8')); fd = (d['figures'] if 'figures' in d else d)[f]
    ign = [z for z in (fd.get('ignore') or []) if isinstance(z, (list, tuple)) and len(z) == 4]
    skip = {str(e).replace('-', '') for e in (fd.get('skip_edge_check') or [])}
    if not ign and not skip: return []
    fd['ignore'] = []; fd['skip_edge_check'] = []
    tmp = wd / 'spec_noign.yaml'; tmp.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding='utf-8')
    sh([PY, T / 'geo_tikz.py', 'check', tmp, '--fig', f, '--out', wd / 'chk_noign'])
    try: r = json.loads((wd / 'chk_noign' / 'check.json').read_text(encoding='utf-8'))['results'][0]
    except Exception as e: chua_kiem(f, 'vùng che không che nét gốc (G14, khong_che)', e); return []
    out = []
    for it in r.get('issues', []):
        m = re.search(r'\[(\d+), (\d+), (\d+), (\d+)\]', it.get('msg', ''))
        if it.get('code') in ('NET_THIEU', 'NET_THUA') and m:
            x0, y0, x1, y1 = map(int, m.groups()); n = re.search(r'~(\d+)px', it['msg']); n = int(n.group(1)) if n else 0
            if n >= 20 and any(not (x1 < z[0] or x0 > z[2] or y1 < z[1] or y0 > z[3]) for z in ign):
                out.append(f"{it['code']} ~{n}px tại {[x0, y0, x1, y1]}")
        elif it.get('code') in ('SAI_KIEU_NET', 'CANH_KHONG_CO') and it.get('msg', '').split(':')[0] in skip:
            out.append(f"cạnh {it['msg']}")
    for e in r.get('edges', []):
        if e.get('edge') in skip and e.get('source') not in (None, 'miễn kiểm') and e.get('coverage') is not None and e['coverage'] < 0.25:
            out.append(f"cạnh {e['edge']} không có trên ảnh gốc (phủ {e['coverage']:.0%})")
    return out

def near_overlap(fd, lo=0.6, hi=5.0, coords=None):
    """[25v] G14: cặp nét (solid/dashed/vectors) chung một đầu mút, góc giữa chúng trong (lo°, hi°) -> gần trùng.
    Góc < lo° coi là cùng một đường thẳng có chủ ý (điểm nằm trên cạnh); > hi° đọc được."""
    import math
    pts = {}
    try:                                    # điểm suy ra (trọng tâm, giao điểm...) tính lại như geo_tikz, không dùng px gợi ý cũ
        sys.path.insert(0, str(T)); import geo_tikz
        pts = {k: [float(v[0]), float(v[1])] for k, v in geo_tikz.Geo(fd).px.items()}
    except Exception:
        for k, v in (fd.get('points') or {}).items():
            if isinstance(v, (list, tuple)): pts[k] = v
            elif isinstance(v, dict) and v.get('px'): pts[k] = v['px']
    segs = []
    for key in ('solid', 'dashed'):
        for e in fd.get(key) or []:
            ns = [x for x in str(e).split('-') if x]
            segs += [(a, b) for a, b in zip(ns, ns[1:])]
    for e in fd.get('vectors') or []:
        a, _, b = str(e).partition('->'); segs.append((a, b))
    segs = [(a, b) for a, b in segs if a in pts and b in pts and a != b]
    out = []
    for i in range(len(segs)):
        for j in range(i + 1, len(segs)):
            s1, s2 = segs[i], segs[j]; c = set(s1) & set(s2)
            if len(c) != 1: continue
            o = c.pop(); p = s1[0] if s1[1] == o else s1[1]; q = s2[0] if s2[1] == o else s2[1]
            u = (pts[p][0] - pts[o][0], pts[p][1] - pts[o][1]); w = (pts[q][0] - pts[o][0], pts[q][1] - pts[o][1])
            nu, nw = math.hypot(*u), math.hypot(*w)
            if nu < 1 or nw < 1: continue
            ang = math.degrees(math.acos(max(-1, min(1, (u[0] * w[0] + u[1] * w[1]) / nu / nw))))
            if coords and all(n in coords for n in (o, p, q)):     # [25w] có tọa độ 3D: trùng chỉ hợp lệ khi thật sự cùng phương
                U = [a - b for a, b in zip(coords[p], coords[o])]; V = [a - b for a, b in zip(coords[q], coords[o])]
                cr = (U[1] * V[2] - U[2] * V[1], U[2] * V[0] - U[0] * V[2], U[0] * V[1] - U[1] * V[0])
                if math.hypot(*cr) < 1e-9 * (math.hypot(*U) * math.hypot(*V) + 1e-12): continue
                if ang < hi and min(nu, nw) * math.sin(math.radians(ang)) < 8: out.append(f'{o}{p} và {o}{q} lệch {ang:.1f}° (tọa độ 3D không cùng phương)')
                continue
            gap = min(nu, nw) * math.sin(math.radians(ang))      # [25x] khoảng tách ở đầu xa: >= 8px là đọc được
            if lo < ang < hi and gap < 8: out.append(f'{o}{p} và {o}{q} lệch {ang:.1f}° (tách {gap:.0f}px)')
    return out

def die(msg):
    sys.exit('figflow LỖI: ' + msg)


def khac_goc(st, f, v, ten, msg):
    """[13b] THỨ BẬC CHUNG: đúng đề > đọc được > bố cục theo gốc (G13). Bản vẽ KHÁC ảnh gốc về pixel (cautruc, soi sau, kiểm kê)
    KHÔNG chặn: ghi QA 'KHÁC GỐC' để người dùng duyệt bằng mắt trên trang so sánh. figplan `chan_khop_goc: true` = chặn như cũ."""
    if (v or {}).get('chan_khop_goc') is True: die(msg)
    dong = msg.split('\n')[0]
    st[f]['qa'].append(f'{f} QA KHÁC GỐC ({ten}) — không chặn, xem trang so sánh: ' + dong[:400])
    print(f'  CẢNH BÁO {f}: KHÁC GỐC ({ten}) — ' + dong[:200])


def _env(extra=None):
    # [31c] script loại 9/11 nằm ở CFG vẫn import được tay/imgprint/scene_icons (không cần chép vào CFG)
    return {**os.environ, 'PYTHONPATH': str(T) + os.pathsep + os.environ.get('PYTHONPATH', ''), **(extra or {})}


def sh(cmd, cwd=None, env=None):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, env=_env(env))
    return r.returncode, (r.stdout or '') + (r.stderr or '')


def sha(p):
    p = pathlib.Path(p)
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16] if p.exists() else None


def qa_dir(pkg):
    d = pkg / 'QA' / 'figflow'; d.mkdir(parents=True, exist_ok=True); return d


def load_state(pkg):
    p = qa_dir(pkg) / 'state.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}


def save_state(pkg, st):
    (qa_dir(pkg) / 'state.json').write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding='utf-8')


def load_plan(cfg):
    p = cfg / 'figplan.yaml'
    if not p.exists(): die(f'thiếu {p} — chạy `figflow.py plan` trước')
    import cfg_yaml; return cfg_yaml.doc(p)   # [10a] YAML sai -> báo dòng/cột, không traceback


def originals(pkg):
    return sorted(p for p in (pkg / 'media' / 'fig').glob('FIG*') if p.suffix.lower() in ('.png', '.jpg', '.jpeg'))


def anh_moi(pkg, f):
    """[23a] ảnh kết quả của F trong fig/ (PNG hoặc JPEG — loại 10/11 giữ màu), None nếu không có."""
    for e in ('.png', '.jpg'):
        if (pkg / 'fig' / f'{f}{e}').exists(): return pkg / 'fig' / f'{f}{e}'
    return None


TU_MAU = re.compile(r'(?i)(?<![\\\w])(màu|đỏ|xanh|vàng|tím|hồng|cam|nâu)(?!\w)')


def de_nhac_mau(pkg, f):
    """[23a] record chứa F có nhắc màu (đường màu đỏ, vùng xanh…) -> không tạo bản in xám (màu mang thông tin)."""
    t = (pkg / 'main.tex').read_text(encoding='utf-8')
    for m in re.finditer(r'\\begin\{(?:ex|lythuyet)\}.*?\\end\{(?:ex|lythuyet)\}', t, re.S):
        if re.search(r'fig/%s\b' % f, m.group(0)):
            txt = re.sub(r'\\\(.*?\\\)|%[^\n]*|\\[a-zA-Z]+', ' ', m.group(0), flags=re.S)
            return bool(TU_MAU.search(txt))
    return False


def fig_outputs(pkg, f):
    return [p for p in (pkg / 'fig' / f'{f}.tex', pkg / 'fig' / f'{f}.png', pkg / 'fig' / f'{f}.jpg',
                        pkg / 'fig' / f'{f}_xam.png', pkg / 'fig' / f'{f}_xam.jpg', pkg / 'fig' / f'{f}_bg.png') if p.exists()]


def out_hash(pkg, f):
    return '|'.join(f'{p.name}:{sha(p)}' for p in fig_outputs(pkg, f))


def record_text(main, f):
    for m in re.finditer(r'\\begin\{(ex|lythuyet)\}\{([^}]*)\}(.*?)\\end\{\1\}', main, re.S):
        if re.search(r'\{(?:media/)?fig/%s(?:\.\w+)?\}' % f, m.group(3)): return m.group(3)
    return ''


def record_of(main, f):
    for m in re.finditer(r'\\begin\{(ex|lythuyet)\}\{([^}]*)\}(.*?)\\end\{\1\}', main, re.S):
        if re.search(r'\{(?:media/)?fig/%s(?:\.\w+)?\}' % f, m.group(3)):
            lab = re.search(r'%\[source_label: ([^\]]*)\]', m.group(3))
            return m.group(2), (lab.group(1) if lab else m.group(2))
    return None, None


def pkg_tokens(pkg):
    """mã gói lấy từ ID record trong main.tex (L12.C3.3_1_1.B01 -> L12_C3_3_1_1, 3_1_1); không có thì từ tên thư mục."""
    m = re.search(r'\\begin\{(?:ex|lythuyet)\}\{(L\d+)\.(C\d+)\.([^.}]+)\.', (pathlib.Path(pkg) / 'main.tex').read_text(encoding='utf-8'))
    if m: return {f'{m.group(1)}_{m.group(2)}_{m.group(3)}', m.group(3)}
    code = re.sub(r'_V\d+\w*$', '', pathlib.Path(pkg).resolve().name)
    return {x for x in (code, re.sub(r'^L\d+_C\d+_', '', code)) if x}


def _tok_in(k, s):
    """[22b] mã gói k xuất hiện trọn trong s (không là đuôi/đầu của mã dài hơn: '1_1' không nằm trong '3_1_1' hay '1_1_2')."""
    return re.search(r'(?<!\d)(?<!\d_)' + re.escape(k) + r'(?!\d)(?!_\d)', s) is not None


def find_specs(cfg, f, pkg):
    """G9: spec có sẵn chứa khóa F: mọi file trong CFG; file mẫu của tools CHỈ khi tên hoặc dòng đầu nói đúng gói này
    (tránh nhận nhầm FIG cùng số của tài liệu khác)."""
    hits, tok = [], pkg_tokens(pkg)
    for d in (cfg, T, T / 'mau'):                   # [24b] file mẫu nằm ở tools/mau/
        for pat in ('*.yaml', '*.yml', '*.py'):
            for p in sorted(d.glob(pat)):
                if p.name in ('figplan.yaml', 'figflow.py'): continue
                try: t = p.read_text(encoding='utf-8')
                except Exception: continue
                if d != cfg and not any(_tok_in(k, p.name) or _tok_in(k, t[:400]) for k in tok): continue   # [22b] mã '1_1' không khớp nhầm '3_1_1'
                if re.search(r'^\s*%s\s*:' % f, t, re.M) or (p.suffix == '.py' and re.search(r"['\"]%s['\"]" % f, t)):
                    hits.append({T: 'tools/', T / 'mau': 'tools/mau/'}.get(d, '') + p.name)
    return hits


_DEFER = None
import threading; _LOCK = threading.Lock()   # [25r] khi chạy song song: gom các lần sửa main.tex, áp tuần tự sau cùng


def set_main_ref(pkg, f, kind):
    pkg = pathlib.Path(pkg)   # [14c] nhận cả chuỗi đường dẫn
    if _DEFER is not None:
        _DEFER.append((pkg, f, kind)); return
    """Thay mọi \\includegraphics của F (media/fig hoặc fig/F.png) bằng \\input{fig/F} (kind='tex') hoặc ảnh fig/F.png."""
    p = pkg / 'main.tex'; t = p.read_text(encoding='utf-8')
    pat = re.compile(r'\\includegraphics(\[[^\]]*\])?\{(?:media/)?fig/%s(?:\.(?:png|jpe?g))?\}' % f)
    if kind == 'tex':
        t2, n = pat.subn(lambda m: '\\input{fig/%s}' % f, t)
    else:
        ext = 'jpg' if kind == 'jpg' else 'png'           # [23a] loại 10/11 giữ màu: ảnh chụp là JPEG
        t2, n = pat.subn(lambda m: '\\includegraphics%s{fig/%s.%s}' % (m.group(1) or '', f, ext), t)
        t2, n2 = re.subn(r'\\input\{fig/%s\}' % f, lambda m: '\\includegraphics[width=\\linewidth]{fig/%s.%s}' % (f, ext), t2); n += n2
    if kind == 'tex' and not n and '\\input{fig/%s}' % f not in t:
        die(f'{f}: không tìm thấy chỗ đặt hình trong main.tex')
    if kind == 'tex' and r'\usepackage{tikz}' not in t2:   # [02c] gói chưa có hình TikZ nào (tài liệu lý thuyết) -> nạp TikZ
        t2 = t2.replace(r'\usepackage{graphicx}', r'\usepackage{graphicx}' + '\n' + r'\usepackage{tikz}\usetikzlibrary{arrows.meta,calc}', 1)
    if kind == 'tex':   # [02d] hình đứng một mình trên dòng (Word: đoạn căn giữa) -> căn giữa
        t2 = re.sub(r'(?m)^((?:\\input\{fig/FIG\d+\}[ ]*(?:\\quad[ ]*)*)+)$', lambda m: '{\\centering ' + m.group(1).strip() + '\\par}', t2)
    # đồng bộ %[figs]/%[images] + cờ figures_redrawn của record chứa hình
    def fix(mm):
        head, kind_, rid, blk, end = mm.groups()
        if not re.search(r'\{(?:media/)?fig/%s(?:\.\w+)?\}' % f, blk): return mm.group(0)
        lines = blk.split('\n'); meta = [l for l in lines if re.match(r'%\[[a-z_0-9]+: .*\]$', l)]
        body = '\n'.join(l for l in lines if l not in meta)
        figs = list(dict.fromkeys(re.findall(r'\\input\{fig/(FIG\d+)\}', body)))
        imgs = list(dict.fromkeys(re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{fig/([^}]+)\}', body)))
        pos = next((i for i, l in enumerate(meta) if l.startswith(('%[figs:', '%[images:'))), None)   # giữ vị trí cũ (thứ tự như v3_slim)
        new = [l for l in meta if not l.startswith(('%[figs:', '%[images:'))]
        add = (['%[figs: ' + ','.join(figs) + ']'] if figs else []) + (['%[images: ' + ','.join(imgs) + ']'] if imgs else [])
        if pos is None:
            order = ['id', 'source_label', 'source_lines', 'section', 'question_type', 'answer', 'answer_from', 'format_fixes',
                     'qa_flags', 'source_issue', 'source_fix_applied']
            keys = [l[2:].split(':')[0] for l in new]
            pos = max([i + 1 for i, k in enumerate(keys) if k in order] or [0])
        new[pos:pos] = add
        if kind_ == 'ex' and kind == 'tex':
            if any(l.startswith('%[qa_flags:') for l in new):
                new = [l[:-1] + ',figures_redrawn]' if l.startswith('%[qa_flags:') and 'figures_redrawn' not in l else l for l in new]
            else: new.append('%[qa_flags: figures_redrawn]')
        return head + '\n'.join(new + [l for l in lines if l not in meta]) + end
    t2 = re.sub(r'(\\begin\{(ex|lythuyet)\}\{([^}]*)\}\n)(.*?)(\\end\{\2\})', fix, t2, flags=re.S)
    p.write_text(t2, encoding='utf-8')


def width_pt(pkg, f):
    t = (pkg / 'main.tex').read_text(encoding='utf-8')
    m = re.search(r'\\includegraphics\[width=([\d.]+)pt[^\]]*\]\{(?:media/)?fig/%s' % f, t)
    return float(m.group(1)) if m else None


def cai_anh(pkg, f, res):
    """[23a] chép ảnh imgprint (và bản in xám <F>_xam.* nếu có) vào fig/, xóa bản cũ khác đuôi, sửa main.tex."""
    (pkg / 'fig').mkdir(exist_ok=True)
    for p in fig_outputs(pkg, f):
        if '_bg' not in p.name: p.unlink()
    shutil.copy(res, pkg / 'fig' / f'{f}{res.suffix}')
    xam = res.with_name(f'{f}_xam{res.suffix}')
    if xam.exists(): shutil.copy(xam, pkg / 'fig' / xam.name)
    set_main_ref(pkg, f, res.suffix[1:])


def imgprint_one(pkg, f, mode, wpt, extra=None):
    """imgprint trên gói tạm (chỉ một ảnh) -> trả đường dẫn ảnh kết quả (PNG, hoặc JPEG khi mode mau + ảnh chụp)."""
    td = pathlib.Path(tempfile.mkdtemp(prefix='ff_ip_'))
    (td / 'media' / 'fig').mkdir(parents=True)
    src = next(p for p in originals(pkg) if p.stem == f); shutil.copy(src, td / 'media' / 'fig' / (f + '.png'))
    (td / 'main.tex').write_text('\\includegraphics[width=%.1fpt]{media/fig/%s.png}\n' % (wpt or 300, f), encoding='utf-8')
    (td / 'c.yaml').write_text(yaml.safe_dump({f: dict({'mode': mode}, **(extra or {}))}), encoding='utf-8')
    rc, o = sh([PY, T / 'imgprint.py', td, '--cfg', td / 'c.yaml', '--out', td / 'out', '--accept-all', '--apply'])
    res = anh_moi(td, f) or td / 'fig' / (f + '.png')
    if not res.exists(): die(f'{f}: imgprint không ra ảnh ({o.strip()[-300:]})')
    return res, o.strip().split('\n')[0]


# ------------------------------------------------------------------ 1. plan
def cmd_plan(a):
    pkg, cfg = pathlib.Path(a.pkg), pathlib.Path(a.cfg); cfg.mkdir(parents=True, exist_ok=True)
    pp = cfg / 'figplan.yaml'
    import cfg_yaml; plan = cfg_yaml.doc(pp) if pp.exists() else {}
    plan = plan or {}
    main = (pkg / 'main.tex').read_text(encoding='utf-8')
    sys.path.insert(0, str(T))
    try:
        import imgprint as IP
    except Exception:
        IP = None
    rows, added = [], 0
    for o in originals(pkg):
        f = o.stem
        rid, lab = record_of(main, f)
        cur = 'tex' if (pkg / 'fig' / f'{f}.tex').exists() else (anh_moi(pkg, f).suffix[1:] if anh_moi(pkg, f) else 'goc')
        specs = find_specs(cfg, f, pkg)
        kind = '?'
        if IP:
            try:
                img = IP.load(str(o)); wpt = width_pt(pkg, f) or 300
                kind = IP.classify(img, img.shape[1] / (wpt / 72.27))[0]
            except Exception: pass
        sug = []
        names = [pathlib.Path(s).name for s in specs]
        if any('scene_icons' in s for s in names): sug.append('7 (có spec scene_icons)')
        elif any(s.startswith('scene_') for s in names): sug.append('8 (có spec scene_tikz)')
        if any(s.startswith(('geo_spec', 'spec_')) for s in names): sug.append('6 (có spec geo)')
        if any(s.startswith('redraw') and s.endswith('.py') for s in names): sug.append('9/11 (có script redraw)')
        if not sug: sug.append({'geo': '6 hoặc 2–5 (nét)', 'diagram': '7/9/11 (sơ đồ có clipart)', 'photo': '7/8/9/10 (ảnh chụp)'}.get(kind, '?'))
        if f not in plan:
            plan[f] = {'cat': None, 'goi_y': '; '.join(sug), 'spec_co_san': specs or None, 'cau': lab, 'hien_tai': cur}
            if cur == 'tex': plan[f]['goi_y'] += '; đã có fig/%s.tex -> co_san nếu không vẽ lại' % f
            added += 1
        rows.append((f, lab, cur, kind, '; '.join(sug), specs))
    pp.write_text('# figflow plan: mỗi hình một khóa FIGnnn, sửa giá trị cat theo dòng lenh/goi_y của hình đó\n'
                  + yaml.safe_dump(plan, allow_unicode=True, sort_keys=True, width=200), encoding='utf-8')
    for f, lab, cur, kind, sug, specs in rows:
        print(f'{f:7s} {str(lab):12s} hiện tại={cur:4s} ảnh={kind:7s} gợi ý: {sug}' + (f'  spec: {specs}' if specs else ''))
    miss = [f for f, v in plan.items() if not v or v.get('cat') in (None, '?')]
    print(f'plan: {len(rows)} hình, thêm {added}; chưa điền cat: {miss or "không"} -> {pp}')


# ------------------------------------------------------------------ 2. grid
def cmd_grid(a):
    from PIL import Image, ImageDraw
    pkg = pathlib.Path(a.pkg); out = qa_dir(pkg) / 'grid'; out.mkdir(exist_ok=True); st = load_state(pkg)
    for f in a.figs.split(','):
        src = next((p for p in originals(pkg) if p.stem == f), None)
        if not src: die(f'{f}: không có ảnh gốc trong media/fig')
        im = Image.open(src).convert('RGBA'); bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im)
        s = a.scale; im = bg.convert('RGB').resize((im.width * s, im.height * s), Image.LANCZOS); d = ImageDraw.Draw(im)
        for x in range(0, im.width, 10 * s):
            X = x // s; c = (255, 0, 0) if X % 50 == 0 else (255, 205, 205); d.line([(x, 0), (x, im.height)], fill=c)
            if X % 50 == 0: d.text((x + 2, 2), str(X), fill=(255, 0, 0))
        for y in range(0, im.height, 10 * s):
            Y = y // s; c = (0, 0, 255) if Y % 50 == 0 else (205, 205, 255); d.line([(0, y), (im.width, y)], fill=c)
            if Y % 50 == 0: d.text((2, y + 2), str(Y), fill=(0, 0, 255))
        im.save(out / f'{f}.png')
        st.setdefault(f, {}).setdefault('steps', {})['grid'] = time.time(); print(f'{f}: lưới ×{s} -> {out / (f + ".png")}')
    save_state(pkg, st)


# ------------------------------------------------------------------ 3. run
CHUA_KIEM = {}   # [10c] {FIG: [lý do]} phép kiểm hỏng giữa chừng -> QA "CHƯA KIỂM ĐƯỢC" (trước: except -> bỏ qua im lặng)


def chua_kiem(f, viec, e):
    s = f'{f} QA CHƯA KIỂM ĐƯỢC: {viec} ({type(e).__name__}: {str(e)[:120]}) — kiểm bằng mắt trên trang so sánh'
    CHUA_KIEM.setdefault(f, []).append(s); print(s)


def step(st, f, name, ok=True, info=None):
    e = st.setdefault(f, {}).setdefault('steps', {})
    e[name] = {'t': time.time(), 'ok': ok, **({'info': info} if info else {})}
    if name == 'install' and CHUA_KIEM.get(f):
        q = st[f].setdefault('qa', [])
        q += [x for x in CHUA_KIEM.pop(f) if x not in q]


def need(v, key, f, cat):
    if not v.get(key): die(f'{f} (loại {cat}): thiếu `{key}` trong figplan.yaml')
    return v[key]


def install_tex(pkg, f, src, note):
    body = pathlib.Path(src).read_text(encoding='utf-8')
    if not body.lstrip().startswith('%'):
        body = f'% {f} | {note}; ảnh gốc: media/fig/{f}.png\n' + body
    if not body.rstrip().endswith('%'): body = body.rstrip() + '%\n'
    (pkg / 'fig').mkdir(exist_ok=True); (pkg / 'fig' / f'{f}.tex').write_text(body, encoding='utf-8')
    for stale in (pkg / 'fig' / f'{f}.png', pkg / 'fig' / f'{f}.jpg', pkg / 'fig' / f'{f}_xam.png', pkg / 'fig' / f'{f}_xam.jpg'):
        if stale.exists() and '_bg' not in stale.name: stale.unlink()
    set_main_ref(pkg, f, 'tex')


def kiem_toan_tay(pkg, cfg, f, v, src, st):
    """[01b] hình vẽ tay: máy kiểm hàm, điểm gióng, quan hệ của đề, nét khuất (tay_kiem). Sai -> CHẶN; hình đã duyệt ở gói giao -> chỉ cảnh báo."""
    import tay_kiem, dung
    try: de = (dung.de_bai(pkg).get(f) or ('', '', None))[2]
    except Exception as e: de = None; print(f'  {f}: không đọc được đề để kiểm toán ({e})')
    loi, da = tay_kiem.kiem(src.read_text(encoding='utf-8'), de); bo = v.get('tay_cho_phep') or {}
    st.setdefault(f, {})['kiem_toan'] = {'da': da, 'bo': {k: str(bo[k]) for k in bo if any(k == e[0] for e in loi)}}
    loi = [e for e in loi if e[0] not in bo]
    if not loi: return
    msg = '; '.join('%s %s (%s)' % e for e in loi); ck = cfg / 'CHECKLIST_duyet.yaml'
    if ck.exists() and f in (yaml.safe_load(ck.read_text(encoding='utf-8')) or {}): print(f'CẢNH BÁO {f} (đã duyệt, giữ nguyên): {msg}'); return
    step(st, f, 'tay', False, msg)
    die(f'{f}: {msg} — sửa {src} hoặc khai dữ kiện của ĐỀ bằng dòng `%[kiem: …]` (cú pháp: đầu tay_kiem.py); máy báo nhầm: figplan `tay_cho_phep: {{MÃ: "lý do"}}`')


def nhan_tex(pkg, f, v, st, he=1.0):
    """[14c] nhancheck cho hình TikZ không qua script figflow (vẽ tay `tay`, BBT/bảng loại 2–4): nhãn đè nét / dính nhau -> CHẶN."""
    import nhancheck as NC
    wd = pkg / 'QA' / 'figflow' / 'work' / f
    try: errs = NC.check(pkg, f, wd, v.get('nhan_cho_phep') or {}, he)
    except Exception as e: step(st, f, 'nhan', False, f'nhancheck lỗi: {e}'); die(f'{f}: nhancheck không chạy được: {e}')
    if errs:
        msg = '; '.join(f"{e['loai']} {e['nhan']}" + (f" (gợi ý dời {e['doi']} px)" if e.get('doi') else '') for e in errs)
        step(st, f, 'nhan', False, msg)
        die(f'{f}: {msg} — xem {wd}/{f}_nhan.png (đỏ = chữ chạm nét, cam = hai nhãn dính). Sửa file TikZ: dời nhãn sang chỗ trống, '
            f'nhãn trục đặt nền trắng (`fill=white,inner sep=1pt`) và vẽ SAU nét; bảng: hạ/nới ô. Chỉ khi bắt buộc chạm: figplan `nhan_cho_phep`')
    step(st, f, 'nhan', True, 'nhancheck: nhãn không đè nét, không dính')


def nhan_buoc(pkg, cfg, f, v, st, wd, script):
    # [06k] nhãn không đè nét / không dính nhau, đường cong không mấp mô (QUY_TAC mục 5, G18) — máy kiểm, tự dời GẦN, còn lỗi thì CHẶN
    import nhancheck as NC
    errs, mm = [], []
    duyet, giu = set(v.get('nhan_duyet_doi') or []), set(v.get('nhan_duyet_giu') or [])   # [07e] người dùng duyệt đề xuất G0.6
    for vong in range(3):
        errs = NC.check(pkg, f, wd, v.get('nhan_cho_phep') or {})
        if v.get('g0') and vong == 0:            # [07e] G0: nhan_doi.yaml của hình CHỈ chứa nhãn người dùng duyệt, dời đúng đề xuất lân cận của máy
            import yaml as _y
            fp_ = pathlib.Path(cfg) / 'nhan_doi.yaml'
            with _LOCK:
                all_ = (_y.safe_load(fp_.read_text(encoding='utf-8')) or {}) if fp_.exists() else {}
                cu = all_.pop(f, None)
                if cu: fp_.write_text(_y.safe_dump(all_, allow_unicode=True, sort_keys=True, default_flow_style=None), encoding='utf-8')
            if cu:                                # bỏ dời cũ (không duyệt / đo trên bản cũ) -> vẽ lại ở vị trí gốc rồi mới đề xuất
                rc, o = sh([PY, script, pkg.resolve(), f])
                if rc: die(f'{f}: chạy lại script lỗi:\n{o[-500:]}')
                errs = NC.check(pkg, f, wd, v.get('nhan_cho_phep') or {})
            sel = [e for e in errs if e['nhan'] in duyet and e.get('doi')]
            if sel:
                with _LOCK: n, _tay = NC.ghi_doi(cfg, f, sel)
                if n:
                    rc, o = sh([PY, script, pkg.resolve(), f])
                    if rc: die(f'{f}: chạy lại script sau khi dời nhãn đã duyệt lỗi:\n{o[-500:]}')
                    continue
        if not errs or v.get('g0'): break      # [06p] G0.6: hình minh họa 2D/3D KHÔNG tự dời nhãn (trừ nhãn người dùng duyệt, trên)
        with _LOCK: n, _tay = NC.ghi_doi(cfg, f, errs)
        if not n: break
        rc, o = sh([PY, script, pkg.resolve(), f])
        if rc: die(f'{f}: chạy lại script sau khi dời nhãn lỗi:\n{o[-500:]}')
    mm = NC.muot((pkg / 'fig' / f'{f}.tex').read_text(encoding='utf-8'), NC._U(pkg, f))
    if errs or mm:
        msg = '; '.join(f"{e['loai']} {e['nhan']}" for e in errs) + ('; ' if errs and mm else '') + \
              '; '.join((f'LƯỢN SÓNG nét thứ {k + 1} ({n} cặp điểm uốn sát nhau; dáng lượn thật của gốc -> báo người dùng, không tự miễn)' if g == 'lượn' else f'MẤP MÔ nét thứ {k + 1} ({n} chỗ gãy tới {g}°)') for k, n, g in mm)
        if v.get('g0') and errs and not mm:      # [06p] G0.6: máy so CÙNG CHỖ trên gốc
            import khung, json as _j
            png = pkg / 'media' / 'fig' / f'{f}.png'; kk = khung.tach(png); tex = (pkg / 'fig' / f'{f}.tex').read_text(encoding='utf-8')
            mp = _j.loads((wd / f'{f}_cautruc.json').read_text(encoding='utf-8'))['map']
            sach, de = [], []
            nd = [x for x in NC.tach_node(tex)[0] if x[2].strip('{} ')]     # cùng thứ tự node như nhancheck (_i)
            for e in errs:
                if e.get('_i') is None or e['_i'] >= len(nd): sach.append(f"{e['loai']} {e['nhan']}"); continue
                mm_ = nd[e['_i']]
                if mm_[0] is None: sach.append(f"{e['loai']} {e['nhan']}"); continue      # [23a] nhãn đặt theo tên điểm: không so được cùng chỗ trên gốc
                xy = (mp[0] + float(mm_[0]) * mp[2], mp[1] - float(mm_[1]) * mp[3]); kq, ms = khung.goc_de(png, xy, kk)
                dx_ = e.get('doi')                       # [07b] đề xuất CHỈ trong lân cận chỗ gốc (≤ TRAN × chiều cao chữ, người dùng chốt); nhancheck tính theo pt
                _w = v.get('wpt') or khung._wpt(pkg, f, mp); ppt = 1.25 * (kk['W'] / _w) if _w else 1.0   # đơn vị dời nhancheck (sgk) = 1,25 pt, trục y xuống (như sgk_tikz)
                dxs = (f"; đề xuất dời ({dx_[0] * ppt:+.1f}; {dx_[1] * ppt:+.1f}) px gốc → ({xy[0] + dx_[0] * ppt:.0f}; {xy[1] + dx_[1] * ppt:.0f}), trần {e.get('tran', 0) * ppt:.0f} px"
                       if dx_ else f"; lân cận ≤ {NC.TRAN:g} chiều cao chữ không có chỗ trống → đề xuất giữ như gốc")
                (de if kq == 'de' else sach).append(f"{e['loai']} {e['nhan']} tại ({xy[0]:.0f}, {xy[1]:.0f}) — {ms}" + (dxs if kq == 'de' else ''))
            for x in de:
                t_ = x.split(' tại ')[0].rsplit(' ', 1)[-1]
                if t_ in giu: st[f]['qa'].append(f'{f} QA G0.6 nhãn chạm nét như GỐC — người dùng duyệt GIỮ (figplan nhan_duyet_giu): {x.split(";")[0]}')
                elif t_ in duyet: st[f]['qa'].append(f'{f} QA G0.6 nhãn ĐÃ DỜI theo duyệt, vẫn chạm như gốc: {x.split(";")[0]}')
                else: st[f]['qa'].append(f'{f} QA G0.6 nhãn đè như GỐC (đề xuất dời trong REVIEW, chỉ dời khi người dùng duyệt — figplan nhan_duyet_doi / nhan_duyet_giu): {x}')
            if not sach:
                step(st, f, 'nhan', True, f'{len(de)} nhãn đè như gốc -> QA chờ duyệt (G0.6)'); return
            msg = '; '.join(sach)
        step(st, f, 'nhan', False, msg)
        if v.get('g0'):
            die(f'{f}: {msg} — xem {wd}/{f}_nhan.png. G0.6: so CÙNG CHỖ trên ảnh gốc — gốc sạch -> lỗi bản vẽ (nét lệch, chữ to hơn gốc, '
                f'nét dày hơn): sửa bản vẽ, KHÔNG dời nhãn; gốc cũng đè -> ghi REVIEW + đề xuất vị trí mới, chỉ dời khi người dùng duyệt')
        die(f'{f}: {msg} — xem {wd}/{f}_nhan.png. Sửa trong {script.name}: đặt nhãn ở phía trống của vật nó ghi (dưới/trái vạch chia, '
            f'ngoài phần tô), nhỏ cỡ chữ, hoặc gộp nhãn nhiều dòng bằng \\shortstack; đường bám nét -> tay.tron(); hàm đã biết -> vẽ từ hàm. '
            f'Chỉ khi nhãn BẮT BUỘC chạm nét (như gốc, không có chỗ khác): figplan `nhan_cho_phep: {{"chuỗi nhãn": "lý do"}}`')
    step(st, f, 'nhan', True, 'nhancheck: nhãn không đè nét, không dính; nét trơn')


def run_fig(pkg, cfg, f, v, st):
    cat = str(v.get('cat')); st.setdefault(f, {})['cat'] = cat; st[f]['steps'] = {k: x for k, x in st[f].get('steps', {}).items() if k == 'grid'}
    st[f]['plan'] = v
    st[f]['qa'] = []
    wd = qa_dir(pkg) / 'work' / f; shutil.rmtree(wd, ignore_errors=True); wd.mkdir(parents=True)
    if cat == '6':
        spec = cfg / need(v, 'spec', f, 6); rules = cfg / need(v, 'rules', f, 6)
        rc, o = sh([PY, T / 'geo_regularize.py', 'audit', spec, '--fig', f]); step(st, f, 'regularize_audit', True, o.strip()[-400:])
        rsp = wd / 'spec_r.yaml'
        rc, o = sh([PY, T / 'geo_regularize.py', 'apply', spec, rules, '-o', rsp])
        if rc or not rsp.exists(): die(f'{f}: geo_regularize apply lỗi:\n{o[-800:]}')
        d = yaml.safe_load(rsp.read_text(encoding='utf-8'))      # image_dir tuyệt đối để chạy từ thư mục tạm
        idir = pathlib.Path(d.get('image_dir', '.')); d['image_dir'] = str((spec.parent / idir).resolve() if not idir.is_absolute() else idir)
        rsp.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding='utf-8'); step(st, f, 'regularize_apply')
        sys.path.insert(0, str(T)); import coord_check
        main = (pkg / 'main.tex').read_text(encoding='utf-8')
        rep = coord_check.run_check(rsp, f, main, record_text(main, f), v.get('toa_do'))
        (wd / 'toa_do.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding='utf-8')
        msg = f"tọa độ: {rep['status']}" + (f" ({rep['ly_do']})" if rep.get('ly_do') else '') + f" · {len(rep['diem'])} điểm"
        if rep['status'] == 'LỖI':      # [25x] chồng hình là chuẩn: gốc khác tọa độ đề -> chỉ BÁO, không chặn, không tự dời
            st[f]['qa'].append(f'{f} QA hình gốc khác tọa độ đề: {rep.get("ly_do", "")}')
        elif rep['status'] == 'CẢNH BÁO': st[f]['qa'].append(f'{f} QA {msg}')
        elif rep['status'] == 'KHÔNG ÁP DỤNG':   # [25v] G13: không có số liệu để kiểm -> khai toa_do (đặt a = 1) trong figplan
            st[f]['qa'].append(f'{f} QA chưa kiểm toán học: {rep.get("ly_do", "")} — khai figplan toa_do (a = 1) nếu đề có dữ kiện')
        step(st, f, 'toa_do', True, msg)
        fdr = d['figures'][f] if 'figures' in d else d
        c3 = {}
        try:
            disp, _ = coord_check.display_names(fdr)
            c3 = {disp.get(n, n): list(v) + [0] * (3 - len(v)) for n, v in rep['diem'].items()}
        except Exception as e: st[f]['qa'].append(f'{f} QA toa_do: không ghép được tên điểm với tọa độ đề ({type(e).__name__}: {e}) — net_trung chạy không có tọa độ 3D')   # [12g]
        # [25x] THỨ BẬC: chồng hình (giống ảnh gốc) > đọc được > đúng đề.
        # (1) dữ kiện đề (dukien.py) chỉ để BÁO: hình gốc khác đề -> dòng QA cho người dùng duyệt, KHÔNG tự dời điểm.
        import dukien
        pxr = dukien.fig_px(fdr); xs = [q[0] for q in pxr.values()]; ys = [q[1] for q in pxr.values()]
        diag = math.hypot(max(xs) - min(xs), max(ys) - min(ys))
        rows = dukien.check(dukien.extract(record_text(main, f)), pxr, diag)
        (wd / 'dukien.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8')
        for r in rows:
            if r['ok'] is False: st[f]['qa'].append(f"{f} QA hình gốc khác đề: {r['loai']} {''.join(r['diem'])} lệch {r['lech']} « {r['cau']} »")
        step(st, f, 'dukien', True, dukien.summary(rows)[0])
        # (2) chồng hình: rules chỉ được NẮN NHỎ; điểm dời xa vị trí đọc trên ảnh gốc -> CHẶN (trừ figplan cho_doi: {P: "lý do"})
        drift = drift_points(spec, f, rsp, diag)
        cho = v.get('cho_doi') or {}
        far = [(k, m) for k, m in drift if k not in cho]
        if far:
            khac_goc(st, f, v, 'nắn theo quan hệ', f'{f}: nắn làm điểm rời vị trí ảnh gốc: ' + ', '.join(f'{k} {m:.0f}px' for k, m in far)
                + f' (ngưỡng {drift_thr(diag):.0f}px) — [13c] đúng đề trước: giữ bản nắn, người dùng xem trang so sánh')
        for k, m in drift:
            if k in cho: st[f]['qa'].append(f'{f} QA dời {k} {m:.0f}px khỏi gốc: {cho[k]}')
        step(st, f, 'chong_hinh', True)
        # (3) nét có trên ảnh gốc giữa hai điểm có tên mà spec không vẽ (vd hai nét đứt sát nhau A'A, A'G) -> CHẶN
        miss = missing_edges(rsp, f)
        if miss and not v.get('net_thieu_mien'):
            step(st, f, 'net_goc', False, '; '.join(miss))
            die(f'{f}: ảnh gốc có nét chưa khai trong spec: ' + '; '.join(miss) + ' — thêm vào solid/dashed (hoặc figplan net_thieu_mien: "lý do")')
        step(st, f, 'net_goc', True)
        bad = near_overlap(fdr, coords=c3)   # [25v] G14: hai nét chung đầu mút gần trùng nhau ([25w] dùng tọa độ 3D nếu có)
        if bad: step(st, f, 'net_trung', False, '; '.join(bad)); die(f'{f}: nét gần trùng (khó đọc / sai hình): ' + '; '.join(bad)
                                                                     + ' — đổi phép chiếu trong rules (QUY_TAC_VE_HINH G14)')
        hid = hidden_by_ignore(rsp, f, wd)          # [25x] ignore / skip_edge_check không được che nét gốc thật
        if hid and not v.get('ignore_ly_do'):
            step(st, f, 'khong_che', False, '; '.join(hid))
            die(f'{f}: ignore/skip_edge_check đang che nét có trong ảnh gốc: ' + '; '.join(hid)
                + ' — đọc lại điểm/nét thay vì che; chỉ che chữ/trang trí (figplan ignore_ly_do: "lý do")')
        if hid: st[f]['qa'].append(f'{f} QA vùng che có nét gốc: {v["ignore_ly_do"]}')
        rc, o = sh([PY, T / 'geo_tikz.py', 'check', rsp, '--fig', f, '--out', wd / 'chk'])
        if rc:
            lg = v.get('lech_goc')                 # [13c] chồng hình với gốc không chặn (G13): QA KHÁC GỐC; lech_goc chỉ còn là ghi chú
            if not lg:
                khac_goc(st, f, v, 'chồng hình loại 6', f'{f}: geo_tikz check CHƯA ĐẠT (xem {wd / "chk" / "CHECK_REPORT.md"}):\n{o[-600:]}'
                    )
            else: st[f]['qa'].append(f'{f} QA lệch ảnh gốc có chủ ý: {lg}')
        step(st, f, 'geo_check', True, o.strip().split('\n')[-1])
        rc, o = sh([PY, T / 'geo_tikz.py', 'build', rsp, '--fig', f, '--out', wd / 'b'])
        tex = wd / 'b' / 'tikz' / f'{f}.tex'
        if not tex.exists(): die(f'{f}: geo_tikz build không ra {tex}:\n{o[-600:]}')
        install_tex(pkg, f, tex, 'geo_tikz + geo_regularize (figflow loại 6)'); step(st, f, 'install')
    elif cat == '7':
        spec = cfg / need(v, 'spec', f, 7)
        _ga = pkg / 'media' / 'fig' / f'{f}.png'                          # [03b] ảnh gốc -> icon lấy màu vật
        rc, o = sh([PY, T / 'scene_icons.py', spec, wd, f] + (['--anh', _ga] if _ga.exists() else []))
        if not (wd / f'{f}.tex').exists(): die(f'{f}: scene_icons không ra hình:\n{o[-800:]}')
        qa = [l.strip() for l in o.split('\n') if re.match(r'\s*%s\s+QA\s' % f, l)]
        st[f]['qa'] = qa; step(st, f, 'scene_icons', True, [l.strip() for l in o.split('\n') if l.strip().startswith(f)])
        install_tex(pkg, f, wd / f'{f}.tex', 'scene_icons (figflow loại 7)'); step(st, f, 'install')
    elif cat == '8':
        spec = cfg / need(v, 'spec', f, 8)
        rc, o = sh([PY, T / 'scene_tikz.py', spec, wd, f])
        if rc or not (wd / f'{f}.tex').exists(): die(f'{f}: scene_tikz lỗi:\n{o[-800:]}')
        diem = [l for l in o.split('\n') if 'diem:' in l]; step(st, f, 'scene_tikz', True, diem)
        install_tex(pkg, f, wd / f'{f}.tex', 'scene_tikz (figflow loại 8)'); step(st, f, 'install')
    elif cat == '9':
        box = need(v, 'photo', f, 9); script = cfg / need(v, 'script', f, 9)
        res, line = imgprint_one(pkg, f, v.get('mode', 'gray'), width_pt(pkg, f)); step(st, f, 'imgprint_photo', True, line)
        from PIL import Image                                 # figflow cắt vùng ảnh chụp (box theo pixel ảnh gốc)
        src = Image.open(res); k = src.width / Image.open(next(p for p in originals(pkg) if p.stem == f)).width
        x0, y0, x1, y1 = box; (pkg / 'fig').mkdir(exist_ok=True)
        src.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k))).save(pkg / 'fig' / f'{f}_bg.png'); step(st, f, 'crop_photo', True, box)
        env = _env({'FIGFLOW_PHOTO_BOX': ','.join(str(x) for x in box)})
        r = subprocess.run([PY, str(script), str(pkg.resolve()), f], capture_output=True, text=True, env=env); rc, o = r.returncode, r.stdout + r.stderr
        tex = pkg / 'fig' / f'{f}.tex'
        if rc or not tex.exists(): die(f'{f}: script {script.name} lỗi hoặc không ghi fig/{f}.tex:\n{o[-800:]}')
        if f'fig/{f}_bg.png' not in tex.read_text(encoding='utf-8'): die(f'{f}: loại 9 nhưng fig/{f}.tex không dùng fig/{f}_bg.png')
        step(st, f, 'script', True, o.strip()[-300:]); set_main_ref(pkg, f, 'tex'); step(st, f, 'install')
    elif cat == '10':
        if v.get('khong_yeu_to_toan') is not True and not str(v.get('giu_goc') or '').strip():   # [09b] tranh minh họa phức tạp: giữ ảnh gốc
            die(f'{f}: loại 10 chỉ cho ảnh KHÔNG có yếu tố toán (`khong_yeu_to_toan: true`) hoặc tranh minh họa phức tạp có lớp toán ĐỌC RÕ trên gốc (`giu_goc: "lý do"`, QUY_TAC G1)')
        res, line = imgprint_one(pkg, f, v.get('mode', 'mau'), width_pt(pkg, f), dict(kind='photo', _khong_xam=de_nhac_mau(pkg, f)))
        step(st, f, 'imgprint', True, line); cai_anh(pkg, f, res); step(st, f, 'install')
    elif cat == '11':
        if v.get('fallback') == 'imgprint':
            need(v, 'ly_do', f, 11)
            # [23a] mặc định `mau` (giữ màu + bản in xám; người dùng chốt 2026-11-23). `mode: gray|flat` vẫn dùng được khi khai.
            res, line = imgprint_one(pkg, f, v.get('mode', 'mau'), width_pt(pkg, f), dict(_khong_xam=de_nhac_mau(pkg, f)))
            step(st, f, 'imgprint_fallback', True, line); cai_anh(pkg, f, res); step(st, f, 'install')
        else:
            script = (T / 've_may.py') if v.get('may') else cfg / need(v, 'script', f, 11)   # [11g] `may:` = máy tự đo + dựng (không viết script)
            if v.get('may'): os.environ['MATHDB_CFG'] = str(cfg.resolve())
            # [25v] G16: hình vẽ tay phải dựng điểm từ dữ kiện đề (không chép pixel) và tự kiểm bằng assert
            if not v.get('quan_he_mien') and not v.get('may'):
                if not v.get('quan_he'): die(f'{f}: loại 11 thiếu `quan_he:` (dữ kiện toán của hình, vd "ABC đều nội tiếp đĩa; O trên trục đĩa") '
                                             f'hoặc `quan_he_mien: "lý do"` (hình minh họa không có quan hệ toán)')
                if 'assert' not in script.read_text(encoding='utf-8'): die(f'{f}: script {script.name} chưa tự kiểm quan_he bằng assert (G16)')
            rc, o = sh([PY, script, pkg.resolve(), f])
            if rc or not (pkg / 'fig' / f'{f}.tex').exists(): die(f'{f}: script {script.name} lỗi/không ghi fig/{f}.tex:\n{o[-800:]}')
            step(st, f, 'script', True, o.strip()[-300:])
            import so_mau                                  # [11g] hình gốc CÓ MÀU: so bóng + màu bằng máy, KHÔNG khai miễn được
            _og = next(p for p in originals(pkg) if p.stem == f)
            if so_mau.la_mau(_og):
                r = so_mau.so(pkg, f, wd, _sty(pkg))
                step(st, f, 'so_mau', not r.get('loi'), r.get('dong', ''))
                if r.get('loi'): khac_goc(st, f, v, 'so màu', f'{f}: {r["loi"]}'); step(st, f, 'so_mau', True, 'KHÁC GỐC (QA)')
                st[f]['qa'].append(f'{f} QA so màu: {r["dong"]}')
            elif not v.get('chong_mien'):                  # [25x] loại 11 cũng phải CHỒNG HÌNH với ảnh gốc
                r = overlay11(pkg, f, wd, v.get('bo_vung') or [])
                if r.get('loi'): step(st, f, 'chong_hinh', False, r['loi']); die(f'{f}: {r["loi"]}')
                msg = f"thiếu {r['thieu']:.1%} thừa {r['thua']:.1%} (ngưỡng {OV_MAX:.0%}) — xem {r['png']}"
                if r['thieu'] > OV_MAX or r['thua'] > OV_MAX:
                    khac_goc(st, f, v, 'chồng hình loại 11', f'{f}: chồng hình CHƯA KHỚP ảnh gốc: {msg}')
                step(st, f, 'chong_hinh', True, msg)
                if v.get('bo_vung'): st[f]['qa'].append(f'{f} QA bỏ vùng (G2): {v.get("bo_vung_ly_do", "?")}')
            else: st[f]['qa'].append(f'{f} QA không chồng hình: {v["chong_mien"]}')
            nhan_buoc(pkg, cfg, f, v, st, wd, script)
            set_main_ref(pkg, f, 'tex'); step(st, f, 'install')
    elif cat == 'sgk':   # [06l] vẽ lại KIỂU SGK (sgk_tikz.py, G19): script -> cautruc (so cấu trúc với gốc, CHẶN) -> nhancheck -> cài
        if True:
            if v.get('spec') and v.get('g0') and not v.get('script'):   # [11b] hình khối khai bằng YAML (g0_spec.py): model không viết Python
                script = T / 'g0_spec.py'; os.environ['MATHDB_CFG'] = str(cfg.resolve())
                if not (cfg / v['spec']).exists(): die(f'{f}: không thấy file khai {cfg / v["spec"]} (mẫu: tools/mau/g0_spec_2B_FIG003_example.yaml; hướng dẫn: python3 tools/g0_dan.py {pkg} {f} --cfg {cfg})')
            else: script = cfg / need(v, 'script', f, 'sgk')
            if v.get('g0') and not (cfg / 'soi' / f'{f}_truoc.txt').exists():      # [11a] SOI TRƯỚC bắt buộc (G0.16): chưa soi gốc thì chưa được dựng
                die(f'{f}: CHƯA SOI TRƯỚC — chạy `python3 tools/soi_truoc.py {pkg} {f} --cfg {cfg} --diem "A=x,y B=x,y …"` (mọi điểm đo trên gốc), xem tấm '
                    f'{pkg}/QA/figflow/work/{f}/{f}_soi_truoc_*.png (phóng ×6) và DANH SÁCH NÉT/CHÙM NÉT máy in; script chỉ nối nét có trong danh sách (QUY_TAC G0.16)')
            if not v.get('quan_he'): die(f'{f}: loại sgk thiếu `quan_he:` (dữ kiện toán của hình: hàm, giao điểm, miền)')
            if 'assert' not in script.read_text(encoding='utf-8'): die(f'{f}: script {script.name} chưa tự kiểm quan_he bằng assert (G16)')
        rc, o = sh([PY, script, pkg.resolve(), f], env={'MATHDB_KHOP_GOC': '1' if v.get('chan_khop_goc') is True else '0'})   # [13d] mặc định dựng THEO ĐỀ
        if rc or not (pkg / 'fig' / f'{f}.tex').exists(): die(f'{f}: script {script.name} lỗi/không ghi fig/{f}.tex:\n{o[-800:]}')
        step(st, f, 'script', True, o.strip()[-300:])
        if v.get('g0') and v.get('cautruc_mien') and v.get('nguoi_dung_duyet') is not True:
            die(f'{f}: hình G0 khai `cautruc_mien` — chỉ khi người dùng duyệt (`nguoi_dung_duyet: true`), không tự miễn (G0.7)')
        if v.get('cautruc_mien'): st[f]['qa'].append(f'{f} QA không so cấu trúc: {v["cautruc_mien"]}')
        else:
            if not (wd / f'{f}_cautruc.json').exists(): die(f'{f}: script chưa gọi H.khop(O=(x, y), ux=.., uy=..) trước H.ghi — cautruc cần O/đơn vị đo trên ảnh gốc '
                                                             f'(hoặc figplan `cautruc_mien: "lý do"` nếu hình không có hệ trục)')
            import cautruc
            lg_ = []
            if str(v.get('g0')) == 'luoi':        # [07k] vùng lưới dày: bỏ kiểm liền/đứt từng nét trong đó
                import khung as _kh
                lg_ = [g['bbox'] for g in _kh.tach(pkg / 'media' / 'fig' / f'{f}.png', None, bool(v.get('nen_xam'))).get('gach', [])]
            import khung as _kh2; _bc = _kh2.bo_chu(v, 10 ** 9, 1); _bc = [[int(a) for a in h] for h in _bc[0]] if isinstance(_bc[0], list) else []   # [12i] vùng chú thích "Hình …"
            _nh = []
            if v.get('g0'):                                                 # [12i] hình G0: hộp NHÃN gốc do khung tách (theo màu, chữ dính mũi tên vẫn tách được) = vùng chữ cho cautruc
                try:
                    import khung as _kh4
                    _cj = json.loads((wd / f'{f}_cautruc.json').read_text(encoding='utf-8')).get('map') if (wd / f'{f}_cautruc.json').exists() else None
                    _tx = (pkg / 'fig' / f'{f}.tex').read_text(encoding='utf-8') if (pkg / 'fig' / f'{f}.tex').exists() else ''
                    _nd = [(_cj[0] + float(a) * _cj[2], _cj[1] - float(b) * _cj[3]) for a, b in re.findall(r'\\node\[[^\]]*\] at \((-?[\d.]+),(-?[\d.]+)\)', _tx)] if _cj else []
                    for n_ in _kh4.tach(pkg / 'media' / 'fig' / f'{f}.png', None, bool(v.get('nen_xam')))['nhan']:
                        b = n_['bbox']; h_ = max(b[3] - b[1], 6)
                        if n_.get('chac') and any(math.dist(q_, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)) <= 1.2 * h_ for q_ in _nd):   # chỉ hộp có NHÃN bản vẽ đặt tại đó (bỏ hộp nhãn giả trên nét đứt, FIG028)
                            _nh.append([int(b[0]) - 1, int(b[1]) - 1, int(b[2]) + 2, int(b[3]) + 2])
                except Exception as e_: st[f]['qa'].append(f'{f} QA cấu trúc: không lấy được hộp nhãn khung ({type(e_).__name__})')
            r = cautruc.check(pkg, f, wd, (v.get('chu_vung') or []) + _bc + _nh, bool(v.get('nen_xam')), lg_, bo_vung=_bc)
            for q in r['qa']: st[f]['qa'].append(f'{f} QA cấu trúc: {q}')
            if v.get('nen_xam'): st[f]['qa'].append(f'{f} QA bỏ nền xám trang trí của gốc (G2): {v["nen_xam"]}')
            if r['loi']:
                step(st, f, 'cautruc', False, '; '.join(r['loi']))
                ten_ = []                                                    # [12i] chỉ rõ NÉT NÀO của bản vẽ ở mỗi tọa độ lỗi (thanhphan), khỏi đoán trên ảnh
                try:
                    import thanhphan as _tp
                    for mxy in re.finditer(r'px \((\d+), (\d+)\)', '; '.join(r['loi'])):
                        p_ = (float(mxy.group(1)), float(mxy.group(2)))
                        dong = [l for l in _tp.chay(pkg, f, [p_], R=6.0) if 'bản vẽ nét #' in l][:2]
                        if dong: ten_.append(f'({p_[0]:.0f}, {p_[1]:.0f}): ' + ' | '.join(l.strip() for l in dong))
                except Exception as e_: ten_.append(f'(không gọi được thanhphan: {type(e_).__name__})')
                noi_sua = f'CFG/{v["spec"]}' if v.get('spec') else script.name
                khac_goc(st, f, v, 'cấu trúc', f'{f}: CẤU TRÚC chưa khớp gốc — ' + '; '.join(r['loi']) + (('\n  nét bản vẽ tại chỗ lỗi:\n    ' + '\n    '.join(ten_)) if ten_ else '') +
                    f'\n  xem {r["png"]} (đỏ = gốc có, bản mới không có; cam = nét lệch). '
                    f'Sửa trong {noi_sua}: thêm nét/vạch thiếu, đo lại hàm/điểm; gốc vẽ sai toán rõ (lệch lớn) -> giữ như gốc + báo nhóm 2 (G13)')
            if not r['loi']: step(st, f, 'cautruc', True, f'ngưỡng {r["T"][0]:.1f}/{r["T"][1]:.1f} px; ' + (f'{len(r["qa"])} dòng QA' if r['qa'] else 'khớp'))
        import taylint as TL                                             # [23d] hình sgk/g0 cũng kiểm: vectơ một chữ \\mdbv, gốc có màu -> bản vẽ phải có màu (CHẶN)
        _te = [e for e in TL.check((pkg / 'fig' / f'{f}.tex').read_text(encoding='utf-8'), v.get('tay_cho_phep') or {}, goc_co_mau=goc_co_mau(pkg, f)) if e[0] in ('VEC_DAI_1_CHU', 'MAU_GOC')]
        if _te:
            _m = '; '.join('%s %s (%s)' % e for e in _te); step(st, f, 'trinh_bay', False, _m)
            die(f'{f}: {_m} — sửa {cfg / v["spec"] if v.get("spec") else script.name} (nhãn vectơ một chữ: \\mdbv{{u}}; màu: net `kieu` raw TikZ draw={{rgb,255:…}}, to `mau: \'#hex\'`); bắt buộc giữ: figplan `tay_cho_phep: {{MÃ: "lý do"}}`')
        if v.get('g0'):   # [06p] G0: mô hình 3D + quan hệ + khung gốc (nhãn, chấm, màu tô)
            if str(v['g0']) not in ('khoi', 'phang', 'luoi'): die(f'{f}: `g0:` phải là khoi | phang | luoi (luoi = hình lưới mắt cáo/gạch dày vẽ bằng nét, 07k: khung + so kiểu/mật độ lưới với gốc, không đòi mô hình 3D)')
            import g0check
            r = g0check.check(pkg, f, wd, v)
            for q in r['qa']: st[f]['qa'].append(f'{f} QA G0: {q}')
            if v.get('chan_khop_goc') is not True:                         # [13c] so vị trí/kiểu với gốc -> QA KHÁC GỐC, chỉ lỗi toán/thiếu chặn
                r['loi'], _kg = g0check.tach(r['loi'])
                for l_ in _kg: khac_goc(st, f, {}, 'G0', f'{f}: {l_}')
            if r['loi']:
                step(st, f, 'g0', False, '; '.join(r['loi']))
                die(f'{f}: G0 CHƯA ĐẠT ({len(r["loi"])} lỗi):\n  - ' + '\n  - '.join(r['loi'][:10]) + (f'\n  … +{len(r["loi"]) - 10}' if len(r['loi']) > 10 else '') +
                    f'\n  khung gốc: {wd / (f + "_khung.png")} · sửa trong {(str(cfg / v['spec']) + ' / ' + str(cfg / 'soi' / (f + '_diem.yaml'))) if v.get('spec') and not v.get('script') else script.name} (không cắt nét, không khai miễn, không nới assert — G0.7)')
            step(st, f, 'g0', True, f'{len(r["qa"])} dòng QA')
            import subprocess as _sp                                     # [07q] SOI SAU: gốc | bản vẽ phóng ×6 tại mọi điểm mô hình + đỉnh ≥ 3 nét
            _o = _sp.run([sys.executable, str(T / 'soi_truoc.py'), str(pkg), f, '--sau'], capture_output=True, text=True)
            st[f]['qa'].append(f'{f} QA SOI: ' + (_o.stdout.strip().splitlines() or ['(lỗi soi_truoc: ' + _o.stderr[-200:] + ')'])[0])
            import json as _js                                           # [11a] ô khớp nét < 0,85 phải có ghi chú riêng (thay `soi_da_xem` tự khai)
            _sj = wd / f'{f}_soi_sau.json'
            if not _sj.exists(): die(f'{f}: soi sau không chạy được: {_o.stderr[-300:]}')
            _d = _js.loads(_sj.read_text(encoding='utf-8')); _gc = v.get('soi_ghi_chu') or {}
            if not isinstance(_gc, dict): die(f'{f}: `soi_ghi_chu` phải là {{tên ô: "đã soi: …"}} (mỗi ô điểm thấp một ghi chú)')
            _thieu = [f'{t} (đủ {r:.2f} · đúng {q:.2f})' for t, (r, q) in sorted(_d.items(), key=lambda kv: min(kv[1])) if min(r, q) < 0.85 and not str(_gc.get(t, '')).strip()]
            if _thieu:
                khac_goc(st, f, v, 'soi sau', f'{f}: SOI SAU — {len(_thieu)} ô khớp nét < 0,85 chưa có ghi chú: ' + '; '.join(_thieu) + f'. Xem từng ô đó trong {pkg}/QA/figflow/work/{f}/{f}_soi_sau_*.png '
                    f'(gốc | bản vẽ ×6): sai -> sửa script; đúng -> figplan `soi_ghi_chu: {{"<tên ô>": "đã soi: lý do điểm thấp"}}`')
            for t, g in _gc.items():
                if t in _d and min(_d[t]) < 0.85: st[f]['qa'].append(f'{f} QA SOI ô {t} (đủ {_d[t][0]:.2f} · đúng {_d[t][1]:.2f}): {g}')
        nhan_buoc(pkg, cfg, f, v, st, wd, script)
        # [07i] KIỂM KÊ mực gốc chưa được bản vẽ giải thích (kiemke.py): không phụ thuộc bộ nhận diện — bắt nhãn/nét/cung bị bỏ sót
        if v.get('kiemke_bo'):
            st[f]['qa'].append(f'{f} QA bỏ kiểm kê mực (07i): {v["kiemke_bo"]}')
        elif (wd / f'{f}_cautruc.json').exists():
            import kiemke
            bv = v.get('kiemke_bo_vung') or []
            if bv and not v.get('kiemke_ly_do'): die(f'{f}: `kiemke_bo_vung` cần `kiemke_ly_do: "lý do"` (G14: không che mực gốc thật)')
            import khung as _kh3; _bc = _kh3.bo_chu(v, 10 ** 9, 1); _bc = [[int(a) for a in h] for h in _bc[0]] if isinstance(_bc[0], list) else []
            _nk = []
            if v.get('g0'):                                                 # [12i] vùng NHÃN gốc (nới lên 0,9 chiều cao: mũi tên \vec cao hơn của LaTeX) — nhãn đã kiểm ở khung (vị trí, cỡ); kiểm kê không chặn vì KIỂU CHỮ
                try:
                    import khung as _kh5
                    for n_ in _kh5.tach(pkg / 'media' / 'fig' / f'{f}.png', None, bool(v.get('nen_xam')))['nhan']:
                        if n_.get('chac'): b_ = n_['bbox']; h_ = b_[3] - b_[1]; _nk.append([b_[0] - 2, b_[1] - int(0.9 * h_) - 2, b_[2] + 2, b_[3] + 2])
                except Exception as e_:                                     # [03b] không im lặng: kiểm kê chạy KHÔNG trừ vùng nhãn gốc -> có thể báo thừa
                    st[f]['qa'].append(f'{f} QA CHƯA KIỂM ĐƯỢC: vùng nhãn gốc (khung.tach lỗi {type(e_).__name__}) — kiểm kê có thể báo nhầm ở chỗ nhãn')
            r = kiemke.kiem(pkg, f, wd, list(bv) + _bc + _nk)               # [12i] + vùng chú thích `bo_chu` + vùng nhãn gốc
            for q in r['qa']: st[f]['qa'].append(f'{f} QA {q}')
            if bv: st[f]['qa'].append(f'{f} QA vùng bỏ kiểm kê: {v["kiemke_ly_do"]}')
            if r['loi']:
                step(st, f, 'kiemke', False, '; '.join(r['loi']))
                khac_goc(st, f, v, 'kiểm kê', f'{f}: KIỂM KÊ — mực gốc chưa có trong bản vẽ ({len(r["loi"])} chỗ):\n  - ' + '\n  - '.join(r['loi'][:8]) +
                    f'\n  xem {r["png"]} (đỏ = gốc có, bản vẽ không có; cam = bản vẽ thừa). Thêm nhãn/nét/cung thiếu trong {script.name}; '
                    f'chỉ khi đó là nền/trang trí của gốc: figplan `kiemke_bo_vung: [[x0,y0,x1,y1]]` + `kiemke_ly_do` (G2/G14)')
            if not r['loi']: step(st, f, 'kiemke', True, f'thặng dư {r["tong"]} px ({r["ty_le"]:.2%}); {len(r["qa"])} dòng QA')
        set_main_ref(pkg, f, 'tex'); step(st, f, 'install')
    elif cat == 'dung':   # [12a] DỰNG THEO ĐỀ (dung.py, QUY_TAC G20): tham số của đề ở CFG/dung.yaml; máy khớp bố cục + tự kiểm + so đề với gốc
        rc, o = sh([PY, T / 'dung.py', 've', pkg.resolve(), '--cfg', cfg.resolve(), f])
        if rc: step(st, f, 'dung', False, o[-300:]); die(f'{f}: dung.py dừng:\n{o[-900:]}')
        if 'NGOÀI MẪU' in o:   # [12c] hình chưa có mẫu: CHỜ VẼ — không cài, không coi là xong; gate chặn tới khi đổi cat sang loại 6/11/sgk (QUY_TAC mục 0)
            ly = next((l.split('NGOÀI MẪU', 1)[1].split('->')[0].strip() for l in o.split('\n') if 'NGOÀI MẪU' in l), '')
            step(st, f, 'dung', False, 'CHỜ VẼ ' + ly); die(f'{f}: CHỜ VẼ — ngoài mẫu dung.py {ly}; đổi figplan `cat` theo VIEC_MODEL mục 4: hình khối/vectơ -> việc 3 `python3 tools/g0_dan.py GOI {f} --cfg CFG`; hình khác -> việc 5 `cat: tay`')
        st[f]['qa'] += [f'{f} QA G20 ' + l.strip()[3:].strip() for l in o.split('\n') if l.strip().startswith('QA:')]
        step(st, f, 'dung', True, '; '.join(l.strip() for l in o.split('\n') if 'khớp ĐỀ–GỐC' in l or 'KHỚP đáp án' in l or 'so nét' in l)[:300])
        nhan_tex(pkg, f, v, st, 0.4 if 'ĐẠT (kho, đã duyệt)' in o else 1.0)   # [29a] hình lắp lại từ kho: người dùng đã duyệt, chỉ chặn nhãn đè thật · [24e] hình dựng theo đề cũng qua nhancheck (L12_C5_2_4 FIG024: nhãn A(0;0;0) bị nét đè mà máy không chặn)
        set_main_ref(pkg, f, 'tex'); step(st, f, 'install')
    elif cat == 'bo':   # [02e] ảnh không còn trong main.tex (phần bị bỏ theo D1 đã duyệt): không vẽ, không so sánh; ảnh gốc vẫn ở media/fig/
        need(v, 'ly_do', f, 'bo')
        _m = [l for l in (pkg / 'main.tex').read_text(encoding='utf-8').split('\n') if not l.lstrip().startswith('%')]
        if any(re.search(r'fig/%s\b' % f, l) for l in _m): die(f'{f}: cat bo nhưng main.tex vẫn dùng {f} — bỏ `bo` hoặc xóa chỗ dùng')
        step(st, f, 'bo', True, v['ly_do'])
    elif cat == 'tay':   # [14c] TikZ vẽ tay ở CFG: chép vào fig/ mỗi lượt -> nhancheck -> cài
        need(v, 'file', f, 'tay'); src = cfg / v['file']
        if not src.exists(): die(f'{f}: tay — không có {src}')
        shutil.copy(src, pkg / 'fig' / f'{f}.tex')
        for k in v.get('kem') or []:
            if not (cfg / k).exists(): die(f'{f}: tay — thiếu file kèm {cfg / k}')
            shutil.copy(cfg / k, pkg / 'fig' / pathlib.Path(k).name)
        import taylint as TL   # [14f] kiểu trình bày hình vẽ tay (góp ý người dùng 4DE3)
        te = TL.check(src.read_text(encoding='utf-8'), v.get('tay_cho_phep') or {}, goc_co_mau=goc_co_mau(pkg, f), toan=False)   # [23b] gốc có màu -> bản vẽ tay phải có màu
        if te:
            msg = '; '.join('%s %s (%s)' % e for e in te); step(st, f, 'tay', False, msg)
            die(f'{f}: {msg} — sửa {src} (QUY_TAC G21 mục trình bày); bắt buộc giữ: figplan `tay_cho_phep: {{MÃ: "lý do"}}`')
        kiem_toan_tay(pkg, cfg, f, v, src, st)
        step(st, f, 'tay', True, f'{v["file"]} (loai_goc={v.get("loai_goc", "11")})')
        nhan_tex(pkg, f, v, st)
        set_main_ref(pkg, f, 'tex'); step(st, f, 'install')
    elif cat == 'kho':   # [25d] bản đã được người dùng duyệt, lấy từ kho_hinh/: chép nguyên, không kiểm lại kiểu vẽ
        need(v, 'file', f, 'kho')
        if not (cfg / v['file']).exists(): die(f'{f}: kho — không có {cfg / v["file"]}')
        shutil.copy(cfg / v['file'], pkg / 'fig' / f'{f}.tex'); step(st, f, 'kho', True, str(v.get('nguon', '')))
        set_main_ref(pkg, f, 'tex'); step(st, f, 'install')
    elif cat in ('co_san', '1', '2', '3', '4', '5'):
        if not fig_outputs(pkg, f) and cat != '1': die(f'{f}: loại {cat} nhưng không có fig/{f}.tex|png')
        step(st, f, 'co_san', True, f'loai_goc={v.get("loai_goc", cat)}')
        if cat in ('2', '3', '4') and (pkg / 'fig' / f'{f}.tex').exists(): nhan_tex(pkg, f, v, st)   # [14c] bảng/BBT/biểu đồ TikZ cũng kiểm đè chữ
    else:
        die(f'{f}: cat "{cat}" không hợp lệ (6–11, co_san, 1–5)')
    st[f]['out_hash'] = out_hash(pkg, f); st[f]['run_at'] = time.time()
    if st[f].get('compared_hash') != st[f]['out_hash']: st[f].pop('compared_hash', None)   # kết quả y hệt -> giữ lần so sánh cũ


def cmd_run(a):
    pkg, cfg = pathlib.Path(a.pkg), pathlib.Path(a.cfg); plan = load_plan(cfg); st = load_state(pkg); st['_cfg'] = str(cfg.resolve())
    figs = a.fig.split(',') if a.fig else sorted(plan)
    bad = [f for f in figs if not plan.get(f) or str(plan[f].get('cat')) not in CATS]
    if bad: die(f'chưa điền/sai `cat`: {bad}')
    import loai_hinh   # [12h] báo sớm hình đi đường cũ (gate sẽ CHẶN) trước khi tốn công chạy
    for e in loai_hinh.kiem(pkg, cfg, {f: plan[f] for f in figs})[0]: print('LOẠI CŨ', e)
    (pkg / 'fig').mkdir(exist_ok=True)   # [06m] gói chưa có fig/ (vd. mọi hình là imgprint fallback) -> FileNotFoundError khi cài
    # [25r] chạy song song từng hình (công cụ con độc lập, mỗi hình một thư mục làm việc); main.tex sửa tuần tự ở cuối
    global _DEFER
    from concurrent.futures import ThreadPoolExecutor
    _DEFER, fails = [], []
    jobs = max(1, min(a.jobs or (os.cpu_count() or 2), len(figs)))
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        futs = {f: ex.submit(run_fig, pkg, cfg, f, plan[f], st) for f in figs}
        for f in figs:
            try: futs[f].result()
            except SystemExit as e: fails.append(str(e)); st.get(f, {}).pop('out_hash', None)
            except Exception as e: fails.append(f'{f}: {type(e).__name__}: {e}'); st.get(f, {}).pop('out_hash', None)
    defer, _DEFER = _DEFER, None
    bad = {x.group(1) for m in fails for x in [re.search(r'(FIG\d+)', m)] if x}   # [12c] thông báo có tiền tố 'figflow LỖI:'
    for pk, f, kind in defer:
        if f not in bad: set_main_ref(pk, f, kind)
    save_state(pkg, st)
    for f in figs:
        if f in bad: continue
        s = st[f]; print(f'{f}: loại {plan[f]["cat"]} -> {" -> ".join(s["steps"])}' + (f'  QA: {len(s["qa"])}' if s.get('qa') else ''))
        for q in s.get('qa', []): print('     ', q)
    if fails:
        print('\n'.join(fails)); sys.exit(f'figflow run: {len(fails)} hình lỗi (các hình khác đã cài)')


# ------------------------------------------------------------------ 4. compare
def auto_items(pkg, f, s):
    """[31i] mục checklist máy tự quyết được (QUY_TAC mục 6) -> {mục: lý do}. Chỉ điền TRUE khi chắc; còn lại để người/model nhìn."""
    out = {}
    tex = (pkg / 'fig' / f'{f}.tex').read_text(encoding='utf-8') if (pkg / 'fig' / f'{f}.tex').exists() else None
    if (tex is not None or anh_moi(pkg, f)) and any(p.stem == f for p in originals(pkg)):
        out['so_hieu'] = 'fig/%s.* cùng số ảnh gốc media/fig/%s' % (f, f)
    if tex is None: return out
    labs = ' '.join(re.findall(r'node\s*(?:\[[^\]]*\])?\s*(?:at\s*\([^)]*\))?\s*(?:\[[^\]]*\])?\s*\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}', tex))
    if not re.search(r'[0-9]|-|−|_|\^|\\frac|\\sqrt', labs.replace('\\prime', '')):
        out['dau_chi_so'] = 'nhãn không có số, dấu −, chỉ số'
    if not re.search(r'->|-\{?(?:Stealth|Latex|latex|>)|\\vec|overrightarrow|arrows?=', tex):
        out['vecto_chieu_dung'] = 'hình không có mũi tên/vectơ'
    if not re.search(r'\$\s*[xyz]\s*\$|\{\s*\$?[xyz]\$?\s*\}', tex):
        out['truc_nhan_dung'] = 'hình không có nhãn trục x/y/z'
    td = (s.get('steps') or {}).get('toa_do')
    if isinstance(td, dict) and 'ĐẠT' in str(td.get('info', '')) and not any('khác đề' in q or 'khác tọa độ' in q for q in s.get('qa', [])):
        out['quan_he_toan'] = 'tọa độ đề ĐẠT (coord_check), không có QA khác đề'
    return out


def cmd_compare(a):
    from PIL import Image, ImageOps, ImageDraw
    pkg, cfg = pathlib.Path(a.pkg), pathlib.Path(a.cfg); plan = load_plan(cfg); st = load_state(pkg); qd = qa_dir(pkg)
    allf = [f for f in sorted(plan) if f in st and st[f].get('steps') and str(plan[f].get('cat')) != 'bo']
    if not allf: die('chưa có hình nào chạy `run`')
    ck_p = qd / 'CHECKLIST.yaml'
    ck0 = (yaml.safe_load(ck_p.read_text(encoding='utf-8')) or {}) if ck_p.exists() else {}
    # [25x] tiết kiệm token: mặc định chỉ dựng trang so sánh cho hình MỚI ĐỔI (checklist cũ còn khớp hash thì bỏ qua)
    figs = allf if getattr(a, 'tat_ca', False) else [f for f in allf if (ck0.get(f) or {}).get('_hash') != st[f].get('out_hash')
                                                     or any((ck0.get(f) or {}).get(k) is None for k in CHECK_ITEMS)]
    if getattr(a, 'fig', None):                                         # [12i] --fig F1,F2: chỉ so các hình này (không dựng lại cả gói)
        chon = [x.strip() for x in a.fig.split(',') if x.strip()]
        thieu_ = [x for x in chon if x not in allf]
        if thieu_: die(f'compare --fig: {",".join(thieu_)} chưa chạy `run` (figflow.py run PKG --cfg CFG --fig F)')
        figs = chon
    if not figs:
        for f in allf: st[f]['compared_hash'] = st[f].get('out_hash')
        save_state(pkg, st); print('so sánh: không có hình mới đổi (checklist còn khớp)'); return
    if not getattr(a, 'fig', None):
        for old in qd.glob('SO_SANH_*.png'): old.unlink()
    td = pathlib.Path(tempfile.mkdtemp(prefix='ff_cmp_'))
    for d in ('fig', 'media'): shutil.copytree(pkg / d, td / d)
    shutil.copy(_sty(pkg), td)
    pre = (pkg / 'main.tex').read_text(encoding='utf-8').split('\\begin{document}')[0]
    pre = '\n'.join(l for l in pre.split('\n') if not l.startswith('%[') and 'fancy' not in l)
    if 'mathdb' not in pre: pre += '\n\\usepackage{mathdb}\n'
    body = []
    for f in figs:
        if (pkg / 'fig' / f'{f}.tex').exists(): body.append('\\clearpage\\noindent\\input{fig/%s}' % f)
        elif anh_moi(pkg, f): body.append('\\clearpage\\noindent\\includegraphics[width=12cm]{fig/%s}' % anh_moi(pkg, f).name)
        else: body.append('\\clearpage\\noindent (không có bản vẽ)')
    (td / 't.tex').write_text(pre + '\\pagestyle{empty}\\begin{document}\n' + '\n'.join(body) + '\n\\end{document}\n', encoding='utf-8')
    rc, o = sh(['xelatex', '-interaction=nonstopmode', 't.tex'], cwd=td)
    if not (td / 't.pdf').exists(): die('biên dịch trang so sánh lỗi:\n' + o[-800:])
    sh(['pdftoppm', '-r', '150', '-png', 't.pdf', 'q'], cwd=td)
    pages = sorted(td.glob('q-*.png')); rows = []
    for f, pg in zip(figs, pages):
        im = Image.open(pg).convert('RGB'); bb = ImageOps.invert(im).getbbox(); im = im.crop(bb) if bb else im
        og = Image.open(next(p for p in originals(pkg) if p.stem == f)).convert('RGBA'); w = Image.new('RGBA', og.size, 'white'); w.alpha_composite(og)
        og = w.convert('RGB'); s = min(im.height / og.height, 600 / og.width); og = og.resize((max(1, int(og.width * s)), max(1, int(og.height * s))))
        R = Image.new('RGB', (og.width + im.width + 40, max(og.height, im.height) + 28), 'white')   # [11g] trang so sánh IN MÀU
        R.paste(og, (0, 26)); R.paste(im, (og.width + 40, 26)); dr = ImageDraw.Draw(R)
        dr.text((4, 4), f'{f}  cat {st[f].get("cat")}  -  GOC (trai) | MOI (phai)', fill=(0, 0, 0)); dr.line([(og.width + 20, 20), (og.width + 20, R.height)], fill=(128, 128, 128))
        rows.append(R)
    sheets = []
    nhom_ = [[x] for x in range(len(rows))] if getattr(a, 'fig', None) else [list(range(i, min(i + 4, len(rows)))) for i in range(0, len(rows), 4)]
    for gi, idx in enumerate(nhom_):
        part = [rows[x] for x in idx]; W = max(r.width for r in part); H = sum(r.height + 16 for r in part)
        S = Image.new('RGB', (W, H), 'white'); y = 0
        for r in part: S.paste(r, (0, y)); y += r.height + 16
        p = qd / (f'SO_SANH_{figs[idx[0]]}.png' if getattr(a, 'fig', None) else f'SO_SANH_{gi + 1:02d}.png'); S.save(p); sheets.append(p)
        print(f'  {p.name}: ' + ', '.join(figs[x] for x in idx))        # [12i] trang nào chứa hình nào
    ck = dict(ck0)
    for f in allf:
        if f not in figs: st[f]['compared_hash'] = st[f].get('out_hash')
    for f in figs:
        items = CHECK_ITEMS + (['huong_vat'] if str(st[f].get('cat')) in ('7', '9') else [])
        old = ck.get(f) or {}
        if old.get('_hash') != st[f].get('out_hash'): old = {}          # hình đổi -> phải xem lại từ đầu
        ck[f] = {**{k: old.get(k) for k in items}, '_hash': st[f].get('out_hash'), 'ghi_chu': old.get('ghi_chu')}
        auto = auto_items(pkg, f, st[f])                                   # [31i] mục máy kiểm được -> điền sẵn
        for k, why in auto.items():
            if k in ck[f] and ck[f][k] is None: ck[f][k] = True
        ck[f]['_tu_dong'] = auto or None
        st[f]['compared_hash'] = st[f].get('out_hash')
    ck_p.write_text('# Xem SO_SANH_*.png rồi điền true/false từng mục; false phải có ghi_chu. Hình đổi sau khi so sánh -> mục bị xóa.\n'
                    + yaml.safe_dump(ck, allow_unicode=True, sort_keys=True), encoding='utf-8')
    save_state(pkg, st)
    print(f'so sánh ({len(figs)} hình đổi: {",".join(figs)}):', ', '.join(p.name for p in sheets))
    for f in figs:
        con = [k for k, v in ck[f].items() if not k.startswith('_') and k != 'ghi_chu' and v is None]
        print(f'  {f}: máy điền sẵn {sorted((ck[f].get("_tu_dong") or {}))} · CẦN NHÌN: {con}')
    print('xem xong (NGƯỜI DÙNG duyệt): figflow.py duyet PKG --cfg CFG ' + ','.join(figs) + ' --nguoi-dung "<lời người dùng>" [--sai FIG:muc:ghi_chu]')


# ------------------------------------------------------------------ 5. gate
def thieu_da_thu(f, v, da_giao=()):
    """[10a] để ảnh (11 fallback imgprint) là lối thoát CUỐI: hình có yếu tố toán phải khai `da_thu` (đường đã thử + dòng CHẶN cuối);
    trước: khai `ly_do: "het ngan sach"` là qua (model yếu chọn ngay). Hình đã duyệt ở gói giao (CHECKLIST_duyet) miễn."""
    if str(v.get('cat')) != '11' or v.get('fallback') != 'imgprint' or v.get('khong_yeu_to_toan') or f in da_giao: return None
    if len(str(v.get('da_thu') or '').strip()) >= 15: return None
    return (f'{f}: để ảnh (fallback imgprint) phải khai `da_thu: "<đường đã thử: g0_dan/dung/tay> — <dòng CHẶN cuối cùng>"` '
            f'(chưa thử vẽ thì đổi `cat` theo dòng lenh/goi_y); hình để ảnh sẽ thành mục CHỜ NGƯỜI DÙNG')


def gate_errors(pkg, cfg):
    errs, warns = [], []
    plan = load_plan(cfg); st = load_state(pkg)
    ck_p = qa_dir(pkg) / 'CHECKLIST.yaml'; ck = (yaml.safe_load(ck_p.read_text(encoding='utf-8')) or {}) if ck_p.exists() else {}
    main = (pkg / 'main.tex').read_text(encoding='utf-8')
    _dg = cfg / 'CHECKLIST_duyet.yaml'; da_giao = set((yaml.safe_load(_dg.read_text(encoding='utf-8')) or {}).keys()) if _dg.exists() else set()   # [10a] hình đã duyệt ở gói giao
    req = {'6': ['regularize_audit', 'regularize_apply', 'toa_do', 'geo_check', 'install'], '7': ['scene_icons', 'install'],
           '8': ['scene_tikz', 'install'], '9': ['imgprint_photo', 'crop_photo', 'script', 'install'], '10': ['imgprint', 'install'],
           '11': ['install'], 'sgk': ['script', 'nhan', 'install'], 'dung': ['dung', 'nhan', 'install'], 'co_san': ['co_san'], 'tay': ['tay', 'nhan', 'install'], 'bo': ['bo'], 'kho': ['kho', 'install']}
    for o in originals(pkg):
        f = o.stem; v = plan.get(f) or {}; cat = str(v.get('cat'))
        if f'{f}.' not in main and f'{f}}}' not in main and f not in plan: continue   # [11e] ảnh mồ côi: phần chứa nó đã bị bỏ (regex fix_source) -> không đòi phân loại
        if cat not in CATS: errs.append(f'{f}: chưa phân loại trong figplan.yaml'); continue
        s = st.get(f)
        if not s: errs.append(f'{f}: chưa chạy `run`'); continue
        steps = s.get('steps', {})
        _np = lambda d: {k: x for k, x in (d or {}).items() if k not in ('qa_da_bao', 'cau', 'goi_y', 'hien_tai', 'spec_co_san', 'lenh', 'da_thu', 'nguoi_dung_giu_anh', 'qh_khac_goc')}  # [25x] khóa ghi chú không bắt chạy lại
        if s.get('plan') is not None and _np(s.get('plan')) != _np(v): errs.append(f'{f}: figplan đổi sau lần `run` cuối — chạy lại `run`')
        need_ = req.get(cat, ['co_san']) + (['g0'] if cat == 'sgk' and v.get('g0') else [])
        cho = (steps.get('dung') or {}).get('info', '') if cat == 'dung' else ''
        if cho.startswith('CHỜ VẼ'): errs.append(f'{f}: {cho} — hình ngoài mẫu dung.py, CHƯA vẽ (VIEC_MODEL mục 4: việc 3 `g0_dan.py GOI {f} --cfg CFG` hoặc việc 5 `cat: tay`)'); continue
        miss = [k for k in need_ if k not in steps or (isinstance(steps[k], dict) and not steps[k].get('ok'))]
        if miss: errs.append(f'{f} (loại {cat}): thiếu bước {miss}')
        if cat == 'bo': continue
        if s.get('out_hash') != out_hash(pkg, f): errs.append(f'{f}: fig/{f}.* bị sửa sau `run` (sửa spec/script rồi chạy lại, không sửa tay — G11)')
        if s.get('compared_hash') != out_hash(pkg, f): errs.append(f'{f}: chưa `compare` sau lần chạy cuối')
        c = ck.get(f) or {}
        if c.get('_hash') != out_hash(pkg, f): errs.append(f'{f}: checklist không khớp bản hiện tại — chạy `compare`, xem lại')
        else:
            items = [k for k in c if not k.startswith('_') and k != 'ghi_chu']
            todo = [k for k in items if c[k] is None]; no = [k for k in items if c[k] is False]
            if todo: errs.append(f'{f}: checklist chưa điền {todo}')
            if no and not c.get('ghi_chu'): errs.append(f'{f}: checklist có mục false {no} mà không có ghi_chu')
        if cat == '8' and v.get('diem_khop_loi_giai') is not True: errs.append(f'{f}: loại 8 — đối chiếu dòng `diem:` với lời giải rồi khai `diem_khop_loi_giai: true`')
        e_ = thieu_da_thu(f, v, da_giao)
        if e_: errs.append(e_)
        if s.get('qa') and v.get('qa_da_bao') is not True: errs.append(f'{f}: còn {len(s["qa"])} dòng QA của công cụ — báo người dùng rồi khai `qa_da_bao: true`')
        if cat in ('6', '7', '8', '9', '11') and v.get('fallback') != 'imgprint':
            if re.search(r'\\includegraphics(\[[^\]]*\])?\{(?:media/)?fig/%s(\.\w+)?\}' % f, main):
                errs.append(f'{f}: main.tex vẫn chèn ảnh của {f} thay vì \\input{{fig/{f}}}')
            if '\\input{fig/%s}' % f not in main: errs.append(f'{f}: main.tex không có \\input{{fig/{f}}}')
        if cat == 'co_san': warns.append(f'{f}: co_san (loại gốc {v.get("loai_goc", "?")}) — chưa qua figflow, report ghi rõ')
    for p in (pkg / 'fig').glob('FIG*.tex'):
        if not any(o.stem == p.stem for o in originals(pkg)): errs.append(f'{p.name}: không có ảnh gốc cùng số (G7)')
    try:   # [12h] gỡ dần đường chồng lấn (loai_hinh.py, QUY_TAC mục 3.0): hình có mẫu dựng theo đề không đi đường cũ
        import loai_hinh; e2, q2 = loai_hinh.kiem(pkg, cfg, plan); errs += e2; warns += q2
    except Exception as e: errs.append(f'loai_hinh: không kiểm được đường vẽ ({type(e).__name__}: {e})')
    return errs, warns


def cmd_gate(a):
    pkg, cfg = pathlib.Path(a.pkg), pathlib.Path(a.cfg)
    errs, warns = gate_errors(pkg, cfg)
    for w in warns: print('CẢNH BÁO', w)
    for e in errs: print('CHẶN   ', e)
    print('figflow gate:', 'ĐẠT' if not errs else f'{len(errs)} mục CHẶN')
    sys.exit(1 if errs else 0)


# ------------------------------------------------------------------ 6. report
TOOL = {'dung': 'dựng theo ĐỀ (dung.py, G20) · tự kiểm + so đề–gốc', 'sgk': 'kiểu SGK (sgk_tikz) · cautruc + nhancheck ĐẠT', '6': 'geo_tikz + geo_regularize', '7': 'scene_icons', '8': 'scene_tikz', '9': 'ảnh chụp (imgprint) + sơ đồ TikZ (script)',
        '10': 'imgprint (ảnh chụp thuần)', '11': 'TikZ tay (script)', 'co_san': 'có sẵn từ lượt trước (chưa qua figflow)', 'kho': 'bản đã duyệt lấy từ kho hình', 'tay': 'TikZ vẽ tay (G21) · nhancheck ĐẠT', 'bo': 'không vẽ: ảnh thuộc phần ĐỀ đã bỏ (D1)'}


def cmd_report(a):
    pkg, cfg = pathlib.Path(a.pkg), pathlib.Path(a.cfg); plan = load_plan(cfg); st = load_state(pkg)
    main = (pkg / 'main.tex').read_text(encoding='utf-8')
    ck_p = qa_dir(pkg) / 'CHECKLIST.yaml'; ck = (yaml.safe_load(ck_p.read_text(encoding='utf-8')) or {}) if ck_p.exists() else {}
    print('## Hình (figflow)')
    for f in sorted(plan):
        v = plan[f] or {}; cat = str(v.get('cat')); s = st.get(f, {}); rid, lab = record_of(main, f)
        if rid and lab: lab = f"{lab} ({str(rid).split('.')[-1]})"     # [31i] Câu 2 (TN02) / Câu 2 (TLN02)
        tool = TOOL.get(cat, f'loại {cat} (tab_tex/bbt_tikz/graph_tikz)')
        if cat == '11' and v.get('fallback') == 'imgprint': tool = f'imgprint (không vẽ được: {v.get("ly_do")})'
        extra = []
        if cat == '6' and isinstance(s.get('steps', {}).get('toa_do'), dict): extra.append(s['steps']['toa_do'].get('info', ''))
        if s.get('qa'): extra.append('QA: ' + '; '.join(q.split('QA', 1)[-1].strip() for q in s['qa']))
        if (ck.get(f) or {}).get('ghi_chu'): extra.append(ck[f]['ghi_chu'])
        if v.get('ghi_chu'): extra.append(v['ghi_chu'])
        print(f'- {f} · {lab or "-"} · {tool}' + (' · ' + ' · '.join(extra) if extra else ''))



def cmd_duyet(a):
    """[25x] điền checklist sau khi XEM ảnh so sánh: mọi mục = true cho các hình nêu; --sai FIG:muc:ghi_chu để đánh false."""
    nd = (a.nguoi_dung or '').strip()
    if len(nd) < 2 or nd.startswith('<'):   # [10a] duyệt hình là việc của NGƯỜI DÙNG: bắt buộc chép lời duyệt của họ
        die('duyet: thiếu --nguoi-dung "<lời duyệt của người dùng>" — chỉ chạy SAU KHI người dùng xem PDF so sánh và trả lời. '
            'Model không tự duyệt: DỪNG, gửi PDF, chờ người dùng')
    pkg, cfg = pathlib.Path(a.pkg), pathlib.Path(a.cfg); st = load_state(pkg); ck_p = qa_dir(pkg) / 'CHECKLIST.yaml'
    ck = (yaml.safe_load(ck_p.read_text(encoding='utf-8')) or {}) if ck_p.exists() else {}
    figs = sorted(ck) if a.figs == 'all' else a.figs.split(',')
    for f in figs:
        if f not in ck: die(f'{f}: chưa có trong checklist — chạy compare trước')
        if ck[f].get('_hash') != st.get(f, {}).get('out_hash'): die(f'{f}: hình đã đổi sau compare — chạy compare lại')
        for k in ck[f]:
            if not k.startswith('_') and k != 'ghi_chu': ck[f][k] = True
        if a.ghi_chu: ck[f]['ghi_chu'] = a.ghi_chu
        ck[f]['_nguoi_dung'] = nd[:200]
    for item in a.sai or []:
        f, k, note = item.split(':', 2); ck[f][k] = False; ck[f]['ghi_chu'] = note
    ck_p.write_text('# điền bằng figflow.py duyet\n' + yaml.safe_dump(ck, allow_unicode=True, sort_keys=True), encoding='utf-8')
    print(f'duyệt: {len(figs)} hình')

def sosanh_pdf(pkg, out_pdf, figs=None):
    """[14d] PDF duyệt hình: mỗi hình một trang, ẢNH GỐC (media/fig) | ẢNH MỚI (fig/F.tex hoặc fig/F.png), tiêu đề = FIG · câu · ID."""
    pkg = pathlib.Path(pkg).resolve(); main = (pkg / 'main.tex').read_text(encoding='utf-8')
    pre = '\n'.join(l for l in main.split('\\begin{document}')[0].split('\n') if not l.startswith('%'))
    cau = {}
    for m in re.finditer(r'\\begin\{(ex|lythuyet)\}\{([^}]*)\}(.*?)\\end\{\1\}', main, re.S):   # [22c] + khối lý thuyết
        lab = re.search(r'%\[source_label:\s*([^\]]*)\]', m.group(3))
        for f in re.findall(r'fig/(FIG\d+)', m.group(3)): cau.setdefault(f, f'{lab.group(1).strip() if lab else ("lý thuyết" if m.group(1) == "lythuyet" else "")} · {m.group(2)}')
    goc = {p.stem: p for p in sorted((pkg / 'media' / 'fig').glob('FIG*.*'))}
    figs = figs or sorted(f for f in goc if f in cau or anh_moi(pkg, f) or (pkg / 'fig' / f'{f}.tex').exists())   # [22c] MỌI hình (cả imgprint, loại 10)
    try:                                                                 # [24d] gói V1 chưa bọc record: lấy số câu/bài đọc từ đề
        import dung
        for f, m_ in dung.de_bai(pkg).items(): cau.setdefault(f, re.sub(r'^P\d+\.', '', str(m_[0])))
    except Exception as e: print(f'sosanh: không đọc được số câu ({e})')
    td = pathlib.Path(tempfile.mkdtemp(prefix='sosanh_'))
    for d in ('fig', 'media'):                                            # [23b] chép thật: xelatex chạy cách ly không đọc qua liên kết tắt
        if (pkg / d).is_dir(): shutil.copytree(pkg / d, td / d)
    sty = pkg / 'mathdb.sty' if (pkg / 'mathdb.sty').exists() else T / 'mathdb.sty'; shutil.copy(sty, td / 'mathdb.sty')
    try: kq = yaml.safe_load((pkg / 'QA' / 'dung' / 'ket_qua.yaml').read_text(encoding='utf-8')) or {}
    except Exception: kq = {}
    try: stt = load_state(pkg)
    except Exception: stt = {}
    sys.path.insert(0, str(T)); import gocsai
    def tex_an(t): return re.sub(r'([_%&#$])', r'\\\1', str(t)).replace('°', r'\ensuremath{^\circ}').replace('≈', r'\ensuremath{\approx}').replace('→', r'\ensuremath{\to}')
    def chu(t): return tex_an(re.sub(r'[{}]', '', str(t).replace('\\', '/')).replace('^', '\x00').replace('~', ' ')).replace('\x00', r'\^{}')
    b = []; sai = []; tay = {}                                            # [01b] nói rõ hình nào vẽ tay, máy đã kiểm gì, hình nào bỏ mẫu
    try:
        import loai_hinh; pl = {f: (stt.get(f) or {}).get('plan') or {} for f in stt if not f.startswith('_')}
        tay = {f: f'có mẫu {m} ({k or "chưa thử dựng"}) nhưng vẽ tay: {l or "không ghi lý do"}' for f, m, k, l in loai_hinh.tay_co_mau(stt.get('_cfg') or pkg / 'cfg', pl)[1] if f in figs}
    except Exception as e: print(f'sosanh: không lập được danh sách hình bỏ mẫu ({e})')
    for f in figs:
        k_ = kq.get(f) or {}; s_ = stt.get(f) or {}                    # [25f] MỌI đường vẽ: khai tay (dung.yaml / figplan `goc_sai`) hoặc QA máy nói gốc sai đề
        ld = gocsai.ly_do(list(s_.get('qa') or []) + list(k_.get('qa') or []), k_.get('goc_sai') or (s_.get('plan') or {}).get('goc_sai'))
        if ld: sai.append((f, ld))
        nhac = (r'\noindent\fcolorbox{red}{red!6}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule}{\color{red}\textbf{HÌNH GỐC VẼ KHÔNG ĐÚNG, NÊN VẼ THEO NỘI DUNG TOÁN.}'
                r'\par\footnotesize\color{black}' + ''.join(r'\textbullet~%s\par ' % tex_an(x) for x in ld) + r'}}\par\medskip') if ld else ''
        kt_ = s_.get('kiem_toan')
        if kt_ is not None and kt_.get('da') != ['bảng']:
            nhac += r'\noindent{\footnotesize\color{%s}Vẽ tay. %s}\par\smallskip ' % (('black!60', 'Máy đã kiểm: ' + chu('; '.join(kt_['da'])) + '.') if kt_.get('da') else ('orange!80!black', r'\textbf{Máy chưa kiểm được phần toán của hình này, cần nhìn kỹ.}'))
            if kt_.get('bo'): nhac += r'\noindent{\footnotesize\color{orange!80!black}Cho qua: %s}\par\smallskip ' % chu('; '.join(f'{k}: {x}' for k, x in kt_['bo'].items()))
        if f in tay: nhac += r'\noindent{\footnotesize\color{orange!80!black}%s}\par\smallskip ' % chu(tay[f])
        new = (r'\resizebox{\linewidth}{!}{\input{fig/%s}}' % f) if (pkg / 'fig' / f'{f}.tex').exists() else \
              (r'\includegraphics[width=\linewidth]{fig/%s}' % anh_moi(pkg, f).name if anh_moi(pkg, f) else r'\textit{(chưa có hình mới)}')
        b += [r'\clearpage\noindent\textbf{%s} — %s\par\medskip' % (f, cau.get(f, '').replace('_', r'\_')) + nhac,
              r'\noindent\begin{minipage}[t]{0.47\textwidth}\centering\textit{ẢNH GỐC}\par\smallskip\includegraphics[width=\linewidth,height=0.7\textheight,keepaspectratio]{media/fig/%s}\end{minipage}\hfill' % goc[f].name,
              r'\begin{minipage}[t]{0.50\textwidth}\centering\textit{ẢNH MỚI}\par\smallskip %s\end{minipage}' % new]
    if tay:
        b = [r'\noindent\textbf{%d HÌNH CÓ MẪU NHƯNG VẼ TAY}\par\medskip' % len(tay)] + [r'\noindent\textbf{%s} — {\small %s}\par\smallskip ' % (f, chu(x)) for f, x in tay.items()] + [r'\bigskip '] + b
        print(f'sosanh: {len(tay)} hình có mẫu nhưng vẽ tay (trang đầu): ' + ', '.join(tay))
    if sai:                                                              # [25f] trang đầu: danh sách hình gốc sai, đọc ngay
        tt = [r'\noindent{\color{red}\large\textbf{%d HÌNH GỐC VẼ KHÔNG ĐÚNG, NÊN VẼ THEO NỘI DUNG TOÁN}}\par\medskip' % len(sai)]
        tt += [r'\noindent\textbf{%s} — %s\par\smallskip{\small %s}\par\medskip' % (f, cau.get(f, '').replace('_', r'\_'), ''.join(r'\textbullet~%s\par ' % tex_an(x) for x in ld)) for f, ld in sai]
        b = tt + b
        print(f'sosanh: {len(sai)} hình GỐC VẼ KHÔNG ĐÚNG (khung đỏ + trang đầu): ' + ', '.join(f for f, _ in sai))
    if 'mathdb' not in pre: pre += '\n\\usepackage{mathdb}\n'            # [24d] gói V1 chưa nạp mathdb (TikZ, màu) -> trước đây cột ẢNH MỚI in rỗng
    (td / 'ss.tex').write_text(pre + '\n\\begin{document}\n' + '\n'.join(b) + '\n\\end{document}\n', encoding='utf-8')
    subprocess.run(['xelatex', '-interaction=nonstopmode', 'ss.tex'], cwd=td, capture_output=True, timeout=600)
    if not (td / 'ss.pdf').exists(): die('sosanh: biên dịch lỗi, xem ' + str(td / 'ss.log'))
    log_ = (td / 'ss.log').read_text(encoding='utf-8', errors='replace'); loi_ = [x for x in log_.split('\n') if x.startswith('! ')]; tr_ = re.search(r'Output written on .*?\((\d+) pages?', log_.replace('\n', ''))
    if loi_ or not tr_ or int(tr_.group(1)) < len(figs): die(f'sosanh: PDF KHÔNG dùng được — {len(loi_)} lỗi TeX, {tr_.group(1) if tr_ else 0} trang cho {len(figs)} hình' + (f'; lỗi đầu: {loi_[0][:200]}' if loi_ else '') + f'. Xem {td / "ss.log"}')   # [24d] trước đây lỗi vẫn báo xong
    shutil.copy(td / 'ss.pdf', out_pdf); shutil.rmtree(td, ignore_errors=True)
    print(f'sosanh: {len(figs)} hình -> {out_pdf}')


def cmd_sosanh(a):
    pkg = pathlib.Path(a.pkg)
    sosanh_pdf(pkg, pathlib.Path(a.out) if a.out else pkg.parent / (re.sub(r'_V\d+$', '', pkg.resolve().name) + '_so_sanh_hinh.pdf'),
               a.fig.split(',') if a.fig else None)
    try: import kho_hinh; kho_hinh.ghi_gui(pkg, pathlib.Path(a.cfg) if a.cfg else None, a.fig.split(',') if a.fig else sorted(p.stem for p in (pkg / 'fig').glob('FIG*.tex')))   # [30f] giữ bản đang gửi cho sổ lỗi hình
    except Exception as e: print(f'sosanh: không chụp được bản đã gửi ({e})')
    try: import mau_kho; mau_kho.soi(pkg, a.fig.split(',') if a.fig else None)   # [31a] nhãn xa vật nó ghi: cảnh báo, không chặn
    except Exception as e: print(f'sosanh: không soi được nhãn ({e})')


def goc_co_mau(pkg, f):
    """[23b] Anh goc (media/fig/<f>.*) co mau ro (>= 0,3% diem anh bao hoa, khong tinh vien/tron xam) -> True. Loi doc anh -> False."""
    try:
        import numpy as np
        from PIL import Image
        p = next(iter(sorted((pkg / 'media' / 'fig').glob(f + '.*'))), None)
        if p is None or p.suffix.lower() not in ('.png', '.jpg', '.jpeg'): return False
        a = np.asarray(Image.open(p).convert('RGB')).astype(int)
        return float(((a.max(2) - a.min(2)) > 60).mean()) >= 0.003
    except Exception as e: chua_kiem(f, 'gốc có màu không (MAU_GOC)', e); return False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    for n, fn in (('plan', cmd_plan), ('run', cmd_run), ('compare', cmd_compare), ('gate', cmd_gate), ('report', cmd_report)):
        q = sp.add_parser(n); q.add_argument('pkg'); q.add_argument('--cfg', required=True); q.set_defaults(fn=fn)
        if n == 'compare': q.add_argument('--tat-ca', dest='tat_ca', action='store_true', help='dựng lại trang so sánh cho MỌI hình'); q.add_argument('--fig', help='[12i] chỉ so các hình này (F1,F2) -> SO_SANH_<F>.png')
        if n == 'run': q.add_argument('--fig'); q.add_argument('--jobs', type=int, help='số hình chạy song song (mặc định = số CPU)')
    q = sp.add_parser('duyet'); q.add_argument('pkg'); q.add_argument('figs'); q.add_argument('--cfg', required=True)
    q.add_argument('--ghi-chu', dest='ghi_chu'); q.add_argument('--sai', action='append'); q.set_defaults(fn=cmd_duyet)
    q.add_argument('--nguoi-dung', dest='nguoi_dung', help='[10a] BẮT BUỘC: lời duyệt của người dùng (chép nguyên văn)')
    q = sp.add_parser('sosanh'); q.add_argument('pkg'); q.add_argument('--fig'); q.add_argument('--out'); q.add_argument('--cfg'); q.set_defaults(fn=cmd_sosanh)   # [14d] PDF gốc | mới
    q = sp.add_parser('grid'); q.add_argument('pkg'); q.add_argument('figs'); q.add_argument('--scale', type=int, default=4); q.set_defaults(fn=cmd_grid)
    a = ap.parse_args(); a.fn(a)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
