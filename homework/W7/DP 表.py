def substring_match_dp(text, pattern):
    n, m = len(text), len(pattern)
    if m == 0:
        return 0
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if text[i - 1] == pattern[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
                if dp[i][j] == m:
                    return i - m
    return -1


print(substring_match_dp("abxabcabcaby", "abcaby"))
