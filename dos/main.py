import sys
from collections import deque
import bisect
import time
import numpy as np
from collections import Counter


DIRECTIONS = [
    [-1, 0],  # left
    [0, -1],  # down
    [1, 0],  # right
    [0, 1],  # up
]

# TODO: maybe use numpy 2d array?


__timer_enabled = True
__timer = time.time()
__times = {}


def timer(text: str):
    if not __timer_enabled:
        return
    global __timer
    t = time.time()
    print("Hit", text, round((t - __timer) * 1000, 4), "ms")
    if text not in __times:
        __times[text] = 0
    __times[text] += t - __timer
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

    distances = dict(Counter(sorted(grid[fort[0]][fort[1]] for fort in forts)))

    timer("_reset")
    
    for day in range(days + 1):
        # print(distances)
        timer("beforesort")
        keys = sorted(distances.keys(), reverse=True)
        timer("aftersort")

        accumulator = -1
        maximum = 0
        for key in keys:
            val = distances[key]
            accumulator += val
            # print(f"val {val} key {key} acc {accumulator}")
            # maximum = max(maximum, accumulator + key)
            result = accumulator + key
            if result > maximum:
                maximum = result

        timer("loop")
        print(f"k {len(keys)}")
        print(maximum)

        fort = futureForts[day]
        dist = grid[fort[0]][fort[1]]
        if fort in forts:
            forts.remove(fort)
            distances[dist] -= 1
            if not distances[dist]:
                del distances[dist]
        else:
            forts.add(fort)
            if dist not in distances:
                distances[dist] = 1
            else:
                distances[dist] += 1


if __name__ == "__main__":
    main()


print(__times)