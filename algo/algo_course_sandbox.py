from collections import defaultdict, deque
import heapq

GRID = [                    #定義
    "S.X..",
    ".X.X.",
    "...X.",
    "XX...",
    "...XG",
]

# 0=下, 1=上, 2=右, 3=左
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
INF = 10**9


def find_pos(grid, ch):
    for r, row in enumerate(grid):
        for c, val in enumerate(row):
            if val == ch:
                return (r, c)
    raise ValueError(f"Missing {ch}")


# 1. 狀態擴充 A*（圖論搜尋 + 轉彎懲罰 + 動態封路）
# 找步數少的路，還會盡量幫你少轉彎、避開牆壁 X 與封路
def astar_turn_aware(grid, turn_cost=2, blocked=frozenset()):
    h, w = len(grid), len(grid[0])
    start, goal = find_pos(grid, "S"), find_pos(grid, "G")
    manh = lambda p: abs(p[0] - goal[0]) + abs(p[1] - goal[1])

    pq = [(manh(start), 0, start[0], start[1], -1)]
    best_g = {(start[0], start[1], -1): 0}
    parent = {}
    expanded = 0

    while pq:
        _, g, r, c, d = heapq.heappop(pq)
        state = (r, c, d)
        if g > best_g.get(state, INF):
            continue
        expanded += 1

        if (r, c) == goal:
            path = []
            cur = state
            while cur in parent:
                path.append((cur[0], cur[1]))
                cur = parent[cur]
            path.append(start)
            path.reverse()
            turns = sum(
                1
                for i in range(2, len(path))
                if (path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1])
                != (path[i - 1][0] - path[i - 2][0], path[i - 1][1] - path[i - 2][1])
            )
            return {"cost": g, "turns": turns, "expanded": expanded, "path": path}

        for nd, (dr, dc) in enumerate(DIRS):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < h and 0 <= nc < w) or grid[nr][nc] == "X":
                continue
            if ((r, c), (nr, nc)) in blocked or ((nr, nc), (r, c)) in blocked:
                continue
            step_w = 1 + (turn_cost if (d != -1 and d != nd) else 0)
            ng = g + step_w
            nstate = (nr, nc, nd)
            if ng < best_g.get(nstate, INF):
                best_g[nstate] = ng
                parent[nstate] = state
                heapq.heappush(pq, (ng + manh((nr, nc)), ng, nr, nc, nd))

    return {"cost": -1, "turns": -1, "expanded": expanded, "path": []}


# 2. DP 記憶化：從終點反向算各狀態 (r, c, prev_dir) 到 G 的最少剩餘成本
# 先替整張地圖做好『終點倒推查表』，告訴你從每一格、每個朝向出發，到終點最少還要花多少成本
def dp_suffix_cost_table(grid, turn_cost=2, blocked=frozenset()):
    h, w = len(grid), len(grid[0])
    goal = find_pos(grid, "G")
    memo = {}

    def dfs_dp(r, c, prev_d, visiting):
        if (r, c) == goal:
            return 0
        key = (r, c, prev_d)
        if key in memo:
            return memo[key]
        if key in visiting:
            return INF

        visiting.add(key)
        best = INF
        for nd, (dr, dc) in enumerate(DIRS):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < h and 0 <= nc < w) or grid[nr][nc] == "X":
                continue
            if ((r, c), (nr, nc)) in blocked or ((nr, nc), (r, c)) in blocked:
                continue
            step_w = 1 + (turn_cost if (prev_d != -1 and prev_d != nd) else 0)
            sub = dfs_dp(nr, nc, nd, visiting)
            if sub < INF:
                best = min(best, step_w + sub)
        visiting.remove(key)
        memo[key] = best
        return best

    start = find_pos(grid, "S")
    start_cost = dfs_dp(start[0], start[1], -1, set())
    return start_cost, memo


# 3. 動態封路前後的重算對照
def compare_replanning(grid, turn_cost=2):  # 比較封路前後的展開狀態數與成本
    blocked = {((2, 2), (2, 3)), ((2, 3), (2, 2))}
    before = astar_turn_aware(grid, turn_cost=turn_cost, blocked=frozenset())
    after = astar_turn_aware(grid, turn_cost=turn_cost, blocked=blocked)
    dp_before, _ = dp_suffix_cost_table(grid, turn_cost=turn_cost, blocked=frozenset())
    dp_after, _ = dp_suffix_cost_table(grid, turn_cost=turn_cost, blocked=blocked)
    return {
        "before_expanded": before["expanded"],
        "after_expanded": after["expanded"],
        "before_cost": before["cost"],
        "after_cost": after["cost"],
        "dp_before": dp_before,
        "dp_after": dp_after,
    }


