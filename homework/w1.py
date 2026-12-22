import time

# 方法 1：內建指數運算
def power2n_1(n):
    return 2**n

# 方法 2a：用遞迴 (重複呼叫兩次，未優化)
def power2n_2a(n):
    if n == 0:
        return 1
    return power2n_2a(n - 1) + power2n_2a(n - 1)

# 方法 2b：用遞迴 (單次呼叫乘以 2)
def power2n_2b(n):
    if n == 0:
        return 1
    return 2 * power2n_2b(n - 1)

# 方法 3：用遞迴 + 查表 (記憶化搜尋 Memoization)
memo = {}

def power2n_3(n):
    if n == 0:
        return 1
    if n in memo:
        return memo[n]
    # 即使寫成相加兩次，因為有查表，第二次會直接取得結果
    result = power2n_3(n - 1) + power2n_3(n - 1)
    memo[n] = result
    return result

def benchmark(func, n, name, skip_if_too_slow=False):
    print(f"--- 測試 {name} (n={n}) ---")
    if skip_if_too_slow and n > 30:
        print(f"[跳過] n={n} 對方法 2a 來說運算量過大 ($O(2^n)$)，在有限時間內無法算完。\n")
        return
    
    start_time = time.perf_counter()
    result = func(n)
    end_time = time.perf_counter()
    
    elapsed_ms = (end_time - start_time) * 1000
    print(f"結果: {result}")
    print(f"耗時: {elapsed_ms:.6f} 毫秒\n")

if __name__ == "__main__":
    N = 100
    print(f"=== 開始測試計算 2^{N} ===\n")
    
    # 測試方法 1
    benchmark(power2n_1, N, "方法 1: 內建 2**n")
    
    # 測試方法 2a (n=100 會跑不出來，這裡示範跳過，並額外測 n=25 展示其緩慢)
    benchmark(power2n_2a, N, "方法 2a: 遞迴 (相加兩次)", skip_if_too_slow=True)
    benchmark(power2n_2a, 25, "方法 2a: 遞迴 (相加兩次) [縮小測試]")
    
    # 測試方法 2b
    benchmark(power2n_2b, N, "方法 2b: 遞迴 (2 * f(n-1))")
    
    # 測試方法 3
    memo.clear() # 清空表確保測試公平
    benchmark(power2n_3, N, "方法 3: 遞迴 + 查表 (Memoization)")
