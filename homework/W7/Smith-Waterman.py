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


print(smith_waterman("GATTACA", "GCATGCU"))
