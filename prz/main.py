import sys

stdin = sys.stdin.read()
data = stdin.split("\n")

keywords = data[1:]

if keywords[-1] == "":
    keywords = keywords[:-1]

# keywords = [
#     "aaaaba",
#     "aaaaczzz",
#     "aaaadb",
# ]  # "zada", "zawe", "zawd", "zapi"]

tree: dict = {keywords[0]: ""}

numMoves = 0
buffer = ""


def addToTree(key):
    global tree

    currentTree = tree
    running = True
    while running:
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
        # if "" in currentTree:
        #     print('breaking')
        #     break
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
            # print('matched prefix', prefixLen, key, treeKey, len(treeKey))
            if prefixLen == len(treeKey):
                # TODO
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


# building the tree
for key in keywords[1:]:
    addToTree(key)


lastVisit = ""


def visitWebpage(name):
    global lastVisit
    global numMoves
    global buffer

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

    numMoves += keys

    # print("Visiting", name)
    
    if tabLen <= len(name):
        buffer += "T" + "B" * (len(lastVisit) - prefixLen) + name[prefixLen:] + "E"
    else:
        buffer += name + "E"

    # print(
    #     "visit: matched prefix of",
    #     prefixLen,
    #     "tab:",
    #     tabLen,
    #     "notab:",
    #     len(name),
    #     "forpage",
    #     name,
    # )

    # print("best version", keys)

    lastVisit = name


def maxLen(name) -> int:
    # print("maxlen called, searching for", name)
    l = 0
    for ele in keywords:
        if ele.startswith(name) and len(name) > l:
            l = len(name)

    return l

# accually visiting keys:
def visitTree(prefix, currentTree,):
    # print("called with", prefix, currentTree)
    # longest key has to be last
    # we don't care about the rest
    # longestKey = max(currentTree, key=len)
    # print("Sorting tree", currentTree.keys())
    sortedKeys = sorted(currentTree.keys(), key=lambda x: maxLen(prefix + x), )
    longestKey = sortedKeys[-1]
    # print("Sorted:", sortedKeys, "longest key:", longestKey)
    
    for key in currentTree:
        if key == longestKey:
            continue
        if type(currentTree[key]) == str:
            visitWebpage(prefix + key)
            continue
        # print("visiting", prefix, key)
        visitTree(prefix + key, currentTree[key])

    if type(currentTree[longestKey]) == str:
        visitWebpage(prefix + longestKey)
        return
    # print("visiting", longestKey)
    visitTree(prefix + longestKey, currentTree[longestKey])


visitTree("", tree)

# decision tree:
# aaaa:
#  -> ba
#  -> db
#  -> czzzz


print(len(buffer))
print(buffer)


# print(tree)