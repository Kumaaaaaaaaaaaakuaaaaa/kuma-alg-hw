from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple


# --- AST 節點 ---
class Expr:
    pass


@dataclass(frozen=True)
class Var(Expr):
    name: str


@dataclass(frozen=True)
class Abs(Expr):
    param: str
    body: Expr


@dataclass(frozen=True)
class App(Expr):
    func: Expr
    arg: Expr


def pretty(expr: Expr) -> str:
    if isinstance(expr, Var):
        return expr.name
    if isinstance(expr, Abs):
        return f"(λ{expr.param}. {pretty(expr.body)})"
    if isinstance(expr, App):
        left = f"({pretty(expr.func)})" if isinstance(expr.func, Abs) else pretty(expr.func)
        right = pretty(expr.arg) if isinstance(expr.arg, Var) else f"({pretty(expr.arg)})"
        return f"{left} {right}"
    raise TypeError(expr)


# --- 詞法分析與解析器 ---
def tokenize(src: str) -> List[str]:
    tokens: List[str] = []
    i = 0
    while i < len(src):
        ch = src[i]
        if ch.isspace():
            i += 1
        elif ch in "().=λ\\":
            tokens.append(ch)
            i += 1
        else:
            j = i
            while j < len(src) and not src[j].isspace() and src[j] not in "().=λ\\":
                j += 1
            tokens.append(src[i:j])
            i = j
    return tokens


class Parser:
    def __init__(self, tokens: List[str]):
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> Optional[str]:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self, expected: Optional[str] = None) -> str:
        tok = self.peek()
        if tok is None or (expected is not None and tok != expected):
            raise SyntaxError(f"預期 {expected!r}，但得到 {tok!r} (pos={self.pos})")
        self.pos += 1
        return tok

    def parse_expr(self) -> Expr:
        tok = self.peek()
        if tok in ("λ", "\\"):
            self.consume()
            params: List[str] = []
            while self.peek() not in (".", None):
                params.append(self.consume())
            self.consume(".")
            body = self.parse_expr()
            expr = body
            for p in reversed(params):
                expr = Abs(p, expr)
            return self._maybe_apply(expr)
        return self._parse_app()

    def _parse_atom(self) -> Expr:
        tok = self.peek()
        if tok == "(":
            self.consume("(")
            expr = self.parse_expr()
            self.consume(")")
            return expr
        if tok in ("λ", "\\"):
            return self.parse_expr()
        if tok is None or tok in (")", ".", "="):
            raise SyntaxError(f"非預期的語彙 {tok!r}")
        return Var(self.consume())

    def _parse_app(self) -> Expr:
        expr = self._parse_atom()
        while (tok := self.peek()) is not None and tok not in (")", ".", "="):
            expr = App(expr, self._parse_atom())
        return expr

    def _maybe_apply(self, expr: Expr) -> Expr:
        while (tok := self.peek()) is not None and tok not in (")", ".", "="):
            expr = App(expr, self._parse_atom())
        return expr


def parse(src: str) -> Expr:
    tokens = tokenize(src)
    parser = Parser(tokens)
    expr = parser.parse_expr()
    if parser.peek() is not None:
        raise SyntaxError(f"多餘的輸入: {parser.tokens[parser.pos:]}")
    return expr


# --- 自由變數與捕捉避免替換 ---
def free_vars(expr: Expr) -> Set[str]:
    if isinstance(expr, Var):
        return {expr.name}
    if isinstance(expr, Abs):
        return free_vars(expr.body) - {expr.param}
    if isinstance(expr, App):
        return free_vars(expr.func) | free_vars(expr.arg)
    return set()


def fresh_name(base: str, avoid: Set[str]) -> str:
    idx = 1
    while f"{base}_{idx}" in avoid:
        idx += 1
    return f"{base}_{idx}"


