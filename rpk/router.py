import copy
import sys

# def print(*args, **kwargs):
#     pass

negIndex = -1
tileMap = {}
moveBuffer = []


def findTile(grid, tile, special=0) -> tuple[int, int]:
    if tile == 0:
        return findLastEmpty(grid, special)

    return tileMap[tile]


def findTileNonGrid(grid, tile, err=True) -> tuple[int, int]:
    # if tile == 0:
    #     return findLastEmpty(grid, special)

    for y in range(len(grid)):
        for x in range(len(grid)):
            if grid[y][x] == tile:
                return (y, x)
    if err:
        # print("TILE NOT FOUND", grid, tile, file=sys.stderr)
        raise RuntimeError
    return None  # pyright:ignore


def findLastEmpty(grid, special=0, err=True) -> tuple[int, int]:
    return findTileNonGrid(grid, 0, err)


def sign(n: int):
    if n < 0:
        return -1
    return 1


def doMove(grid, start, end, allowDiagonals: bool = False, isGrid=True):
    # print(f"doMove from={start} to={end}, {allowDiagonals} ({isGrid}): {grid[start[0]][start[1]]}", file=sys.stderr)

    # print(str(grid).replace("], ", "],\n "), file=sys.stderr)

    assert not grid[end[0]][end[1]], "Attempt to move to a non-empty tile"
    # assert grid[start[0]][start[1]] >= 0, f"Attempt to move a frozen tile"
    assert abs(start[0] - end[0]) == 1 or abs(start[1] - end[1]) == 1, "Illegal move"
    assert abs(start[0] - end[0]) + abs(start[1] - end[1]) == 1 or (
        allowDiagonals and abs(start[0] - end[0]) + abs(start[1] - end[1]) == 2
    ), f"Illegal diagonal move (allowDiagonals is {allowDiagonals})"
    assert (
        start[0] >= 0
        and start[0] < len(grid)
        and start[1] >= 0
        and start[1] < len(grid)
    ), "Illegal start pos"
    assert (
        end[0] >= 0 and end[0] < len(grid) and end[1] >= 0 and end[1] < len(grid)
    ), "Illegal end pos"

    grid[end[0]][end[1]] = grid[start[0]][start[1]]
    grid[start[0]][start[1]] = 0
    # print(str(grid).replace("], ", "],\n "), file=sys.stderr)
    tileMap[grid[end[0]][end[1]]] = end

    if grid[end[0]][end[1]] > 0 and isGrid:
        moveBuffer.append((start, end))


def movePiece(grid, start, end, blank, forceRouter=False):
    if start == end:
        return

    if grid[blank[0]][blank[1]] != 0:
        raise RuntimeError

    # print("Called", start, end, blank, file=sys.stderr)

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
            preGoalRow = blank[0] - 1 if blank[0] == len(grid) - 1 else blank[0] + 1
            preGoal = (preGoalRow, blank[1])
            # print("Pregoal is", preGoal, file=sys.stderr)

            moveBlank(grid, blank, preGoal)
            blank = preGoal

        # print("Going to blankGoal", blankGoal, file=sys.stderr)
        moveBlank(grid, blank, blankGoal)
        doMove(grid, start, blankGoal)

        piece = blankGoal
        blank = start

        sideY = piece[0] - (1 if piece[0] == len(grid) - 1 else -1)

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

        # print("DOMOVE, END X", file=sys.stderr)

    # y movement
    if piece[0] != end[0]:
        sideX = piece[1] - (1 if piece[1] == len(grid) - 1 else -1)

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

    # print("movePiece done", file=sys.stderr)


def moveBlank(grid, start, end, yFirst=False, isGrid=True, skip=True):
    # print(f"moveBlank from {start} to {end}, {skip}, {isGrid}", file=sys.stderr)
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


