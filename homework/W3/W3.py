import itertools


def eval_literal(literal, assignment):
    """評估單一文字（literal），格式為 (變數名稱, 是否為正文字)"""
    var, is_positive = literal
    val = assignment[var]
    return val if is_positive else (not val)


def eval_cnf(clauses, assignment):
    """評估 CNF 合取範式：(C1 AND C2 AND ... AND Cm)，每個子句為析取 (l1 OR l2 OR ...)"""
    for clause in clauses:
        if not any(eval_literal(lit, assignment) for lit in clause):
            return False
    return True


def format_clause(clause):
    """將子句轉為可讀字串，例如 (x1 OR NOT x2)"""
    parts = []
    for var, is_positive in clause:
        parts.append(var if is_positive else f"NOT {var}")
    return "(" + " OR ".join(parts) + ")"


def format_formula(clauses):
    """將 CNF 轉為可讀字串"""
    if not clauses:
        return "TRUE"
    return " AND ".join(format_clause(c) for c in clauses)


def solve_sat_truth_table(variables, clauses, print_table=True):
    """
    系統性列舉真值表解決 SAT 問題
    - variables: 變數名稱清單，例如 ["x1", "x2", "x3"]
    - clauses: CNF 子句清單，例如 [[("x1", True), ("x2", False)], ...]
    回傳: 所有滿足公式的指派（dict 清單）
    """
    solutions = []
    total_rows = 2 ** len(variables)

    if print_table:
        print(f"公式: {format_formula(clauses)}")
        print(f"變數數: {len(variables)}，真值表總列數: {total_rows}")
        header = " | ".join(f"{v:>4}" for v in variables) + " |  SAT"
        print(header)
        print("-" * len(header))

    for values in itertools.product([False, True], repeat=len(variables)):
        assignment = dict(zip(variables, values))
        is_sat = eval_cnf(clauses, assignment)
        if is_sat:
            solutions.append(assignment)

        if print_table:
            row = " | ".join(f"{int(assignment[v]):>4}" for v in variables)
            mark = "  YES" if is_sat else "   no"
            print(row + " |" + mark)

    if print_table:
        print("-" * 40)
        if solutions:
            print(f"結果: SAT（共 {len(solutions)} 組解）")
            for idx, sol in enumerate(solutions, 1):
                sol_str = ", ".join(f"{k}={int(v)}" for k, v in sol.items())
                print(f"  解 {idx}: {sol_str}")
        else:
            print("結果: UNSAT（無任何真值指派可滿足此公式）")
        print()

    return solutions


if __name__ == "__main__":
    # 範例 1：可滿足 (x1 OR NOT x2) AND (NOT x1 OR x3) AND (x2 OR x3)
    vars_1 = ["x1", "x2", "x3"]
    clauses_1 = [
        [("x1", True), ("x2", False)],
        [("x1", False), ("x3", True)],
        [("x2", True), ("x3", True)],
    ]
    solve_sat_truth_table(vars_1, clauses_1)

    # 範例 2：不可滿足 (x1) AND (NOT x1)
    vars_2 = ["x1"]
    clauses_2 = [
        [("x1", True)],
        [("x1", False)],
    ]
    solve_sat_truth_table(vars_2, clauses_2)

    # 範例 3：矛盾子句集合 -> UNSAT
    vars_3 = ["p", "q"]
    clauses_3 = [
        [("p", True)],
        [("q", True)],
        [("p", False), ("q", False)],
    ]
    solve_sat_truth_table(vars_3, clauses_3)
