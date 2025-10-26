import math


# TODO: solution where width < height
def validSolution(height, width, number):
    # BANDAID FIX
    if number + 1 == height:
        return True

    # print("called with",height, width, number)
    if width < height:
        raise RuntimeError("?")

    # x, y
    vector = [1, number]
    # scale vector so y -> height
    scalar = height / number

    vector[0], vector[1] = vector[0] * scalar, vector[1] * scalar
    vector[0], vector[1] = vector[0] % width, vector[1] % height

    # y has to be 0!
    # TODO: remove this in release
    assert vector[1] == 0, f"I hate floating point operations: {vector[1]} :((("

    # this will make a diagonal line from top left to bottom right
    if vector[0] == 0:
        return False

    # calculate amount of times to scale vector to reach end
    scalar = math.ceil(width / vector[0])
    
    # print(vector, scalar)
    prev = vector[0]
    
    vector[0], vector[1] = vector[0] * scalar, vector[1] * scalar
    vector[0], vector[1] = vector[0] % width, vector[1] % height

    if vector[0] == 0:
        return False
    
    if vector[0] <= 2:
        return True
    
    if prev - vector[0] in [1,2]:
        return True
    
    # print(vector)
    if width % (vector[0]) == 0 and vector[0] >= 2:
        return False
    
    return True


# print(validSolution(6, 9, 1))
# print(validSolution(4, 9, 1))

# print(validSolution(3, 4, 1))


# print(validSolution(4, 9, 1))