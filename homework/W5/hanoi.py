def hanoi_recursive(n, src="A", aux="B", dst="C", moves=None):
    if moves is None:
        moves = []
    if n == 0:
        return moves
    hanoi_recursive(n - 1, src, dst, aux, moves)
    moves.append((src, dst))
    hanoi_recursive(n - 1, aux, src, dst, moves)
    return moves


def hanoi_iterative(n, src="A", aux="B", dst="C"):
    moves = []
    stack = [(n, src, aux, dst, False)]
    while stack:
        k, s, a, d, moved_base = stack.pop()
        if k == 0:
            continue
        if moved_base:
            moves.append((s, d))
        else:
            # 後進先出：反序推入以維持正確搬移順序
            stack.append((k - 1, a, s, d, False))
            stack.append((1, s, a, d, True))
            stack.append((k - 1, s, d, a, False))
    return moves


if __name__ == "__main__":
    r_moves = hanoi_recursive(3)
    i_moves = hanoi_iterative(3)
    assert r_moves == i_moves
    print(f"步數: {len(r_moves)}, 路徑: {r_moves}")
