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

    # TODO: is deque accually nesesarry??
    queue = deque([(0, 0)])

    maxPossibleDistance = 0

    while queue:
        x, y = queue.popleft()
        distance = grid[x][y] + 1

        for dx, dy in DIRECTIONS:
            nx, ny = x + dx, y + dy
            if 0 <= nx < size and 0 <= ny < size and grid[nx][ny] == 0:
                grid[nx][ny] = distance
                queue.append((nx, ny))
                if distance > maxPossibleDistance:
                    maxPossibleDistance = distance

    grid[0][0] = 0

    distances = dict(Counter(grid[fort[0]][fort[1]] for fort in forts))

    # diffs = {}

    diffs = np.zeros(maxPossibleDistance + 1, dtype=np.int32)

    accumulator = -1
    distancesSorted = sorted(distances.keys())
    for key in reversed(distancesSorted):
        val = distances[key]
        accumulator += val
        result = accumulator + key

        diffs[key] = result

    timer("prepare")

    # main loop
    for day in range(days + 1):
        timer("loop.start")
        print(diffs.max())
        timer("finding.max")

        # next fort
        fort = futureForts[day]
        dist = grid[fort[0]][fort[1]]

        if fort in forts:
            forts.remove(fort)  # remove fort
            distances[dist] -= 1  # remove fort distances

            if not distances[dist]:
                del distances[dist]
                diffs[dist] = 0
                del distancesSorted[bisect.bisect_left(distancesSorted, dist)]

            idx = bisect.bisect_right(distancesSorted, dist)
            for key in distancesSorted[:idx]:
                diffs[key] -= 1
            timer("delete.loop")

        else:
            forts.add(fort)
            if dist not in distances:
                distances[dist] = 1
                bisect.insort(distancesSorted, dist)

                distances_sorted = sorted(distances.keys(), reverse=True)
                timer("adding.sorting")
                last = dist - 1

                for key in distances_sorted:
                    if key > dist:
                        last = diffs[key] - key + dist
                timer("addind.loop")
                diffs[dist] = last

            else:
                distances[dist] += 1

            idx = bisect.bisect_right(distancesSorted, dist)
            for key in distancesSorted[:idx]:
                diffs[key] += 1
            timer("adding.loop2")

        timer("loop-end")


if __name__ == "__main__":
    main()

if __timer_enabled:
    # cool visualiastion
    s = {k: v for k, v in sorted(__times.items(), key=lambda item: -item[1])}
    maxLen = max(map(len, __times.keys()))
    for i in s:
        print(f"{i} {' '* (maxLen - len(i))} {__times[i]}", file=sys.stderr)
    # print(__times, file=sys.stderr)


# {'_reset': 1.008741855621338, 'beforesort': 3.560652494430542, 'aftersort': 11.85927939414978, 'loop': 76.81238341331482}
# bad: {'_reset': 1.0260064601898193, 'beforesort': 2.1583003997802734, 'aftersort': 10.668007612228394, 'loop': 112.59294748306274}
# LOOOOP!!!!
