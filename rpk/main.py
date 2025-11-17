import math
import sys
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
    skip: bool = True,
    _grid: list[list[int]] = None,  # pyright:ignore
):
    # Default grid reference
    if _grid is None:
        _grid = grid

    startY, startX = start
    endY, endX = end

    if grid[startY][startX] != 0:
        raise RuntimeError("Start position must contain the blank (0).")

    if grid[endY][endX] == 0 and skip:
        return  # Already there

    dx = sign(endX - startX)
    dy = sign(endY - startY)

    def moveX(y: int):
        for x in range(startX, endX, dx):
            doMove((y, x + dx), (y, x), _grid=_grid)

    def moveY(x: int):
        for y in range(startY, endY, dy):
            doMove((y + dy, x), (y, x), _grid=_grid)

    if yFirst:
        moveY(startX)
        moveX(endY)
    else:
        moveX(startY)
        moveY(endX)


def movePiece(
    start: tuple[int, int],
    end: tuple[int, int],
    blank: tuple[int, int],
    forceRouter: bool = False,
):
    if start == end:
        return

    startY, startX = start
    endY, endX = end
    blankY, blankX = blank

    # blank must actually be blank
    if grid[blankY][blankX] != 0:
        raise RuntimeError("Blank position must contain 0.")

    # if piece is blank and routing is not forced, just move the blank itself
    if grid[startY][startX] == 0 and not forceRouter:
        return moveBlank(grid, start, end)

    piece = start
    doX = startX != endX
    directionX = sign(endX - startX)

    # X MOVEMENT
    if doX:
        blankGoal = (startY, startX + directionX)

        # edge case: blank shares the same row as the piece
        if blankY == startY:
            preGoalRow = blankY - 1 if blankY == s - 1 else blankY + 1
            preGoal = (preGoalRow, blankX)
            moveBlank(grid, blank, preGoal)
            blank = preGoal
            blankY, blankX = blank

        # move blank in front of the piece
        moveBlank(grid, blank, blankGoal)
        doMove(start, blankGoal)

        piece = blankGoal
        blank = start
        blankY, blankX = blank

        sideY = piece[0] - (1 if piece[0] == s - 1 else -1)

        # sweep across X toward endX
        for x in range(piece[1], endX, directionX):
            # collapse tunnel
            doMove((sideY, x - directionX), (piece[0], x - directionX))

            # reshuffle steps
            doMove((sideY, x), (sideY, x - directionX))
            doMove((sideY, x + directionX), (sideY, x))
            doMove((piece[0], x + directionX), (sideY, x + directionX))

            # move piece into next column
            doMove((piece[0], x), (piece[0], x + directionX))

        piece = (startY, endX)
        blank = (startY, endX - directionX)

    # Y MOVEMENT
    pieceY, pieceX = piece

    if pieceY != endY:
        sideX = pieceX - (1 if pieceX == s - 1 else -1)
        directionY = sign(endY - pieceY)

        # if we did NOT do X routing, prep the blank horizontally first
        if not doX:
            if blankX != pieceX:
                stepX = pieceX + sign(blankX - pieceX)
            else:
                stepX = sideX

            blankGoal = (pieceY, stepX)
            moveBlank(grid, blank, blankGoal)
            blank = blankGoal
            blankY, blankX = blank

        # move blank directly in front of piece vertically
        blankGoal = (pieceY + directionY, pieceX)
        moveBlank(grid, blank, blankGoal, yFirst=True)
        blank = blankGoal

        # move piece into blank
        doMove(piece, blank)
        piece, blank = blank, piece

        # vertical sweep toward endY
        for y in range(piece[0], endY, directionY):
            # collapse
            doMove((y - directionY, sideX), (y - directionY, piece[1]))

            # reshuffle
            doMove((y, sideX), (y - directionY, sideX))
            doMove((y + directionY, sideX), (y, sideX))
            doMove((y + directionY, piece[1]), (y + directionY, sideX))

            # move piece into next row
            doMove((y, piece[1]), (y + directionY, piece[1]))


