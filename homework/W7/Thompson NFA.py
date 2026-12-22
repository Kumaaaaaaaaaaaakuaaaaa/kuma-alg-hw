def regex_match_nfa(text, pattern):
    tokens = []
    i = 0
    while i < len(pattern):
        ch = pattern[i]
        star = (i + 1 < len(pattern) and pattern[i + 1] == "*")
        tokens.append((ch, star))
        i += 2 if star else 1

    def expand_epsilon(state_set):
        expanded = set(state_set)
        stack = list(expanded)
        while stack:
            cur = stack.pop()
            if cur < len(tokens) and tokens[cur][1] and (cur + 1) not in expanded:
                expanded.add(cur + 1)
                stack.append(cur + 1)
        return expanded

    states = expand_epsilon({0})
    for ch in text:
        next_states = set()
        for s in states:
            if s < len(tokens):
                pch, star = tokens[s]
                if pch == "." or pch == ch:
                    next_states.add(s if star else s + 1)
        states = expand_epsilon(next_states)
    return len(tokens) in states


print(regex_match_nfa("aab", "c*a*b"))
