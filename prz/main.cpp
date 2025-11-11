#include <iostream>
#include <string>
#include <unordered_map>
#include <list>
#include <memory>
#include <vector>
#include <algorithm>

using namespace std;

template<typename K, typename V>
class ordered_map {
private:
    using Pair = pair<const K, V>;
    list<Pair> entries;
    unordered_map<K, typename list<Pair>::iterator> index;

public:
    using iterator = typename list<Pair>::iterator;
    using const_iterator = typename list<Pair>::const_iterator;

    V& operator[](const K& key) {
        auto it = index.find(key);
        if (it != index.end()) return it->second->second;
        entries.emplace_back(key, V{});
        auto itList = prev(entries.end());
        index[key] = itList;
        return itList->second;
    }

    iterator begin() { return entries.begin(); }
    iterator end() { return entries.end(); }
    const_iterator begin() const { return entries.begin(); }
    const_iterator end() const { return entries.end(); }

    size_t erase(const K& key) {
        auto it = index.find(key);
        if (it != index.end()) {
            entries.erase(it->second);
            index.erase(it);
            return 1;
        }
        return 0;
    }

    bool empty() const { return entries.empty(); }
};

struct Node {
    ordered_map<string, shared_ptr<Node>> children;
    int max_suffix_len;
};

shared_ptr<Node> tree = make_shared<Node>();
string buffer;
string lastVisit;

inline void addToTree(shared_ptr<Node> currentTree, const string& key) {
    string remaining = key;

    while (true) {
        if (currentTree->max_suffix_len < remaining.size()) {
            currentTree->max_suffix_len = remaining.size();
        } 

        bool matched = false;
        for (auto& [treeKey, child] : currentTree->children) {
            if (!treeKey.empty() && remaining[0] == treeKey[0]) {
                size_t prefixLen = 0;
                for (; prefixLen < min(treeKey.size(), remaining.size()); ++prefixLen)
                    if (treeKey[prefixLen] != remaining[prefixLen]) break;

                if (prefixLen == treeKey.size()) {
                    // matched entire keyword
                    if (child->children.empty()) child->children[""] = make_shared<Node>();
                    currentTree = child;
                    remaining = remaining.substr(prefixLen);
                    matched = true;
                    break;
                }
            }
        }
        if (!matched) break;
    }

    for (auto it = currentTree->children.begin(); it != currentTree->children.end(); ++it) {
        // find if there is a key that starts with the samme prefix
        const string& treeKey = it->first;
        if (!treeKey.empty() && remaining[0] == treeKey[0]) {
            size_t prefixLen = 0;
            // check how many letters match
            for (; prefixLen < min(treeKey.size(), remaining.size()); ++prefixLen)
                if (treeKey[prefixLen] != remaining[prefixLen]) break;

            if (prefixLen == treeKey.size()) {
                it->second->children[remaining.substr(prefixLen)] = make_shared<Node>();
            } else {
                auto oldNode = it->second;
                string branch = treeKey.substr(0, prefixLen);
                string a = treeKey.substr(prefixLen);
                string b = remaining.substr(prefixLen);

                currentTree->children.erase(treeKey);

                auto newNode = make_shared<Node>();
                newNode->children[a] = oldNode;
                newNode->children[b] = make_shared<Node>();
                currentTree->children[branch] = newNode;
            }
            return;
        }
    }

    currentTree->children[remaining] = make_shared<Node>();
}


inline void visitWebpage(const string& name) {
    size_t prefixLen = 0;
    // how many characters both strings have in common
    while (prefixLen < min(name.size(), lastVisit.size()) && name[prefixLen] == lastVisit[prefixLen])
        ++prefixLen;


    // press tab
    // clear out to prefix
    // type remaining page name
    double tabLen = lastVisit.empty() || prefixLen == 0 ? 1e10
        : 1 + (lastVisit.size() - prefixLen + name.size() - prefixLen);

    if (tabLen <= name.size()) {
        buffer += "T";
        buffer.append(lastVisit.size() - prefixLen, 'B');
        buffer += name.substr(prefixLen);
        buffer += "E";
    } else {
        buffer += name + "E";
    }

    lastVisit = name;
}

void visitTree(const string& prefix, const shared_ptr<Node>& node) {
    for (const auto& [key, child] : node->children) {
        if (child->children.empty()) {
            visitWebpage(prefix + key);
        } else {
            visitTree(prefix + key, child);
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    long n;
    cin >> n;
    cin.ignore();

    vector<string> keywords(n);
    for (long i = 0; i < n; ++i) getline(cin, keywords[i]);

    // sort elements by len
    sort(keywords.begin(), keywords.end(),
         [](const string& a, const string& b) { return a.size() < b.size(); });

    // build tree
    tree->children[keywords[0]] = make_shared<Node>();
    for (size_t i = 1; i < keywords.size(); ++i) addToTree(tree, keywords[i]);

    // visit
    visitTree("", tree);

    cout << buffer.size() << "\n" << buffer << "\n";
    return 0;
}
