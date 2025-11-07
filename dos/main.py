import sys
from collections import deque, Counter
import numpy as np
import time
from array import array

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

    a = data[0].split()
    size, days = int(a[0]), int(a[1])

    # array to save 3 nanoseconds
    grid = array("l", [0]) * (size * size)

    timer("grid.alloc")

    forts = set()

    # mark obstructions and forts
    for y, row in enumerate(data[1 : size + 1]):
        for x, char in enumerate(row):
            if char == "#":
                grid[y * size + x] = -1
            if char == "F":
                forts.add(y * size + x)

    timer("grid")

    queue = deque([(0, 0)])
    # floodfill algorithm on the board
    while queue:
        x, y = queue.popleft()
        distance = grid[y * size + x] + 1

        # flattened out list is 20ms faster than loop for 1000x1000 grid :)

        # RIGHT
        nx, ny = x + 1, y
        index = ny * size + nx
        if 0 <= nx < size and 0 <= ny < size and grid[index] == 0:
            grid[index] = distance
            queue.append((nx, ny))

        # LEFT
        nx, ny = x - 1, y
        index = ny * size + nx
        if 0 <= nx < size and 0 <= ny < size and grid[index] == 0:
            grid[index] = distance
            queue.append((nx, ny))

        # DOWN
        nx, ny = x, y + 1
        index = ny * size + nx
        if 0 <= nx < size and 0 <= ny < size and grid[index] == 0:
            grid[index] = distance
            queue.append((nx, ny))

        # UP
        nx, ny = x, y - 1
        index = ny * size + nx
        if 0 <= nx < size and 0 <= ny < size and grid[index] == 0:
            grid[index] = distance
            queue.append((nx, ny))

    grid[0] = 0

    timer("floodfill")

    maxPossibleDistance = max(grid)

    timer("floodfill.max")

    # parse forts that will be built in the future
    futureForts = array("l", [0]) * days
    for index, row in enumerate(data[size + 1 : -1]):
        a = row.split()
        y, x = int(a[0]) - 1, int(a[1]) - 1
        futureForts[index] = y * size + x

    timer("future-forts")

    # maps distance to start =>> number of forts that far
    distances = Counter(grid[fort] for fort in forts)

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

    timer("enter-loop")

    # main loop
    for day in range(days):
        print(maxVal)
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

            # make all forts behind it 1 closer
            diffs[: dist + 1] -= 1

            # if index was affected
            if maxIndex == dist:
                maxIndex = np.argmax(diffs)
                maxVal = max(diffs[maxIndex], 0)

            elif maxIndex < dist + 1:
                newMaxIndex = np.argmax(diffs[dist:]) + dist
                newMaxVal = diffs[newMaxIndex]
                if newMaxVal > maxVal - 1:
                    maxIndex = newMaxIndex
                    maxVal = newMaxVal
                else:
                    maxVal -= 1

            continue

        # adding fort
        forts.add(fort)
        if dist not in distances:
            # fist fort of that distance
            distances[dist] = 1
            diffs[dist] = 0

            last = dist - 1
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

            continue

        # add fort to forts of the same distance
        distances[dist] += 1

        # move all forts behind it one tile further
        diffs[0 : dist + 1] += 1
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

            continue

    print(max(maxVal, 0))


if __name__ == "__main__":
    main()


if __timer_enabled:
    timer("finish")
    # cool visualiastion
    s = {k: v for k, v in sorted(__times.items(), key=lambda item: -item[1])}
    maxLen = max(map(len, __times.keys()))
    for i in s:
        print(f"{i} {' '* (maxLen - len(i))} {__times[i]}", file=sys.stderr)


# 1.6 -> 5.1
# 1.8 -> 6!!!!
