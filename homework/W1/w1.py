import time


# 方法 1：直接計算
# 原理：呼叫 Python 內建次方運算子 **。在底層會用快速冪（二進位拆解）處理，不用自己開遞迴呼叫堆疊，因此速度最快、最省記憶體。
def power2n_1(n):
    return 2**n


# 方法 2a：用遞迴（重複計算兩次）
# 原理：依照 2^n = 2^(n-1) + 2^(n-1) 拆成兩個子問題。
# 問題：每次呼叫都會再分支出 2 個子呼叫，形成高度 n 的完整二元樹，總呼叫數約 2^n。
# 後果：n 稍微變大（如 n = 100）就會指數爆炸，在合理時間內算不出來。
def power2n_2a(n):
    if n == 0:
        return 1
    return power2n_2a(n - 1) + power2n_2a(n - 1)


# 方法 2b：用遞迴（每次只呼叫一次）
# 原理：依照 2^n = 2 * 2^(n-1) 遞迴，每次只往下呼叫一層，回來後乘以 2。
# 優點：呼叫鏈長度只有 n，時間複雜度降為 O(n)，n = 100 可以順利算出。
# 限制：仍受限於 Python 預設遞迴深度上限（通常約 1000 層），n 太大會拋出 RecursionError。
def power2n_2b(n):
    if n == 0:
        return 1
    return 2 * power2n_2b(n - 1)


# 方法 3：用遞迴 + 查表（Memoization）
# 原理：用 memo 陣列記錄已經算過的 power2n(k)。每次先查表，有值就直接回傳，不再往下遞迴。
# 優點：雖然寫法保留 power2n_3(n - 1) + power2n_3(n - 1)，但每個 n 只會真正算一次，時間複雜度為 O(n)。
# 注意：memo 長度需大於測試上限 n（此處設 1000），且同樣受遞迴深度上限影響。
memo = [None] * 1000
memo[0] = 1


def power2n_3(n):
    if memo[n] is not None:
        return memo[n]
    memo[n] = power2n_3(n - 1) + power2n_3(n - 1)
    return memo[n]


if __name__ == "__main__":
    n = 100
    print(f"=== 測試 n = {n} ===\n")

    # 測試 方法 1
    start = time.perf_counter()
    res1 = power2n_1(n)
    end = time.perf_counter()
    print(f"方法 1 (2**n): 結果 = {res1}")
    print(f"耗時 = {(end - start) * 1000:.6f} 毫秒\n")

    # 測試 方法 2b
    start = time.perf_counter()
    res2b = power2n_2b(n)
    end = time.perf_counter()
    print(f"方法 2b (2*power2n(n-1)): 結果 = {res2b}")
    print(f"耗時 = {(end - start) * 1000:.6f} 毫秒\n")

    # 測試 方法 3
    start = time.perf_counter()
    res3 = power2n_3(n)
    end = time.perf_counter()
    print(f"方法 3 (遞迴+查表): 結果 = {res3}")
    print(f"耗時 = {(end - start) * 1000:.6f} 毫秒\n")

    # 測試 方法 2a（n = 100 會跑太久，先測 n = 25 示範，再說明 n = 100 出不來）
    print("方法 2a (power2n(n-1)+power2n(n-1)):")
    demo_n = 25
    start = time.perf_counter()
    res2a = power2n_2a(demo_n)
    end = time.perf_counter()
    print(f"  n = {demo_n} 結果 = {res2a}，耗時 = {(end - start) * 1000:.2f} 毫秒")
    print(f"  n = {n} 無法在合理時間內算出（時間複雜度 O(2^n)，約需執行 2^{n} 次呼叫）")
