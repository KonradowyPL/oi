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

def pathfind(start=(0, 0), end=(0, 0)):
    cost = 1

    
    closed = set()
    closed.add(start)
    action = [
        [0 for col in range(width)] for row in range(height)
    ]  # the action grid
    

    x = start[0]
    y = start[1]
    g = 0
    f = g + 0  # cost from starting cell to destination cell
    cell = [[f, g, x, y]]

    found = False  # flag that is set when search is complete
    resign = False  # flag set if we can't find expand

    while not found and not resign:
        if len(cell) == 0:
            raise ValueError("Algorithm is unable to find solution")
        else:  # to choose the least costliest action so as to move closer to the goal
            cell.sort()
            cell.reverse()
            next_cell = cell.pop()
            x = next_cell[2]
            y = next_cell[3]
            g = next_cell[1]

            if x == end[0] and y == end[1]:
                found = True
            else:
                for i in range(len(DIRECTIONS)):  # to try out different valid actions
                    x2 = x + DIRECTIONS[i][0]
                    y2 = y + DIRECTIONS[i][1]
                    if (
                        x2 >= 0
                        and x2 < height
                        and y2 >= 0
                        and y2 < width
                        and not (x2, y2) in closed
                        and not (x2, y2) in barriers
                    ):
                        g2 = g + cost
                        f2 = g2 + 0
                        cell.append([f2, g2, x2, y2])
                        closed.add((x2,y2))
                        action[x2][y2] = i
                        
    invpath = []
    x = end[0]
    y = end[1]
    invpath.append([x, y])  # we get the reverse path from here
    
    while x != start[0] or y != start[1]:
        x2 = x - DIRECTIONS[action[x][y]][0]
        y2 = y - DIRECTIONS[action[x][y]][1]
        x = x2
        y = y2
        invpath.append([x, y])

    path = []
    for i in range(len(invpath)):
        path.append(invpath[len(invpath) - 1 - i])
    return path, action

print(barriers)


print(pathfind(end=(3,3)))
