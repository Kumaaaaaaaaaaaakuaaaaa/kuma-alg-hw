def simplify(expr):
    if not isinstance(expr, tuple):
        return expr
    op = expr[0]
    args = tuple(simplify(a) for a in expr[1:])

    if op == "+":
        a, b = args
        if a == 0:
            return b
        if b == 0:
            return a
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            return a + b
    elif op == "-":
        a, b = args
        if b == 0:
            return a
        if a == b:
            return 0
    elif op == "*":
        a, b = args
        if a == 0 or b == 0:
            return 0
        if a == 1:
            return b
        if b == 1:
            return a
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            return a * b
    elif op == "/":
        a, b = args
        if a == 0:
            return 0
        if b == 1:
            return a
    elif op == "^":
        base, exp = args
        if exp == 0:
            return 1
        if exp == 1:
            return base
    return (op, *args)


def sym_diff(expr, var="x"):
    if isinstance(expr, (int, float)):
        return 0
    if isinstance(expr, str):
        return 1 if expr == var else 0

    op = expr[0]
    if op == "+":
        _, u, v = expr
        return simplify(("+", sym_diff(u, var), sym_diff(v, var)))
    if op == "-":
        _, u, v = expr
        return simplify(("-", sym_diff(u, var), sym_diff(v, var)))
    if op == "*":
        _, u, v = expr
        return simplify((
            "+",
            ("*", sym_diff(u, var), v),
            ("*", u, sym_diff(v, var)),
        ))
    if op == "/":
        _, u, v = expr
        num = ("-", ("*", sym_diff(u, var), v), ("*", u, sym_diff(v, var)))
        return simplify(("/", num, ("^", v, 2)))
    if op == "^":
        _, u, n = expr
        if not isinstance(n, (int, float)):
            raise ValueError("目前僅支援常數次方微分")
        return simplify(("*", ("*", n, ("^", u, n - 1)), sym_diff(u, var)))
    raise ValueError(f"不支援的運算子: {op}")


if __name__ == "__main__":
    # f(x) = 3*x^2 + 2*x + 5 -> f'(x) = 6*x + 2
    expr = ("+", ("+", ("*", 3, ("^", "x", 2)), ("*", 2, "x")), 5)
    print("d/dx:", sym_diff(expr, "x"))
