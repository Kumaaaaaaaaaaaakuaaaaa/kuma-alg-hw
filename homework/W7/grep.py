# 3. grep：DP 正則比對（支援 . 與 *） vs. Thompson NFA 模擬
def regex_match_dp(text, pattern):
    m, n = len(text), len(pattern)
    dp = [[False] * (n + 1) for _ in range(m + 1)]
    dp[0][0] = True
    for j in range(2, n + 1):
        if pattern[j - 1] == "*":
            dp[0][j] = dp[0][j - 2]

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if pattern[j - 1] == "*":
                dp[i][j] = dp[i][j - 2]
                if pattern[j - 2] == "." or pattern[j - 2] == text[i - 1]:
                    dp[i][j] = dp[i][j] or dp[i - 1][j]
            elif pattern[j - 1] == "." or pattern[j - 1] == text[i - 1]:
                dp[i][j] = dp[i - 1][j - 1]
    return dp[m][n]


def regex_match_nfa(text, pattern):
    # 簡化版 Thompson 狀態集合模擬（支援字元、.、*）
    tokens = []
    i = 0
    while i < len(pattern):
        ch = pattern[i]
        star = (i + 1 < len(pattern) and pattern[i + 1] == "*")
        tokens.append((ch, star))
        i += 2 if star else 1

    states = {0}
    for ch in text:
        next_states = set()
        for s in states:
            if s < len(tokens):
                pch, star = tokens[s]
                if pch == "." or pch == ch:
                    next_states.add(s + 1 if not star else s)
                if star:
                    # 跳過該 * 狀態並嘗試匹配下一個 token
                    pass
        # 處理 epsilon 跳轉（允許跳過 * 單元）
        expanded = set(next_states)
        stack = list(expanded)
        while stack:
            cur = stack.pop()
            if cur < len(tokens) and tokens[cur][1] and (cur + 1) not in expanded:
                expanded.add(cur + 1)
                stack.append(cur + 1)
        states = expanded
    # 結尾允許剩餘全為 * 的狀態
    stack = list(states)
    while stack:
        cur = stack.pop()
        if cur < len(tokens) and tokens[cur][1] and (cur + 1) not in states:
            states.add(cur + 1)
            stack.append(cur + 1)
    return len(tokens) in states


