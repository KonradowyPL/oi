import random


for _ in range(1000):
    for _ in range(1000):
        print(".", end="")
        continue
        n = random.random()
        if n > 0.4:
            print(".", end="")
        elif n > 0.2:
            print("#", end="")
        else:
            print("F", end="")

    print()


