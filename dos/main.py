import heapq

board = open("temp-board.txt", "r").read()

width = height = 1000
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


def gridDistance(start, end):
    dx = start[0] - end[0]
    dy = start[1] - end[1]
    return abs(dx) + abs(dy)


def aStar(start=(0, 0), end=(0, 0)):
    closed = {}
    closed[start] = 0

    # queue elements: (f_score, weight, move)
    queue = []
    heapq.heappush(queue, (gridDistance(start, end), 0, start))

    print('pathfind.start')
    
    while queue:
        f_score, weight, move = heapq.heappop(queue)

        if move == end:
            break

        for dIndex, dir in enumerate(DIRECTIONS):
            x = move[0] + dir[0]
            y = move[1] + dir[1]
            pos = (x, y)
            if (
                0 <= x < width
                and 0 <= y < height
                and pos not in closed
                and pos not in barriers
            ):
                new_weight = weight + 1
                closed[pos] = dIndex
                print('closing', pos)
                f = new_weight + gridDistance(pos, end)
                heapq.heappush(queue, (f, new_weight, pos))

    print('pathfind.end')

    print(len(closed))
    
    if end not in closed:
        raise RuntimeError("what the fuck")


    # reconstruct path
    path = []
    pos = end
    while pos != start:
        path.append(pos)
        dIndex = closed[pos]
        pos = (pos[0] - DIRECTIONS[dIndex][0], pos[1] - DIRECTIONS[dIndex][1])
    path.append(start)
    print('pathfind.finish')
    return path[::-1]


# Example usage
d = aStar(end=(999, 999))
# print(d)
print(len(d))
