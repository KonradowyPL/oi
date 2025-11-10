#include <iostream>
#include <string>
#include <vector>
#include <algorithm>

// Insertion-ordered map implementation
template<typename K, typename V>
class OrderedMap {
private:
    std::vector<std::pair<K, V>> items;

public:
    bool contains(const K& key) const {
        return std::any_of(items.begin(), items.end(),
                           [&](const auto& p) { return p.first == key; });
    }

    V& operator[](const K& key) {
        for (auto& [k, v] : items)
            if (k == key)
                return v;
        items.push_back({key, V{}});
        return items.back().second;
    }

    void erase(const K& key) {
        items.erase(std::remove_if(items.begin(), items.end(),
                                   [&](const auto& p) { return p.first == key; }),
                    items.end());
    }

    auto begin() { return items.begin(); }
    auto end() { return items.end(); }
    auto begin() const { return items.begin(); }
    auto end() const { return items.end(); }

    bool empty() const { return items.empty(); }
};

// Tree node
struct Node {
    OrderedMap<std::string, Node> children;
};

// Add key to prefix tree
void addToTree(Node& root, std::string key) {
    if (key.empty()) return; // prevent empty string errors

    Node* current = &root;
    bool running = true;

    // Step 1: traverse and merge existing prefixes
    while (running) {
        bool found = false;

        for (auto& [treeKey, node] : current->children) {
            if (treeKey.empty() || key.empty())
                continue;

            if (key[0] == treeKey[0]) {
                size_t prefixLen = 0;
                while (prefixLen < std::min(treeKey.size(), key.size()) &&
                       treeKey[prefixLen] == key[prefixLen]) {
                    prefixLen++;
                }

                if (prefixLen == treeKey.size()) {
                    // matched full treeKey, go deeper
                    current = &node;
                    if (prefixLen < key.size())
                        key = key.substr(prefixLen);
                    else
                        key.clear();
                    found = true;
                    break;
                }
            }
        }

        if (!found) break;
    }

    // Step 2: insert new branch
    for (auto it = current->children.begin(); it != current->children.end(); ++it) {
        const std::string& treeKey = it->first;
        if (treeKey.empty() || key.empty())
            continue;

        if (key[0] == treeKey[0]) {
            size_t prefixLen = 0;
            while (prefixLen < std::min(treeKey.size(), key.size()) &&
                   treeKey[prefixLen] == key[prefixLen]) {
                prefixLen++;
            }

            if (prefixLen == treeKey.size()) {
                std::string suffix = (prefixLen < key.size()) ? key.substr(prefixLen) : "";
                if (!suffix.empty())
                    it->second.children[suffix] = Node{};
            } else {
                // Split branch
                Node oldSubTree = it->second;
                current->children.erase(treeKey);

                std::string branch = treeKey.substr(0, prefixLen);
                std::string a = (prefixLen < treeKey.size()) ? treeKey.substr(prefixLen) : "";
                std::string b = (prefixLen < key.size()) ? key.substr(prefixLen) : "";

                Node newNode;
                if (!a.empty()) newNode.children[a] = oldSubTree;
                if (!b.empty()) newNode.children[b] = Node{};

                current->children[branch] = newNode;
            }
            return;
        }
    }

    current->children[key] = Node{};
}

// Pretty print tree (recursive)
void printTree(const Node& node, int depth = 0) {
    for (const auto& [k, child] : node.children) {
        std::cout << std::string(depth * 2, ' ') << "- " << k << '\n';
        printTree(child, depth + 1);
    }
}

int main() {
    Node root;

    addToTree(root, "apple");
    addToTree(root, "app");
    addToTree(root, "apply");
    addToTree(root, "banana");
    addToTree(root, "band");
    addToTree(root, "bat");

    printTree(root);
    return 0;
}
