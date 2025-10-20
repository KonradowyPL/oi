import math
import random
import sys
import time


# def primeFactors(n):
#     factors = set()
#     i = 2
#     while i * i <= n:
#         while n % i == 0:
#             factors.add(i)
#             n //= i
#         i += 1
#     if n > 1:
#         factors.add(n)

#     return factors


# def commonPrimeFactors(a, b):
#     return primeFactors(a) & primeFactors(b)


def bruteForce(a, b) -> str:
    # print("Using brute force")
    # TODO: is it true?
    # if a == b:
    #     return "L" * (a - 1) + "D"

    for d in range(1, min(a, b)):
        if visitsAllTiles(a, b, d):
            # print("brute force passed for", a, b, d)
            return "D" * d + "L"
        # if visitsAllTiles(b, a, d):
        #     return "D" * d + "L"

    # print("Brute force not found")
    if a > b:
        return "D" * (b - 1) + "L"
    return "L" * (a - 1) + "D"




def visitsAllTiles(width: int, height: int, n: int) -> bool:
    if width <= 0 or height <= 0:
        return False
    g = math.gcd(height, n)
    return math.gcd(width, height // g) == 1

# def lcm(a, b):
#     return a // math.gcd(a, b) * b

# def generateSequence(n, m) -> str:
#     if n == 1:
#         return "D"
#     elif m == 1:
#         return "L"

#     factors = commonPrimeFactors(n, m)
#     # no common factors
#     if len(factors) == 0:
#         return "LD"

#     mul = math.prod(factors)
#     # print("mul", mul, "factors", factors)

#     vertical = "L" if n % mul == 0 else "D"
#     horizontal = "D" if n % mul == 0 else "L"

#     if n % mul == 0 and m % mul == 0:
#         # no easy solution
#         return bruteForce(n, m)

#     factorsSolution = vertical * (mul - 1) + horizontal

#     return factorsSolution


# x = (dx * h) mod w
# smallest dx where x != 0

# stdin = sys.stdin.read()
# data = stdin.split("\n")

# a = data[0].split(" ")
# n, m = int(a[0]), int(a[1])
# n = 9
# m = 6
# seq = generateSequence(n, m)
# print(len(seq))
# print(seq)
# exit(0)


def test(h, w):
    print(f"Running test, n = {w}, m = {h}")
    sys.stdout.flush()

    seqIndex = 0

    x = y = 0
    start = time.time()
    seq = bruteForce(h, w)
    end = time.time()
    print(seq, end="")
    stood = 0

    grid = [[0] * w for _ in range(h)]

    while True:
        if grid[y][x] == 0:
            stood += 1

        grid[y][x] += 1
        if grid[y][x] > 5:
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

        if stood >= w * h:
            break

        # print(x, y, seqIndex)

        seqIndex += 1
        if seqIndex >= len(seq):
            seqIndex = 0

        # for rowId, row in enumerate(grid):
        #     string = "".join(list(map(str,row)))
        #     print(string)

        # # # time.sleep(1)
        # print(f'\033[{h + 1}A')

    print(
        f"\033[1A\rtest n = {w}, m = {h} succesfull with len {len(seq)}, after {round(end-start,3)}s\n"
    )


while True:
    n = random.randint(1, 1000)
    m = random.randint(1, 1000)
    test(n, m)


# test(9, 18)
