"""ve_may.py — [11g] script MÁY cho figflow loại 11 khi figplan khai `may:` (model không viết Python, không đo bằng mắt).

    FIG007: {cat: '11', may: {kieu: thiet_dien, a: 3, b: 2, td: deu, nhan: {'$x$': [641, 308]}}}     -> khoi_td.py
    FIG009: {cat: '11', may: {kieu: thung}}                                                           -> tron_xoay.py
    FIG006: {cat: '11', may: {kieu: thiet_dien, a: 3, b: 2, nhu: FIG007}}      # cùng hình với FIG007 (khác cỡ): dùng lại khai báo nhãn theo tỉ lệ

Số đo máy lưu ở CFG/do/F.yaml (khai báo `may` không đổi thì lần sau dùng lại, không khớp lại). figflow gọi: ve_may.py GOI F.
"""
import sys, os, re, json, pathlib, hashlib
import yaml

T_ = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(T_))
import tay


def rong_pt(pkg, f, v):
    if v.get('rong_pt'): return float(v['rong_pt'])
    cands = [pkg / 'main.tex'] + sorted((pkg / 'QA').glob('main_*.tex')) + [pkg.parent / (pkg.name.replace('_V2', '_V1')) / 'main.tex']
    for p in cands:
        if p.exists():
            m = re.search(r'\\includegraphics\[width=([\d.]+)pt[^\]]*\]\{(?:media/)?fig/%s' % f, p.read_text(encoding='utf-8'))
            if m: return float(m.group(1))
    raise SystemExit(f've_may: không tìm thấy bề rộng in của {f} — khai `may: {{rong_pt: …}}`')


def main():
    pkg = pathlib.Path(sys.argv[1]); f = sys.argv[2]
    cfg = pathlib.Path(os.environ.get('MATHDB_CFG') or pkg / 'cfg')
    plan = yaml.safe_load((cfg / 'figplan.yaml').read_text(encoding='utf-8')); v = dict(plan[f]['may'])
    png = next(p for p in sorted((pkg / 'media' / 'fig').glob(f + '.*')))
    from PIL import Image
    W, H = Image.open(png).size
    if v.get('nhu'):                                   # dùng khai báo của hình mẫu, đổi nhãn theo tỉ lệ cỡ ảnh
        src = dict(plan[v['nhu']]['may']); pm = next(p for p in sorted((pkg / 'media' / 'fig').glob(v['nhu'] + '.*')))
        import khoi_td, numpy as np
        ma, mb = khoi_td.mat_na(khoi_td.anh(pm)), khoi_td.mat_na(khoi_td.anh(png))
        bb = lambda m: (np.nonzero(m)[1].min(), np.nonzero(m)[1].max(), np.nonzero(m)[0].min(), np.nonzero(m)[0].max())
        A, B = bb(ma), bb(mb); sx, sy = (B[1] - B[0]) / (A[1] - A[0]), (B[3] - B[2]) / (A[3] - A[2])
        nh = {k: [B[0] + (p[0] - A[0]) * sx, B[2] + (p[1] - A[2]) * sy] for k, p in (src.get('nhan') or {}).items() if k not in (v.get('bo_nhan') or [])}
        src.update({k: x for k, x in v.items() if k not in ('nhu', 'bo_nhan')}); src['nhan'] = nh; v = src
    key = hashlib.sha1((json.dumps(v, sort_keys=True, default=str) + str(png.stat().st_size)).encode()).hexdigest()[:12]
    dp = cfg / 'do' / f'{f}.yaml'; old = yaml.safe_load(dp.read_text(encoding='utf-8')) if dp.exists() else None
    kq = old['kq'] if old and old.get('key') == key else None
    Tt = tay.Hinh(f, W, H, rong_pt(pkg, f, v))
    if v['kieu'] == 'thiet_dien':
        import khoi_td; kq = khoi_td.ve(Tt, png, v, kq)
        assert kq['iou'] >= khoi_td.IOU_MIN
        print(f'{f}: khối thiết diện — bóng mô hình trùng gốc {kq["iou"]:.1%}, lưới={kq["luoi"]}')
    elif v['kieu'] == 'thung':
        import tron_xoay; kq = tron_xoay.ve(Tt, png, v, kq)
        assert kq['so_dai'] >= 1
        print(f'{f}: thùng — {kq["so_dai"]} đai, {len(kq["van"])} ván, elip nền={"có" if kq.get("elip") else "không"}')
    else: raise SystemExit(f've_may: chưa có kiểu `{v["kieu"]}` (thiet_dien | thung)')
    dp.parent.mkdir(exist_ok=True); dp.write_text(yaml.safe_dump({'key': key, 'kq': kq}, allow_unicode=True, sort_keys=False), encoding='utf-8')
    Tt.ghi(pkg)


if __name__ == '__main__': main()
