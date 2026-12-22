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


print(boyer_moore_search("abxabcabcaby", "abcaby"))
