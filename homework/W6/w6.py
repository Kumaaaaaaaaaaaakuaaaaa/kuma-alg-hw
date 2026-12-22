from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple
import re


# ============================================================
# 1. AST 節點定義
# ============================================================
class Term:
    pass


@dataclass(frozen=True)
class Var(Term):
    name: str

    def __str__(self) -> str:
        return self.name


@dataclass(frozen=True)
class Lam(Term):
    param: str
    body: Term

    def __str__(self) -> str:
        return f"(λ{self.param}. {self.body})"


@dataclass(frozen=True)
class App(Term):
    fn: Term
    arg: Term

    def __str__(self) -> str:
        return f"({self.fn} {self.arg})"


# ============================================================
# 2. 詞法分析與語法分析器（支援 \ 或 λ，也支援多參數簡寫 λx y. body）
# ============================================================
TOKEN_REGEX = re.compile(r"\s*(?:([λ\\().])|([A-Za-z_][A-Za-z0-9_']*))")


def tokenize(text: str) -> List[str]:
    tokens = []
    pos = 0
    while pos < len(text):
        m = TOKEN_REGEX.match(text, pos)
        if not m:
            raise SyntaxError(f"無法解析字元位置 {pos}: {text[pos:]!r}")
        tok = m.group(1) or m.group(2)
        if tok:
            tokens.append(tok)
        pos = m.end()
    return tokens


class Parser:
    def __init__(self, tokens: List[str]):
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> Optional[str]:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self, expected: Optional[str] = None) -> str:
        tok = self.peek()
        if tok is None:
            raise SyntaxError("非預期的輸入結尾")
        if expected and tok != expected:
            raise SyntaxError(f"預期 {expected!r}，但收到 {tok!r}")
        self.pos += 1
        return tok

    def parse(self) -> Term:
        term = self.parse_term()
        if self.peek() is not None:
            raise SyntaxError(f"多餘的語彙：{self.peek()!r}")
        return term

    def parse_term(self) -> Term:
        tok = self.peek()
        if tok in ("λ", "\\"):
            self.consume()
            params = []
            while self.peek() not in (".", None):
                params.append(self.consume())
            if not params:
                raise SyntaxError("λ 後面至少需要一個參數名稱")
            self.consume(".")
            body = self.parse_term()
            # 柯里化展開：λx y. body -> λx. (λy. body)
            for p in reversed(params):
                body = Lam(p, body)
            return body
        return self.parse_app()

    def parse_app(self) -> Term:
        # 函式應用採左結合：f x y -> ((f x) y)
        left = self.parse_atom()
        while self.peek() not in (None, ")", "."):
            right = self.parse_atom()
            left = App(left, right)
        return left

    def parse_atom(self) -> Term:
        tok = self.peek()
        if tok == "(":
            self.consume("(")
            term = self.parse_term()
            self.consume(")")
            return term
        if tok in ("λ", "\\", ")", ".", None):
            raise SyntaxError(f"非預期的符號：{tok!r}")
        return Var(self.consume())


def parse(text: str) -> Term:
    return Parser(tokenize(text)).parse()


# ============================================================
# 3. 自由變數、α-轉換（避免變數捕獲）與 β-歸約
# ============================================================
def free_vars(t: Term) -> Set[str]:
    if isinstance(t, Var):
        return {t.name}
    if isinstance(t, Lam):
        return free_vars(t.body) - {t.param}
    if isinstance(t, App):
        return free_vars(t.fn) | free_vars(t.arg)
    raise TypeError(t)


def fresh_name(base: str, avoid: Set[str]) -> str:
    i = 1
    while f"{base}{i}" in avoid:
        i += 1
    return f"{base}{i}"


def substitute(
    term: Term,
    target: str,
    value: Term,
    alpha_logs: List[str],
) -> Term:
    if isinstance(term, Var):
        return value if term.name == target else term

    if isinstance(term, App):
        return App(
            substitute(term.fn, target, value, alpha_logs),
            substitute(term.arg, target, value, alpha_logs),
        )

    if isinstance(term, Lam):
        if term.param == target:
            # target 被內層 λ 遮蔽，不再替換
            return term
        fv_value = free_vars(value)
        if term.param in fv_value:
            # 發生變數捕獲風險 -> 先做 α-轉換
            avoid = free_vars(term.body) | fv_value | {target}
            new_param = fresh_name(term.param, avoid)
            alpha_logs.append(f"α: λ{term.param} -> λ{new_param}")
            renamed_body = substitute(term.body, term.param, Var(new_param), alpha_logs)
            return Lam(new_param, substitute(renamed_body, target, value, alpha_logs))
        return Lam(term.param, substitute(term.body, target, value, alpha_logs))

    raise TypeError(term)


