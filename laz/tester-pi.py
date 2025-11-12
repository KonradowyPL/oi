import time
import random
from main import calculate

longestTest = 0
longsetData = (0, 0)


def test(height, width):
    global longestTest
    global longsetData

    # print(f"Running test, n = {height}, m = {width}")

    start = time.time()
    seq = calculate(height, width)
    end = time.time()
    # print(seq, end="")

    if end - start > longestTest:
        longestTest = end - start
        longsetData = (height, width)

    return

    seqIndex = 0
    x = y = 0
    stood = 0
    grid = [[0] * width for _ in range(height)]

    while True:
        if grid[y][x] == 0:
            stood += 1

        grid[y][x] += 1

        if grid[y][x] > 10:
            print()
            raise RuntimeError

        char = seq[seqIndex]

        if char == "L":
            x, y = ((x - 1) % width, y)
        if char == "P":
            x, y = ((x + 1) % width, y)
        if char == "G":
            x, y = (x, (y - 1) % height)
        if char == "D":
            x, y = (x, (y + 1) % height)

        if stood >= width * height:
            break

        # print(x, y, seqIndex)

        seqIndex += 1
        if seqIndex >= len(seq):
            seqIndex = 0

        # for rowId, row in enumerate(grid):
        #     string = "".join(list(map(str,row)))
        #     print(string)

        # time.sleep(0.1)
        # print(f'\033[{h + 1}A')

    print(
        f"\033[1A\rtest n = {height}, m = {width} succesfull with len {len(seq)}, after {round(end-start,3)}s"
    )


# print(test(48, 3))
# exit()

# 0.7842061519622803 (931109, 931109)
# 1.1591627597808838 (913272, 913272)
# 0.23367953300476074 (1000000, 750000)

import multiprocessing as mp

def main():
    try:
        # Number of processes = number of CPU cores (you can adjust)
        numProcesses = mp.cpu_count()

        for m in range(112936, 1000000):
            print(m, round(longestTest, 5), longsetData)

            # Prepare all arguments for this 'm'
            argsList = [(n, m) for n in range(1000000)]

            # Use a pool of worker processes
            with mp.Pool(processes=numProcesses) as pool:
                # Map the worker function to the argument list
                results = pool.map(worker, argsList)

                # Optionally, process results
                for res in results:
                    pass  # do something with each result if needed
# try:
#     for m in range(112936, 1000000, 1):
#         print(m, round(longestTest, 5), longsetData, )
#         for n in range(1000000):

#             test(n, m)
    except KeyboardInterrupt:
        print("\n\n", longestTest, longsetData)
    finally:
        print("\n\n", longestTest, longsetData)
        
def worker(args):
    n, m = args
    return test(n, m)  # Replace with your actual function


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

# test n = 48, m = 64 succesfull with len 16, after 0.0s
# DDDDDDDDDDDDDDDP
