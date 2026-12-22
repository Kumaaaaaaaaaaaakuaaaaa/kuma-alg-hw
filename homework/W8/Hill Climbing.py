import random


def tour_length(tour, dist):
    n = len(tour)
    return sum(dist[tour[i]][tour[(i + 1) % n]] for i in range(n))


def solve_tsp_hill_climbing(dist, iterations=1000, seed=42):
    rng = random.Random(seed)
    n = len(dist)
    current = list(range(n))
    rng.shuffle(current)
    current_len = tour_length(current, dist)

    for _ in range(iterations):
        i, j = sorted(rng.sample(range(n), 2))
        neighbor = current[:]
        neighbor[i], neighbor[j] = neighbor[j], neighbor[i]
        neighbor_len = tour_length(neighbor, dist)
        if neighbor_len < current_len:
            current, current_len = neighbor, neighbor_len

    return current, current_len


if __name__ == "__main__":
    dist = [
        [0, 2, 9, 10, 7],
        [2, 0, 6, 4, 3],
        [9, 6, 0, 8, 5],
        [10, 4, 8, 0, 6],
        [7, 3, 5, 6, 0],
    ]
    tour, length = solve_tsp_hill_climbing(dist)
    print("爬山演算法:", tour, "總距離:", length)
