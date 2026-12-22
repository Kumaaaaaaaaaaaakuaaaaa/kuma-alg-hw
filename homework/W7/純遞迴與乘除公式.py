def comb_recursive(n, k):
    if k == 0 or k == n:
        return 1
    return comb_recursive(n - 1, k - 1) + comb_recursive(n - 1, k)


def comb_formula(n, k):
    k = min(k, n - k)
    res = 1
    for i in range(1, k + 1):
        res = res * (n - k + i) // i
    return res


print(comb_recursive(5, 2), comb_formula(5, 2))
