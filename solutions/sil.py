def solve(n):
    for a in range(3 * 8):
        b = n - 3 * a

        if b % 8 == 0 and b >= 0:
            return a * 3 + b == n

    return False

n = int(input())

if solve(n):
    print("TAK")
else:
    print('NIE')
