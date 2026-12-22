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


# 2. BLAST：Smith-Waterman 動態規劃 vs. Seed-and-Extend
def smith_waterman(seq_a, seq_b, match=2, mismatch=-1, gap=-1):
    m, n = len(seq_a), len(seq_b)
    h = [[0] * (n + 1) for _ in range(m + 1)]
    best = 0
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            diag = h[i - 1][j - 1] + (match if seq_a[i - 1] == seq_b[j - 1] else mismatch)
            score = max(0, diag, h[i - 1][j] + gap, h[i][j - 1] + gap)
            h[i][j] = score
            if score > best:
                best = score
    return best


def seed_and_extend(query, db, k=3):
    # 建立資料庫 k-mer 索引，命中後向兩側無間隙延伸
    index = {}
    for idx in range(len(db) - k + 1):
        seed = db[idx:idx + k]
        index.setdefault(seed, []).append(idx)

    hits = []
    for q_idx in range(len(query) - k + 1):
        seed = query[q_idx:q_idx + k]
        for d_idx in index.get(seed, []):
            left = 0
            while q_idx - left - 1 >= 0 and d_idx - left - 1 >= 0 and query[q_idx - left - 1] == db[d_idx - left - 1]:
                left += 1
            right = k
            while q_idx + right < len(query) and d_idx + right < len(db) and query[q_idx + right] == db[d_idx + right]:
                right += 1
            hits.append((q_idx - left, d_idx - left, left + right))
    return hits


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


# 4. 單字搜尋：DP 比對表 vs. Boyer-Moore（壞字元規則簡化版）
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


def boyer_moore_search(text, pattern):
    n, m = len(text), len(pattern)
    if m == 0:
        return 0
    bad_char = {ch: idx for idx, ch in enumerate(pattern)}
    shift = 0
    while shift <= n - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[shift + j]:
            j -= 1
        if j < 0:
            return shift
        last_pos = bad_char.get(text[shift + j], -1)
        shift += max(1, j - last_pos)
    return -1


# 5. 海量敏感詞過濾：DP 狀態計數 vs. Aho-Corasick 自動機
def count_safe_strings_dp(length, forbidden, alphabet_size=26):
    # 非動態規劃對照：計算長度為 length 且不含任何 forbidden 字串的字串數（以 DP 示範狀態轉移）
    forbidden_set = set(forbidden)
    dp = [0] * (length + 1)
    dp[0] = 1
    for i in range(1, length + 1):
        total = dp[i - 1] * alphabet_size
        # 簡化扣除以禁止詞結尾的組合（實務上需搭配自動機狀態）
        for word in forbidden_set:
            wlen = len(word)
            if i >= wlen:
                total -= dp[i - wlen]
        dp[i] = max(0, total)
    return dp[length]


class AhoCorasick:
    def __init__(self, patterns):
        self.trie = [{}]
        self.fail = [0]
        self.output = [[]]
        for pat in patterns:
            node = 0
            for ch in pat:
                if ch not in self.trie[node]:
                    self.trie[node][ch] = len(self.trie)
                    self.trie.append({})
                    self.fail.append(0)
                    self.output.append([])
                node = self.trie[node][ch]
            self.output[node].append(pat)

        from collections import deque
        q = deque()
        for ch, nxt in self.trie[0].items():
            q.append(nxt)
        while q:
            cur = q.popleft()
            for ch, nxt in self.trie[cur].items():
                q.append(nxt)
                f = self.fail[cur]
                while f and ch not in self.trie[f]:
                    f = self.fail[f]
                self.fail[nxt] = self.trie[f].get(ch, 0)
                self.output[nxt].extend(self.output[self.fail[nxt]])

    def search(self, text):
        node = 0
        matches = []
        for i, ch in enumerate(text):
            while node and ch not in self.trie[node]:
                node = self.fail[node]
            node = self.trie[node].get(ch, 0)
            for pat in self.output[node]:
                matches.append((i - len(pat) + 1, pat))
        return matches


# 6. 排列組合 C(n, k)：DP 巴斯卡三角形 vs. 遞迴／乘除公式
def comb_dp(n, k):
    dp = [[0] * (k + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = 1
        for j in range(1, min(i, k) + 1):
            if i == j:
                dp[i][j] = 1
            else:
                dp[i][j] = dp[i - 1][j - 1] + dp[i - 1][j]
    return dp[n][k]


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


if __name__ == "__main__":
    print("1. diff:", lcs_diff(["a", "b", "c"], ["a", "c", "d"]), "Myers D:", myers_diff_length("abc", "acd"))
    print("2. BLAST:", smith_waterman("GATTACA", "GCATGCU"), "Seeds:", seed_and_extend("GATTACA", "XXGATTACAYY", k=3))
    print("3. grep:", regex_match_dp("aab", "c*a*b"), regex_match_nfa("aab", "c*a*b"))
    print("4. search:", substring_match_dp("abxabcabcaby", "abcaby"), boyer_moore_search("abxabcabcaby", "abcaby"))
    ac = AhoCorasick(["he", "she", "his", "hers"])
    print("5. AC:", ac.search("ushers"))
    print("6. C(5, 2):", comb_dp(5, 2), comb_recursive(5, 2), comb_formula(5, 2))
