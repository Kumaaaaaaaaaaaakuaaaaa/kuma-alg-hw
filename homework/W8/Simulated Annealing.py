import math
import random


def tour_length(tour, dist):
    n = len(tour)
    return sum(dist[tour[i]][tour[(i + 1) % n]] for i in range(n))


def solve_tsp_simulated_annealing(dist, t_start=50.0, t_end=1e-3, alpha=0.99, seed=42):
    rng = random.Random(seed)
    n = len(dist)
    current = list(range(n))
    rng.shuffle(current)
    current_len = tour_length(current, dist)

    best, best_len = current[:], current_len
    temp = t_start

    while temp > t_end:
        i, j = sorted(rng.sample(range(n), 2))
        candidate = current[: i + 1] + current[i + 1 : j + 1][::-1] + current[j + 1 :]
        cand_len = tour_length(candidate, dist)
        delta = cand_len - current_len

        if delta < 0 or rng.random() < math.exp(-delta / temp):
            current, current_len = candidate, cand_len
            if current_len < best_len:
                best, best_len = current[:], current_len
        temp *= alpha

    return best, best_len


if __name__ == "__main__":
    dist = [
        [0, 2, 9, 10, 7],
        [2, 0, 6, 4, 3],
        [9, 6, 0, 8, 5],
        [10, 4, 8, 0, 6],
        [7, 3, 5, 6, 0],
    ]
    tour, length = solve_tsp_simulated_annealing(dist)
    print("模擬退火法:", tour, "總距離:", length)
