def solve_sqrt_iterative(target: float, tol: float = 1e-12, max_iter: int = 100):
    if target < 0:
        raise ValueError("target 必須大於或等於 0")
    if target == 0:
        return 0.0, []

    x = target if target >= 1.0 else 1.0
    history = []

    for step in range(1, max_iter + 1):
        next_x = 0.5 * (x + target / x)
        err = abs(next_x - x)
        history.append((step, next_x, err))
        x = next_x
        if err < tol:
            break

    return x, history


if __name__ == "__main__":
    target = 2.0
    root, history = solve_sqrt_iterative(target)
    print(f"目標: sqrt({target})")
    for step, val, err in history:
        print(f"第 {step:2d} 次迭代: x = {val:.12f}, 誤差 = {err:.3e}")
    print(f"最終近似值: {root:.12f}")
