import math
from fractions import Fraction


# TODO: solution where width < height
def validSolution(height, width, number):
    # BANDAID FIX
    if number + 1 == height:
        return True
    if height == width:
        return number >= height - 1

    # print("called with",height, width, number)
    if width < height:
        raise RuntimeError("?")

    # x, y
    # scale vector so y -> height
    scalar = Fraction(height, number)
    vector = [1 * scalar, number * scalar]

    vector[0], vector[1] = vector[0] % width, vector[1] % height

    # y has to be 0!
    # TODO: remove this in release
    assert vector[1] == 0, f"I hate floating point operations: {vector[1]} :((("

    # this will make a diagonal line from top left to bottom right
    if vector[0] == 0:
        return False

    # calculate min step
    p, q = vector[0].numerator, vector[0].denominator
    g = math.gcd(p, width * q)
    minStep = Fraction(g, q)

    if minStep == 0:
        return False

    # print(minStep, "v:", vector[0])
    if minStep == 1:
        return True

    if minStep == 2 and number == 1:
        return True
    
    if minStep == 2 and number == 2:
        return False

    if width % (minStep) == 0 and minStep >= 2:
        return False

    return True


# print(validSolution(4, 6, 1))
