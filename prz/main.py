keywords = [
    "aaaaba",
    "aaaaczzz",
    "aaaadb",
    "zada",
    "zawe",
    "zawd",
    "zapi"
]


# tree = keywords[0]
tree: dict = {keywords[0]: ""}


def addToTree(key):
    global tree

    currentTree = tree
    while True:
        for treeKey in currentTree:
            if key[0] == treeKey[0]:
                prefixLen = 0
                for prefixLen in range(min(len(treeKey), len(key))):
                    if treeKey[prefixLen] != key[prefixLen]:
                        break
                else:
                    prefixLen += 1

                if prefixLen == len(treeKey):
                    # matched entire keyword
                    currentTree = currentTree[treeKey]
                    key = key[prefixLen:]
                    break
        break

    for treeKey in currentTree:
        # find if there is a key that start with the same letter
        if key[0] == treeKey[0]:
            # check how many letters match
            prefixLen = 0
            for prefixLen in range(min(len(treeKey), len(key))):
                if treeKey[prefixLen] != key[prefixLen]:
                    break
            else:
                prefixLen += 1
            # print('matched prefix', prefixLen, key, treeKey)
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

    print(tree)


# accually visiting keys:
def visitTree(prefix, currentTree):
    print("called with", prefix, currentTree)
    # longest key has to be last
    # we don't care about the rest
    longestKey = max(currentTree, key=len)
    for key in currentTree:
        if key == longestKey:
            continue
        if type(currentTree[key]) == str:
            print("webpage", prefix + key)
            continue
        # print("visiting", prefix, key)
        visitTree(prefix + key, currentTree[key])

    if type(currentTree[longestKey]) == str:
        print("webpage", prefix + longestKey)
        return
    # print("visiting", longestKey)
    visitTree(prefix + longestKey, currentTree[longestKey])


visitTree("", tree)

# decision tree:
# aaaa:
#  -> ba
#  -> db
#  -> czzzz
