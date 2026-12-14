"""Dung bang bien thien / bang xet dau bang TikZ thuan (khong can tkz-tab), dung cho fix-source.

    import bbt_tikz as B
    tex = B.table([r'$-\\infty$', '$-1$', r'$+\\infty$'], [
        B.sign(r"$f'(x)$", ['', '-', '0', '+', '']),               # 2n-1 o: diem, khoang, diem, ..., diem
        B.var('$f(x)$', [('+', r'$+\\infty$'), ('-', '$1$'), ('+', r'$+\\infty$')]),
        B.text('$u$', ['', '$3$', '']),                               # n o, dat tai cac diem
    ], width=10)

var(): moi diem (muc, chu) voi muc '+' (tren), '-' (duoi), 'm' (giua), so 0..1 (0 = tren, 1 = duoi) hoac None (bo qua);
mui ten noi cac diem lien tiep khac None. Them `between=[(i, muc, chu)]` de dat chu giua diem i va i+1
(vd. moc chen them tren mui ten). `notes=[(x_cm, y_cm, chu)]` de ghi chu tu do (toa do trong bang).
[4B] `bars=[i]`: hai vach dung tai diem i (ham khong xac dinh); o var tai i: ('|', (muc, chu_trai), (muc, chu_phai)).
[2026-10-19 opt] `fn=` (bieu thuc sympy cua ham o hang var): may tu kiem tra dau dao ham, so 0, gia tri/gioi han tai moc,
chieu mui ten (verify_fig.check_bbt). Luon kiem tra chu de nhau / tran o (do kich thuoc that bang XeLaTeX).
Ket qua la Tikz (chuoi) co .issues; fix_source gom vao QA/FIG_CHECK.md. Khong khai bao fn -> ghi chu "chua kiem tra so lieu".
"""


def sign(label, cells, h=0.9):
    return {'type': 'sign', 'label': label, 'cells': cells, 'h': h}


def var(label, points, h=2.0, between=None):
    return {'type': 'var', 'label': label, 'cells': points, 'h': h, 'between': between or []}


def text(label, cells, h=0.9):
    return {'type': 'text', 'label': label, 'cells': cells, 'h': h}


