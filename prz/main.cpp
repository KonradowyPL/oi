#include <iostream>
#include <string>
#include <unordered_map>
#include <list>
#include <memory>
#include <vector>
#include <algorithm>

using namespace std;

struct Node {
    unordered_map<string, shared_ptr<Node>> children;
    size_t max_suffix_len;
};

shared_ptr<Node> tree = make_shared<Node>();
string buffer;
string lastVisit;

// adds string to tree
inline void addToTree(shared_ptr<Node> currentTree, const string& key) {
    string remaining = key;

    while (true) {
        if (currentTree->max_suffix_len < remaining.size()) {
            currentTree->max_suffix_len = remaining.size();
        } 

        bool matched = false;
        for (auto& [treeKey, child] : currentTree->children) {
            if (!treeKey.empty() && !remaining.empty() && remaining[0] == treeKey[0]) {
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

    if (currentTree->max_suffix_len < remaining.size()) {
        currentTree->max_suffix_len = remaining.size();
    } 

    for (auto it = currentTree->children.begin(); it != currentTree->children.end(); ++it) {
        const string& treeKey = it->first;
        if (!treeKey.empty() && !remaining.empty() && remaining[0] == treeKey[0]) {
            size_t prefixLen = 0;
            for (; prefixLen < min(treeKey.size(), remaining.size()); ++prefixLen)
                if (treeKey[prefixLen] != remaining[prefixLen]) break;

            if (prefixLen == treeKey.size()) {
                // full match, attach remainder
                string suffix = remaining.substr(prefixLen);
                it->second->children[suffix] = make_shared<Node>();

                if (it->second->max_suffix_len < suffix.size()) {
                    it->second->max_suffix_len = suffix.size();
                }
            } else {
                // partial match — split node
                auto oldNode = it->second;
                string branch = treeKey.substr(0, prefixLen);
                string a = treeKey.substr(prefixLen);
                string b = remaining.substr(prefixLen);

                currentTree->children.erase(treeKey);

                auto newNode = make_shared<Node>();
                newNode->children[a] = oldNode;
                newNode->children[b] = make_shared<Node>();

                // Correct max_suffix_len propagation
                size_t oldBranchDepth = oldNode->max_suffix_len + a.size();
                size_t newBranchDepth = b.size();
                newNode->max_suffix_len = max(oldBranchDepth, newBranchDepth);

                currentTree->children[branch] = newNode;
            }
            return;
        }
    }

    // no match
    currentTree->children[remaining] = make_shared<Node>();

    if (currentTree->max_suffix_len < remaining.size()) {
        currentTree->max_suffix_len = remaining.size();
    } 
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
    vector<pair<string, shared_ptr<Node>>> sorted_children(
        node->children.begin(), node->children.end());
    
    // sort by len
    sort(sorted_children.begin(), sorted_children.end(),
         [](const auto& a, const auto& b) {
             size_t scoreA = a.first.size() + a.second->max_suffix_len;
             size_t scoreB = b.first.size() + b.second->max_suffix_len;
             return scoreA < scoreB;
         });

    // traverse tree
    for (const auto& [key, child] : sorted_children) {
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
    
    // build tree
    tree->children[keywords[0]] = make_shared<Node>();
    for (size_t i = 1; i < keywords.size(); ++i) addToTree(tree, keywords[i]);

    // visit
    visitTree("", tree);

    cout << buffer.size() << "\n" << buffer << "\n";
    return 0;
}
