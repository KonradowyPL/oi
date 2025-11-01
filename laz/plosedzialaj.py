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

    vector[0] *= vector[0].denominator

    # this will make a diagonal line from top left to bottom right
    if vector[0] == 0:
        return False

    # calculate min step
    p, q = vector[0].numerator, vector[0].denominator
    g = math.gcd(p, width * q)
    # interval is the minimum width on which the sequences will repeat
    interval = Fraction(g, q)

    # has to be int
    assert interval.denominator == 1

    minWidth = int(interval)

    if minWidth == 0:
        return False

    if minWidth == 1:
        return True

    if minWidth == 2 and number == 1:
        return True

    if minWidth == 2 and number == 2:
        return False

    if width % minWidth == 0:
        v = (number * minWidth) % height

        if v == 0:
            return False

        minHeight = height - (height // v) * v
        # print(v, number + 1, minWidth, minHeight,)

        # if minHeight == 0:
        #     return False

        if (minHeight != height or minWidth != width) and minHeight != 0 and minHeight >= minWidth:
            return validSolution(minHeight, minWidth, number)

        if v == number + 1:
            return True

        if v % (number + 1) == 0 and v != 0 and v <= number + 2:
            return True

        if v == (minWidth + 1) * 2:
            return False

        # if v == 6 and number == 2:
        #     print('d')
        #     return True

        return False
    return True


# print(validSolution(5, 10, 3))
# print(validSolution(8, 12, 3))
# print(validSolution(9, 12, 2))
# print(validSolution(3, 6, 1))
# print(validSolution(12, 15, 2))
