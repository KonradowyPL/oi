import heapq
import sys

stdin = sys.stdin.read()
data = stdin.split("\n")

a = data[0].split(" ")
size, days = int(a[0]), int(a[1])


barriers = set()
forts = set()

for y, row in enumerate(data[1 : size + 1]):
    for x, char in enumerate(row):
        if char == "#":
            barriers.add((x, y))
        if char == "F":
            forts.add((x, y))


futureForts = []
for row in data[size + 1 :]:
    a = row.split(" ")
    y, x = int(a[0]) - 1, int(a[1]) - 1
    futureForts.append((x, y))
futureForts.append((9999, 9999))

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

    index = 0

    # queue elements: (f_score, index, weight, move)
    # f_score: distance score basing on heuristics
    # index: if two emements have same f_score, index makes sure that newer will be visited first
    # weight: road len from start to pos
    # move: tupple (int, int): position
    queue = []
    heapq.heappush(queue, (gridDistance(start, end), index, 0, start))

    # print("pathfind.start")

    while queue:
        index -= 1
        _, _, weight, move = heapq.heappop(queue)
        weight += 1

        if move == end:
            break

        for dIndex, dir in enumerate(DIRECTIONS):
            x = move[0] + dir[0]
            y = move[1] + dir[1]
            pos = (x, y)
            if (
                0 <= x < size
                and 0 <= y < size
                and pos not in closed
                and pos not in barriers
            ):
                # add to closed
                closed[pos] = dIndex
                f_score = weight + gridDistance(pos, end)
                heapq.heappush(queue, (f_score, index, weight, pos))

    # print("pathfind.end")

    # print(len(closed))

    if end not in closed:
        # "Gwarantujemy, że żaden fort nie zostanie nigdy “odcięty” od zamku, to znaczy będzie możliwe przedostanie się z zamku do dowolnego aktualnie istniejącego fortu."
        raise RuntimeError("what the fuck")

    # reconstruct path

    # um accually I don't care about path, I just need path length
    # path = []
    path = 0
    pos = end
    while pos != start:
        # path.append(pos)
        dIndex = closed[pos]
        pos = (pos[0] - DIRECTIONS[dIndex][0], pos[1] - DIRECTIONS[dIndex][1])
        path += 1
    # path.append(start)
    # print("pathfind.finish")
    # return path[::-1]
    return path


# # Example usage
# d = aStar(end=(999, 999))
# print(d)


for day in range(days + 1):
    print("day", day)
    distances = []

    if len(forts) == 0:
        print(0)
        continue

    for fort in forts:
        distances.append(aStar(end=fort))

    distances.sort(reverse=True)
    # print(distances)
    for index in range(len(distances)):
        distances[index] += index
    distances.sort(reverse=True)

    print(distances[0])

    fort = futureForts[day]
    if fort in forts:
        # remove
        forts.remove(fort)
    else:
        # add
        forts.add(fort)
