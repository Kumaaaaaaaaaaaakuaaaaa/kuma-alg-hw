# 1. diff：LCS 動態規劃 vs. Myers 差異演算法（簡化版）
def lcs_diff(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])

    ops = []
    i, j = m, n
    while i > 0 and j > 0:
        if a[i - 1] == b[j - 1]:
            ops.append(("=", a[i - 1]))
            i -= 1
            j -= 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            ops.append(("-", a[i - 1]))
            i -= 1
        else:
            ops.append(("+", b[j - 1]))
            j -= 1
    while i > 0:
        ops.append(("-", a[i - 1]))
        i -= 1
    while j > 0:
        ops.append(("+", b[j - 1]))
        j -= 1
    return list(reversed(ops))


def myers_diff_length(a, b):
    # 計算最短編輯腳本（SES）長度，非動態規劃的對角線擴張思路
    n, m = len(a), len(b)
    max_d = n + m
    v = {1: 0}
    for d in range(max_d + 1):
        for k in range(-d, d + 1, 2):
            if k == -d or (k != d and v.get(k - 1, -1) < v.get(k + 1, -1)):
                x = v.get(k + 1, 0)
            else:
                x = v.get(k - 1, 0) + 1
            y = x - k
            while x < n and y < m and a[x] == b[y]:
                x += 1
                y += 1
            v[k] = x
            if x >= n and y >= m:
                return d
    return max_d