def solveRow(y: int):
    global negIndex

    def ensureBlankNotOnRow(y):
        p = findBlank()
        if p[0] == y:
            doMove((p[0] + 1, p[1]), p)
            return (p[0] + 1, p[1])
        return p

    def freezeTileAt(y, x):
        global negIndex
        pos = (y, x)
        endGrid[y][x] = negIndex
        grid[y][x] = negIndex
        tileMap[negIndex] = pos
        negIndex -= 1

    for x in range(0, s - 2):

        # already correct
        if grid[y][x] == endGrid[y][x]:
            if endGrid[y][x] == 0:
                freezeTileAt(y, x)
            continue

        # has to be emptied
        if endGrid[y][x] == 0:
            # empty out tile below
            if grid[y + 1][x] != 0:
                moveBlank(grid, findBlank(), (y + 1, x), yFirst=True)

            doMove((y, x), (y + 1, x))
            freezeTileAt(y, x)
            continue

        p = ensureBlankNotOnRow(y)
        t = findTile(endGrid[y][x])

        # edge case: tile is directly below
        if t[0] == y + 1:
            movePiece(t, (y + 2, x), p)
            t = (y + 2, x)

        p = ensureBlankNotOnRow(y)

        # route the tile into position
        movePiece(t, (y, x), p)

        # edge case: tile directly to the right
        if grid[y][x + 1] == 0:
            doMove((y + 1, x + 1), (y, x + 1))

    # freeze last 2 tiles if blank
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

    # allready correct
    if grid[y][s - 2] == endGrid[y][s - 2] and grid[y][s - 1] == endGrid[y][s - 1]:
        return

    # solve the last 2 tiles of the row

    # Step 0: move remaining pieces to safe location
    p = ensureBlankNotOnRow(y)
    movePiece(findTile(endGrid[y][s - 2]), (y + 2, s - 1), p)

    p = ensureBlankNotOnRow(y)
    movePiece(findTile(endGrid[y][s - 1]), (y + 2, s - 1), p)

    # Step 1: move each piece into final position using force routing
    p = ensureBlankNotOnRow(y)
    movePiece(findTile(endGrid[y][s - 2]), (y, s - 1), p, forceRouter=True)

    p = ensureBlankNotOnRow(y)
    movePiece(findTile(endGrid[y][s - 1]), (y, s - 1), p, forceRouter=True)


# solves fainal two rows
def solveLastRows():
    global negIndex

    last = s - 1
    second = s - 2

    def freezeIfBlank(row: int, col: int):
        global negIndex
        if endGrid[row][col] == 0:
            pos = findBlank()
            endGrid[row][col] = negIndex
            grid[pos[0]][pos[1]] = negIndex
            tileMap[negIndex] = pos
            negIndex -= 1

    def bothCorrect(col: int):
        return (
            grid[last][col] == endGrid[last][col]
            and grid[second][col] == endGrid[second][col]
        )

    # solve columns left to right, except last two
    for x in range(0, s - 2):

        # freeze blanks if needed
        freezeIfBlank(last, x)
        freezeIfBlank(second, x)

        # already correct
        if bothCorrect(x):
            continue

        # step 0: move both target tiles to a safe area
        movePiece(findTile(endGrid[second][x]), (last, x + 2), findBlank())
        movePiece(findTile(endGrid[last][x]), (last, x + 2), findBlank())

        # step 1: place the bottom (second row) tile
        movePiece(
            findTile(endGrid[second][x]), (last, x), findBlank(), forceRouter=True
        )

        # edge case: blank is aboce
        if grid[second][x] == 0:
            doMove((second, x + 1), (second, x))

        # step 2: place the top (last row) tile
        movePiece(
            findTile(endGrid[last][x]), (last, x + 1), findBlank(), forceRouter=True
        )
        movePiece(findTile(endGrid[last][x]), (last, x), findBlank(), forceRouter=True)


