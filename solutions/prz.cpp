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
        // update max_suffix_len
        currentTree->max_suffix_len = max(currentTree->max_suffix_len, remaining.size());
    
        bool matched = false;
        
        // loop over all keys recursively
        for (auto& [treeKey, child] : currentTree->children) {
            if (treeKey.empty() || remaining.empty() || remaining[0] != treeKey[0])
                continue;
    
            // common prefix
            size_t prefixLen = mismatch(
                treeKey.begin(), treeKey.end(),
                remaining.begin(), remaining.end()
            ).first - treeKey.begin();
    
            if (prefixLen == treeKey.size()) {
                // entire key matched
                if (child->children.empty()) child->children[""] = make_shared<Node>();
    
                // move deeper
                currentTree = child;
                remaining.erase(0, prefixLen);
                matched = true;
                break;
            }
        }
    
        if (!matched) break;
    }
    

    currentTree->max_suffix_len = max(currentTree->max_suffix_len, remaining.size());

    // loop over all keys
    for (auto it = currentTree->children.begin(); it != currentTree->children.end(); it++) {
        const string& treeKey = it->first;
        if (treeKey.empty() || remaining.empty() || remaining[0] != treeKey[0])
            continue;
    
        // common prefix
        size_t prefixLen = mismatch(
            treeKey.begin(), treeKey.end(),
            remaining.begin(), remaining.end()
        ).first - treeKey.begin();
    
        auto& child = it->second;
    
        if (prefixLen == treeKey.size()) {
            // full match: attach remainder
            string suffix = remaining.substr(prefixLen);
            child->children[suffix] = make_shared<Node>();
            child->max_suffix_len = max(child->max_suffix_len, suffix.size());
        } else {
            // partial match: split existing node
            auto oldNode = move(child);
            string branch = treeKey.substr(0, prefixLen);
            string a = treeKey.substr(prefixLen);
            string b = remaining.substr(prefixLen);
    
            auto newNode = make_shared<Node>();
            newNode->children[a] = move(oldNode);
            newNode->children[b] = make_shared<Node>();
    
            newNode->max_suffix_len = max(newNode->children[a]->max_suffix_len + a.size(), b.size());
    
            currentTree->children.erase(it);
            currentTree->children[branch] = move(newNode);
        }
    
        return; // match found
    }

    // no match
    currentTree->children[remaining] = make_shared<Node>();
    currentTree->max_suffix_len = max(currentTree->max_suffix_len, remaining.size());
}




inline void visitWebpage(const string& name) {
    // common prefix
    size_t prefixLen = mismatch(
        name.begin(), name.end(),
        lastVisit.begin(), lastVisit.end()
    ).first - name.begin();

    // press tab
    // clear out to prefix
    // type remaining page name
    if (!lastVisit.empty() && prefixLen && lastVisit.size() < prefixLen * 2) {
        buffer += "T";
        buffer.append(lastVisit.size() - prefixLen, 'B');
        buffer += name.substr(prefixLen);
    } else {
        buffer += name;
    }
    
    buffer += "E";
    lastVisit = name;
}

void visitTree(const string& prefix, const shared_ptr<Node>& node) {
    vector<pair<string, shared_ptr<Node>>> sortedChildren(
        node->children.begin(), node->children.end());
    
    // sort by len
    sort(sortedChildren.begin(), sortedChildren.end(),
    [](const auto& a, const auto& b) {
        return (a.first.size() + a.second->max_suffix_len) <
               (b.first.size() + b.second->max_suffix_len);
    });

    // traverse tree
    for (const auto& [key, child] : sortedChildren) {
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

    long lines;
    cin >> lines;
    cin.ignore();

    vector<string> keywords(lines);
    for (long i = 0; i < lines; i++) getline(cin, keywords[i]);
    
    // build tree
    tree->children[keywords[0]] = make_shared<Node>();
    for (size_t i = 1; i < keywords.size(); i++) addToTree(tree, keywords[i]);

    // visit
    visitTree("", tree);

    cout << buffer.size() << "\n" << buffer << "\n";
    return 0;
}
