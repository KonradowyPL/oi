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
    grid: list[list[int]],
    start: tuple[int, int],
    end: tuple[int, int],
    allowDiagonals: bool = False,
    isGrid=True,
):
    assert not grid[end[0]][end[1]], "Attempt to move to a non-empty tile"
    assert abs(start[0] - end[0]) == 1 or abs(start[1] - end[1]) == 1, "Illegal move"
    assert abs(start[0] - end[0]) + abs(start[1] - end[1]) == 1 or (
        allowDiagonals and abs(start[0] - end[0]) + abs(start[1] - end[1]) == 2
    ), f"Illegal diagonal move (allowDiagonals is {allowDiagonals})"
    assert (
        start[0] >= 0 and start[0] < s and start[1] >= 0 and start[1] < s
    ), "Illegal start pos"
    assert end[0] >= 0 and end[0] < s and end[1] >= 0 and end[1] < s, "Illegal end pos"

    grid[end[0]][end[1]] = grid[start[0]][start[1]]
    grid[start[0]][start[1]] = 0
    tileMap[grid[end[0]][end[1]]] = end
    if grid[end[0]][end[1]] > 0 and isGrid:
        moveBuffer.append((start, end))


def moveBlank(
    grid: list[list[int]],
    start: tuple[int, int],
    end: tuple[int, int],
    yFirst: bool = False,
    isGrid: bool = True,
    skip: bool = True,
):
    if grid[start[0]][start[1]] != 0:
        raise RuntimeError
    if grid[end[0]][end[1]] == 0 and skip:
        return

    dx = sign(end[1] - start[1])
    dy = sign(end[0] - start[0])

    if yFirst:
        for y in range(start[0], end[0], dy):
            doMove(grid, (y + dy, start[1]), (y, start[1]), isGrid=isGrid)

        for x in range(start[1], end[1], dx):
            doMove(grid, (end[0], x + dx), (end[0], x), isGrid=isGrid)

    else:
        for x in range(start[1], end[1], dx):
            doMove(grid, (start[0], x + dx), (start[0], x), isGrid=isGrid)

        for y in range(start[0], end[0], dy):
            doMove(grid, (y + dy, end[1]), (y, end[1]), isGrid=isGrid)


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
        doMove(grid, start, blankGoal)

        piece = blankGoal
        blank = start

        sideY = piece[0] - (1 if piece[0] == s - 1 else -1)

        # x loop
        for x in range(piece[1], end[1], directionX):

            # collapse tunnel
            doMove(grid, (sideY, x - directionX), (piece[0], x - directionX))

            # reshuffle
            doMove(grid, (sideY, x), (sideY, x - directionX))
            doMove(grid, (sideY, x + directionX), (sideY, x))
            doMove(grid, (piece[0], x + directionX), (sideY, x + directionX))

            # move piece into next column
            doMove(grid, (piece[0], x), (piece[0], x + directionX))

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
        doMove(grid, piece, blank)
        piece, blank = blank, piece

        # y loop
        for y in range(piece[0], end[0], directionY):

            # collapse tunnel
            doMove(grid, (y - directionY, sideX), (y - directionY, piece[1]))

            # reshuffle
            doMove(grid, (y, sideX), (y - directionY, sideX))
            doMove(grid, (y + directionY, sideX), (y, sideX))
            doMove(grid, (y + directionY, piece[1]), (y + directionY, sideX))

            # move piece into next row
            doMove(grid, (y, piece[1]), (y + directionY, piece[1]))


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
            doMove(grid, (y, x), (y + 1, x))

            endGrid[y][x] = grid[y][x] = negIndex
            tileMap[negIndex] = (y, x)

            negIndex -= 1

            continue

        p = findBlank()
        if p[0] == y:
            doMove(grid, (p[0] + 1, p[1]), p)
            p = (p[0] + 1, p[1])

        t = findTile(endGrid[y][x])

        if t[0] == y + 1:
            movePiece(t, (y + 2, x), p)
            t = (y + 2, x)

        p = findBlank()
        if p[0] == y:
            doMove(grid, (p[0] + 1, p[1]), p)
            p = (p[0] + 1, p[1])

        movePiece(t, (y, x), p)
        # move blank 1 down
        if grid[y][x + 1] == 0:
            doMove(grid, (y + 1, x + 1), (y, x + 1))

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
        doMove(grid, (p[0] + 1, p[1]), p)
        p = (p[0] + 1, p[1])

    # step 0: move remaining pieces to safe spot:
    movePiece(
        findTile(endGrid[y][s - 2]),
        (y + 2, s - 1),
        p,
    )

    p = findBlank()
    if p[0] == y:
        doMove(grid, (p[0] + 1, p[1]), p)
        p = (p[0] + 1, p[1])

    movePiece(
        findTile(endGrid[y][s - 1]),
        (y + 2, s - 1),
        p,
    )

    p = findBlank()
    if p[0] == y:
        doMove(grid, (p[0] + 1, p[1]), p)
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
        doMove(grid, (p[0] + 1, p[1]), p)
        p = (p[0] + 1, p[1])

    movePiece(
        findTile(endGrid[y][s - 1]),
        (y, s - 1),
        p,
        forceRouter=True,
    )


