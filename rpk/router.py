import copy


def findTile(grid, tile) -> tuple[int, int]:
    for y in range(len(grid)):
        for x in range(len(grid)):
            if grid[y][x] == tile:
                return (y, x)

    # print("TILE NOT FOUND")
    raise RuntimeError


def sign(n:int):
    if n < 0:
        return -1
    return 1

def doMove(grid, start, end):
    print(f"Moving from={start} to={end}")
    assert not grid[end[0]][end[1]], "Attempt to move to a non-empty tile"
    assert abs(start[0] - end[0]) < 2 and abs(start[1] - end[1]) < 2, "Illegal move"
    grid[end[0]][end[1]] = grid[start[0]][start[1]]
    grid[start[0]][start[1]] = 0
    print(str(grid).replace("], ", "],\n "))

def moveBlank(grid, start, end):
    if grid[start[0]][start[1]] != 0:
        raise RuntimeError
    if grid[end[0]][end[1]] == 0:
        return
    
    for x in range(start[1], end[1], sign(end[1] - start[1])):
        doMove(grid, (start[0], x + sign(end[1] - start[1])), (start[0], x))

    for y in range(start[0], end[0], sign(end[0] - start[0])):
        doMove(grid, (y + sign(end[1] - start[1]), end[0]), (y, end[0]))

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
