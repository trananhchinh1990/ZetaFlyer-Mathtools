"""bieuthuc.py — tính biểu thức số AN TOÀN, dùng chung cho mọi công cụ (thay các chỗ `eval` rải rác).

    import bieuthuc as BT
    BT.tinh('2*sqrt(3)/x', {'sqrt': math.sqrt, 'x': 1.5})      # -> số
    c = BT.bien_dich('x**2 - 1'); BT.chay(c, {'x': 2})           # biên dịch một lần, chạy nhiều lần (đồ thị)

Chỉ cho phép: số, chuỗi (làm khóa W['AB']), tên, + - * / // % **, so sánh, and/or/not, a if c else b,
gọi hàm, chỉ số x[k], thuộc tính không bắt đầu bằng `_` (sp.sqrt), bộ/danh sách.
Cấm: lambda, comprehension, gán, tên hoặc thuộc tính bắt đầu bằng `_` (chặn lối thoát qua __class__ …), `__builtins__`.
Biểu thức bị cấm -> ValueError. Tên chưa khai -> NameError như eval thường (khoi_dd dựa vào điều này).
"""
import ast

_CHO = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.BoolOp, ast.Compare, ast.IfExp, ast.Call, ast.keyword,
        ast.Constant, ast.Name, ast.Load, ast.Subscript, ast.Attribute, ast.Tuple, ast.List, ast.Slice,
        ast.operator, ast.unaryop, ast.boolop, ast.cmpop)


def bien_dich(expr, ten='<bieuthuc>'):
    s = str(expr).strip()
    try: cay = ast.parse(s, mode='eval')
    except SyntaxError as e: raise ValueError(f'biểu thức sai cú pháp `{s}`: {e.msg}') from None
    for n in ast.walk(cay):
        if not isinstance(n, _CHO): raise ValueError(f'biểu thức `{s}` có thành phần không cho phép: {type(n).__name__}')
        if isinstance(n, ast.Name) and n.id.startswith('_'): raise ValueError(f'biểu thức `{s}`: tên `{n.id}` không cho phép')
        if isinstance(n, ast.Attribute) and n.attr.startswith('_'): raise ValueError(f'biểu thức `{s}`: thuộc tính `{n.attr}` không cho phép')
        if isinstance(n, ast.Constant) and not isinstance(n.value, (int, float, complex, str)): raise ValueError(f'biểu thức `{s}`: hằng không cho phép')
    return compile(cay, ten, 'eval')


def chay(code, env):
    return eval(code, {'__builtins__': {}}, env)


def tinh(expr, env=None, ten='<bieuthuc>'):
    return chay(bien_dich(expr, ten), dict(env or {}))
