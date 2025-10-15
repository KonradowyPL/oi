def binarySearchClosestBelow(arr, target):
    """
    Performs binary search on a decreasingly sorted list `arr`
    and returns the index of the element closest to but <= target.
    If all elements are greater than target, returns len(arr).
    """
    low, high = 0, len(arr) - 1
    result = len(arr)  # default if all elements > target

    while low <= high:
        mid = (low + high) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] > target:
            low = mid + 1  # move right (since list is decreasing)
        else:
            result = mid
            high = mid - 1  # move left

    return result


arr = [100, 80, 60, 40, 20]
print(binarySearchClosestBelow(arr, 70))  # Output: 2 (value 60)
print(binarySearchClosestBelow(arr, 80))  # Output: 1 (exact match)
print(binarySearchClosestBelow(arr, 10))  # Output: 5 (no smaller element)
