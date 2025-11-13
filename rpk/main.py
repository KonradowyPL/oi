import math


size, kings = 4, 3

startGrid = [
    [1, 0, 2, 0],
    [0, 0, 0, 0],
    [0, 3, 0, 0],
    [0, 0, 0, 0],
]

endGrid = [
    [0, 0, 0, 0],
    [0, 0, 1, 0],
    [0, 0, 0, 0],
    [0, 2, 0, 3],
]

emptySpace = (1,1)


# GDID == [y][x]!!!


def move(start:tuple[int,int], end:tuple[int,int]):
    # 1. move empty space to where the end is

    # positive: moving it left, negative: moving it right 
    dir = emptySpace[1] > end[1]
    for x in range(min(emptySpace[1], end[1]), max(emptySpace[1], end[1])):
        print('dx', dir, x)

    # positive: moving it up, negative: moving it down 
    dir = emptySpace[0] > end[0]
    for y in range(min(emptySpace[0], end[0]), max(emptySpace[0], end[0])):
        print('dy', dir, y)


minGrid = [[0] * math.ceil(size / 2) for _ in range(math.ceil(size / 2))]

for y, row in enumerate(startGrid):
    for x, cell in enumerate(row):
        if cell:
            minGrid[y // 2][x // 2] = cell
            
            
minEndGrid = [[0] * math.ceil(size / 2) for _ in range(math.ceil(size / 2))]

for y, row in enumerate(endGrid):
    for x, cell in enumerate(row):
        if cell:
            minEndGrid[y // 2][x // 2] = cell

print(str(minGrid).replace('], ', '],\n '))
print(str(minEndGrid).replace('], ', '],\n '))



print(move(start=(0,0), end=(0,1)))