def subst(expr: Expr, target: str, replacement: Expr) -> Expr:
    if isinstance(expr, Var):
        return replacement if expr.name == target else expr
    if isinstance(expr, App):
        return App(subst(expr.func, target, replacement), subst(expr.arg, target, replacement))
    if isinstance(expr, Abs):
        if expr.param == target:
            return expr
        fv_repl = free_vars(replacement)
        if expr.param in fv_repl:
            avoid = free_vars(expr.body) | fv_repl | {target}
            new_param = fresh_name(expr.param, avoid)
            renamed_body = subst(expr.body, expr.param, Var(new_param))
            return Abs(new_param, subst(renamed_body, target, replacement))
        return Abs(expr.param, subst(expr.body, target, replacement))
    return expr


# --- 單步歸約（Normal-order / Applicative-order）---
def step_normal(expr: Expr) -> Tuple[Expr, bool]:
    if isinstance(expr, Var):
        return expr, False
    if isinstance(expr, App):
        if isinstance(expr.func, Abs):
            return subst(expr.func.body, expr.func.param, expr.arg), True
        new_func, changed = step_normal(expr.func)
        if changed:
            return App(new_func, expr.arg), True
        new_arg, changed = step_normal(expr.arg)
        if changed:
            return App(expr.func, new_arg), True
        return expr, False
    if isinstance(expr, Abs):
        new_body, changed = step_normal(expr.body)
        return Abs(expr.param, new_body), changed
    return expr, False


def step_applicative(expr: Expr) -> Tuple[Expr, bool]:
    if isinstance(expr, Var):
        return expr, False
    if isinstance(expr, Abs):
        new_body, changed = step_applicative(expr.body)
        return Abs(expr.param, new_body), changed
    if isinstance(expr, App):
        new_func, changed = step_applicative(expr.func)
        if changed:
            return App(new_func, expr.arg), True
        new_arg, changed = step_applicative(expr.arg)
        if changed:
            return App(expr.func, new_arg), True
        if isinstance(expr.func, Abs):
            return subst(expr.func.body, expr.func.param, expr.arg), True
        return expr, False
    return expr, False


def expand_env(expr: Expr, env: Dict[str, Expr]) -> Expr:
    if isinstance(expr, Var):
        return expand_env(env[expr.name], env) if expr.name in env else expr
    if isinstance(expr, Abs):
        if expr.param in env:
            return expr
        return Abs(expr.param, expand_env(expr.body, env))
    if isinstance(expr, App):
        return App(expand_env(expr.func, env), expand_env(expr.arg, env))
    return expr


def evaluate(src: str, env: Optional[Dict[str, Expr]] = None, max_steps: int = 40, strategy: str = "normal") -> None:
    env = env or {}
    expr = expand_env(parse(src), env)
    stepper = step_normal if strategy == "normal" else step_applicative

    print(f"輸入程式: {src}")
    print(f"  step  0: {pretty(expr)}")
    for i in range(1, max_steps + 1):
        nxt, changed = stepper(expr)
        if not changed:
            print(f"  [完成] 共 {i - 1} 步達到正規式（Normal Form）\n")
            return
        expr = nxt
        print(f"  step {i:2d}: {pretty(expr)}")
    print(f"  [上限] 達 {max_steps} 步仍未終止（可能為發散項如 Ω）\n")


if __name__ == "__main__":
    prelude_src = {
        "TRUE": r"\t f. t",
        "FALSE": r"\t f. f",
        "NOT": r"\p. p FALSE TRUE",
        "ZERO": r"\f x. x",
        "ONE": r"\f x. f x",
        "SUCC": r"\n f x. f (n f x)",
        "ADD": r"\m n f x. m f (n f x)",
    }
    env = {k: parse(v) for k, v in prelude_src.items()}

    programs = [
        # 1. 基本 identity 與自應用
        r"(\x. x) y",
        # 2. 具名布林邏輯（NOT TRUE -> FALSE）
        "NOT TRUE",
        # 3. 具名邱奇數加法（ADD ONE ONE）
        "ADD ONE ONE",
        # 4. 捕捉避免測試（避免 x 被外層 λx 吞掉）
        r"(\x. \y. x) y",
    ]

    for prog in programs:
        evaluate(prog, env=env, max_steps=30, strategy="normal")