def _table_tex(xs, rows, width=10.0, label_w=1.5, x_h=0.9, xlabel='$x$', notes=None, font=r'\small', bars=(), pad=(0.6, 0.6)):
    n = len(xs)
    x0, x1 = label_w + pad[0], width - pad[1]
    P = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)] if n > 1 else [(x0 + x1) / 2]
    H = x_h + sum(r['h'] for r in rows)
    o = [r'\begin{tikzpicture}[x=1cm,y=1cm,font=%s,>=Stealth]' % font,
         r'\draw (0,0) rectangle (%.2f,%.2f);' % (width, -H),
         r'\draw (%.2f,0)--(%.2f,%.2f);' % (label_w, label_w, -H),
         r'\node at (%.2f,%.2f) {%s};' % (label_w / 2, -x_h / 2, xlabel)]
    for p, t in zip(P, xs):
        o.append(r'\node at (%.2f,%.2f) {%s};' % (p, -x_h / 2, t))
    y = -x_h
    for k, r in enumerate(rows):
        o.append(r'\draw (0,%.2f)--(%.2f,%.2f);' % (y, width, y))
        top, bot = y, y - r['h']; mid = (top + bot) / 2
        o.append(r'\node at (%.2f,%.2f) {%s};' % (label_w / 2, mid, r['label']))
        if r['type'] == 'sign':
            pos = []
            for i in range(2 * n - 1):
                pos.append(P[i // 2] if i % 2 == 0 else (P[i // 2] + P[i // 2 + 1]) / 2)
            cells = r['cells']
            assert len(cells) == 2 * n - 1, 'sign(): can 2n-1 o (diem, khoang, diem, ...)'
            for p, t in zip(pos, cells):
                if t: o.append(r'\node at (%.2f,%.2f) {$%s$};' % (p, mid, t) if not t.startswith('$') else r'\node at (%.2f,%.2f) {%s};' % (p, mid, t))
        elif r['type'] == 'text':
            for p, t in zip(P, r['cells']):
                if t: o.append(r'\node at (%.2f,%.2f) {%s};' % (p, mid, t))
        else:
            _lv = {'+': top - 0.35, '-': bot + 0.35, 'm': mid}
            lv = type('L', (), {'__getitem__': lambda _, k: _lv[k] if k in _lv else top - 0.35 - (r['h'] - 0.7) * float(k)})()
            names = []   # [4B] o tai diem gian doan: ('|', (muc_trai, chu_trai), (muc_phai, chu_phai))
            for i, (p, c) in enumerate(zip(P, r['cells'])):
                if c is None: names.append(None); continue
                if c[0] == '|':
                    (lL, tL), (lR, tR) = c[1], c[2]
                    nL, nR = 'r%dp%dL' % (k, i), 'r%dp%dR' % (k, i)
                    if tL is not None: o.append(r'\node[inner sep=2pt,anchor=east] (%s) at (%.2f,%.2f) {%s};' % (nL, p - 0.1, lv[lL], tL or r'\phantom{0}'))
                    if tR is not None: o.append(r'\node[inner sep=2pt,anchor=west] (%s) at (%.2f,%.2f) {%s};' % (nR, p + 0.1, lv[lR], tR or r'\phantom{0}'))
                    names.append((nL if tL is not None else None, nR if tR is not None else None)); continue
                level, t = c
                nm = 'r%dp%d' % (k, i)
                if level in ('+', '-') and t and 'frac' in t:   # [14c] nhãn cao (phân số) ở mép hàng: neo mép trên/dưới để không chạm đường kẻ ngang
                    o.append(r'\node[inner sep=2pt,anchor=%s] (%s) at (%.2f,%.2f) {%s};' % ('north' if level == '+' else 'south', nm, p, top - 0.10 if level == '+' else bot + 0.10, t))
                else:
                    o.append(r'\node[inner sep=2pt] (%s) at (%.2f,%.2f) {%s};' % (nm, p, lv[level], t or r'\phantom{0}'))
                names.append((nm, nm))
            prev = None
            for nn in names:
                if nn is None: continue
                inn, out = nn
                if prev and inn: o.append(r'\draw[->,shorten <=3pt,shorten >=3pt] (%s) -- (%s);' % (prev, inn))
                prev = out
            for i, level, t in r['between']:
                o.append(r'\node[fill=white,inner sep=1pt] at (%.2f,%.2f) {%s};' % ((P[i] + P[i + 1]) / 2, lv[level], t))
        y = bot
    for i in bars:   # [4B] hai vach dung tai diem khong xac dinh (tiem can dung), tu hang y' xuong het bang
        for d in (-0.05, 0.05):
            o.append(r'\draw (%.2f,%.2f)--(%.2f,%.2f);' % (P[i] + d, -x_h, P[i] + d, -H))
    for xx, yy, t in notes or []:
        o.append(r'\node at (%.2f,%.2f) {%s};' % (xx, yy, t))
    o.append(r'\end{tikzpicture}')
    return '\n'.join(o)


def _layout(xs, rows, width, label_w, x_h, xlabel, font, bars, pad=(0.6, 0.6), want_pad=False):
    try:
        import labelsize
    except Exception:
        return []
    n = len(xs); x0, x1 = label_w + pad[0], width - pad[1]
    P = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)] if n > 1 else [(x0 + x1) / 2]
    txt = list(xs) + [xlabel] + [r['label'] for r in rows]
    for r in rows:
        for c in r['cells']:
            if isinstance(c, str): txt.append(c if c.startswith('$') else '$%s$' % c)
            elif c and c[0] == '|': txt += [q[1] for q in c[1:] if q and q[1]]
            elif c: txt.append(c[1])
    S = labelsize.sizes([t for t in txt if t], font)
    W = lambda t: S.get(t, (0.3, 0.3))[0] + 0.08
    if want_pad:   # [opt] le trai/phai du cho nhan rong nhat o moc dau / moc cuoi (vd. -48 000)
        def ends(i):
            ws = [W(xs[i])]
            for r in rows:
                if r['type'] == 'sign': c = r['cells'][0 if i == 0 else -1]
                else: c = r['cells'][i] if i < len(r['cells']) else None
                if isinstance(c, str) and c: ws.append(W(c if c.startswith('$') else '$%s$' % c))
                elif c and c[0] != '|' and c[1]: ws.append(W(c[1]))
            return max(ws)
        return (max(0.6, ends(0) / 2 + 0.15), max(0.6, ends(n - 1) / 2 + 0.15))
    iss = []
    def chk(items, where):   # items: (trai, phai, chu) tren cung mot hang/muc
        items = sorted(items)
        for a, b in zip(items, items[1:]):
            if a[1] > b[0] + 0.02:
                iss.append({'level': 'LỖI', 'code': 'bbt_overlap', 'msg': f'{where}: "{a[2]}" đè "{b[2]}" — tăng width'})
        for a in items:
            if a[0] < label_w + 0.03: iss.append({'level': 'LỖI', 'code': 'bbt_border', 'msg': f'{where}: "{a[2]}" chạm cột nhãn — tăng width'})
            if a[1] > width - 0.03: iss.append({'level': 'LỖI', 'code': 'bbt_border', 'msg': f'{where}: "{a[2]}" tràn mép phải — tăng width'})
    chk([(p - W(t) / 2, p + W(t) / 2, t) for p, t in zip(P, xs) if t], f'hàng {xlabel}')
    for r in [xlabel] + [r['label'] for r in rows]:
        if r and W(r) > label_w + 0.05: iss.append({'level': 'CẢNH BÁO', 'code': 'bbt_label_w', 'msg': f'nhãn hàng "{r}" rộng hơn cột nhãn — tăng label_w'})
    for r in rows:
        if r['type'] == 'var':
            lv = {}
            for i, (p, c) in enumerate(zip(P, r['cells'])):
                if not c: continue
                if c[0] == '|':
                    for side, q in (('L', c[1]), ('R', c[2])):
                        if q and q[1]:
                            w = W(q[1]); a = (p - 0.1 - w, p - 0.1) if side == 'L' else (p + 0.1, p + 0.1 + w)
                            lv.setdefault(q[0], []).append((a[0], a[1], q[1]))
                    continue
                if c[1]: lv.setdefault(c[0], []).append((p - W(c[1]) / 2, p + W(c[1]) / 2, c[1]))
            for k, items in lv.items(): chk(items, f'hàng {r["label"]}')
        elif r['type'] in ('sign', 'text'):
            pos = [P[i // 2] if i % 2 == 0 else (P[i // 2] + P[i // 2 + 1]) / 2 for i in range(2 * n - 1)] if r['type'] == 'sign' else P
            its = []
            for p, c in zip(pos, r['cells']):
                if c: t = c if c.startswith('$') else '$%s$' % c; its.append((p - W(t) / 2, p + W(t) / 2, t))
            chk(its, f'hàng {r["label"]}')
    return iss


def table(xs, rows, width=10.0, label_w=1.5, x_h=0.9, xlabel='$x$', notes=None, font=r'\small', bars=(), fn=None, check=True):
    """Bang bien thien TikZ + kiem tra (xem chu thich dau file). fn: ham so cua hang var (sympy) de kiem tra so lieu."""
    from graph_tikz import Tikz
    pad = (0.6, 0.6); iss = []; w0 = width
    if check:   # [opt] le hai dau theo nhan that; con de nhan -> noi rong (toi da 3 lan x1.12)
        try: pad = _layout(xs, rows, width, label_w, x_h, xlabel, font, bars, want_pad=True) or pad
        except Exception: pass
        for _ in range(4):
            lay = _layout(xs, rows, width, label_w, x_h, xlabel, font, bars, pad)
            if not any(i['level'] == 'LỖI' for i in lay): break
            width *= 1.12
        iss += lay
        if width > w0 + 1e-9: iss.append({'level': 'GHI CHÚ', 'code': 'autofix_width', 'msg': f'tự nới rộng bảng {w0:g} → {width:.1f} cm để tránh đè chữ'})
    tex = _table_tex(xs, rows, width=width, label_w=label_w, x_h=x_h, xlabel=xlabel, notes=notes, font=font, bars=bars, pad=pad)
    if check:
        if fn is not None:
            import verify_fig
            try: iss += verify_fig.check_bbt(fn, xs, rows, bars)
            except Exception as e: iss.append({'level': 'CẢNH BÁO', 'code': 'check_failed', 'msg': f'không kiểm tra được số liệu: {e}'})
        else:
            iss.append({'level': 'GHI CHÚ', 'code': 'no_fn', 'msg': 'chưa khai báo fn= nên máy chưa kiểm tra số liệu BBT'})
    out = Tikz(tex); out.issues = iss
    return out
