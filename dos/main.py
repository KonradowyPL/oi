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


__timer_enabled = False
__timer = time.time()
__times = {}


def timer(text: str):
    if not __timer_enabled:
        return
    global __timer
    t = time.time()
    # print("Hit", text, round((t - __timer) * 1000, 4), "ms")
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

    distances = dict(Counter(grid[fort[0]][fort[1]] for fort in forts))

    diffs = {}

    accumulator = -1
    keys = sorted(distances.keys(), reverse=True)
    for key in keys:
        val = distances[key]
        accumulator += val
        result = accumulator + key

        diffs[key] = result

    # same as distances, but stores only keys when their value is above 1
    # as keys with value of 1 can't change result unless key is the biggest distance
    # TODO: maybe store this as set

    timer("_reset")

    # lastPoint = -1

    # ~~ Store difference in points for diff[distance]
    # ~~ where value is the number of points that have to get added

    for day in range(days + 1):

        fort = futureForts[day]
        dist = grid[fort[0]][fort[1]]

        # print(diffs)

        # # print(distancesAbove, maxDistance)
        # # print(distances)
        # timer("beforesort")

        # keys = sorted(distances.keys(), reverse=True)

        # timer("aftersort")

        # accumulator = -1
        # maximum = 0
        # for key in keys:
        #     val = distances[key]
        #     accumulator += val
        #     result = accumulator + key
        #     if result > maximum:
        #         maximum = result

        # timer("loop")
        # # print(f"k {len}")
        # print(maximum)

        print(max(diffs.values()) if diffs else 0)

        if fort in forts:
            forts.remove(fort)
            distances[dist] -= 1

            if not distances[dist]:
                del distances[dist]
                del diffs[dist]

            keys = sorted(distances.keys(), reverse=True)

            for key in keys:
                if key <= dist:
                    diffs[key] -= 1

        else:
            forts.add(fort)
            if dist not in distances:
                distances[dist] = 1

                keys = sorted(distances.keys(), reverse=True)

                last = dist - 1

                for key in keys:
                    if key > dist:
                        # print('difference', diffs[key] - key)
                        last = diffs[key] - key + dist

                # print("last:", last, "inserting", dist)
                diffs[dist] = last
                # print("before", diffs)

            else:
                distances[dist] += 1

            keys = sorted(distances.keys(), reverse=True)

            for key in keys:
                if key <= dist:
                    diffs[key] += 1

        # print('adding after', dist)
        # print("after", diffs)

        timer("loop-end")


if __name__ == "__main__":
    main()

if __timer_enabled:
    print(__times)


# {'_reset': 1.008741855621338, 'beforesort': 3.560652494430542, 'aftersort': 11.85927939414978, 'loop': 76.81238341331482}
# bad: {'_reset': 1.0260064601898193, 'beforesort': 2.1583003997802734, 'aftersort': 10.668007612228394, 'loop': 112.59294748306274}
# LOOOOP!!!!


# TODO: liczenie tylko elementow których jest więcej niz 1!
