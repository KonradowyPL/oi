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
    int max_suffix_len;
};

shared_ptr<Node> tree = make_shared<Node>();
string buffer;
string lastVisit;

inline void addToTree(shared_ptr<Node> currentTree, const string& key) {
    string remaining = key;

    while (true) {
        // cast sizes to int to match Node::max_suffix_len type
        if (currentTree->max_suffix_len < static_cast<int>(remaining.size())) {
            currentTree->max_suffix_len = static_cast<int>(remaining.size());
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

    if (currentTree->max_suffix_len < static_cast<int>(remaining.size())) {
        currentTree->max_suffix_len = static_cast<int>(remaining.size());
    } 

    for (auto it = currentTree->children.begin(); it != currentTree->children.end(); ++it) {
        // find if there is a key that starts with the samme prefix
        const string& treeKey = it->first;
        if (!treeKey.empty() && !remaining.empty() && remaining[0] == treeKey[0]) {
            size_t prefixLen = 0;
            // check how many letters match
            for (; prefixLen < min(treeKey.size(), remaining.size()); ++prefixLen)
                if (treeKey[prefixLen] != remaining[prefixLen]) break;

            if (prefixLen == treeKey.size()) {
                // insert remainder as child of existing node
                string suffix = remaining.substr(prefixLen);
                it->second->children[suffix] = make_shared<Node>();

                // update that new child's max_suffix_len (it's a leaf -> 0, but keep consistent)
                if (it->second->max_suffix_len < static_cast<int>(suffix.size())) {
                    it->second->max_suffix_len = static_cast<int>(suffix.size());
                }
            } else {
                // partial match -> split node
                auto oldNode = it->second;
                string branch = treeKey.substr(0, prefixLen);
                string a = treeKey.substr(prefixLen);
                string b = remaining.substr(prefixLen);

                // erase the old mapping (erase by key)
                currentTree->children.erase(treeKey);

                auto newNode = make_shared<Node>();
                newNode->children[a] = oldNode;
                newNode->children[b] = make_shared<Node>();

                // newNode must reflect the deepest possible suffix reachable below it.
                // old branch contributes oldNode->max_suffix_len + a.size()
                // new branch contributes b.size()
                int oldBranchDepth = oldNode->max_suffix_len + static_cast<int>(a.size());
                int newBranchDepth = static_cast<int>(b.size());
                newNode->max_suffix_len = std::max(oldBranchDepth, newBranchDepth);

                currentTree->children[branch] = newNode;

                return;
            }
            return;
        }
    }

    currentTree->children[remaining] = make_shared<Node>();

    if (currentTree->max_suffix_len < static_cast<int>(remaining.size())) {
        currentTree->max_suffix_len = static_cast<int>(remaining.size());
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
    // Copy children into a sortable container
    vector<pair<string, shared_ptr<Node>>> sorted_children(
        node->children.begin(), node->children.end());

    // Sort by (key length + max_suffix_len), descending
    sort(sorted_children.begin(), sorted_children.end(),
         [](const auto& a, const auto& b) {
             int scoreA = static_cast<int>(a.first.size()) + a.second->max_suffix_len;
             int scoreB = static_cast<int>(b.first.size()) + b.second->max_suffix_len;
             return scoreA < scoreB; // descending order
         });

    // Traverse in sorted order
    for (const auto& [key, child] : sorted_children) {
        if (child->children.empty()) {
            visitWebpage(prefix + key);
        } else {
            visitTree(prefix + key, child);
        }
    }
}

void printTree(const shared_ptr<Node>& node, const string& prefix = "", bool isLast = true) {
    static const string branch = "│   ";
    static const string tee = "├── ";
    static const string corner = "└── ";

    // Print this node (skip for root if desired)
    if (!prefix.empty()) {
        cout << prefix
             << (isLast ? corner : tee)
             << "(max=" << node->max_suffix_len << ")\n";
    } else {
        cout << "(root, max=" << node->max_suffix_len << ")\n";
    }

    // Collect and sort children by max_suffix_len (descending)
    vector<pair<string, shared_ptr<Node>>> sorted_children(
        node->children.begin(), node->children.end());
    sort(sorted_children.begin(), sorted_children.end(),
         [](const auto& a, const auto& b) {
             return a.second->max_suffix_len > b.second->max_suffix_len;
         });

    // Recurse into children
    for (size_t i = 0; i < sorted_children.size(); ++i) {
        const auto& [key, child] = sorted_children[i];
        bool lastChild = (i == sorted_children.size() - 1);

        cout << prefix
             << (isLast ? "    " : branch)
             << key << " → ";
        printTree(child, prefix + (isLast ? "    " : branch), lastChild);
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
    // sort(keywords.begin(), keywords.end(),
    //      [](const string& a, const string& b) { return a.size() < b.size(); });
    
    // build tree
    tree->children[keywords[0]] = make_shared<Node>();
    for (size_t i = 1; i < keywords.size(); ++i) addToTree(tree, keywords[i]);

    // visit
    visitTree("", tree);

    cout << buffer.size() << "\n" << buffer << "\n";
    return 0;
}
