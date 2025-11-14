import copy


def findTile(grid, tile) -> tuple[int, int]:
    for y in range(len(grid)):
        for x in range(len(grid)):
            if grid[y][x] == tile:
                return (y, x)

    # print("TILE NOT FOUND")
    raise RuntimeError


def sign(n: int):
    if n < 0:
        return -1
    return 1


def doMove(grid, start, end, allowDiagonals=False):
    print(f"doMove from={start} to={end}")
    assert not grid[end[0]][end[1]], "Attempt to move to a non-empty tile"
    assert abs(start[0] - end[0]) == 1 or abs(start[1] - end[1]) == 1, "Illegal move"
    assert abs(start[0] - end[0]) + abs(start[1] - end[1]) == 1 or (
        allowDiagonals and abs(start[0] - end[0]) + abs(start[1] - end[1]) == 2
    ), "Illegal diagonal move"
    grid[end[0]][end[1]] = grid[start[0]][start[1]]
    grid[start[0]][start[1]] = 0
    print(str(grid).replace("], ", "],\n "))


def movePiece(grid, start, end, blank):
    if start == end:
        return

    piece = start

    # 1: move blank to piece
    # if start[1] == end[1]:
    # Case 1: x pos of start and end matches
    # 2: move piece to the correct location

    # x pos of start and end doesen't match
    if start[1] != end[1]:
        blankGoal = (start[0], start[1] + sign(end[1] - start[1]))
        # Edge case: y pos of blank is the same as start
        if start[0] == blank[0]:
            # make sure not to go off grid
            preGoal = (
                (blank[0] - 1, blank[1])
                if blank[0] == len(grid) - 1
                else (blank[0] + 1, blank[1])
            )
            print("Pregoal is", preGoal)
            moveBlank(grid, blank, preGoal)
            blank = preGoal
        print("Going to blankGoal", blankGoal)
        moveBlank(grid, blank, blankGoal)

        doMove(grid, start, blankGoal)
        piece = blankGoal
        blank = start

        print("piece", piece)
        print("blank", blank)

        for x in range(piece[1], end[1], sign(end[1] - piece[1])):
            # TODO: coppy from y loop whith indexes replaced
            raise NotImplementedError

    # go to the correct y
    if start[0] != end[0]:
        blankGoal = (blank[0] + sign(end[0] - blank[0]), piece[1])
        moveBlank(grid, blank, blankGoal, yFirst=True)
        blank = blankGoal

        doMove(grid, piece, blank)
        piece, blank = blank, piece

        for y in range(piece[0], end[0], sign(end[0] - piece[0])):
            x = piece[1] - (1 if piece[1] == len(grid) - 1 else -1)

            doMove(grid, (blank[0], x), blank)  # collapse
            doMove(grid, (blank[0] + sign(end[0] - start[0]), x), (blank[0], x)) # reshuffle 1
            doMove(grid, (blank[0] + sign(end[0] - start[0]) * 2, x), (blank[0] + sign(end[0] - start[0]), x)) # reshuffle 1
            doMove(grid, (blank[0] + sign(end[0] - start[0]) * 2, piece[1]),   (blank[0] + sign(end[0] - start[0]) * 2, x)) # to buffer
            
            doMove(grid, piece, (piece[0]+ sign(end[0] - start[0]), piece[1]))
            blank = piece
            piece = (piece[0]+ sign(end[0] - start[0]), piece[1])




def moveBlank(grid, start, end, yFirst=False):
    if grid[start[0]][start[1]] != 0:
        raise RuntimeError
    if grid[end[0]][end[1]] == 0:
        return

    print(f"moveBlank from {start} to {end}")

    dx = sign(end[1] - start[1])
    dy = sign(end[0] - start[0])

    if yFirst:
        for y in range(start[0], end[0], dy):
            doMove(grid, (y + dy, start[1]), (y, start[1]))

        for x in range(start[1], end[1], dx):
            doMove(grid, (end[0], x + dx), (end[0], x))

    else:
        for x in range(start[1], end[1], dx):
            doMove(grid, (start[0], x + dx), (start[0], x))

        for y in range(start[0], end[0], dy):
            doMove(grid, (y + dy, end[1]), (y, end[1]))


def solveRow(grid, end, allowDiagonals, y):
    print("Solving row", y)

    for x in range(0, len(grid)):
        # allready correct
        if grid[y][x] == end[y][x]:
            continue
        # has to be emptied
        if end[y][x] == 0:
            if grid[y + 1][x] != 0:
                raise NotImplementedError
            doMove(grid, (y, x), (y + 1, x))
            continue

        raise NotImplementedError


# solves fainal two rows
def solveLastRows(grid, end, allowDiagonals):
    for x in range(0, len(grid - 2)):
        # case: upper is wrong
        # case: lower is wrong
        # case: both are wrong
        # case: both are correct
        pass


def solve(start: list[list[int]], end: list[list[int]], allowDiagonals: bool = False):
    grid = copy.deepcopy(start)
    print(str(grid).replace("], ", "],\n "))

    for y in range(0, len(grid) - 2):
        solveRow(grid, end, allowDiagonals, y)

    solveLastRows(grid, end, allowDiagonals)

    smallSolver(grid, end, allowDiagonals)
    smallSolver(grid, end, allowDiagonals)
    smallSolver(grid, end, allowDiagonals)

    print("REACHED:", grid == end)


# solve fainal 2x2 grid
def smallSolver(grid, end, allowDiagonals):
    for y in range(len(grid) - 2, len(grid)):
        print("Y = ", y)
        for x in range(len(grid) - 2, len(grid)):
            if grid[y][x] == 0:
                continue

            if grid[y][x] == end[y][x]:
                continue

            # do move
            target = findTile(end, grid[y][x])

            if grid[target[0]][target[1]] != 0:
                continue  # wait for other piece to free up the spot

            diff = (y - target[0], x - target[1])
            relDiff = abs(diff[0]), abs(diff[1])
            assert relDiff[0] < 2 and relDiff[1] < 2, "Unsolvable configuration"
            # print("reldiff:", relDiff)

            if relDiff == (1, 1) and not allowDiagonals:
                # print("diff:", diff)
                a = (y, diff[1])
                b = (diff[0], x)

                if grid[a[0]][a[1]] == 0:
                    doMove(grid, (y, x), a)
                    y, x = a
                elif grid[b[0]][b[1]] == 0:
                    doMove(grid, (y, x), b)
                    y, x = b
                else:
                    raise NotImplementedError
                    # TODO: rotation

            doMove(grid, (y, x), target)
