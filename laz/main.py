import math
import sys
from plosedzialaj import validSolution


def lcm(a, b):
    return a // math.gcd(a, b) * b


# function that calcylates if
# basing on a pattern:
# n moves down, 1 move right
# user will eventually stand on all tiles.
# def validSolution(width: int, height: int, n: int) -> bool:
#     if width <= 0 or height <= 0:
#         return False
#     g = math.gcd(height, n)
#     print(width, height, n, g,
#           math.gcd(width, height // g), lcm(width, height))
#     return math.gcd(width, height // g) == 1


# brute forces the validSolutionFunction on all possible parameters
def bruteForce(a: int, b: int) -> str: 
    for d in range(1, max(a, b)):
        if validSolution(a, b, d):
            return "D" * d + "P"
        # if validSolution(b, a, d):
        #     return "P" * d + "D"

    # print('failsafe')
    # return "D" * (a - 1) + "P"
    return ""
    
    
    if a > b:
        return "D" * (b - 1) + "P"
    return "P" * (a - 1) + "D"


def calculate(a, b) -> str:
    if a == 2 or b == 2:
        return "DP"
    
    bf = bruteForce(a, b)
    return bf
    
    if len(bf) >= min(a,b):
        if a > b:
            return "D" * (b - 1) + "P"
        return "P" * (a - 1) + "D"
    return bf

if __name__ == "__main__":
    stdin = sys.stdin.read()
    data = stdin.split("\n")

    a = data[0].split(" ")
    n, m = int(a[0]), int(a[1])

    seq = calculate(n, m)
    print(len(seq))
    print(seq)
