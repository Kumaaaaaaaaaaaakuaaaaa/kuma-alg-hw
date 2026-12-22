def seed_and_extend(query, db, k=3):
    index = {}
    for idx in range(len(db) - k + 1):
        seed = db[idx:idx + k]
        index.setdefault(seed, []).append(idx)

    hits = []
    for q_idx in range(len(query) - k + 1):
        seed = query[q_idx:q_idx + k]
        for d_idx in index.get(seed, []):
            left = 0
            while (
                q_idx - left - 1 >= 0
                and d_idx - left - 1 >= 0
                and query[q_idx - left - 1] == db[d_idx - left - 1]
            ):
                left += 1
            right = k
            while (
                q_idx + right < len(query)
                and d_idx + right < len(db)
                and query[q_idx + right] == db[d_idx + right]
            ):
                right += 1
            hits.append((q_idx - left, d_idx - left, left + right))
    return hits


print(seed_and_extend("GATTACA", "XXGATTACAYY", k=3))
