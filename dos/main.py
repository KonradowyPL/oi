board = """Z...
###.
F.#F
...F"""

width, height = 4, 3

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


def aStar(start=(0, 0), end=(0, 0)):
    def gridDistance(start, end):
        dx = start[0] - end[0]
        dy = start[1] - end[1]
        return abs(dx) + abs(dy)

    closed = {}
    closed[start] = (0, 0)

    queue = set()
    queue.add((start, 0))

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
                queue.add((pos, weight + 1))
                closed[pos] = (weight + 1, dIndex)
        # TODO: instead of sorting, put emements in the corect index in the first place
        sorted(queue, key=lambda dat: (dat[1] + gridDistance(dat[0], end)))

    print(closed)


print(aStar(end=(3, 3)))
