import sys
from collections import deque
import bisect
import time
import numpy as np


DIRECTIONS = [
    [-1, 0],  # left
    [0, -1],  # down
    [1, 0],  # right
    [0, 1],  # up
]

# TODO: maybe use numpy 2d array?


__timer_enabled = True
__timer = time.time()


def timer(text: str):
    if not __timer_enabled:
        return
    global __timer
    t = time.time()
    print("Hit", text, round((t - __timer) * 1000, 4), "ms")
    __timer = t


def main():
    stdin = sys.stdin.read()
    data = stdin.split("\n")

    a = data[0].split(" ")
    size, days = int(a[0]), int(a[1])

    grid = [[0] * size for _ in range(size)]

    forts = set()

    for y, row in enumerate(data[1 : size + 1]):
        for x, char in enumerate(row):
            if char == "#":
                grid[x][y] = -1
            if char == "F":
                forts.add((x, y))

    futureForts = []
    for row in data[size + 1 : -1]:
        a = row.split(" ")
        y, x = int(a[0]) - 1, int(a[1]) - 1
        futureForts.append((x, y))
    futureForts.append((0, 0))

    # for y in range(size):
    #     for x in range(size):
    #         print(grid[x][y], end=" ")
    #     print()

    queue = deque([(0, 0)])

    while queue:
        x, y = queue.popleft()
        distance = grid[x][y] + 1

        for dx, dy in DIRECTIONS:
            nx, ny = x + dx, y + dy
            if 0 <= nx < size and 0 <= ny < size and grid[nx][ny] == 0:
                grid[nx][ny] = distance
                queue.append((nx, ny))

    grid[0][0] = 0

    # print("")
    # for y in range(size):
    #     for x in range(size):
    #         print(grid[x][y], end=" ")
    #     print()

    # main loop

    timer("floodfill.end")

    distances = sorted(grid[fort[0]][fort[1]] for fort in forts)

    timer("distnaces.end")

    for day in range(days + 1):
        timer('day.loop')
        
        arr = np.array(distances[::-1], dtype=np.int64)
        
        timer('day.numpy')
        
        # same as
        # for index in range(len(newDistances)): newDistances[index] += index
        arr += np.arange(len(arr))

        timer('day.arrange')
        
        print(arr.max() if arr.size else 0)


        # Process fort change
        fort = futureForts[day]
        dist = grid[fort[0]][fort[1]]
        if fort in forts:
            forts.remove(fort)
            # Remove distance using bisect
            i = bisect.bisect_left(distances, dist)
            if i < len(distances) and distances[i] == dist:
                distances.pop(i)
        else:
            forts.add(fort)
            # Insert distance maintaining sort order
            bisect.insort(distances, dist)

        timer("day.iteration")

if __name__ == "__main__":
    main()
