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

    # grid = [[0] * size for _ in range(size)]
    grid = np.zeros((size, size), dtype=np.int16)

    forts = set()

    for y, row in enumerate(data[1 : size + 1]):
        for x, char in enumerate(row):
            if char == "#":
                grid[x, y] = -1
            if char == "F":
                forts.add((x, y))

    futureForts = []
    for row in data[size + 1 : -1]:
        a = row.split(" ")
        y, x = int(a[0]) - 1, int(a[1]) - 1
        futureForts.append((x, y))
    futureForts.append((0, 0))

    queue = deque([(0, 0)])
    maxPossibleDistance = 0

    while queue:
        x, y = queue.popleft()
        distance = grid[x, y] + 1

        for dx, dy in DIRECTIONS:
            nx, ny = x + dx, y + dy
            if 0 <= nx < size and 0 <= ny < size and grid[nx, ny] == 0:
                grid[nx, ny] = distance
                queue.append((nx, ny))
                if distance > maxPossibleDistance:
                    maxPossibleDistance = distance

    grid[0, 0] = 0 
    exit()

    # maps distance to start =>> number of forts that far
    distances = dict(Counter(grid[fort[0], fort[1]] for fort in forts))

    # maps distance to fort =>> distance to fort + order in which fort gets selected
    diffs = np.zeros(maxPossibleDistance + 1, dtype=np.int32)

    accumulator = -1
    for key in sorted(distances.keys(), reverse=True):  # pyright:ignore
        val = distances[key]
        accumulator += val
        result = accumulator + int(key)

        diffs[key] = result

    timer("prepare")
    
    # main loop
    for day in range(days + 1):
        timer("loop.start")
        print(max(diffs.max(), 0))
        timer("finding.max")

        # next fort
        fort = futureForts[day]
        dist = grid[fort[0]][fort[1]]

        if fort in forts:
            # removing fort
            forts.remove(fort)
            distances[dist] -= 1

            # deleting it from lists
            if not distances[dist]:
                del distances[dist]
                diffs[dist] = 0

            # make all forts behind it 1 closer
            diffs[: dist + 1] -= 1

        else:
            # adding fort
            forts.add(fort)
            if dist not in distances:
                # fist fort of that distance
                distances[dist] = 1
                diffs[dist] = 0

                last = dist - 1
                for key in sorted(distances.keys(), reverse=True): #pyright:ignore
                    if key > dist:
                        last = diffs[key] - key + dist
                diffs[dist] = last

            else:
                # add fort to forts of the same distance
                distances[dist] += 1

            # move all forts behind it one tile further
            diffs[: dist + 1] += 1

        timer("loop.end")


if __name__ == "__main__":
    main()

if __timer_enabled:
    # cool visualiastion
    s = {k: v for k, v in sorted(__times.items(), key=lambda item: -item[1])}
    maxLen = max(map(len, __times.keys()))
    for i in s:
        print(f"{i} {' '* (maxLen - len(i))} {__times[i]}", file=sys.stderr)

# ________________________________________________________
# Executed in  983.89 millis    fish           external
#    usr time    2.16 secs      0.00 micros    2.16 secs
#    sys time    0.09 secs    854.00 micros    0.09 secs
# TOBEAT:  983.89 millis  