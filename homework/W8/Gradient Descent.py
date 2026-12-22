import math


def tour_length(tour, dist):
    n = len(tour)
    return sum(dist[tour[i]][tour[(i + 1) % n]] for i in range(n))


def sinkhorn(mat, iters=8):
    n = len(mat)
    rows = [[math.exp(x) for x in r] for r in mat]
    for _ in range(iters):
        for i in range(n):
            s = sum(rows[i]) or 1.0
            rows[i] = [v / s for v in rows[i]]
        for j in range(n):
            s = sum(rows[i][j] for i in range(n)) or 1.0
            for i in range(n):
                rows[i][j] /= s
    return rows


def solve_tsp_gradient_descent(dist, steps=200, lr=0.15):
    n = len(dist)
    logits = [[0.0] * n for _ in range(n)]

    for _ in range(steps):
        probs = sinkhorn(logits)
        for i in range(n):
            for j in range(n):
                grad = dist[i][j] if i != j else 100.0
                logits[i][j] -= lr * grad * probs[i][j]

    visited = {0}
    tour = [0]
    while len(tour) < n:
        cur = tour[-1]
        nxt = min((j for j in range(n) if j not in visited), key=lambda j: dist[cur][j])
        tour.append(nxt)
        visited.add(nxt)

    return tour, tour_length(tour, dist)


if __name__ == "__main__":
    dist = [
        [0, 2, 9, 10, 7],
        [2, 0, 6, 4, 3],
        [9, 6, 0, 8, 5],
        [10, 4, 8, 0, 6],
        [7, 3, 5, 6, 0],
    ]
    tour, length = solve_tsp_gradient_descent(dist)
    print("梯度下降法 (鬆弛+解碼):", tour, "總距離:", length)
