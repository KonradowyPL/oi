import sys

from numpy import long

stdin = sys.stdin.read()
data = stdin.split("\n")

keywords = data[1:]

if keywords[-1] == "":
    keywords = keywords[:-1]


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


def lenPass(tree, pre=0) -> int:
    l = 0
    for key in tree:
        if type(tree[key]) == str:
            l = max(l, len(key + tree[key]) + pre)
        else:
            # Recursive, scarry!
            l = max(l, lenPass(tree[key], pre=pre + len(key)))

    tree["__len"] = l
    return l

def visitTree(tree, prefix):
    # TABLEN = last - prefix + new - prefix + 1
    #  aaabbbbb
    # TABLEN = (len - prefix) +  (len - prefix) + 1
    #          ^ next backspace  ^ curr type      ^ press tab

    canUseTab = {}
    
    for key, item in tree.items():
        if key.startswith("__"):
            continue
        if type(item) == str:
            tabLen = ((len(prefix + key + item) - len(prefix)) * 2 + 1) <= len(prefix + key + item)
            canUseTab[key + item] = tabLen
        else:
            canUseTab[key] = visitTree(item, prefix + key)
    
    print(canUseTab)
    
    for key, item in tree.items():
        if key.startswith("__"):
            continue
        if type(item) == str:
            print("Visiting", prefix + key + item)
    
    return all(canUseTab.values())
    

# building the tree
for key in keywords[1:]:
    addToTree(key)

lenPass(tree)
print(tree)

visitTree(tree, "")

lastVisit = ""


print(len(buffer))
print(buffer)


# print(tree)