def solve(start: list[list[int]], _end: list[list[int]], allowDiagonals):
    global grid
    global endGrid
    global s

    # init
    endGrid = _end
    origEnd = copy.deepcopy(endGrid)
    grid = copy.deepcopy(start)
    s = len(start)

    # presolve
    # find two blanks and move them to the bottom-right edge
    firstBlank = findTileNonGrid(endGrid, 0)

    moveBlank(endGrid, firstBlank, (s - 1, s - 1), False, skip=False, _grid=endGrid)
    endGrid[s - 1][s - 1] = -1
    secondBlank = findTileNonGrid(endGrid, 0, err=False)
    if secondBlank:
        moveBlank(endGrid, secondBlank, (s - 2, s - 1), skip=False, _grid=endGrid)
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
    # case: at least two empty cells
    # all positions are easily reachable
    if secondBlank:
        for _ in range(2):  # repeat twice to put all tiles
            for y in range(s - 2, s):
                for x in range(s - 2, s):
                    current = grid[y][x]
                    if current == 0 or current == endGrid[y][x]:
                        continue

                    target = findTileNonGrid(endGrid, current)
                    dy, dx = y - target[0], x - target[1]
                    relDy, relDx = abs(dy), abs(dx)

                    assert relDy < 2 and relDx < 2, "Unsolvable configuration"

                    # diagonal adjustment if needed
                    if (relDy, relDx) == (1, 1):
                        a = (y, target[1])
                        b = (target[0], x)

                        if grid[a[0]][a[1]] == 0:
                            doMove((y, x), a, allowDiagonals)
                            y, x = a
                        elif grid[b[0]][b[1]] == 0:
                            doMove((y, x), b, allowDiagonals)
                            y, x = b
                        else:
                            raise RuntimeError("Tile blocked; impossible state")

                        dy, dx = y - target[0], x - target[1]
                        relDy, relDx = abs(dy), abs(dx)

                    # move target out of the way if occupied
                    if grid[target[0]][target[1]] != 0:
                        if y == target[0]:
                            u = s - 2 if y == s - 1 else s - 1
                            pos = (u, target[1])
                        else:
                            u = s - 2 if x == s - 1 else s - 1
                            pos = (target[0], u)
                        doMove(target, pos)

                    # move tile into its final position
                    doMove((y, x), target, _grid=grid)

    # case: one empty cell, diagonals allowed
    elif allowDiagonals:
        for y in range(s - 2, s):
            for x in range(s - 2, s):
                current = grid[y][x]
                if current == 0 or current == endGrid[y][x]:
                    continue

                target = findTileNonGrid(endGrid, current)

                if grid[target[0]][target[1]] == 0:
                    doMove((y, x), target, True)
                    continue

                blank = findBlank()
                doMove(target, blank, True)
                doMove((y, x), target, True)

    # case: rotate without diagonals (possibly unsolvable)
    else:
        blank = findBlank()
        rel = (s - 1 - blank[0], s - 1 - blank[1])

        sequence = [(0, 0), (1, 0), (1, 1), (0, 1)]
        i = sequence.index(rel)

        for k in range(2, 4 * 5):
            pos = sequence[(i + k) % 4]
            gridPos = (pos[0] + s - 2, pos[1] + s - 2)

            if gridPos == blank:
                continue  # should be unreachable

            doMove(gridPos, blank)
            blank = gridPos

            # check if all four tiles are in their final positions
            if (
                grid[s - 1][s - 1] == endGrid[s - 1][s - 1]
                and grid[s - 2][s - 1] == endGrid[s - 2][s - 1]
                and grid[s - 1][s - 2] == endGrid[s - 1][s - 2]
                and grid[s - 2][s - 2] == endGrid[s - 2][s - 2]
            ):
                return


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


