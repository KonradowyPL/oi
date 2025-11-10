#include <iostream>
#include <string>
#include <unordered_map>
#include <memory>
#include <algorithm>
#include <iostream>
#include <unordered_map>
#include <list>
#include <utility>
#include <string>
#include <iostream>
#include <unordered_map>
#include <list>
#include <utility>
#include <memory>
#include <string>
using namespace std;


template<typename K, typename V>
class OrderedUnorderedMap {
private:
    using Pair = std::pair<const K, V>;
    std::list<Pair> entries;
    std::unordered_map<K, typename std::list<Pair>::iterator> index;

public:
    // Typedefs for iterator compatibility
    using iterator = typename std::list<Pair>::iterator;
    using const_iterator = typename std::list<Pair>::const_iterator;

    OrderedUnorderedMap() = default;

    // Access or insert element
    V& operator[](const K& key) {
        auto it = index.find(key);
        if (it != index.end()) {
            return it->second->second;
        }
        entries.emplace_back(key, V{});
        auto listIt = std::prev(entries.end());
        index[key] = listIt;
        return listIt->second;
    }

    // Insert element if not exists
    std::pair<iterator, bool> insert(const Pair& p) {
        auto it = index.find(p.first);
        if (it != index.end()) {
            return {it->second, false};
        }
        entries.push_back(p);
        auto listIt = std::prev(entries.end());
        index[p.first] = listIt;
        return {listIt, true};
    }

    // Find element
    iterator find(const K& key) {
        auto it = index.find(key);
        return it != index.end() ? it->second : entries.end();
    }

    const_iterator find(const K& key) const {
        auto it = index.find(key);
        return it != index.end() ? it->second : entries.end();
    }

    // Erase by key
    size_t erase(const K& key) {
        auto it = index.find(key);
        if (it != index.end()) {
            entries.erase(it->second);
            index.erase(it);
            return 1;
        }
        return 0;
    }

    // Iterators
    iterator begin() { return entries.begin(); }
    iterator end() { return entries.end(); }
    const_iterator begin() const { return entries.begin(); }
    const_iterator end() const { return entries.end(); }
    const_iterator cbegin() const { return entries.cbegin(); }
    const_iterator cend() const { return entries.cend(); }

    // Size
    size_t size() const { return entries.size(); }
    bool empty() const { return entries.empty(); }

    // Clear
    void clear() {
        entries.clear();
        index.clear();
    }

    // Check if key exists
    bool contains(const K& key) const {
        return index.find(key) != index.end();
    }
};

struct Node {
    OrderedUnorderedMap<string, shared_ptr<Node>> children;
};

// globals
shared_ptr<Node> tree = make_shared<Node>();
long long keyPresses;
std::string buffer;
std::string lastVisit;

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

void visitWebpage(const string& name) {
    // compute length of common prefix
    size_t prefixLen = 0;
    for (; prefixLen < min(name.size(), lastVisit.size()); ++prefixLen) {
        if (name[prefixLen] != lastVisit[prefixLen]) {
            break;
        }
    }

    // compute tabLen
    double tabLen = 1 + static_cast<double>(lastVisit.size() - prefixLen + name.size() - prefixLen);

    if (lastVisit.empty() || prefixLen == 0) {
        tabLen = 1e10; // like Python's 10e10
    }

    long long keys = static_cast<long long>(min(tabLen, static_cast<double>(name.size()))) + 1;
    keyPresses += keys;

    // Build buffer
    if (tabLen <= static_cast<double>(name.size())) {
        buffer += "T";
        buffer.append(lastVisit.size() - prefixLen, 'B'); // "B" * (...)
        buffer += name.substr(prefixLen);
        buffer += "E";
    } else {
        buffer += name + "E";
    }

    // Update lastVisit
    lastVisit = name;
}

void visitTree(const string& prefix, const shared_ptr<Node>& currentTree) {
    for (const auto& [key, item] : currentTree->children) {
        // Empty string means this is a terminal node ("": "")
        if (item->children.empty()) {
            visitWebpage(prefix + key);
            continue;
        }

        // Recursively visit subtrees
        visitTree(prefix + key, item);
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    
    vector<string> keywords;
    keywords.reserve(n);

    string key;
    getline(cin, key); // consume leftover newline after the integer

    for (int i = 0; i < n; ++i) {
        if (!getline(cin, key)) break;
        if (!key.empty())
            keywords.push_back(key);
    }

    // Sort by length
    sort(keywords.begin(), keywords.end(),
         [](const string& a, const string& b) { return a.size() < b.size(); });

    // Initialize tree with first keyword
    tree->children[keywords[0]] = make_shared<Node>();

    // Build the tree
    for (size_t i = 1; i < keywords.size(); ++i) {
        addToTree(tree, keywords[i]);
    }

    // Output structure (for debug)
    // cout << "Tree structure:\n";
    // printTree(tree);

    visitTree("", tree);

    cout << buffer.size() << "\n" << buffer << "\n";

    return 0;
}