def solveRow(grid, end, allowDiagonals, y, b):
    global negIndex

    # print("Solving row", y, file=sys.stderr)

    for x in range(0, len(grid) - 2):
        # print("Solving row", y, "collumn", x, file=sys.stderr)
        # print("should be", end[y][x], "is", grid[y][x], file=sys.stderr)
        # allready correct
        if grid[y][x] == end[y][x]:
            # print("piece allready correct", file=sys.stderr)
            # freeze blank tile
            if end[y][x] == 0:
                end[y][x] = grid[y][x] = negIndex
                tileMap[negIndex] = (y, x)
                negIndex -= 1

            continue
        # has to be emptied
        if end[y][x] == 0:
            if grid[y + 1][x] != 0:
                # print("HAS TO BE EMPTIED:", file=sys.stderr)
                moveBlank(grid, findLastEmpty(grid), (y + 1, x), yFirst=True)
                # pos = findLastEmpty(grid)
                # movePiece(grid, (y, x), pos, pos)
            doMove(grid, (y, x), (y + 1, x))

            end[y][x] = grid[y][x] = negIndex
            tileMap[negIndex] = (y, x)

            negIndex -= 1

            continue

        p = findLastEmpty(grid)
        if p[0] == y:
            doMove(grid, (p[0] + 1, p[1]), p)
            p = (p[0] + 1, p[1])

        t = findTile(grid, end[y][x])

        if t[0] == y + 1:
            movePiece(grid, t, (y + 2, x), p)
            t = (y + 2, x)

        p = findLastEmpty(grid)
        if p[0] == y:
            doMove(grid, (p[0] + 1, p[1]), p)
            p = (p[0] + 1, p[1])

        movePiece(grid, t, (y, x), p)
        # move blank 1 down
        if grid[y][x + 1] == 0:
            doMove(grid, (y + 1, x + 1), (y, x + 1))

    # print("base tile end", file=sys.stderr)

    # freze last 2 blank tiles:
    if end[y][len(grid) - 2] == 0:
        pos = findLastEmpty(grid)
        end[y][len(grid) - 2] = negIndex
        grid[pos[0]][pos[1]] = negIndex
        tileMap[negIndex] = pos

        negIndex -= 1
    if end[y][len(grid) - 1] == 0:
        pos = findLastEmpty(grid)
        end[y][len(grid) - 1] = negIndex
        grid[pos[0]][pos[1]] = negIndex
        tileMap[negIndex] = pos
        negIndex -= 1

    if (
        grid[y][len(grid) - 2] == end[y][len(grid) - 2]
        and grid[y][len(grid) - 1] == end[y][len(grid) - 1]
    ):
        return

    p = findLastEmpty(grid)
    if p[0] == y:
        doMove(grid, (p[0] + 1, p[1]), p)
        p = (p[0] + 1, p[1])

    # step 0: move remaining pieces to safe spot:
    # print("Moving pieces to safe spot", file=sys.stderr)
    movePiece(
        grid,
        findTile(grid, end[y][len(grid) - 2]),
        (y + 2, len(grid) - 1),
        p,
    )

    p = findLastEmpty(grid)
    if p[0] == y:
        doMove(grid, (p[0] + 1, p[1]), p)
        p = (p[0] + 1, p[1])

    # print("P1!!!!!", file=sys.stderr)
    movePiece(
        grid,
        findTile(grid, end[y][len(grid) - 1]),
        (y + 2, len(grid) - 1),
        p,
    )

    p = findLastEmpty(grid)
    if p[0] == y:
        doMove(grid, (p[0] + 1, p[1]), p)
        p = (p[0] + 1, p[1])

    # print("P2!!!!!", file=sys.stderr)

    # step 1: move pieces to the correct place
    movePiece(
        grid,
        findTile(grid, end[y][len(grid) - 2]),
        (y, len(grid) - 1),
        p,
        forceRouter=True,
    )

    p = findLastEmpty(grid)
    if p[0] == y:
        doMove(grid, (p[0] + 1, p[1]), p)
        p = (p[0] + 1, p[1])

    # print("MOVING SECOND PIECE", file=sys.stderr)
    movePiece(
        grid,
        findTile(grid, end[y][len(grid) - 1]),
        (y, len(grid) - 1),
        p,
        forceRouter=True,
    )


# solves fainal two rows
def solveLastRows(grid, end, allowDiagonals):
    global negIndex

    for x in range(0, len(grid) - 2):
        # print("solving coll", x, file=sys.stderr)
        if end[len(grid) - 1][x] == 0:
            pos = findLastEmpty(grid)
            end[len(grid) - 1][x] = negIndex
            grid[pos[0]][pos[1]] = negIndex
            tileMap[negIndex] = pos
            negIndex -= 1

        if end[len(grid) - 2][x] == 0:
            pos = findLastEmpty(grid)
            end[len(grid) - 2][x] = negIndex
            grid[pos[0]][pos[1]] = negIndex
            tileMap[negIndex] = pos
            negIndex -= 1

        if (
            grid[len(grid) - 1][x] == end[len(grid) - 1][x]
            and grid[len(grid) - 2][x] == end[len(grid) - 2][x]
        ):
            continue

        # step 0: move pieces to a safe spot:

        movePiece(
            grid,
            findTile(grid, end[len(grid) - 2][x], special=x),
            (len(grid) - 1, x + 2),
            findLastEmpty(grid, special=x),
        )

        movePiece(
            grid,
            findTile(grid, end[len(grid) - 1][x], special=x),
            (len(grid) - 1, x + 2),
            findLastEmpty(grid, special=x),
        )

        # step 1: move bottom piece
        # print("STEP move bottom piece", file=sys.stderr)
        movePiece(
            grid,
            findTile(grid, end[len(grid) - 2][x], special=x),
            (len(grid) - 1, x),
            findLastEmpty(grid, special=x),
            forceRouter=True,
        )

        if grid[len(grid) - 2][x] == 0:
            # print("STEP--edge case", file=sys.stderr)
            doMove(grid, (len(grid) - 2, x + 1), (len(grid) - 2, x))

        # step 2: move top piece
        # print("STEP move top piece", file=sys.stderr)
        movePiece(
            grid,
            findTile(grid, end[len(grid) - 1][x], special=x),
            (len(grid) - 1, x + 1),
            findLastEmpty(grid, special=x),
            forceRouter=True,
        )
        # print("STEP move top piece second time", file=sys.stderr)
        movePiece(
            grid,
            findTile(grid, end[len(grid) - 1][x], special=x),
            (len(grid) - 1, x),
            findLastEmpty(grid, special=x),
            forceRouter=True,
        )


