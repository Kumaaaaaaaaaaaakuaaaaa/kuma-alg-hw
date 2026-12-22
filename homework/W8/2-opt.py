def tour_length(tour, dist):
    n = len(tour)
    return sum(dist[tour[i]][tour[(i + 1) % n]] for i in range(n))


def solve_tsp_improvement(dist):
    n = len(dist)
    best = list(range(n))
    best_len = tour_length(best, dist)
    improved = True

    while improved:
        improved = False
        for i in range(n - 1):
            for j in range(i + 2, n):
                if i == 0 and j == n - 1:
                    continue
                candidate = best[: i + 1] + best[i + 1 : j + 1][::-1] + best[j + 1 :]
                cand_len = tour_length(candidate, dist)
                if cand_len < best_len:
                    best, best_len = candidate, cand_len
                    improved = True
    return best, best_len


if __name__ == "__main__":
    dist = [
        [0, 2, 9, 10, 7],
        [2, 0, 6, 4, 3],
        [9, 6, 0, 8, 5],
        [10, 4, 8, 0, 6],
        [7, 3, 5, 6, 0],
    ]
    tour, length = solve_tsp_improvement(dist)
    print("改良法 (2-opt):", tour, "總距離:", length)
