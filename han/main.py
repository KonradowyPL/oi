maxNum = 3

stacks = [[2], [1, 3], []]


def move(start, end):
    item = stacks[start].pop(0)
    stacks[end].append(item)
    print("moving:", start, end)


def findNumber(num: int) -> tuple[int, int]:
    for stackIdx, stack in enumerate(stacks):
        if num in stack:
            return stackIdx, stack.index(num)
    return (-1, -1)


# PART one: finding where to put 1.
stackIdx, index = findNumber(1)
# is last or next item is 1 greater
if len(stacks[stackIdx]) == 1 or stacks[stackIdx][index + 1] == 2:
    # proceed to the next item
    # TODO
    print("next")
else:
    # find empty slot
    emptyStackIdx = 0
    for newStackIdx, stack in enumerate(stacks):
        if len(stack) == 0:
            emptyStackIdx = newStackIdx
            break

    print(emptyStackIdx)
    move(stackIdx, emptyStackIdx)



# PART two: moving all items to the same stack as 1:

one, _ = findNumber(1)

for num in range(1, maxNum + 1, 1):
    ss, si = findNumber(num)
    if ss == one:
        continue
    
    move(ss, one)

    print(stacks)
