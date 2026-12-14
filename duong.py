#!/usr/bin/env python3
"""duong.py — [07g] ĐƯỜNG THẲNG của hình gốc, đo từ lớp nét (`lop.py`, đã bỏ chữ màu, giữ nét trên miền tô).
  liền: Hough xác suất trên xương nét (khe ≤ 9 px) -> gộp đoạn thẳng hàng (≤ 2,5°, ≤ 2,2 px) -> độ phủ mực dọc đường (≥ 0,9 = liền)
  đứt : mỗi gạch = mảng mực nhỏ dài (≤ 30 px) -> RANSAC trên tâm gạch (đường qua nhiều gạch nhất, ≤ 2 px, cùng hướng),
        khe > 90 px tách thành hai nét — không phụ thuộc khe gạch nên nét đứt cắt qua nét khác vẫn liền một đường
  đỉnh: giao hai đường mà giao điểm nằm trên (hoặc ≤ 6 px ngoài) cả hai đường.
    python3 tools/duong.py GOI F [--gan x,y]    -> bảng đường + đỉnh; ảnh QA/figflow/work/F/F_duong.png (xanh liền, cam đứt, chấm đỏ = đỉnh)
Giới hạn (giai đoạn 2): đường cong/elip không ra ở đây (dùng donet.elip_khop); ảnh scan mờ có thể tách một nét đứt làm hai khúc.
"""
import sys, math, pathlib
import numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lop
from skimage.morphology import skeletonize


def ang(s): return math.degrees(math.atan2(s[3] - s[1], s[2] - s[0])) % 180


def do(a):
    """a RGB -> (lines: list (p, q, kieu, so_lieu)), dinh: list (x, y, i, j))"""
    L = lop.tach(a); m = L['net'] | L['net_mau']
    lines = []
    sk=skeletonize(cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))>0).astype(np.uint8)*255
    seg=cv2.HoughLinesP(sk,1,np.pi/720,18,minLineLength=14,maxLineGap=9)
    if seg is None: raise SystemExit('duong.do: không tìm thấy nét thẳng nào trên ảnh (ảnh trống/nền đen? xem media/fig) — [22b]')
    seg=seg.reshape(-1,4).astype(float)
    # gộp đoạn thẳng hàng: cùng hướng (≤2°) và khoảng cách đường ≤2 px, chồng/khe ≤ 12 px
    def ang(s): return math.degrees(math.atan2(s[3]-s[1],s[2]-s[0]))%180
    used=[False]*len(seg); lines=[]
    order=np.argsort(-np.hypot(seg[:,2]-seg[:,0],seg[:,3]-seg[:,1]))
    for i in order:
        if used[i]: continue
        grp=[seg[i]]; used[i]=True; changed=True
        while changed:
            changed=False
            P=np.vstack([np.r_[g[:2]] for g in grp]+[np.r_[g[2:]] for g in grp]); c=P.mean(0); _,_,vt=np.linalg.svd(P-c); u=vt[0]; n=np.array([-u[1],u[0]])
            t=(P-c)@u; t0,t1=t.min(),t.max()
            for j in order:
                if used[j]: continue
                s=seg[j]; q=np.array([s[:2],s[2:]])
                if abs(((math.degrees(math.atan2(u[1],u[0]))-ang(s))+90)%180-90)>2.5: continue
                if np.abs((q-c)@n).max()>2.2: continue
                tq=(q-c)@u
                if tq.max()<t0-12 or tq.min()>t1+12: continue
                grp.append(s); used[j]=True; changed=True
        P=np.vstack([g[:2] for g in grp]+[g[2:] for g in grp]); c=P.mean(0); _,_,vt=np.linalg.svd(P-c); u=vt[0]; t=(P-c)@u
        # phủ mực dọc đường -> liền/đứt
        tt=np.arange(t.min(),t.max(),1.0); xy=c+np.outer(tt,u); xi=np.clip(np.round(xy[:,0]).astype(int),0,a.shape[1]-1); yi=np.clip(np.round(xy[:,1]).astype(int),0,a.shape[0]-1)
        mm=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8))[yi,xi]; cov=mm.mean()
        if t.max()-t.min()>=25 and cov>.9: lines.append((c+u*t.min(),c+u*t.max(),'liền',round(float(cov),2)))
    m = m.astype(np.uint8)
    n,lb,st,cen=cv2.connectedComponentsWithStats(m)
    G=[]  # gạch: tâm, hướng, dài
    for i in range(1,n):
        if st[i,4]<6 or max(st[i,2],st[i,3])>30: continue
        ys,xs=np.nonzero(lb==i); P=np.c_[xs,ys].astype(float); c=P.mean(0); _,sv,vt=np.linalg.svd(P-c,full_matrices=False)
        if sv[0]<1.8*max(sv[1],.3): continue
        G.append((c,vt[0],float(np.ptp((P-c)@vt[0]))))
    C=np.array([g[0] for g in G]); U=np.array([g[1] for g in G]); con=np.ones(len(G),bool); chains=[]
    while con.sum()>=3:
        best=None; idx=np.nonzero(con)[0]
        for i in idx:
            for j in idx:
                if j<=i: continue
                v=C[j]-C[i]; dd=np.linalg.norm(v)
                if dd<5: continue
                u=v/dd; nv=np.array([-u[1],u[0]])
                if abs(U[i]@nv)>0.3 or abs(U[j]@nv)>0.3: continue
                inl=idx[(np.abs((C[idx]-C[i])@nv)<=2.0)&(np.abs(U[idx]@nv)<=0.3)]
                if best is None or len(inl)>len(best): best=inl
        if best is None or len(best)<3: break
        P=C[best]; c=P.mean(0); _,_,vt=np.linalg.svd(P-c); u=vt[0]; t=np.sort((P-c)@u)
        # cắt chỗ khe quá lớn (> 60 px): hai nét đứt khác nhau cùng phương
        parts=np.split(t,np.nonzero(np.diff(t)>90)[0]+1)
        for t_ in parts:
            if len(t_)>=3: lines.append((c+u*t_[0],c+u*t_[-1],'đứt',len(t_)))
        con[best]=False
    dinh = []
    for i in range(len(lines)):
        for j in range(i + 1, len(lines)):
            p, q = lines[i][:2]; r, s = lines[j][:2]; d1, d2 = q - p, s - r
            den = d1[0] * d2[1] - d1[1] * d2[0]
            if abs(den) < 1e-6 * np.linalg.norm(d1) * np.linalg.norm(d2) or abs(den) / (np.linalg.norm(d1) * np.linalg.norm(d2)) < math.sin(math.radians(8)): continue
            t = ((r - p)[0] * d2[1] - (r - p)[1] * d2[0]) / den; w = ((r - p)[0] * d1[1] - (r - p)[1] * d1[0]) / den
            if -6 / np.linalg.norm(d1) <= t <= 1 + 6 / np.linalg.norm(d1) and -6 / np.linalg.norm(d2) <= w <= 1 + 6 / np.linalg.norm(d2):
                X = p + t * d1; dinh.append((float(X[0]), float(X[1]), i, j))
    return lines, dinh


