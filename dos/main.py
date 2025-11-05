import sys
from collections import deque, Counter
import numpy as np
import time

DIRECTIONS = [
    [-1, 0],  # left
    [0, -1],  # down
    [1, 0],  # right
    [0, 1],  # up
]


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
    timer("begin")
    stdin = sys.stdin.read()
    data = stdin.split("\n")

    a = data[0].split(" ")
    size, days = int(a[0]), int(a[1])
    grid = [0] * size * size

    forts = set()

    # mark obstructions and forts
    for y, row in enumerate(data[1 : size + 1]):
        for x, char in enumerate(row):
            if char == "#":
                grid[x * size + y] = -1
            if char == "F":
                forts.add(x * size + y)

    timer("grid")

    queue = deque([(0, 0)])
    maxPossibleDistance = 0

    # floodfill algorithm on the board
    while queue:
        x, y = queue.popleft()
        distance = grid[x * size + y] + 1

        for dx, dy in DIRECTIONS:
            nx, ny = x + dx, y + dy
            if 0 <= nx < size and 0 <= ny < size and grid[nx * size + ny] == 0:
                grid[nx * size + ny] = distance
                queue.append((nx, ny))

                if distance > maxPossibleDistance:
                    maxPossibleDistance = distance

    grid[0] = 0

    timer("floodfill")

    # parse forts that will be built in the future
    futureForts = [0] * days
    for index, row in enumerate(data[size + 1 : -1]):
        a = row.split(" ")
        y, x = int(a[0]) - 1, int(a[1]) - 1
        futureForts[index] = x * size + y

    timer("future-forts")

    # maps distance to start =>> number of forts that far
    # distances = dict(Counter(grid[fort[0] * size + fort[1]] for fort in forts))
    distances = dict(Counter(grid[fort] for fort in forts))

    # maps distance to fort =>> distance to fort + order in which fort gets selected
    diffs = np.zeros(maxPossibleDistance + 1, dtype=np.int32)

    accumulator = -1
    for key in sorted(distances.keys(), reverse=True):  # pyright:ignore
        val = distances[key]
        accumulator += val
        result = accumulator + int(key)

        diffs[key] = result

    maxIndex = diffs.argmax()
    maxVal = diffs[maxIndex]

    timer("prepare")

    # main loop
    for day in range(days):
        timer("loop.start")
        print(maxVal)
        timer("finding max")
        # next fort
        fort = futureForts[day]
        dist = grid[fort]

        if fort in forts:
            # removing fort
            forts.remove(fort)
            distances[dist] -= 1

            # deleting it from lists
            if distances[dist] == 0:
                del distances[dist]
                diffs[dist] = 0
            timer("remove-fort")

            # make all forts behind it 1 closer
            diffs[: dist + 1] -= 1

            timer("math")

            # if index was affected
            if maxIndex == dist:
                maxIndex = np.argmax(diffs)
                maxVal = max(diffs[maxIndex], 0)
                timer("max@remove.full")

            elif maxIndex < dist + 1:
                newMaxIndex = np.argmax(diffs[dist:]) + dist
                newMaxVal = diffs[newMaxIndex]
                if newMaxVal > maxVal - 1:
                    maxIndex = newMaxIndex
                    maxVal = newMaxVal
                else:
                    maxVal -= 1

                timer("max@remove.partial")

            continue

        # adding fort
        forts.add(fort)
        if dist not in distances:
            # fist fort of that distance
            distances[dist] = 1
            diffs[dist] = 0
            # maxIndex = maxPossibleDistance + 100

            last = dist - 1
            timer("null")
            for key in sorted(distances.keys(), reverse=True):  # pyright:ignore
                if key > dist:
                    last = diffs[key] - key + dist

            # add new fort to diffs array
            diffs[dist] = last + 1
            diffs[0:dist] += 1

            # calculate new maximum value
            if maxIndex < dist + 1:
                # previous max was inside modifed array
                if last >= maxVal:
                    # new fort is greater
                    maxIndex = dist
                    maxVal = last + 1
                else:
                    maxVal = diffs[maxIndex]
            else:
                # previous max was outside modified array
                # find new max inside
                newMaxIndex = np.argmax(diffs[0 : dist + 1])
                newMaxVal = diffs[newMaxIndex]

                # if is greater set as new max
                if newMaxVal > maxVal:
                    maxIndex = newMaxIndex
                    maxVal = newMaxVal

            timer("max@first")
            continue

        timer("null")
        # add fort to forts of the same distance
        distances[dist] += 1

        # move all forts behind it one tile further
        diffs[0 : dist + 1] += 1
        timer("math")
        # calculate new maximum value
        if maxIndex < dist + 1:
            # was inside modified zone
            maxVal = diffs[maxIndex]

        else:
            # was outside modified zone

            newMaxIndex = np.argmax(diffs[0 : dist + 1])
            newMaxVal = diffs[newMaxIndex]

            # if is greater set as new max
            if newMaxVal > maxVal:
                maxIndex = newMaxIndex
                maxVal = newMaxVal

            timer("max@add")
            continue

        timer("loop end")

    print(max(diffs.max(), 0))


if __name__ == "__main__":
    main()


if __timer_enabled:
    # cool visualiastion
    s = {k: v for k, v in sorted(__times.items(), key=lambda item: -item[1])}
    maxLen = max(map(len, __times.keys()))
    for i in s:
        print(f"{i} {' '* (maxLen - len(i))} {__times[i]}", file=sys.stderr)


# 1.6 -> 5.1
# 1.8 -> 6!!!!
