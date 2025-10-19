keywords = [
    "aaaaba",
    "aaaaczzz",
    "aaaadb",
    "zada",
    "zawe",
    "zawd",
]


# tree = keywords[0]
tree: dict = {keywords[0]: ""}


def addToTree(key):
    global tree

    # TODO: traverse tree

    # if type(tree) == str:
    #     prefixLen = 0
    #     for prefixLen in range(min(len(tree), len(key))):
    #         if tree[prefixLen] != key[prefixLen]:
    #             break

    #     # split tree to two branches
    #     branch = tree[:prefixLen]
    #     a = tree[prefixLen:]
    #     b = key[prefixLen:]

    #     tree = {branch:[a,b]}

    #     print(prefixLen, branch, a, b)

    currentTree = tree
    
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
    
    currentTree[key] = ''

for key in keywords[1:]:
    addToTree(key)
    print(currentTree)

# building the tree


# decision tree:
# aaaa:
#  -> ba
#  -> db
#  -> czzzz
