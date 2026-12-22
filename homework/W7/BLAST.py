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
