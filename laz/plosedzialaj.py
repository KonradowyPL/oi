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

    # print(vector)
    
    if vector[0] == 0:
        # print("invalid")
        return False
    
    # simulation??
    arr = [False] * width
    
    for i in range(width):
        ii = i * vector[0]
        index = math.floor(ii)
        # arr[index % width] = True
        # arr[(index + 1) % width] = True
        for state in range(math.floor(vector[0])):
            val = (ii + state) % vector[0]
            arr[(index + state) % width] = val
    
    print(arr)
    
    # print("returning true for", width, height, number)
    return all(arr)
    
    

# print(validSolution(3, 5, 1))
# print(validSolution(3, 6, 3))
# print(validSolution(3, 6, 1))
# print(validSolution(3, 6, 2))
# print(validSolution(6, 9, 1))


# print(validSolution(9, 6, 2))
print(validSolution(6, 9, 2))

# print(validSolution(9, 6, 1))

