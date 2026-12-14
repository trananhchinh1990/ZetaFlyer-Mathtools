"""[UD1B] Bảng xét dấu / biến thiên vẽ lại bằng bbt_tikz (TikZ thuần). Giữ nguyên số/nhãn/dấu của hình gốc (kể cả chỗ gốc sai: khai fig_allow ở fixes.yaml)."""
import bbt_tikz as B

FIGS = {}

# Ví dụ 19 (A15, người dùng chọn A 2026-11-06): hàng f(x)−g(x) = x⁴−4x², dấu + 0 − 0 − 0 + (gốc ghi nhãn "−4x²", thiếu số 0)
FIGS['FIG012'] = ('Bảng xét dấu x⁴ − 4x² (A15)', B.table(
    [r'$-\infty$', '$-2$', '$0$', '$2$', r'$+\infty$'],
    [B.sign('$x^{4}-4x^{2}$', ['', '+', '0', '-', '0', '-', '0', '+', ''], h=1.0)],
    width=15.5, label_w=2.4, x_h=1.0))

# Ví dụ 20 (A16, người dùng chọn A 2026-11-06): f(x)=eˣ−x−1: x −∞, 0, +∞; f'(x) − 0 +; f(x) +∞ ↘ 0 ↗ +∞ (gốc thiếu −∞, f(−∞) ghi −∞)
import sympy as _sp
_x = _sp.Symbol('x')
FIGS_A = {}
FIGS_A['FIG013'] = ('BBT f(x) = eˣ − x − 1 (A16)', B.table(
    [r'$-\infty$', '$0$', r'$+\infty$'],
    [B.sign("$f'(x)$", ['', '-', '0', '+', ''], h=1.0),
     B.var('$f(x)$', [('+', r'$+\infty$'), ('-', '$0$'), ('+', r'$+\infty$')], h=2.2)],
    width=11.1, label_w=1.8, x_h=1.0, fn=_sp.exp(_x) - _x - 1))

# Bài 4.14b: x: 0, 1, 2; f(x)-g(x): − 0 +
FIGS['FIG019'] = ('Bảng xét dấu f(x) − g(x)', B.table(
    ['$0$', '$1$', '$2$'],
    [B.sign('$f(x)-g(x)$', ['', '-', '0', '+', ''], h=1.1)],
    width=10.1, label_w=3.0, x_h=1.1))

FIGS['FIG013'] = ('BBT f(x) (giữ như gốc)', B.table(
    ['', '$0$', r'$+\infty$'],
    [B.sign("$f'(x)$", ['', '-', '0', '+', ''], h=1.0),
     B.var('$f(x)$', [('+', r'$-\infty$'), ('-', '$0$'), ('+', r'$+\infty$')], h=2.2)],
    width=11.1, label_w=1.8, x_h=1.0))
