import copy

tileMap: dict[int, tuple[int, int]] = {}
moveBuffer: list[tuple[tuple[int, int], tuple[int, int]]] = []
negIndex: int = -1
s: int = 0

grid: list[list[int]] = []
endGrid: list[list[int]] = []


def findTile(tile: int) -> tuple[int, int]:
    if tile == 0:
        return findBlank()

    return tileMap[tile]


def findBlank(err: bool = True) -> tuple[int, int]:
    return findTileNonGrid(grid, 0, err)


def findTileNonGrid(
    nonGrid: list[list[int]], tile: int, err: bool = True
) -> tuple[int, int]:
    for y in range(len(nonGrid)):
        for x in range(len(nonGrid)):
            if nonGrid[y][x] == tile:
                return (y, x)
    if err:
        raise RuntimeError
    return None  # pyright:ignore


def sign(n: int) -> int:
    if n > 0:
        return 1
    return -1


def doMove(
    start: tuple[int, int],
    end: tuple[int, int],
    allowDiagonals: bool = False,
    _grid: list[list[int]] = None,  # pyright:ignore
):
    if _grid is None:
        _grid = grid  # python schenanigans
    assert not _grid[end[0]][end[1]], "Attempt to move to a non-empty tile"
    assert abs(start[0] - end[0]) == 1 or abs(start[1] - end[1]) == 1, "Illegal move"
    assert abs(start[0] - end[0]) + abs(start[1] - end[1]) == 1 or (
        allowDiagonals and abs(start[0] - end[0]) + abs(start[1] - end[1]) == 2
    ), f"Illegal diagonal move (allowDiagonals is {allowDiagonals})"
    assert (
        start[0] >= 0 and start[0] < s and start[1] >= 0 and start[1] < s
    ), "Illegal start pos"
    assert end[0] >= 0 and end[0] < s and end[1] >= 0 and end[1] < s, "Illegal end pos"

    _grid[end[0]][end[1]] = _grid[start[0]][start[1]]
    _grid[start[0]][start[1]] = 0
    tileMap[_grid[end[0]][end[1]]] = end
    if _grid[end[0]][end[1]] > 0 and grid is _grid:
        moveBuffer.append((start, end))


def moveBlank(
    grid: list[list[int]],
    start: tuple[int, int],
    end: tuple[int, int],
    yFirst: bool = False,
    isGrid: bool = True,
    skip: bool = True,
    _grid: list[list[int]] = None,  # pyright:ignore
):
    if _grid is None:
        _grid = grid  # python schenanigans
    if grid[start[0]][start[1]] != 0:
        raise RuntimeError
    if grid[end[0]][end[1]] == 0 and skip:
        return

    dx = sign(end[1] - start[1])
    dy = sign(end[0] - start[0])

    if yFirst:
        for y in range(start[0], end[0], dy):
            doMove((y + dy, start[1]), (y, start[1]), _grid=_grid)

        for x in range(start[1], end[1], dx):
            doMove((end[0], x + dx), (end[0], x), _grid=_grid)

    else:
        for x in range(start[1], end[1], dx):
            doMove((start[0], x + dx), (start[0], x), _grid=_grid)

        for y in range(start[0], end[0], dy):
            doMove((y + dy, end[1]), (y, end[1]), _grid=_grid)


