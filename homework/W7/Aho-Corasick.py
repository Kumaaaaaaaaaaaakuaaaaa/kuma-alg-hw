def count_safe_strings_dp(length, forbidden, alphabet_size=26):
    forbidden_set = set(forbidden)
    dp = [0] * (length + 1)
    dp[0] = 1
    for i in range(1, length + 1):
        total = dp[i - 1] * alphabet_size
        for word in forbidden_set:
            wlen = len(word)
            if i >= wlen:
                total -= dp[i - wlen]
        dp[i] = max(0, total)
    return dp[length]


print(count_safe_strings_dp(4, ["he", "she"]))
