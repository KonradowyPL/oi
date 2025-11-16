import math
import sys

data = next(sys.stdin).split("\n")

a = data[0].split(" ")
size, kings = int(a[0]), int(a[1])
allowDiagonals = size % 2 == 0


# GDID == [y][x]!!!


minGrid = [[0] * math.ceil(size / 2) for _ in range(math.ceil(size / 2))]

preMoveBfr = []
subMoveBfr = []

for y in range(size):
    row = next(sys.stdin)
    for x, cell in enumerate(row.split(" ")):
        if int(cell):
            minGrid[y // 2][x // 2] = int(cell)
            if y % 2 != 0:
                preMoveBfr.append((int(cell), y // 2 * 2 + 1, x + 1))
            if x % 2 != 0:
                preMoveBfr.append((int(cell), y // 2 * 2 + 1, x // 2 * 2 + 1))

minEndGrid = [[0] * math.ceil(size / 2) for _ in range(math.ceil(size / 2))]

for y in range(size):
    row = next(sys.stdin)
    for x, cell in enumerate(row.split(" ")):
        if int(cell):
            minEndGrid[y // 2][x // 2] = int(cell)
            if y % 2 != 0:
                subMoveBfr.append((int(cell), y + 1, x + 1))
            if x % 2 != 0:
                subMoveBfr.append((int(cell), y // 2 * 2 + 1, x + 1))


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


# print("start\n" + str(minGrid).replace("], ", "],\n "), file=sys.stderr)
# print("end\n" + str(minEndGrid).replace("], ", "],\n "), file=sys.stderr)
# print("allowDiagonals", allowDiagonals, file=sys.stderr)


if numBlanks == 0:
    if minGrid == minEndGrid:
        print("TAK")
        exit(0)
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


import copy

checkerGrid = copy.deepcopy(minGrid)

from router import solve


if minGrid == minEndGrid:
    print("TAK")
    exit(0)

sol = solve(minGrid, minEndGrid, allowDiagonals)
print("TAK")


moveBfr = []


for move in sol:
    start, end = move

    piece = checkerGrid[start[0]][start[1]]
    middle = (start[0] + end[0], start[1] + end[1])
    if start[0] != end[0] and start[1] != end[1]:
        toAffectY = middle[0] // 2
        toAffectX = middle[1] // 2

        for y in range(len(checkerGrid) - 1, toAffectY, -1):
            curr = checkerGrid[y][toAffectX]
            if not curr or curr == piece:
                continue
            moveBfr.append((curr, y * 2 + 2, toAffectX * 2 + 1))

        for x in range(len(checkerGrid) - 1, toAffectX, -1):
            curr = checkerGrid[toAffectY][x]
            if not curr or curr == piece:
                continue
            moveBfr.append((curr, toAffectY * 2 + 1, x * 2 + 2))

        for y in range(len(checkerGrid) - 1, toAffectY, -1):
            for x in range(len(checkerGrid) - 1, toAffectX, -1):
                curr = checkerGrid[y][x]
                if not curr or curr == piece:
                    continue
                moveBfr.append((curr, y * 2 + 2, x * 2 + 2))

        diff = (end[0] - start[0], end[1] - start[1])

        if diff[0] == diff[1]:
            delta = (0, 0)
        elif diff[0] == -1:
            delta = (0, 1)
        else:
            delta = (1, 0)

        moveBfr.append(
            (piece, start[0] * 2 + 1 + delta[0], start[1] * 2 + 1 + delta[1])
        )
        moveBfr.append((piece, middle[0] + 1 + delta[0], middle[1] + 1 + delta[1]))
        moveBfr.append((piece, end[0] * 2 + 1, end[1] * 2 + 1))

        for y in range(len(checkerGrid) - 1, toAffectY, -1):
            for x in range(len(checkerGrid) - 1, toAffectX, -1):
                curr = checkerGrid[y][x]
                if not curr or curr == piece:
                    continue
                moveBfr.append((curr, y * 2 + 1, x * 2 + 1))

        for x in range(len(checkerGrid) - 1, toAffectX, -1):
            curr = checkerGrid[toAffectY][x]
            if not curr or curr == piece:
                continue
            moveBfr.append((curr, toAffectY * 2 + 1, x * 2 + 1))

        for y in range(len(checkerGrid) - 1, toAffectY, -1):
            curr = checkerGrid[y][toAffectX]
            if not curr or curr == piece:
                continue
            moveBfr.append((curr, y * 2 + 1, toAffectX * 2 + 1))


    else:
        # moveBfr.append("-1")
        moveBfr.append((piece, middle[0] + 1, middle[1] + 1))
        moveBfr.append((piece, end[0] * 2 + 1, end[1] * 2 + 1))
        # moveBfr.append("+1")

    checkerGrid[end[0]][end[1]] = checkerGrid[start[0]][start[1]]
    checkerGrid[start[0]][start[1]] = 0

print(len(moveBfr) + len(subMoveBfr) + len(preMoveBfr))


for move in preMoveBfr:
    print(*move)
# print()
for move in moveBfr:
    print(*move)
# print()
# for move in reversed(subMoveBfr):
#     print(*move)

# print(sol)

# if sol:
#     print("TAK")
# else:
#     print("NIE")
#     raise RuntimeError

# # print(move(start=(0,0), end=(0,1)))
