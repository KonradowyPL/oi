import sys
from collections import deque, Counter
import numpy as np
from array import array
import random

random.seed(0)


def main():
    stdin = sys.stdin

    # a = next(stdin).split()
    # size, days = int(a[0]), int(a[1])
    size, days = 1000, 450_000

    # array to save 3 nanoseconds
    grid = array("l", [0]) * (size * size)

    forts = set()

    # mark obstructions and forts
    # for y in range(size):
    #     row = next(stdin)
    #     for x, char in enumerate(row):
    #         if char == "#":
    #             grid[y * size + x] = -1
    #         if char == "F":
    #             forts.add(y * size + x)

    for i in range(size * size):
        n = random.randint(0, 10)
        if n > 5:
            grid[i] = -1
        elif n > 2:
            forts.add(i)

    queue = deque([0])
    # floodfill algorithm on the board
    while queue:
        origIndex = queue.popleft()
        distance = grid[origIndex] + 1

        # flattened out list is 20ms faster than loop for 1000x1000 grid :)

        div = origIndex // size
        mod = origIndex % size

        # RIGHT
        if mod != size - 1:
            index = origIndex + 1
            if grid[index] == 0:
                grid[index] = distance
                queue.append(index)

        # LEFT
        if mod != 0:
            index = origIndex - 1
            if grid[index] == 0:
                grid[index] = distance
                queue.append(index)

        # DOWN
        if div != size - 1:
            index = origIndex + size
            if grid[index] == 0:
                grid[index] = distance
                queue.append(index)

        # UP
        if div != 0:
            index = origIndex - size
            if grid[index] == 0:
                grid[index] = distance
                queue.append(index)

    grid[0] = 0

    maxPossibleDistance = max(grid)

    # parse forts that will be built in the future
    futureForts = array("l", [0]) * days
    for index in range(days):
        # row = next(stdin)
        # a = row.split(" ")
        # y, x = int(a[0]) - 1, int(a[1]) - 1

        futureForts[index] = random.randint(0, size - 1)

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

            # TODO: this might potentially be the reason multiple tests would fail
            else:
                maxVal -= 1

            # elif maxIndex < dist + 1:
            #     newMaxIndex = np.argmax(diffs[dist:]) + dist
            #     newMaxVal = diffs[newMaxIndex]
            #     if newMaxVal > maxVal - 1:
            #         maxIndex = newMaxIndex
            #         maxVal = newMaxVal
            #         timer("removing-partial.succeed")

            #     else:
            #         maxVal -= 1
            #         timer("removing-partial.fail")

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
                if dist + 2 >= maxPossibleDistance or dist + 1 == 0:
                    continue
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
            if dist + 2 >= maxPossibleDistance or dist + 1 == 0:
                continue
            newMaxIndex = np.argmax(diffs[0 : dist + 1])
            newMaxVal = diffs[newMaxIndex]

            # if is greater set as new max
            if newMaxVal > maxVal:
                maxIndex = newMaxIndex
                maxVal = newMaxVal

    print(max(maxVal, 0))


if __name__ == "__main__":
    main()


# 1.6 -> 5.1
# 1.8 -> 6!!!!
