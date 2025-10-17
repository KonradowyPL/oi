

def f(a,b):
    print(a,b)
    g = (b - a + (1 if a%2 == 1 else 0) + (1 if b%2 == 1 else 0)) // 2
    nums = range(a, b+1)
    h = len(list(filter(lambda x: x % 2 == 1, nums)))

    assert g == h, f"a = {a}, b={b}, g={g}, h={h}"



for a in range(1000):
    for b in range(1000):
        f(a, a+b)



