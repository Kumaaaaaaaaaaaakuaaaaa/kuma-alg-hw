#題目：智慧農園／魚菜共生循環管路的穩態溶氧（DO）或溫度分佈求解假設有一條串聯 $N = 4$ 個節點的循環管路，兩端連接恆定邊界（左側進水端 $T_0 = 25.0^\circ\text{C}$，右側回流端 $T_{N+1} = 15.0^\circ\text{C}$），並在第 2 個節點（0-based 索引 2）有一個局部加熱或曝氣擾動 $q_2 = +1.0$。
import numpy as np


def generic_iterator(transition_func, is_converged, initial_state, max_iter=1000):
    state = initial_state
    for iteration in range(max_iter):
        next_state = transition_func(state)
        if is_converged(state, next_state, iteration):
            return next_state, iteration + 1
        state = next_state
    print("  [警告] 達到最大迭代次數仍未完全收斂")
    return state, max_iter


def solve_pipe_equilibrium(
    n_nodes: int = 4,
    left_bc: float = 25.0,
    right_bc: float = 15.0,
    source: np.ndarray | None = None,
    omega: float = 0.85,
    tol: float = 1e-6,
    max_iter: int = 2000,
):
    if source is None:
        source = np.zeros(n_nodes, dtype=float)

    def transition(x: np.ndarray) -> np.ndarray:
        x_new = x.copy()
        for i in range(n_nodes):
            left_val = left_bc if i == 0 else x_new[i - 1]
            right_val = right_bc if i == n_nodes - 1 else x[i + 1]
            target = 0.5 * (left_val + right_val) + source[i]
            x_new[i] = (1.0 - omega) * x[i] + omega * target
        return x_new

    converged = lambda old, new, i: np.max(np.abs(new - old)) < tol
    init_state = np.full(n_nodes, 20.0, dtype=float)
    return generic_iterator(transition, converged, init_state, max_iter=max_iter)


if __name__ == "__main__":
    source = np.array([0.0, 0.0, 1.0, 0.0], dtype=float)
    sol, iters = solve_pipe_equilibrium(
        n_nodes=4,
        left_bc=25.0,
        right_bc=15.0,
        source=source,
        omega=0.85,
        tol=1e-6,
    )
    print(f"穩態分佈: {np.round(sol, 6)} (耗時 {iters} 次迭代)")