def readInput(size: int):
    minGrid = [[0] * math.ceil(size / 2) for _ in range(math.ceil(size / 2))]
    minEndGrid = [[0] * math.ceil(size / 2) for _ in range(math.ceil(size / 2))]

    preMoveBfr = []
    subMoveBfr = []

    # Read start grid
    for y in range(size):
        row = next(sys.stdin)
        for x, cell in enumerate(row.split()):
            val = int(cell)
            if val:
                minGrid[y // 2][x // 2] = val
                if y % 2 != 0:
                    preMoveBfr.append((val, y // 2 * 2 + 1, x + 1))
                if x % 2 != 0:
                    preMoveBfr.append((val, y // 2 * 2 + 1, x // 2 * 2 + 1))

    # read end grid
    for y in range(size):
        row = next(sys.stdin)
        for x, cell in enumerate(row.split()):
            val = int(cell)
            if val:
                minEndGrid[y // 2][x // 2] = val
                if y % 2 != 0:
                    subMoveBfr.append((val, y + 1, x + 1))
                if x % 2 != 0:
                    subMoveBfr.append((val, y // 2 * 2 + 1, x + 1))

    return minGrid, minEndGrid, preMoveBfr, subMoveBfr


def checkTrivialCases(
    flattenedStart, flattenedEnd, minGrid, minEndGrid, allowDiagonals
):
    numBlanks = flattenedStart.count(0)

    if numBlanks == 0:
        return minGrid == minEndGrid

    # case 2: one blank and diagonals not allowed → parity checks
    if numBlanks == 1 and not allowDiagonals:
        size = len(minGrid)
        if size % 2 == 1:
            # inversion parity
            if inversionCount(flattenedStart) % 2 != inversionCount(flattenedEnd) % 2:
                return False
        else:
            blankStartRow = flattenedStart.index(0) // size
            blankEndRow = flattenedEnd.index(0) // size
            if (inversionCount(flattenedStart) + blankStartRow) % 2 != (
                inversionCount(flattenedEnd) + blankEndRow
            ) % 2:
                return False

    # solver needed (should be true)
    return None


def generateMoveBuffers(sol, checkerGrid):
    moveBfr = []
    size = len(checkerGrid)

    for start, end in sol:
        piece = checkerGrid[start[0]][start[1]]
        middle = (start[0] + end[0], start[1] + end[1])

        if start[0] != end[0] and start[1] != end[1]:
            toAffectY = middle[0] // 2
            toAffectX = middle[1] // 2

            # Moves affecting Y
            for y in range(size - 1, toAffectY, -1):
                curr = checkerGrid[y][toAffectX]
                if curr and curr != piece:
                    moveBfr.append((curr, y * 2 + 2, toAffectX * 2 + 1))

            # Moves affecting X
            for x in range(size - 1, toAffectX, -1):
                curr = checkerGrid[toAffectY][x]
                if curr and curr != piece:
                    moveBfr.append((curr, toAffectY * 2 + 1, x * 2 + 2))

            # Moves affecting both
            for y in range(size - 1, toAffectY, -1):
                for x in range(size - 1, toAffectX, -1):
                    curr = checkerGrid[y][x]
                    if curr and curr != piece:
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

            for y in range(size - 1, toAffectY, -1):
                for x in range(size - 1, toAffectX, -1):
                    curr = checkerGrid[y][x]
                    if curr and curr != piece:
                        moveBfr.append((curr, y * 2 + 1, x * 2 + 1))

            for x in range(size - 1, toAffectX, -1):
                curr = checkerGrid[toAffectY][x]
                if curr and curr != piece:
                    moveBfr.append((curr, toAffectY * 2 + 1, x * 2 + 1))

            for y in range(size - 1, toAffectY, -1):
                curr = checkerGrid[y][toAffectX]
                if curr and curr != piece:
                    moveBfr.append((curr, y * 2 + 1, toAffectX * 2 + 1))
        else:
            moveBfr.append((piece, middle[0] + 1, middle[1] + 1))
            moveBfr.append((piece, end[0] * 2 + 1, end[1] * 2 + 1))

        # Update checker grid
        checkerGrid[end[0]][end[1]] = piece
        checkerGrid[start[0]][start[1]] = 0

    return moveBfr


def main():
    data = iter(sys.stdin)
    a = next(data).split()
    size, kings = int(a[0]), int(a[1])
    allowDiagonals = size % 2 == 0

    minGrid, minEndGrid, preMoveBfr, subMoveBfr = readInput(size)

    flattenedStart = flatten(minGrid)
    flattenedEnd = flatten(minEndGrid)

    trivial = checkTrivialCases(
        flattenedStart, flattenedEnd, minGrid, minEndGrid, allowDiagonals
    )

    checkerGrid = copy.deepcopy(minGrid)
    if trivial is False:
        print("NIE")
        exit(0)

    try:
        sol = [] if trivial else solve(minGrid, minEndGrid, allowDiagonals)
    except Exception:
        print("NIE")
        return

    print("TAK")

    moveBfr = generateMoveBuffers(sol, checkerGrid)

    # output
    print(len(moveBfr) + len(subMoveBfr) + len(preMoveBfr))

    for move in preMoveBfr:
        print(*move)
    for move in moveBfr:
        print(*move)
    for move in reversed(subMoveBfr):
        print(*move)


if __name__ == "__main__":
    main()
