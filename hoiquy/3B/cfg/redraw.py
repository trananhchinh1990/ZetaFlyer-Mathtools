# FIG001: BBT của F(x) (F' = 2x^2-3x-2): vẽ lại bằng bbt_tikz, bám ảnh gốc (không ghi giá trị cực trị vì gốc để trống).
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bbt_tikz as B
_t = B.table(
    [r'$-\infty$', r'$-\dfrac{1}{2}$', '$2$', r'$+\infty$'],
    [B.sign("$F'(x)$", ['', '+', '0', '-', '0', '+', '']),
     B.var('$F(x)$', [('-', r'$-\infty$'), ('m', ''), ('-', ''), ('+', r'$+\infty$')])],
    width=12.7, fn='2*x**3/3 - 3*x**2/2 - 2*x')
FIGS = {'FIG001': ('BBT của F(x) vẽ lại bằng TikZ (F\'=2x²-3x-2; gốc không ghi giá trị tại x=-1/2 và x=2)', _t)}
