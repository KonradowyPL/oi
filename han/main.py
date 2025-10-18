import sys

stdin = sys.stdin.read()
data = stdin.split("\n")

a = data[0].split(" ")
maxNum, numStacks = int(a[0]), int(a[1])


stacks = []
for line in data[1 : numStacks + 1]:
    stacks.append(list(map(int, line.strip().split(" ")[1:])))

buff = []



def move(start, end):
    if start == end:
        raise RuntimeError
    if len(stacks[end]) > 0 and stacks[end][-1] < stacks[end][0]:
        raise RuntimeError
    
    item = stacks[start].pop(0)
    stacks[end].append(item)
    
    
    # print("moving", start, end)
    buff.append((start, end))


def findNumber(num: int) -> tuple[int, int]:
    for stackIdx, stack in enumerate(stacks):
        if num in stack:
            return stackIdx, stack.index(num)
    return (-1, -1)


# PART one: finding where to put 1.
stackIdx, index = findNumber(1)
# is last or next item is 1 greater

# OPTION A: not move at all:
optionA = True
for index, num in enumerate(stacks[stackIdx]):
    # print("num:", num, "val:", stacks[stackIdx][num])
    if index + 1 != num:
        optionA = False
        break

# OPTION B move to a empty spot
if not optionA:
    # find empty slot
    emptyStackIdx = -1
    for newStackIdx, stack in enumerate(stacks):
        if len(stack) == 0:
            emptyStackIdx = newStackIdx
            break

    if emptyStackIdx == -1:
        # find shortest stacks
        shortest = sorted(stacks, key=len)
        for stackIndex, stack in enumerate(stacks):
            # check if all items can be but somewhere

            canPlaceAll = True
            buffer = []
            for item in stack:
                buffer = []
                # search for stacks that end with value smaller than it
                placeStack = -1
                for index, nextStack in enumerate(stacks):
                    if nextStack[-1] < item:
                        placeStack = index
                        break
                if placeStack == -1:
                    canPlaceAll = False
                    break
                else:
                    buffer.append(placeStack)
            if canPlaceAll:
                for item in buffer:
                    move(stackIndex, item)
                break
        
        emptyStackIdx = -1
        for newStackIdx, stack in enumerate(stacks):
            if len(stack) == 0:
                emptyStackIdx = newStackIdx
                break

        if emptyStackIdx == -1:
            print(-1)
            exit(0)
    move(stackIdx, emptyStackIdx)


# if len(stacks[stackIdx]) == 1:  # or stacks[stackIdx][index + 1] == 2:
#     # proceed to the next item
#     # TODO
#     # print("next")
#     for num in range(maxNum):
#         print("num:", num, 'val:', stacks[stackIdx][num])
#         if stacks[stackIdx][num] != num + 1:
#             raise
# else:


# PART two: moving all items to the same stack as 1:

one, _ = findNumber(1)

for num in range(1, maxNum + 1, 1):
    ss, si = findNumber(num)
    if ss == one:
        continue
    move(ss, one)

    # print(stacks)

print(len(buff))
for line in buff:
    print(line[0] + 1, line[1] + 1)
