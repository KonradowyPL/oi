import sys
import time

start = time.time()

numMoves = 0
buffer = []


def move(start: int, end: int, stacks: list, itemMap: list):
    global numMoves

    if start == end:
        raise RuntimeError
    if len(stacks[end]) > 0 and stacks[end][-1] < stacks[end][0]:
        raise RuntimeError

    item = stacks[start].pop(0)
    stacks[end].append(item)

    itemMap[item] = end
    numMoves += 1

    buffer.append((start + 1, end + 1))


def prepare(stacks: list, itemMap: list):
    one = itemMap[1]

    # check weaher any modifications are nessesarry
    for index, item in enumerate(stacks[one]):
        if item != index + 1:
            break
    else:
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
    print(f"reached main at {round(time.time() - start, 3)}", file=sys.stderr)
    global numMoves

    maxNum, numStacks = map(int, next(sys.stdin).split())

    stacks: list = [None] * numStacks
    itemMap = [0] * (maxNum + 1)

    for index in range(numStacks):
        # skip the first number in the line (stack size)
        parts = next(sys.stdin).split()
        items = list(map(int, parts[1:]))
        stacks[index] = items
        for item in items:
            itemMap[item] = index

    print(f"reached parse at {round(time.time() - start, 3)}", file=sys.stderr)

    prepare(stacks, itemMap)

    print(f"reached prepare at {round(time.time() - start, 3)}", file=sys.stderr)

    one = itemMap[1]
    num = 1

    # first loop: looping until found incorrect peace

    while itemMap[num] == one and num < maxNum:
        num += 1

    print(f"reached fist loop at {round(time.time() - start, 3)}", file=sys.stderr)

    # print number of moves
    print(numMoves + maxNum - num + 1)

    for line in buffer:
        print(line[0], line[1])

    # second loop: print remaining items
    # HOW PRINTING ALONE TAKES 0.5s??
    for num in range(num, maxNum + 1):
        sys.stdout.write(f"{itemMap[num] + 1} {one + 1}\n")

    print(f"reached end at {round(time.time() - start, 3)}", file=sys.stderr)


if __name__ == "__main__":
    main()
