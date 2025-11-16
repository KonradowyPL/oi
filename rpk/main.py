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


def flatten(grid):
    return [x for row in grid for x in row]


def inversionCount(arr):
    # count inversions ignoring 0 (blank)
    inv = 0
    nums = [x for x in arr if x != 0]
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] > nums[j]:
                inv += 1
    return inv


flattenedStart = flatten(minGrid)
flattenEnd = flatten(minEndGrid)


numBlanks = flattenedStart.count(0)

allowDiagonals = size % 2 == 0

print("start\n" + str(minGrid).replace("], ", "],\n "), file=sys.stderr)
print("end\n" + str(minEndGrid).replace("], ", "],\n "), file=sys.stderr)
print("allowDiagonals", allowDiagonals, file=sys.stderr)


if numBlanks == 0:
    print("NIE")
    exit(0)
if numBlanks == 1 and not allowDiagonals:
    if len(minGrid) % 2 == 1:
        if inversionCount(flattenedStart) % 2 != inversionCount(flattenEnd) % 2:
            print("NIE")
            exit(0)
    else:
        blankStart = flattenedStart.index(0) // len(minGrid)
        blankEnd = flattenEnd.index(0) // len(minGrid)

        if (inversionCount(flattenedStart) + blankStart) % 2 != (
            inversionCount(flattenEnd) + blankEnd
        ) % 2:
            print("NIE")
            exit(0)


from router import solve


if minGrid == minEndGrid:
    print("TAK")
    exit(0)

sol = solve(minGrid, minEndGrid, allowDiagonals)


if sol:
    print("TAK")
else:
    print("NIE")
    raise RuntimeError

# # print(move(start=(0,0), end=(0,1)))
