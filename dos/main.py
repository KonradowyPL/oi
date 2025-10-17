import sys
from collections import deque

DIRECTIONS = [
    [-1, 0],  # left
    [0, -1],  # down
    [1, 0],  # right
    [0, 1],  # up
]

# TODO: maybe use numpy 2d array?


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
    for row in data[size + 1 :-1]:
        a = row.split(" ")
        y, x = int(a[0]) - 1, int(a[1]) - 1
        futureForts.append((x, y))
    futureForts.append((9999, 9999))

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
    for day in range(days + 1):
        distances = []

        for fort in forts:
            x = fort[0]
            y = fort[1]
            distances.append(grid[x][y])

        distances.sort(reverse=True)
        # print(distances)
        for index in range(len(distances)):
            distances[index] += index
        distances.sort(reverse=True)

        print(distances[0] if len(distances) > 0 else 0)

        fort = futureForts[day]
        if fort in forts:
            # remove
            forts.remove(fort)
        else:
            # add
            forts.add(fort)

if __name__ == "__main__":
    main()
