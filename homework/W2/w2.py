import math


# 1. T(n) = T(n-1) + 8, T(1) = 1
def t1_rec(n):
    if n == 1:
        return 1
    return t1_rec(n - 1) + 8


def t1_exact(n):
    return 8 * n - 7


# 2. T(n) = 2*T(n-1) + 9, T(1) = 1
def t2_rec(n):
    if n == 1:
        return 1
    return 2 * t2_rec(n - 1) + 9


def t2_exact(n):
    return 10 * (2 ** (n - 1)) - 9


# 3. T(n) = 2*T(n//2) + 1, T(1) = 1 (n 為 2 的冪次)
def t3_rec(n):
    if n == 1:
        return 1
    return 2 * t3_rec(n // 2) + 1


def t3_exact(n):
    return 2 * n - 1


# 4. T(n) = T(n//2) + 1, T(1) = 1 (n 為 2 的冪次)
def t4_rec(n):
    if n == 1:
        return 1
    return t4_rec(n // 2) + 1


def t4_exact(n):
    return int(math.log2(n)) + 1


if __name__ == "__main__":
    print("=== 題目 1 & 2 (n = 1..10) ===")
    for n in range(1, 11):
        assert t1_rec(n) == t1_exact(n), f"t1 mismatch at n={n}"
        assert t2_rec(n) == t2_exact(n), f"t2 mismatch at n={n}"
        print(f"n={n:2d} | T1={t1_rec(n):3d} | T2={t2_rec(n):5d}")

    print("\n=== 題目 3 & 4 (n = 2^k, k = 0..8) ===")
    for k in range(0, 9):
        n = 2**k
        assert t3_rec(n) == t3_exact(n), f"t3 mismatch at n={n}"
        assert t4_rec(n) == t4_exact(n), f"t4 mismatch at n={n}"
        print(f"n={n:3d} (k={k}) | T3={t3_rec(n):3d} | T4={t4_rec(n):2d}")

    print("\n全部精確解與遞迴驗證通過！")
