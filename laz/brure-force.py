import time
from main import calculate
import sys
import random


longestTest = 0
longsetData = (0, 0)

def test(h, w, seq) -> bool:
    seqIndex = 0
    x = y = 0
    stood = 0
    grid = [[0] * w for _ in range(h)]

    while True:
        if grid[y][x] == 0:
            stood += 1

        grid[y][x] += 1

        if grid[y][x] > 2:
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




num = 200


# for height in range(2, num):
#     for width in range(2, num):

# i = 0

# while True:
#         height = random.randint(2, 1000)
#         width = random.randint(2, 1000)
        
#         if height == width:
#             continue
        
#         i += 1
#         print(f"test {i}: {height}x{width}. maxtime: {round(longestTest, 5)} for {longsetData}          ", end="\r")
        

for height in range(2, num):
    # print(height, "            ", end = "\r",)
        # width = height * 2 + 3
    for width in range(2, num):
        # print(f"height = {height}, width = {width}")
        
        start = time.time()
        bf = calculate(height, width)
        end = time.time()

        if end - start > longestTest:
            longestTest = end - start
            longsetData = (height, width)

        minLen = 1
        while not test(height, width, "D" * minLen + "P") and not test(
            height, width, "P" * minLen + "D"
        ):
            minLen += 1
            
        assert test(height, width, bf), f"height={height}, width={width}, got={bf}"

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
                file=sys.stderr,
            )


print(f"longest: {longestTest}, with size: {longsetData}")