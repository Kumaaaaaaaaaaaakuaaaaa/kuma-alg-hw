# Lambda 演算、函數式語言演進、CL3 與解譯器完整說明文件

> 本文件彙整整段對話的理論脈絡、歷史演進、封裝觀念、專題規劃、CL3 重點，以及支援「有名稱 / 沒名稱」輸入與逐步歸約紀錄的 Python Lambda Calculus 解譯器邏輯與完整原始碼。

---

## 目錄

1. [Lambda 演算核心概念](#1-lambda-演算核心概念)
2. [函數式程式設計發展史（從 Lambda Calculus 開始）](#2-函數式程式設計發展史從-lambda-calculus-開始)
3. [Lambda 應用的雙層視角](#3-lambda-應用的雙層視角)
4. [專題提案：具象化 Lambda 歸約器 × 事件規則管線](#4-專題提案具象化-lambda-歸約器--事件規則管線)
5. [CL3（Combinatory Logic 3）重點與除錯檢核](#5-cl3combinatory-logic-3重點與除錯檢核)
6. [封裝（Encapsulation）：OOP 類別 vs. FP 閉包](#6-封裝encapsulationoop-類別-vs-fp-閉包)
7. [Lambda Calculus 解譯器架構與程式邏輯](#7-lambda-calculus-解譯器架構與程式邏輯)
8. [完整可執行程式碼（`lambda_interpreter.py`）](#8-完整可執行程式碼lambda_interpreterpy)

---

## 1. Lambda 演算核心概念

Lambda 演算由 Alonzo Church 於 1930 年代提出，是函數式程式設計與計算理論的基石。其計算能力與圖靈機等價（丘奇-圖靈論題），但以**代數替換與化簡**取代狀態機。

### 1.1 最精簡的三種語法

| 語法形式 | 名稱 | 直覺意義 | 對應程式語言例子 |
| :--- | :--- | :--- | :--- |
| `x` | 變數（Variable） | 參數或符號參照 | `x` |
| `λx. M` | 抽象（Abstraction） | 接收 `x`、回傳 `M` 的匿名函式 | `(x) => M` |
| `(M N)` | 應用（Application） | 將函式 `M` 套用到引數 `N` | `M(N)` |

* **左結合約定**：`M N P` 等價於 `((M N) P)`。
* **柯里化（Currying）**：多參數函式拆成單參數函式巢狀，例如 `λx. λy. x + y` 可簡寫為 `λx y. x + y`。

### 1.2 三大轉換與化簡規則

* **α-轉換（Alpha-conversion）**：重新命名受繫結變數而不改變語意（避免變數捕獲）。
* **β-歸約（Beta-reduction）**：`(λx. M) N → M[x := N]`，即計算的核心。
* **η-轉換（Eta-conversion）**：`λx. (M x) ↔ M`（當 `x` 不在 `M` 的自由變數中時），消去多餘包裝。
* **發散範例（Ω）**：`(λx. x x)(λx. x x)` 在 β-歸約下不會終止，對應無窮遞迴。

### 1.3 編碼與組合子

* **丘奇布林值**：`TRUE = λt f. t`、`FALSE = λt f. f`、`IF = λp a b. p a b`。
* **丘奇數**：以重複套用次數表示自然數，如 `ZERO = λf x. x`、`SUCC = λn f x. f (n f x)`。
* **不動點組合子（Y Combinator）**：在無具名遞迴的情況下構造遞迴函式。

---

## 2. 函數式程式設計發展史（從 Lambda Calculus 開始）

* **1930s**：無型別 Lambda 演算與組合子邏輯（Curry / Schönfinkel）。
* **1940–1960s**：簡單型別 Lambda 演算與邏輯對應觀點。
* **1958**：Lisp 誕生，將 `lambda`、高階函式與程式碼即資料帶入實作。
* **1966**：ISWIM 系統化詞彙範疇與惰性求值概念。
* **1970s**：ML 確立參數化多型與 Hindley–Milner 型別推論。
* **1975–1980s**：Scheme 精煉詞彙範疇與接續；Backus 推動函式層級與組合思維。
* **1980s–1990**：System F、Miranda 與 Haskell 整合純粹函式、惰性求值與型別類別。
* **2000s–2020s**：OCaml、F#、Erlang/Elixir、Scala、Clojure 落地；Rust、TypeScript、Python、Java、C++ 回流吸收不可變性與函式管線。

### 三條支線對照

| 維度 | Lisp / Scheme | ML / Haskell | 主流多範式回流 |
| :--- | :--- | :--- | :--- |
| 型別哲學 | 動態型別為主 | 靜態強型別、ADT、型別推論 | 漸進式型別或局部借用 |
| 求值策略 | 嚴格／提早求值（Eager） | ML 多為 Eager；Haskell 預設 Lazy | 以 Eager 為主，按需串流 |
| 副作用邊界 | 允許狀態突變 | 透過型別系統隔離（如 `IO`） | 鼓勵局部純函式 |

---

## 3. Lambda 應用的雙層視角

1. **程式語言層（匿名函式）**：`map` / `filter` / `reduce` 管線、延遲求值（Thunk）、策略注入與回呼、閉包綁定設定。
2. **雲端架構層（Serverless / AWS Lambda）**：API/Webhook 膠水層、非同步檔案/串流處理、定時排程、IoT 事件前處理。

| 維度 | 適合 Lambda | 建議改用容器 / 常駐服務 |
| :--- | :--- | :--- |
| 流量型態 | 間歇性、突發性、事件觸發 | 穩定高吞吐、長連線 |
| 執行時間 | 短任務（ms 至數分鐘） | 長批次、大型模型訓練 |
| 狀態需求 | 無狀態，狀態外移 | 強依賴本機記憶體／共享狀態 |
| 風險 | 冷啟動、下游併發打爆、鏈式除錯難 | 維運與閒置成本較高 |

---

## 4. 專題提案：具象化 Lambda 歸約器 × 事件規則管線

* **核心構想**：建立能輸出逐步歸約紀錄的迷你 Lambda 計算機，並把「可組合小函式」接上事件過濾、告警分流或報表管線，附帶 Eager vs. Lazy 計算次數對照與反例分析。
* **主要應用場景**：
  1. 規則引擎與動態策略組合（風控、IoT 告警、優惠試算）。
  2. 資料串流與 ETL 轉換管線（清洗、正規化、重播）。
  3. 編譯器／作用域／惰性求值教學與除錯。

---

## 5. CL3（Combinatory Logic 3）重點與除錯檢核

* **避免變數捕獲**：以 α-轉換產生新鮮變數，或改用 De Bruijn 索引消除名稱衝突。
* **求值策略**：Call-by-Name（CBN）、Call-by-Need（惰性＋記憶化）、Call-by-Value（CBV）。
* **SKI 編譯轉譯**：透過括號抽象消去 `λ`，轉為 `S`、`K`、`I` 歸約。
* **常見錯誤**：平行替換誤寫成循序覆蓋、發散式未設步數上限、用字串比對代替結構／De Bruijn 等價判斷。

---

## 6. 封裝（Encapsulation）：OOP 類別 vs. FP 閉包

封裝是將資料與操作細節綁定，只暴露必要介面。

| 比較維度 | OOP 類別封裝 | FP 閉包封裝 |
| :--- | :--- | :--- |
| 隱藏對象 | 欄位、私有方法 | 捕捉的環境變數與求值細節 |
| 對外窗口 | 公開方法／存取器 | 回傳的函式介面 |
| 潛在風險 | 過度 getter/setter 造成假封裝 | 生命週期管理不當或變數捕獲 |

---

## 7. Lambda Calculus 解譯器架構與程式邏輯

解譯器分為五個模組：

1. **AST 節點（`Var`, `Lam`, `App`）**：使用不可變 `dataclass(frozen=True)` 表達變數、抽象與應用。
2. **詞法與語法分析（`tokenize`, `Parser`）**：
   * 支援 `λ` 或 `\` 作為抽象符號。
   * 支援多參數柯里化簡寫（`λx y. body` 展開為巢狀 `Lam`）。
   * 函式應用採左結合（`f x y` 轉為 `((f x) y)`）。
3. **自由變數與防捕獲替換（`free_vars`, `fresh_name`, `substitute`）**：
   * 替換 `target := value` 時，若遇到內層繫結參數 `param` 存在於 `free_vars(value)`，先執行 α-轉換改名再替換，並記錄 `α` 日誌。
   * 若 `param == target`，代表內層遮蔽外層，停止替換。
4. **正規序逐步歸約（`step_normal_order`）**：
   * 優先歸約最左、最外層的 β-redex `(λx. body) arg`。
   * 依序嘗試歸約 `fn`、`arg`、`body`。
   * 若傳入 `env`（有名稱版本），在無 β-redex 可歸約時展開 `Var` 對應的巨集定義。
5. **軌跡輸出與步數保護（`run_trace`）**：
   * 逐印 `Step 0..N` 與每次歸約原因（`β`、`α+β`、`展開名稱`）。
   * 以 `max_steps` 截斷發散輸入（如 `Ω`）。

---

## 8. 完整可執行程式碼（`lambda_interpreter.py`）

```python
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

    run_trace("沒名稱 1：純匿名函式應用 (K 組合子)", "(λx y. x) a b")
    run_trace("沒名稱 2：避免變數捕獲（會自動做 α-轉換）", "(λx y. x) y")
    run_trace("有名稱 1：丘奇布林 AND TRUE FALSE", "AND TRUE FALSE", env=ENV)
    run_trace("有名稱 2：丘奇數加法 PLUS ONE ONE", "PLUS ONE ONE", env=ENV)
    run_trace("沒名稱 3：發散式 Ω（步數保護測試）", "(λx. x x) (λx. x x)", max_steps=5)
