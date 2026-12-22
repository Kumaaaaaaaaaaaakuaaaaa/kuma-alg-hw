def tour_length(tour, dist):
    n = len(tour)
    return sum(dist[tour[i]][tour[(i + 1) % n]] for i in range(n))


def solve_tsp_greedy(dist, start=0):
    n = len(dist)
    visited = {start}
    tour = [start]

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
    tour, length = solve_tsp_greedy(dist)
    print("貪婪演算法:", tour, "總距離:", length)
