import math
import sys

data = next(sys.stdin).split("\n")

a = data[0].split(" ")
size, kings = int(a[0]), int(a[1])




# GDID == [y][x]!!!


minGrid = [[0] * math.ceil(size / 2) for _ in range(math.ceil(size / 2))]

for y in range(size):
    row = next(sys.stdin)
    for x, cell in enumerate(row.split(" ")):
        if int(cell):
            minGrid[y // 2][x // 2] = int(cell)


minEndGrid = [[0] * math.ceil(size / 2) for _ in range(math.ceil(size / 2))]

for y in range(size):
    row = next(sys.stdin)
    for x, cell in enumerate(row.split(" ")):
        if int(cell):
            minEndGrid[y // 2][x // 2] = int(cell)



# print(str(minGrid).replace("], ", "],\n "))
# print(str(minEndGrid).replace("], ", "],\n "))

from router import solve_sliding_puzzle

allowDiagonals = size % 2 == 0
sol = solve_sliding_puzzle(minGrid, minEndGrid, allowDiagonals)

if sol or minGrid == minEndGrid:
    print("TAK")
else:
    print("NIE")

# print(move(start=(0,0), end=(0,1)))
