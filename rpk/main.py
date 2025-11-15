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





from router import solve

allowDiagonals = size % 2 == 0

print("start\n" + str(minGrid).replace("], ", "],\n "), file=sys.stderr)
print("end\n" + str(minEndGrid).replace("], ", "],\n "), file=sys.stderr)
print("allowDiagonals", allowDiagonals, file=sys.stderr)

if minGrid == minEndGrid:
    print("TAK")
    exit(0)

sol = solve(minGrid, minEndGrid, allowDiagonals)


if sol:
    print("TAK")
else:
    print("NIE")

# # print(move(start=(0,0), end=(0,1)))
