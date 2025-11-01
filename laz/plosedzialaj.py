import math


# TODO: solution where width < height
def validSolution(height, width, number):   
    # BANDAID FIX
    if number + 1 == height:
        return True

    if height == width:
        return number >= height - 1

    # if width < height:
    #     raise RuntimeError("?")

    # Main formula
    # minWidth is the minimum grid width on
    # which solution will repeat and will allways give the same result

    x = height % (number * width)
    vec = x // math.gcd(x, number)
    minWidth = math.gcd(vec, width)
    
    # print(f"minWidth={minWidth}")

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
        v = math.gcd(v, height)
    
        if v == 0:
            return False

    
        minHeight = height - (height // v) * v
        
        # print(f"v={v}, minHeight={minHeight}")
        
        if (
            (minHeight != height or minWidth != width)
            and minHeight != 0
            # and minHeight >= minWidth
        ):
            # Recrusive! Scarry!
            return validSolution(minHeight, minWidth, number)

        if v < number:
            return True

        if v == number + 1:
            return True

        if v % (number + 1) == 0 and v != 0 and v <= number + 2:
            return True

        if v == (minWidth + 1) * 2:
            return False

        return False
    return True


# print(validSolution(5, 10, 3))
# print(validSolution(8, 12, 3))
# print(validSolution(9, 12, 2))
# print(validSolution(3, 6, 1))
# print(validSolution(12, 15, 2))


# print(validSolution(45, 54, 8))


# print(validSolution(45, 9, 8))

print(validSolution(18, 3, 5))
