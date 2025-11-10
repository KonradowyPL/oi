#include <iostream>
#include <string>
#include <unordered_map>
#include <memory>
#include <algorithm>
using namespace std;

struct Node {
    unordered_map<string, shared_ptr<Node>> children;
};

shared_ptr<Node> tree = make_shared<Node>();

void addToTree(shared_ptr<Node> currentTree, string key) {
    while (true) {
        bool matched = false;

        for (auto& [treeKey, subTree] : currentTree->children) {
            if (!treeKey.empty() && key[0] == treeKey[0]) {
                size_t prefixLen = 0;
                for (; prefixLen < min(treeKey.size(), key.size()); ++prefixLen) {
                    if (treeKey[prefixLen] != key[prefixLen])
                        break;
                }

                // If full prefix of existing key matches
                if (prefixLen == treeKey.size()) {
                    if (subTree->children.empty())
                        subTree->children[""] = make_shared<Node>();

                    currentTree = subTree;
                    key = key.substr(prefixLen);
                    matched = true;
                    break;
                }
            }
        }

        if (!matched)
            break;
    }

    // Now try to insert or split
    for (auto it = currentTree->children.begin(); it != currentTree->children.end(); ++it) {
        const string& treeKey = it->first;

        if (!treeKey.empty() && key[0] == treeKey[0]) {
            size_t prefixLen = 0;
            for (; prefixLen < min(treeKey.size(), key.size()); ++prefixLen) {
                if (treeKey[prefixLen] != key[prefixLen])
                    break;
            }

            if (prefixLen == treeKey.size()) {
                it->second->children[key.substr(prefixLen)] = make_shared<Node>();
            } else {
                // Copy the existing node and remove safely
                auto subKeys = it->second;
                string oldKey = treeKey;
                string branch = oldKey.substr(0, prefixLen);
                string a = oldKey.substr(prefixLen);
                string b = key.substr(prefixLen);

                currentTree->children.erase(oldKey); // safe erase using key

                auto newBranch = make_shared<Node>();
                newBranch->children[a] = subKeys;
                newBranch->children[b] = make_shared<Node>();

                currentTree->children[branch] = newBranch;
            }
            return;
        }
    }

    // No shared prefix — simple insertion
    currentTree->children[key] = make_shared<Node>();
}

void printTree(const shared_ptr<Node>& node, const string& prefix = "") {
    for (const auto& [k, v] : node->children) {
        cout << prefix << (k.empty() ? "\"\"" : k) << "\n";
        printTree(v, prefix + "  ");
    }
}

int main() {
    addToTree(tree, "apple");
    addToTree(tree, "app");
    addToTree(tree, "bat");
    addToTree(tree, "bar");

    cout << "Tree structure:\n";
    printTree(tree);
    return 0;
}
