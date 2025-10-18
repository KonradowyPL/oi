#!/bin/python

import sys


numMoves = 0
buffer = []


def move(start: int, end: int, stacks: list, itemMap: dict):
    global numMoves

    if start == end:
        raise RuntimeError
    if len(stacks[end]) > 0 and stacks[end][-1] < stacks[end][0]:
        raise RuntimeError

    item = stacks[start].pop(0)
    stacks[end].append(item)

    itemMap[item] = end
    numMoves += 1

    # print("moving", start, "->", end)
    buffer.append((start + 1, end + 1))


def prepare(stacks: list, itemMap: dict):
    one = itemMap[1]

    # check weaher any modifications are nessesarry
    for index, item in enumerate(stacks[one]):
        if item != index + 1:
            break
    else:
        # print("1 is good")
        return  # no problems

    # check if it is possible to move 1 to a empty slot
    for stackIdx, stack in enumerate(stacks):
        if len(stack) == 0:
            move(one, stackIdx, stacks, itemMap)
            return

    # check if it is possible to merge any two stacks
    shortest = sorted(stacks, key=len)

    for stack in shortest:
        for secondStackIdx, secondStack in enumerate(stacks):
            if secondStack[-1] < stack[0]:
                # TODO: is it faster to identify by using first item itemMap??
                stackIndex = stacks.index(stack)
                for _ in range(len(stack)):
                    move(stackIndex, secondStackIdx, stacks, itemMap)

                move(one, stackIndex, stacks, itemMap)
                return

    print(-1)
    exit(0)


def main():
    global numMoves

    stdin = sys.stdin.read()
    data = stdin.split("\n")
    a = data[0].split(" ")
    maxNum, numStacks = int(a[0]), int(a[1])

    stacks = []
    itemMap = {}

    printedMoves = False

    for index, line in enumerate(data[1 : numStacks + 1]):
        items = list(map(int, line.strip().split(" ")[1:]))
        stacks.append(items)
        for item in items:
            itemMap[item] = index

    # print(stacks)
    # print(itemMap)

    prepare(stacks, itemMap)

    one = itemMap[1]

    for num in range(1, maxNum + 1, 1):
        stack = itemMap[num]
        if stack == one:
            # numMoves += 1
            continue

        if not printedMoves:
            print(numMoves + maxNum - num + 1)
            for line in buffer:
                print(line[0], line[1])
            printedMoves = True

        # move(stack, one, stacks, itemMap)
        print(stack + 1, one + 1)

    if not printedMoves:
        print(numMoves)
        for line in buffer:
            print(line[0], line[1])


if __name__ == "__main__":
    main()
