import sys
import time

start = time.time()


tree: dict = {}


def addToTree(key: str):
    global tree

    currentTree = tree
    
    while True:
        for treeKey in currentTree:
            if len(treeKey) > 0 and key[0] == treeKey[0]:
                prefixLen = 0
                for prefixLen in range(min(len(treeKey), len(key))):
                    if treeKey[prefixLen] != key[prefixLen]:
                        break
                else:
                    prefixLen += 1

                if prefixLen == len(treeKey):
                    # matched entire keyword
                    if currentTree[treeKey] == "":
                        currentTree[treeKey] = {"": ""}

                        # break # fix tree
                    currentTree = currentTree[treeKey]
                    key = key[prefixLen:]
                    break
        else:
            break

    for treeKey in currentTree:
        # find if there is a key that start with the same letter
        if len(treeKey) > 0 and key[0] == treeKey[0]:
            # check how many letters match
            prefixLen = 0
            for prefixLen in range(min(len(treeKey), len(key))):
                if treeKey[prefixLen] != key[prefixLen]:
                    break
            else:
                prefixLen += 1

            if prefixLen == len(treeKey):
                currentTree[treeKey][key[prefixLen:]] = ""
            else:
                subKeys = currentTree[treeKey]
                del currentTree[treeKey]
                branch = treeKey[:prefixLen]
                a = treeKey[prefixLen:]
                b = key[prefixLen:]
                newDat = {a: subKeys, b: ""}

                currentTree[branch] = newDat

            return

    currentTree[key] = ""

keyPresses = 0
buffer = ""
lastVisit = ""

def visitWebpage(name):
    global lastVisit
    global keyPresses
    global buffer

    # calculates amount of characters both strings have in common
    prefixLen = 0
    for prefixLen in range(min(len(name), len(lastVisit))):
        if name[prefixLen] != lastVisit[prefixLen]:
            break
    else:
        prefixLen += 1

    # press tab
    # clear out to prefix
    # type remaining page name
    tabLen = 1 + len(lastVisit) - prefixLen + len(name) - prefixLen

    if len(lastVisit) == 0 or prefixLen == 0:
        tabLen = 10e10

    keys = min(tabLen, len(name)) + 1

    keyPresses += keys

    if tabLen <= len(name):
        buffer += "T" + "B" * (len(lastVisit) - prefixLen) + name[prefixLen:] + "E"
    else:
        buffer += name + "E"

    lastVisit = name


# accually visiting keys:
def visitTree(prefix, currentTree):
    for key, item in currentTree.items():
        if type(item) == str:
            visitWebpage(prefix + key + item)
            continue

        visitTree(prefix + key, item)


def main():
    global tree

    stdin = sys.stdin.read()
    data = stdin.split("\n")

    keywords = data[1:]

    # remove last element if empty
    if keywords[-1] == "":
        keywords = keywords[:-1]

    keywords.sort(key=len)

    print(f"Reached parse at {round(time.time() - start, 4)}!", file=sys.stderr)

    tree = {keywords[0]: ""}

    # building the tree
    for key in keywords[1:]:
        addToTree(key)
    # print(tree)
    print(f"Reached build at {round(time.time() - start, 4)}!", file=sys.stderr)

    visitTree("", tree)

    print(f"Reached visit at {round(time.time() - start, 4)}!", file=sys.stderr)

    print(len(buffer))
    print(buffer)

    print(f"Reached print at {round(time.time() - start, 4)}!", file=sys.stderr)


if __name__ == "__main__":
    main()
