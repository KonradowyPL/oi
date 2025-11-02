import math


# function that calcylates if
# basing on a pattern:
# n moves down, 1 move right
# user will eventually stand on all tiles.
def validSolution(height, width, number):
    # Main formula
    # minWidth is the minimum grid width on
    # which solution will repeat and will allways give the same result
    x = height % (number * width)
    vec = x // math.gcd(x, number)
    minWidth = math.gcd(vec, width)

    if minWidth == 0:
        return False

    if minWidth == 1:
        return True

    if minWidth == 2:
        return number == 1

    if width % minWidth != 0:
        return True

    # calculate where will point be after doing first loop
    v = (number * minWidth) % height
    v = math.gcd(v, height)

    if v == 0:
        return False

    if v <= number + 1:
        return True

    # min height on which solution will allways give the same result
    minHeight = height - (height // v) * v

    if (minHeight != height or minWidth != width) and minHeight != 0:
        # Recrusive, Scarry!
        return validSolution(minHeight, minWidth, number)

    return False
