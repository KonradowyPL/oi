from itertools import permutations
import sys


stdin = sys.stdin.read()
data = stdin.split("\n")
websites = data[1:]
if websites[-1] == "":
    websites = websites[:-1]


print(list(permutations(websites)))


def calculateLen(order):
    last = ""
    keystrokes = 0

    for website in order:
        prefixLen = 0
        for prefixLen in range(min(len(website), len(last))):
            if website[prefixLen] != last[prefixLen]:
                break
        else:
            prefixLen += 1

        tabLen = 1 + len(last) - prefixLen + len(website) - prefixLen

        if len(last) == 0 or prefixLen == 0:
            tabLen = 10e10

        keys = min(tabLen, len(website)) + 1

        keystrokes += keys
        last = website

    return keystrokes


minOrder = ()
minLen = 10e10

for order in permutations(websites):
    l = calculateLen(order)
    if l < minLen:
        minLen = l
        minOrder = order

print("minorder:", minOrder, "with len", minLen)
