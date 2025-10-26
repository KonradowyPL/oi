import time
import random
from main import bruteForce

longestTest = 0
longsetData = (0, 0)


def test(h, w):
    global longestTest
    global longsetData

    print(f"Running test, n = {w}, m = {h}")

    start = time.time()
    seq = bruteForce(h, w)
    end = time.time()
    print(seq, end="")

    if end - start > longestTest:
        longestTest = end - start
        longsetData = (h, w)

    seqIndex = 0
    x = y = 0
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


# try:
#     while True:
#         n = random.randint(1, 100)
#         m = random.randint(1, 100)
#         test(n, m)
# except KeyboardInterrupt:
#     print(longestTest, longsetData)

# test(70, 14)

# res = []
# for w in range(1000):
#     for h in range(1000):
#         res.append(len(bruteForce(w, h)))

# print(res)

# def test2(w, h, n):
#     grid = [[False] * w for _ in range(h)]
#     x = y = 0
#     while True:
#         # move down n steps
#         for _ in range(n):
#             grid[y][x] = True
#             y = (y + 1) % h
#         # move right 1 step
#         grid[y][x] = True
#         x = (x + 1) % w

#         if all(all(row) for row in grid):
#             return True


# test2(12, 8, 4)
