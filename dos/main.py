board = """Z...
###.
F.#F
...F"""

width = height = 4

data = board.split("\n")

barriers = set()


for y, row in enumerate(data):
    for x, char in enumerate(row):
        if char == "#":
            barriers.add((x, y))


DIRECTIONS = [
    [-1, 0],  # left
    [0, -1],  # down
    [1, 0],  # right
    [0, 1],  # up
]

# TODO: maybe use list of lists after all????


def binarySearch(arr, targetVal):
    left = 0
    right = len(arr) - 1

    while left <= right:
        mid = (left + right) // 2

        if arr[mid] == targetVal:
            return mid

        if arr[mid] < targetVal:
            left = mid + 1
        else:
            right = mid - 1

    return -1


def gridDistance(start, end):
    dx = start[0] - end[0]
    dy = start[1] - end[1]
    return abs(dx) + abs(dy)


def aStar(start=(0, 0), end=(0, 0)):

    closed = {}
    closed[start] = (0, 0)

    queue = []
    queue.append((start, 0))

    while len(queue) > 0:
        move, weight = queue.pop()

        if move == end:
            break

        for dIndex, dir in enumerate(DIRECTIONS):
            x = move[0] + dir[0]
            y = move[1] + dir[1]
            pos = (x, y)
            if (
                x >= 0
                and y >= 0
                and x <= width
                and y <= height
                and not pos in closed
                and not pos in queue
                and not pos in barriers
            ):  
                
                queue.append((pos, weight + 1))
                closed[pos] = (weight + 1, dIndex)
        # TODO: instead of sorting, put emements in the corect index in the first place
        queue.sort(key=lambda dat: (dat[1] + gridDistance(dat[0], end)), reverse=True)
        print(queue)

    if end not in closed:
        raise RuntimeError("what the fuck")

    path = []
    pos = end
    while pos != start:
        path.append(pos)
        dIndex = closed[pos][1]
        pos = (pos[0] - DIRECTIONS[dIndex][0], pos[1] - DIRECTIONS[dIndex][1])
    path.append(start)
    return path[::-1]


print(aStar(end=(0, 2)))