# solves fainal two rows
def solveLastRows(grid: list[list[int]]):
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
            doMove(grid, (s - 2, x + 1), (s - 2, x))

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
    moveBlank(endGrid, firstBlank, (s - 1, s - 1), False, False, skip=False)
    endGrid[s - 1][s - 1] = -1
    secondBlank = findTileNonGrid(endGrid, 0, err=False)
    if secondBlank:
        moveBlank(
            endGrid,
            secondBlank,
            (s - 2, s - 1),
            isGrid=False,
            skip=False,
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
    solveLastRows(grid)

    # solve fainal 2x2 square
    smallSolver(grid, endGrid, allowDiagonals, bool(secondBlank))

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
def smallSolver(
    grid: list[list[int]], end: list[list[int]], allowDiagonals: bool, secondBlank: bool
):
    if secondBlank:
        # case: at least two empty cells
        # all positions eaisly reachable
        for _ in range(2):
            for y in range(s - 2, s):
                for x in range(s - 2, s):
                    if grid[y][x] == 0 or grid[y][x] == end[y][x]:
                        continue

                    target = findTileNonGrid(end, grid[y][x])

                    diff = (y - target[0], x - target[1])
                    relDiff = abs(diff[0]), abs(diff[1])
                    assert relDiff[0] < 2 and relDiff[1] < 2, "Unsolvable configuration"

                    if relDiff == (1, 1):
                        a = (y, target[1])
                        b = (target[0], x)

                        if grid[a[0]][a[1]] == 0:
                            doMove(grid, (y, x), a, allowDiagonals)
                            y, x = a
                        elif grid[b[0]][b[1]] == 0:
                            doMove(grid, (y, x), b, allowDiagonals)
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
                        doMove(grid, target, pos)

                    doMove(grid, (y, x), target)

    elif allowDiagonals:
        # case: 1 empty cell, diagonals avaiable
        # has to be possible
        for y in range(s - 2, s):
            for x in range(s - 2, s):
                if grid[y][x] == 0 or grid[y][x] == end[y][x]:
                    continue

                target = findTileNonGrid(end, grid[y][x])

                if grid[target[0]][target[1]] == 0:
                    doMove(grid, (y, x), target, True)
                    continue
                blank = findBlank()
                doMove(grid, target, blank, True)
                doMove(grid, (y, x), target, True)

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

            doMove(grid, gridPos, blank)

            blank = gridPos

            if (
                grid[s - 1][s - 1] == end[s - 1][s - 1]
                and grid[s - 2][s - 1] == end[s - 2][s - 1]
                and grid[s - 1][s - 2] == end[s - 1][s - 2]
                and grid[s - 2][s - 2] == end[s - 2][s - 2]
            ):
                return