def movePiece(
    start: tuple[int, int],
    end: tuple[int, int],
    blank: tuple[int, int],
    forceRouter: bool = False,
):
    if start == end:
        return

    if grid[blank[0]][blank[1]] != 0:
        raise RuntimeError

    if grid[start[0]][start[1]] == 0 and not forceRouter:
        return moveBlank(grid, start, end)

    piece = start
    doX = start[1] != end[1]
    # x movement
    directionX = sign(end[1] - start[1])
    if doX:
        blankGoal = (start[0], start[1] + directionX)

        # edge case: blank and start have the same y pos
        if blank[0] == start[0]:
            preGoalRow = blank[0] - 1 if blank[0] == s - 1 else blank[0] + 1
            preGoal = (preGoalRow, blank[1])

            moveBlank(grid, blank, preGoal)
            blank = preGoal

        moveBlank(grid, blank, blankGoal)
        doMove(start, blankGoal)

        piece = blankGoal
        blank = start

        sideY = piece[0] - (1 if piece[0] == s - 1 else -1)

        # x loop
        for x in range(piece[1], end[1], directionX):

            # collapse tunnel
            doMove((sideY, x - directionX), (piece[0], x - directionX))

            # reshuffle
            doMove((sideY, x), (sideY, x - directionX))
            doMove((sideY, x + directionX), (sideY, x))
            doMove((piece[0], x + directionX), (sideY, x + directionX))

            # move piece into next column
            doMove((piece[0], x), (piece[0], x + directionX))

        piece = (start[0], end[1])
        blank = (start[0], end[1] - directionX)

    # y movement
    if piece[0] != end[0]:
        sideX = piece[1] - (1 if piece[1] == s - 1 else -1)

        directionY = sign(end[0] - piece[0])
        # move blank in front of piece
        # if doX:
        if not doX:
            sx = piece[1] + sign(blank[1] - piece[1]) if blank[1] != piece[1] else sideX
            blankGoal = (piece[0], sx)
            moveBlank(grid, blank, blankGoal)
            blank = blankGoal

        blankGoal = (piece[0] + directionY, piece[1])
        moveBlank(grid, blank, blankGoal, yFirst=True)
        blank = blankGoal

        # move piece forward
        doMove(piece, blank)
        piece, blank = blank, piece

        # y loop
        for y in range(piece[0], end[0], directionY):

            # collapse tunnel
            doMove((y - directionY, sideX), (y - directionY, piece[1]))

            # reshuffle
            doMove((y, sideX), (y - directionY, sideX))
            doMove((y + directionY, sideX), (y, sideX))
            doMove((y + directionY, piece[1]), (y + directionY, sideX))

            # move piece into next row
            doMove((y, piece[1]), (y + directionY, piece[1]))


def solveRow(y: int):
    global negIndex

    for x in range(0, s - 2):
        # allready correct
        if grid[y][x] == endGrid[y][x]:
            # freeze blank tile
            if endGrid[y][x] == 0:
                endGrid[y][x] = grid[y][x] = negIndex
                tileMap[negIndex] = (y, x)
                negIndex -= 1
            continue

        # has to be emptied
        if endGrid[y][x] == 0:
            if grid[y + 1][x] != 0:
                moveBlank(grid, findBlank(), (y + 1, x), yFirst=True)
            doMove((y, x), (y + 1, x))

            endGrid[y][x] = grid[y][x] = negIndex
            tileMap[negIndex] = (y, x)

            negIndex -= 1

            continue

        p = findBlank()
        if p[0] == y:
            doMove((p[0] + 1, p[1]), p)
            p = (p[0] + 1, p[1])

        t = findTile(endGrid[y][x])

        if t[0] == y + 1:
            movePiece(t, (y + 2, x), p)
            t = (y + 2, x)

        p = findBlank()
        if p[0] == y:
            doMove((p[0] + 1, p[1]), p)
            p = (p[0] + 1, p[1])

        movePiece(t, (y, x), p)
        # move blank 1 down
        if grid[y][x + 1] == 0:
            doMove((y + 1, x + 1), (y, x + 1))

    # freze last 2 blank tiles:
    if endGrid[y][s - 2] == 0:
        pos = findBlank()
        endGrid[y][s - 2] = negIndex
        grid[pos[0]][pos[1]] = negIndex
        tileMap[negIndex] = pos

        negIndex -= 1
    if endGrid[y][s - 1] == 0:
        pos = findBlank()
        endGrid[y][s - 1] = negIndex
        grid[pos[0]][pos[1]] = negIndex
        tileMap[negIndex] = pos
        negIndex -= 1

    if grid[y][s - 2] == endGrid[y][s - 2] and grid[y][s - 1] == endGrid[y][s - 1]:
        return

    p = findBlank()
    if p[0] == y:
        doMove((p[0] + 1, p[1]), p)
        p = (p[0] + 1, p[1])

    # step 0: move remaining pieces to safe spot:
    movePiece(
        findTile(endGrid[y][s - 2]),
        (y + 2, s - 1),
        p,
    )

    p = findBlank()
    if p[0] == y:
        doMove((p[0] + 1, p[1]), p)
        p = (p[0] + 1, p[1])

    movePiece(
        findTile(endGrid[y][s - 1]),
        (y + 2, s - 1),
        p,
    )

    p = findBlank()
    if p[0] == y:
        doMove((p[0] + 1, p[1]), p)
        p = (p[0] + 1, p[1])

    # step 1: move pieces to the correct place
    movePiece(
        findTile(endGrid[y][s - 2]),
        (y, s - 1),
        p,
        forceRouter=True,
    )

    p = findBlank()
    if p[0] == y:
        doMove((p[0] + 1, p[1]), p)
        p = (p[0] + 1, p[1])

    movePiece(
        findTile(endGrid[y][s - 1]),
        (y, s - 1),
        p,
        forceRouter=True,
    )