def bang(lines, dinh, gan=None, R=25):
    def gan_dt(p, q):
        if gan is None: return True
        d = q - p; t = np.clip((np.array(gan) - p) @ d / (d @ d), 0, 1); return np.linalg.norm(p + t * d - np.array(gan)) <= R
    out = [f"{sum(l[2] == 'liền' for l in lines)} đường liền, {sum(l[2] == 'đứt' for l in lines)} đường đứt, {len(dinh)} giao"]
    for k, (p, q, kieu, sl) in enumerate(lines):
        if gan_dt(p, q): out.append(f"  đường {k} {kieu}: ({p[0]:.1f}; {p[1]:.1f}) – ({q[0]:.1f}; {q[1]:.1f}) · dài {np.linalg.norm(q - p):.0f} · hướng {math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 180:.1f}°")
    for x, y, i, j in dinh:
        if gan is None or math.dist((x, y), gan) <= R: out.append(f"  giao đường {i} × {j}: ({x:.1f}; {y:.1f})")
    return '\n'.join(out)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    pkg, f = pathlib.Path(sys.argv[1]), sys.argv[2]
    gan = tuple(map(float, sys.argv[sys.argv.index('--gan') + 1].split(','))) if '--gan' in sys.argv else None
    a = lop.anh(pkg / 'media' / 'fig' / f'{f}.png'); lines, dinh = do(a)
    print(bang(lines, dinh, gan))
    im = cv2.cvtColor((255 - (255 - a.mean(2)) * .3).astype(np.uint8), cv2.COLOR_GRAY2RGB)
    for k, (p, q, kieu, _) in enumerate(lines):
        cv2.line(im, tuple(map(int, p)), tuple(map(int, q)), (0, 80, 230) if kieu == 'liền' else (240, 120, 0), 2)
        cv2.putText(im, str(k), tuple(map(int, (p + q) / 2)), cv2.FONT_HERSHEY_SIMPLEX, .4, (0, 0, 0), 1)
    for x, y, *_ in dinh: cv2.circle(im, (int(x), int(y)), 3, (220, 0, 0), -1)
    out = pkg / 'QA' / 'figflow' / 'work' / f; out.mkdir(parents=True, exist_ok=True)
    from PIL import Image; Image.fromarray(im).save(out / f'{f}_duong.png'); print('->', out / f'{f}_duong.png')