# 4. 反事實錯誤診斷（結合 DP 剩餘成本表）# 一格一格抓出『到底從哪一步開始救不回來』
def diagnose_with_dp(grid, student_path, turn_cost=2, blocked=frozenset()):
    if not student_path:
        return {"step": -1, "pos": None, "tag": "EMPTY_TRACE", "concept": "grid_search"}

    h, w = len(grid), len(grid[0])
    goal = find_pos(grid, "G")
    _, memo = dp_suffix_cost_table(grid, turn_cost=turn_cost, blocked=blocked)

    for idx, (r, c) in enumerate(student_path):
        if not (0 <= r < h and 0 <= c < w):
            return {"step": idx, "pos": (r, c), "tag": "OUT_OF_BOUNDS", "concept": "grid_search"}
        if grid[r][c] == "X":
            return {"step": idx, "pos": (r, c), "tag": "HIT_WALL", "concept": "grid_search"}

        prev_d = -1
        if idx > 0:
            prev_pos = student_path[idx - 1]
            if (prev_pos, (r, c)) in blocked or ((r, c), prev_pos) in blocked:
                return {
                    "step": idx,
                    "pos": (r, c),
                    "tag": "CROSSED_BLOCKED",
                    "concept": "dynamic_replan",
                }
            dr, dc = r - prev_pos[0], c - prev_pos[1]
            prev_d = DIRS.index((dr, dc)) if (dr, dc) in DIRS else -1

        rem = memo.get((r, c, prev_d), INF)
        if rem >= INF and (r, c) != goal:
            return {
                "step": idx,
                "pos": (r, c),
                "tag": "DEAD_END_OR_BLOCKED",
                "concept": "dynamic_replan",
            }

    if student_path[-1] != goal:
        return {
            "step": len(student_path) - 1,
            "pos": student_path[-1],
            "tag": "STOPPED_EARLY",
            "concept": "astar_turn",
        }
    return {
        "step": len(student_path) - 1,
        "pos": student_path[-1],
        "tag": "OK",
        "concept": "astar_turn",
    }


# 5. DAG 拓撲排序（Kahn's Algorithm）確保沒學過基礎，就不會先被推到進階題
def topo_sort_concepts(edges):
    indeg = defaultdict(int)
    adj = defaultdict(list)
    nodes = set()
    for u, v in edges:
        adj[u].append(v)
        indeg[v] += 1
        nodes.update([u, v])
    q = deque(sorted(n for n in nodes if indeg[n] == 0))
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in sorted(adj[u]):
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return order


# 6. 簡化版 BKT 概念掌握度更新把「猜對」跟「粗心」區分開來
def bkt_update(p_known, correct, p_transit=0.15, p_slip=0.1, p_guess=0.2):
    if correct:
        posterior = (p_known * (1 - p_slip)) / (
            p_known * (1 - p_slip) + (1 - p_known) * p_guess
        )
    else:
        posterior = (p_known * p_slip) / (
            p_known * p_slip + (1 - p_known) * (1 - p_guess)
        )
    return posterior + (1 - posterior) * p_transit


if __name__ == "__main__":
    replan = compare_replanning(GRID, turn_cost=2) #證明「封路會改變搜尋與成本」
    print("Replan comparison:", replan)

    bad_trace = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (2, 3)] #模擬學生走到 (2, 3) 跨過封路邊，示範系統怎麼抓出 CROSSED_BLOCKED 與 dynamic_replan
    diag = diagnose_with_dp(
        GRID, bad_trace, turn_cost=2, blocked={((2, 2), (2, 3)), ((2, 3), (2, 2))}
    )
    print("Diagnosis:", diag)

    dag_edges = [
        ("grid_search", "astar_turn"),
        ("grid_search", "dp_memo"),
        ("astar_turn", "dynamic_replan"),
        ("dp_memo", "dynamic_replan"),
    ]
    order = topo_sort_concepts(dag_edges)
    print("DAG order:", order)

    mastery = {k: 0.3 for k in order}
    if diag["concept"] in mastery:
        mastery[diag["concept"]] = round(
            bkt_update(mastery[diag["concept"]], correct=False), 4
        )
    print("Updated mastery:", mastery)
