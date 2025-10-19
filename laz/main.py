import math
import random


def primeFactors(n):
    factors = set()
    i = 2
    while i * i <= n:
        while n % i == 0:
            factors.add(i)
            n //= i
        i += 1
    if n > 1:
        factors.add(n)
    return factors


def commonPrimeFactors(a, b):
    return primeFactors(a) & primeFactors(b)


def generateSequence(n, m) -> str:
    factors = commonPrimeFactors(n, m)
    # no common factors
    if len(factors) == 0:
        return "LD"

    mul = math.prod(factors)
    print("mul", mul, "factors", factors)

    vertical = "L" if n % mul == 0 else "D"
    horizontal = "D" if n % mul == 0 else "L"

    factorsSolution = vertical * (mul - 1) + horizontal

    return factorsSolution


# def test():
#     w = 10
#     h = 5
#     seqIndex = 0

#     x = y = 0

#     seq = generateSequence(w, h)


#     grid = [["."] * w for _ in range(h)]


#     while True:
#         grid[y][x] = '#'

#         char = seq[seqIndex % len(seq)]

#         if char == 'G': x, y = ((x - 1) % w, y)
#         if char == 'D': x, y = ((x + 1) % w, y)
#         if char == 'L': x, y = (x, (y - 1) % h)
#         if char == 'P': x, y = (x, (y + 1) % h)

#         for rowId, row in enumerate(grid):
#             string = "".join(row)
#             print(string)


#         time.sleep(1)
#         print(f'\033[{h + 1}A')


n = random.randint(10, 100)
m = random.randint(10, 100)
seq = generateSequence(n, m)
print(f"n = {n}, m = {m}")
print(seq)

# test()
