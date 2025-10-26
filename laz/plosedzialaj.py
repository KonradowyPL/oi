import math


def validSolution(width, height, number):
    # x, y
    vector = [1, number]
    # scale vector so number -> height
    scalar = height / number
    
    # print(scalar, number)

    vector[0], vector[1] = vector[0] * scalar, vector[1] * scalar
    # print(vector)
    vector[0], vector[1] = vector[0] % width, vector[1] % height

    assert vector[1] == 0, "I hate floating point operations :((("

    # print(vector)

    if vector[0] == 0:
        # print("invalid")
        return False

    scalar = math.ceil(width / vector[0])
    vector[0], vector[1] = vector[0] * scalar, vector[1] * scalar
    # print(vector)
    vector[0], vector[1] = vector[0] % width, vector[1] % height

    print(vector)
    
    if vector[0] == 0:
        # print("invalid")
        return False
    
    # simulation??
    arr = [0] * width
    
    # first pass:
    # marks amount of tiles from top that will be visited
    for x in range(width):
        enter = vector[0] - (x % vector[0])
        
        arr[x] = enter
    print(arr)
    
    # second pass:
    # marks amount of tiles that will be visited after leaving previous collumn
    for x in range(width):
        enter = vector[0] - ((x - 1) % vector[0])

        if enter - 1 <= arr[x]:
            # print(enter-1 , arr[x], enter - 1 <= arr[x])
            arr[x] = vector[0]
        
        # arr[x] = enter
    print(arr)
    
    
    # print("returning true for", width, height, number)
    return all(e >= vector[0] for e in arr)
    
    

# print(validSolution(3, 5, 1))
# print(validSolution(3, 6, 3))
# print(validSolution(3, 6, 1))
# print(validSolution(3, 6, 2))
# print(validSolution(6, 9, 1))


# print(validSolution(9, 6, 2))
# print(validSolution(6, 9, 2))

print(validSolution(9, 6, 1))