# solves fainal two rows
def solveLastRows():
    global negIndex

    for x in range(0, s - 2):
        if endGrid[s - 1][x] == 0:
            pos = findBlank()
            endGrid[s - 1][x] = negIndex
            grid[pos[0]][pos[1]] = negIndex
            tileMap[negIndex] = pos
            negIndex -= 1

        if endGrid[s - 2][x] == 0:
            pos = findBlank()
            endGrid[s - 2][x] = negIndex
            grid[pos[0]][pos[1]] = negIndex
            tileMap[negIndex] = pos
            negIndex -= 1

        if grid[s - 1][x] == endGrid[s - 1][x] and grid[s - 2][x] == endGrid[s - 2][x]:
            continue

        # step 0: move pieces to a safe spot:
        movePiece(
            findTile(endGrid[s - 2][x]),
            (s - 1, x + 2),
            findBlank(),
        )

        movePiece(
            findTile(endGrid[s - 1][x]),
            (s - 1, x + 2),
            findBlank(),
        )

        # step 1: move bottom piece
        movePiece(
            findTile(endGrid[s - 2][x]),
            (s - 1, x),
            findBlank(),
            forceRouter=True,
        )

        if grid[s - 2][x] == 0:
            doMove((s - 2, x + 1), (s - 2, x))

        # step 2: move top piece
        movePiece(
            findTile(endGrid[s - 1][x]),
            (s - 1, x + 1),
            findBlank(),
            forceRouter=True,
        )
        movePiece(
            findTile(endGrid[s - 1][x]),
            (s - 1, x),
            findBlank(),
            forceRouter=True,
        )


def solve(start: list[list[int]], _end: list[list[int]], allowDiagonals):
    global grid
    global endGrid
    global s

    endGrid = _end
    origEnd = copy.deepcopy(endGrid)
    grid = copy.deepcopy(start)
    s = len(start)

    # presolve
    # find two blanks and move them to the bottom-right edge
    firstBlank = findTileNonGrid(endGrid, 0)

    moveBlank(
        endGrid, firstBlank, (s - 1, s - 1), False, False, skip=False, _grid=endGrid
    )
    endGrid[s - 1][s - 1] = -1
    secondBlank = findTileNonGrid(endGrid, 0, err=False)
    if secondBlank:
        moveBlank(
            endGrid,
            secondBlank,
            (s - 2, s - 1),
            isGrid=False,
            skip=False,
            _grid=endGrid,
        )
    firstBlankPos = findTileNonGrid(endGrid, -1)
    endGrid[firstBlankPos[0]][firstBlankPos[1]] = 0

    #  map tile -> pos
    for y, col in enumerate(grid):
        for x, cell in enumerate(col):
            tileMap[cell] = (y, x)

    # solve rows except last two
    for y in range(0, s - 2):
        solveRow(y)

    # slove last two rows
    solveLastRows()

    # solve fainal 2x2 square
    smallSolver(allowDiagonals, bool(secondBlank))

    # integrity check
    assert grid == endGrid

    # revert presolve moves
    if secondBlank:
        moveBlank(grid, (s - 2, s - 1), secondBlank, yFirst=True, skip=False)
    moveBlank(grid, (s - 1, s - 1), firstBlank, yFirst=True, skip=False)

    grid = list(map(lambda x: list(map(lambda y: y if y > 0 else 0, x)), grid))
    # intergrity check v2
    assert grid == origEnd

    return moveBuffer


