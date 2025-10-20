
from math import gcd

def lcm(a, b):
    return a // gcd(a, b) * b

# def visitsAllTiles(width: int, height: int, n: int) -> bool:
#     if width <= 0 or height <= 0:
#         return False

#     period = lcm(width * (n + 1), height)
#     seen = [[False] * height for _ in range(width)]

#     for t in range(period):
#         x = (t // (n + 1)) % width
#         y = t % height
#         seen[x][y] = True
        
#     return all(all(col) for col in seen)

def visitsAllTiles(width: int, height: int, n: int) -> bool:
    if width <= 0 or height <= 0:
        return False
    g = gcd(height, n)
    return gcd(width, height // g) == 1


# n = 64 # h, height, y
# m = 958 # w, width, x
n = 8
m = 8
# print(minSequence(n, m))
print(visitsAllTiles(8, 4, 4))


