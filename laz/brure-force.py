# from math import gcd
import time

# def lcm(a, b):
#     return a // gcd(a, b) * b

# # def visitsAllTiles(width: int, height: int, n: int) -> bool:
# #     if width <= 0 or height <= 0:
# #         return False

# #     period = lcm(width * (n + 1), height)
# #     seen = [[False] * height for _ in range(width)]

# #     for t in range(period):
# #         x = (t // (n + 1)) % width
# #         y = t % height
# #         seen[x][y] = True

# #     return all(all(col) for col in seen)

# def visitsAllTiles(width: int, height: int, n: int) -> bool:
#     if width <= 0 or height <= 0:
#         return False
#     g = gcd(height, n)
#     return gcd(width, height // g) == 1


# # n = 64 # h, height, y
# # m = 958 # w, width, x
# n = 8
# m = 8
# # print(minSequence(n, m))
# print(visitsAllTiles(8, 4, 4))


def test(h, w, seq) -> bool:
    # print(f"Running test, n = {w}, m = {h}")

    # print(seq, end="")

    seqIndex = 0
    x = y = 0
    stood = 0
    grid = [[0] * w for _ in range(h)]

    while True:
        if grid[y][x] == 0:
            stood += 1

        grid[y][x] += 1

        if grid[y][x] > 5:
            return False

        char = seq[seqIndex]

        if char == "L":
            x, y = ((x - 1) % w, y)
        if char == "P":
            x, y = ((x + 1) % w, y)
        if char == "G":
            x, y = (x, (y - 1) % h)
        if char == "D":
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

        # time.sleep(1)
        # print(f'\033[{h + 1}A')

    # print(
    #     f"\033[1A\rtest n = {w}, m = {h} succesfull with len {len(seq)}, after {round(end-start,3)}s\n"
    # )

    return True


from main import calculate
import sys
import random

num = 100

# TODO: solution where width < height

# for height in range(2, num):
#     for width in range(2, num):

while True:
        height = random.randint(2, 1000)
        width = random.randint(2, 1000)



# for height in range(2, num):
#     for width in range(height, num):
        # print(f"height = {height}, width = {width}")
        # for height in range(2, 10):

        print('testing', height, width, '...')

        bf = calculate(height, width)

        print('got solution')
        
        minLen = 1
        while not test(
            height, width, "D" * minLen + "P"
        ):  # and not test(height, width, "P" * minLen + "D"):
            minLen += 1

        if len(bf) != minLen + 1:
            print(
                f"height = {height}, width = {width}. Solver returned {len(bf)-1}, min = {minLen}",
                (
                    (
                        "(valid)"
                        if test(height, width, "D" * (len(bf) - 1) + "P")
                        else "INVALID!"
                    )
                    if len(bf) > minLen + 1
                    else "LT!"
                ),
                file=sys.stderr
            )