def step_normal_order(
    term: Term,
    env: Optional[Dict[str, Term]] = None,
) -> Tuple[Term, Optional[str]]:
    """
    正規序（Normal Order）：永遠先找最左、最外層的 redex。
    若 env 有提供名稱定義，在尚未找到 β-redex 時可展開有名稱的巨集。
    """
    # 1. 最外層就是 β-redex: (λx. body) arg
    if isinstance(term, App) and isinstance(term.fn, Lam):
        alpha_logs: List[str] = []
        result = substitute(term.fn.body, term.fn.param, term.arg, alpha_logs)
        if alpha_logs:
            return result, f"α+β ({', '.join(alpha_logs)}; {term.fn.param} := {term.arg})"
        return result, f"β ({term.fn.param} := {term.arg})"

    # 2. 若是 App，先試著歸約左邊 fn
    if isinstance(term, App):
        new_fn, reason = step_normal_order(term.fn, env)
        if reason is not None:
            return App(new_fn, term.arg), reason
        new_arg, reason = step_normal_order(term.arg, env)
        if reason is not None:
            return App(term.fn, new_arg), reason
        return term, None

    # 3. 若是 Lam，繼續歸約 body（進到正規形 Normal Form）
    if isinstance(term, Lam):
        new_body, reason = step_normal_order(term.body, env)
        if reason is not None:
            return Lam(term.param, new_body), reason
        return term, None

    # 4. 若是有名稱的 Var，且在 env 裡有定義，就展開
    if isinstance(term, Var) and env and term.name in env:
        return env[term.name], f"展開名稱 {term.name}"

    return term, None


def run_trace(
    title: str,
    expr_str: str,
    env: Optional[Dict[str, Term]] = None,
    max_steps: int = 25,
) -> None:
    print("=" * 72)
    print(f"【{title}】")
    print(f"輸入：{expr_str}")
    print("-" * 72)

    term = parse(expr_str)
    print(f"Step  0: {term}")

    for step in range(1, max_steps + 1):
        new_term, reason = step_normal_order(term, env)
        if reason is None:
            print(f"完成：已達正規形（共 {step - 1} 步）")
            return
        print(f"Step {step:2d}: {new_term}")
        print(f"         ↳ {reason}")
        term = new_term

    print(f"已達步數上限 ({max_steps})，可能為發散／無窮歸約式！")


# ============================================================
# 4. 內建範例：有名稱版本 vs 沒名稱版本
# ============================================================
if __name__ == "__main__":
    # --- 有名稱版本的環境定義（丘奇布林與丘奇數） ---
    ENV: Dict[str, Term] = {
        "TRUE":  parse("λt f. t"),
        "FALSE": parse("λt f. f"),
        "AND":   parse("λp q. p q p"),
        "IF":    parse("λp a b. p a b"),
        "ZERO":  parse("λf x. x"),
        "ONE":   parse("λf x. f x"),
        "TWO":   parse("λf x. f (f x)"),
        "SUCC":  parse("λn f x. f (n f x)"),
        "PLUS":  parse("λm n f x. m f (n f x)"),
    }

    # 範例 1（沒名稱）：純匿名恆等與選擇
    run_trace(
        "沒名稱 1：純匿名函式應用 (K 組合子)",
        "(λx y. x) a b",
    )

    # 範例 2（沒名稱）：觸發 α-轉換（避免變數捕獲）
    run_trace(
        "沒名稱 2：避免變數捕獲（會自動做 α-轉換）",
        "(λx y. x) y",
    )

    # 範例 3（有名稱）：丘奇布林運算 AND TRUE FALSE
    run_trace(
        "有名稱 1：丘奇布林 AND TRUE FALSE",
        "AND TRUE FALSE",
        env=ENV,
    )

    # 範例 4（有名稱）：丘奇數加法 PLUS ONE ONE（結果應等價於 TWO = λf x. f (f x)）
    run_trace(
        "有名稱 2：丘奇數加法 PLUS ONE ONE",
        "PLUS ONE ONE",
        env=ENV,
    )

    # 範例 5（沒名稱）：發散式 Ω，驗證步數保護
    run_trace(
        "沒名稱 3：發散式 Ω（步數保護測試）",
        "(λx. x x) (λx. x x)",
        max_steps=5,
    )
