import math
import random
import sys
from typing import Sequence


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

    print(f"factors: {factors}")
    return factors


def commonPrimeFactors(a, b):
    return primeFactors(a) & primeFactors(b)


def generateSequence(n, m) -> str:
    if n == 1:
        return "L"
    elif m == 1:
        return "D"

    factors = commonPrimeFactors(n, m)
    # no common factors
    if len(factors) == 0:
        return "LD"

    mul = math.prod(factors)
    print("mul", mul, "factors", factors)

    vertical = "L" if n % mul == 0 else "D"
    horizontal = "D" if n % mul == 0 else "L"

    if n % mul == 0 and m % mul == 0:
        # brak ładnej, krótkiej opcji
        if n > m:
            return "L" * (m - 1) + "D"
        return "D" * (n - 1) + "L"

    factorsSolution = vertical * (mul - 1) + horizontal

    return factorsSolution


# stdin = sys.stdin.read()
# data = stdin.split("\n")

# a = data[0].split(" ")
# n, m = int(a[0]), int(a[1])
n = 2 * 7
m = 2 * 11
seq = generateSequence(n, m)
print(len(seq))
print(seq)
exit(0)

def test(w, h):
    print(f"Running test, n = {w}, m = {h}\r", end= "")
    sys.stdout.flush()

    seqIndex = 0

    x = y = 0

    seq = generateSequence(w, h)
    stood = 0

    grid = [[0] * w for _ in range(h)]

    while True:
        if grid[y][x] == 0:
            stood += 1
            grid[y][x] += 1

        if grid[y][x] > 1:
            raise RuntimeError

        char = seq[seqIndex]

        if char == "G":
            x, y = ((x - 1) % w, y)
        if char == "D":
            x, y = ((x + 1) % w, y)
        if char == "L":
            x, y = (x, (y - 1) % h)
        if char == "P":
            x, y = (x, (y + 1) % h)

        if stood == w * h:
            break

        seqIndex += 1
        if seqIndex >= len(seq):
            seqIndex = 0
        # for rowId, row in enumerate(grid):
        #     string = "".join(row)
        #     print(string)

        # time.sleep(1)
        # print(f'\033[{h + 1}A')

    print(f"test n = {w}, m = {h} succesfull with len {len(seq)}")


while True:
    n = random.randint(1, 1000)
    m = random.randint(1, 1000)
    test(n, m)
