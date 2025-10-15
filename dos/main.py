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

def is_sorted(lst):
    return all(lst[i][2] >= lst[i + 1][2] for i in range(len(lst) - 1))   

def gridDistance(start, end):
    dx = start[0] - end[0]
    dy = start[1] - end[1]
    return abs(dx) + abs(dy)


def binarySearchClosestBelow(arr, target):
    """
    Performs binary search on a decreasingly sorted list `arr`
    and returns the index of the element closest to but <= target.
    If all elements are greater than target, returns len(arr).
    """
    low, high = 0, len(arr) - 1
    result = len(arr)  # default if all elements > target

    while low <= high:
        mid = (low + high) // 2
        if arr[mid][2] == target:
            return mid
        elif arr[mid][2] > target:
            low = mid + 1  # move right (since list is decreasing)
        else:
            result = mid
            high = mid - 1  # move left

    return result


def aStar(start=(0, 0), end=(0, 0)):

    closed = {}
    closed[start] = (0, 0)

    queue = []
    queue.append((start, 0, 0))

    while len(queue) > 0:
        move, weight, _sum = queue.pop()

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
                and not pos in queue  # TO NIE DZIALA!!!
                and not pos in barriers
            ):
                index = binarySearchClosestBelow(
                    queue, weight + 1 + gridDistance(pos, end)
                )
                queue.insert(index, (pos, weight + 1, weight + 1 + gridDistance(pos, end)))
                closed[pos] = (weight + 1, dIndex)
        print(len(queue))
    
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