def solve(start: list[list[int]], end: list[list[int]], allowDiagonals):
    origEnd = copy.deepcopy(end)

    grid = copy.deepcopy(start)
    # print('111')
    # print(str(grid).replace("], ", "],\n "), file=sys.stderr)

    # find two blanks and move them to the bottom-right edge
    a = findLastEmpty(end)
    moveBlank(end, a, (len(grid) - 1, len(grid) - 1), False, False, skip=False)
    end[len(grid) - 1][len(grid) - 1] = -1
    b = findLastEmpty(end, err=False)
    if b:
        moveBlank(end, b, (len(grid) - 2, len(grid) - 1), False, False, skip=False)
    a2 = findTileNonGrid(end, -1)
    end[a2[0]][a2[1]] = 0

    for y, col in enumerate(grid):
        for x, cell in enumerate(col):
            tileMap[cell] = (y, x)

    # print("GRID", file=sys.stderr)
    # print(str(grid).replace("], ", "],\n "), file=sys.stderr)
    # print("GOAL", file=sys.stderr)
    # print(str(end).replace("], ", "],\n "), file=sys.stderr)
    # print("SOLVE BEGIN", file=sys.stderr)

    for y in range(0, len(grid) - 2):
        solveRow(grid, end, allowDiagonals, y, b)

    solveLastRows(grid, end, allowDiagonals)
    smallSolver(grid, end, allowDiagonals, b)

    assert grid == end

    # print("FIXING UP GRID", file=sys.stderr)

    # revert presolve moves
    if b:
        moveBlank(grid, (len(grid) - 2, len(grid) - 1), b, yFirst=True, skip=False)
    moveBlank(grid, (len(grid) - 1, len(grid) - 1), a, yFirst=True, skip=False)

    # print("GRID", file=sys.stderr)
    # print(str(grid).replace("], ", "],\n "), file=sys.stderr)
    # print("ORIGEND", file=sys.stderr)
    # print(str(origEnd).replace("], ", "],\n "), file=sys.stderr)
    grid = list(map(lambda x: list(map(lambda y: y if y > 0 else 0, x)), grid))
    assert grid == origEnd

    return moveBuffer


# solve fainal 2x2 grid
def smallSolver(grid, end, allowDiagonals, b):
    if b:
        # case: at least two empty cells
        # all positions eaisly reachable
        # print("smallSolver case 1", file=sys.stderr)
        for _ in range(2):
            for y in range(len(grid) - 2, len(grid)):
                for x in range(len(grid) - 2, len(grid)):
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
                            u = len(grid) - 2 if y == len(grid) - 1 else len(grid) - 1
                            pos = (u, target[1])
                        else:
                            u = len(grid) - 2 if x == len(grid) - 1 else len(grid) - 1
                            pos = (target[0], u)
                        doMove(grid, target, pos)

                    doMove(grid, (y, x), target)

    elif allowDiagonals:
        # case: 1 empty cell, diagonals avaiable
        # has to be possible
        # print("smallSolver case 2", file=sys.stderr)

        for y in range(len(grid) - 2, len(grid)):
            for x in range(len(grid) - 2, len(grid)):
                if grid[y][x] == 0 or grid[y][x] == end[y][x]:
                    continue

                target = findTileNonGrid(end, grid[y][x])

                if grid[target[0]][target[1]] == 0:
                    doMove(grid, (y, x), target, True)
                    continue
                blank = findLastEmpty(grid, special=len(grid) - 2)
                doMove(grid, target, blank, True)
                doMove(grid, (y, x), target, True)

    else:
        # rotate
        # possibly unsolvable
        # print("smallSolver case 3", file=sys.stderr)
        blank = findLastEmpty(grid, special=len(grid) - 2)
        rel = (len(grid) - 1 - blank[0], len(grid) - 1 - blank[0])

        sequence = [(0, 0), (1, 0), (1, 1), (0, 1)]

        i = sequence.index(rel)

        # print("rel", rel, "i", i, file=sys.stderr)

        for k in range(2, 4 * 5):
            pos = sequence[(i + k) % 4]
            gridPos = (pos[0] + len(grid) - 2, pos[1] + len(grid) - 2)

            if gridPos == blank:
                continue  # TODO: find out why, this should be unreachable

            doMove(grid, gridPos, blank)

            blank = gridPos

            if (
                grid[len(grid) - 1][len(grid) - 1] == end[len(grid) - 1][len(grid) - 1]
                and grid[len(grid) - 2][len(grid) - 1]
                == end[len(grid) - 2][len(grid) - 1]
                and grid[len(grid) - 1][len(grid) - 2]
                == end[len(grid) - 1][len(grid) - 2]
                and grid[len(grid) - 2][len(grid) - 2]
                == end[len(grid) - 2][len(grid) - 2]
            ):
                return
