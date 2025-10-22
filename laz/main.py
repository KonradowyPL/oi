import math
import sys


def lcm(a, b):
    return a // math.gcd(a, b) * b

# function that calcylates if
# basing on a pattern:
# n moves down, 1 move right
# user will eventually stand on all tiles.
def validSolution(width: int, height: int, n: int) -> bool:
    """
    Exact test: iterate all elementary steps in one full period and mark the
    exact tiles visited. Returns True iff every tile (x,y) is visited.
    """
    if width <= 0 or height <= 0:
        return False

    period = lcm(width * (n + 1), height)   # period in elementary steps
    seen = [[False] * height for _ in range(width)]

    for t in range(period):
        x = (t // (n + 1)) % width
        y = t % height
        seen[x][y] = True

    return all(all(col) for col in seen)

# brute forces the validSolutionFunction on all possible parameters
def bruteForce(a: int, b: int) -> str:
    for d in range(1, max(a, b)):
        if validSolution(a, b, d):
            return "D" * d + "P"
        if validSolution(b, a, d):
            return "P" * d + "D"

    if a > b:
        return "D" * (b - 1) + "P"
    return "P" * (a - 1) + "D"


if __name__ == "__main__":
    stdin = sys.stdin.read()
    data = stdin.split("\n")

    a = data[0].split(" ")
    n, m = int(a[0]), int(a[1])

    seq = bruteForce(n, m)
    print(len(seq))
    print(seq)
