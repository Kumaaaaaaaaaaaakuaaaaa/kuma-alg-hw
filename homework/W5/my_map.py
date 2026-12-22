def my_map(func, seq):
    if not seq:
        return []
    return [func(seq[0])] + my_map(func, seq[1:])


def my_filter(pred, seq):
    if not seq:
        return []
    head, tail = seq[0], seq[1:]
    return ([head] if pred(head) else []) + my_filter(pred, tail)


def my_reduce(func, seq, initial=None):
    if initial is None:
        if not seq:
            raise TypeError("my_reduce() of empty sequence with no initial value")
        return my_reduce(func, seq[1:], seq[0])
    if not seq:
        return initial
    return my_reduce(func, seq[1:], func(initial, seq[0]))


def _bubble_step(acc, x):
    # acc: (已排序尾端/目前列表, 是否發生交換)
    items, swapped = acc
    if not items:
        return ([x], swapped)
    prev = items[-1]
    if prev > x:
        return (items[:-1] + [x, prev], True)
    return (items + [x], swapped)


def bubble_sort_no_loop(arr):
    if len(arr) <= 1:
        return list(arr)
    next_arr, swapped = my_reduce(_bubble_step, arr, ([], False))
    if not swapped:
        return next_arr
    # 最後一個元素已就定位，對前 n-1 個元素繼續一趟氣泡推進
    prefix, suffix = next_arr[:-1], next_arr[-1:]
    return bubble_sort_no_loop(prefix) + suffix


if __name__ == "__main__":
    nums = [64, 34, 25, 12, 22, 11, 90]
    evens = my_filter(lambda x: x % 2 == 0, nums)
    doubled = my_map(lambda x: x * 2, evens)
    total = my_reduce(lambda a, b: a + b, doubled, 0)
    sorted_nums = bubble_sort_no_loop(nums)

    print("偶數:", evens)
    print("加倍:", doubled)
    print("總和:", total)
    print("泡沫排序:", sorted_nums)