# solve fainal 2x2 grid
def smallSolver(allowDiagonals: bool, secondBlank: bool):
    if secondBlank:
        # case: at least two empty cells
        # all positions eaisly reachable
        for _ in range(2):
            for y in range(s - 2, s):
                for x in range(s - 2, s):
                    if grid[y][x] == 0 or grid[y][x] == endGrid[y][x]:
                        continue

                    target = findTileNonGrid(endGrid, grid[y][x])

                    diff = (y - target[0], x - target[1])
                    relDiff = abs(diff[0]), abs(diff[1])
                    assert relDiff[0] < 2 and relDiff[1] < 2, "Unsolvable configuration"

                    if relDiff == (1, 1):
                        a = (y, target[1])
                        b = (target[0], x)

                        if grid[a[0]][a[1]] == 0:
                            doMove((y, x), a, allowDiagonals)
                            y, x = a
                        elif grid[b[0]][b[1]] == 0:
                            doMove((y, x), b, allowDiagonals)
                            y, x = b
                        else:
                            # should be impossible to reach
                            raise RuntimeError

                        diff = (y - target[0], x - target[1])
                        relDiff = abs(diff[0]), abs(diff[1])

                    if grid[target[0]][target[1]] != 0:
                        # move target to opposite corner
                        if y == target[0]:
                            u = s - 2 if y == s - 1 else s - 1
                            pos = (u, target[1])
                        else:
                            u = s - 2 if x == s - 1 else s - 1
                            pos = (target[0], u)
                        doMove(target, pos)
                    doMove((y, x), target, _grid=grid)

    elif allowDiagonals:
        # case: 1 empty cell, diagonals avaiable
        # has to be possible
        for y in range(s - 2, s):
            for x in range(s - 2, s):
                if grid[y][x] == 0 or grid[y][x] == endGrid[y][x]:
                    continue

                target = findTileNonGrid(endGrid, grid[y][x])

                if grid[target[0]][target[1]] == 0:
                    doMove((y, x), target, True)
                    continue
                blank = findBlank()
                doMove(target, blank, True)
                doMove((y, x), target, True)

    else:
        # rotate
        # possibly unsolvable
        blank = findBlank()
        rel = (s - 1 - blank[0], s - 1 - blank[0])

        sequence = [(0, 0), (1, 0), (1, 1), (0, 1)]
        i = sequence.index(rel)

        for k in range(2, 4 * 5):
            pos = sequence[(i + k) % 4]
            gridPos = (pos[0] + s - 2, pos[1] + s - 2)

            if gridPos == blank:
                continue  # TODO: find out why, this should be unreachable

            doMove(gridPos, blank)

            blank = gridPos

            if (
                grid[s - 1][s - 1] == endGrid[s - 1][s - 1]
                and grid[s - 2][s - 1] == endGrid[s - 2][s - 1]
                and grid[s - 1][s - 2] == endGrid[s - 1][s - 2]
                and grid[s - 2][s - 2] == endGrid[s - 2][s - 2]
            ):
                return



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



checkerGrid = copy.deepcopy(minGrid)

if minGrid == minEndGrid:
    sol = []
else:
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
for move in reversed(subMoveBfr):
    print(*move)

# print(sol)

# if sol:
#     print("TAK")
# else:
#     print("NIE")
#     raise RuntimeError

# # print(move(start=(0,0), end=(0,1)))
