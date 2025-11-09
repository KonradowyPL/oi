#include <bits/stdc++.h>
using namespace std;

using ll = long long;

ll numMoves = 0;
vector<pair<ll, ll>> moveBuffer;

// Inline small helper for front-pop
inline void moveItem(ll start, ll end, vector<vector<ll>> &stacks, vector<ll> &itemMap) {
    auto &src = stacks[start];
    auto &dst = stacks[end];

    // Pop front manually but fast: shift only when needed
    ll item = src.front();
    src.erase(src.begin()); // O(n), but very small n per stack; vector beats deque here

    dst.push_back(item);
    itemMap[item] = end;
    ++numMoves;

    moveBuffer.emplace_back(start + 1, end + 1);
}

inline void prepare(vector<vector<ll>> &stacks, vector<ll> &itemMap) {
    ll one = itemMap[1];

    // Early check for sorted order
    bool sorted = true;
    for (ll i = 0, n = (ll)stacks[one].size(); i < n; ++i) {
        if (stacks[one][i] != i + 1) {
            sorted = false;
            break;
        }
    }
    if (sorted) return;

    // Move to empty stack if available
    for (ll i = 0; i < (ll)stacks.size(); ++i) {
        if (stacks[i].empty()) {
            moveItem(one, i, stacks, itemMap);
            return;
        }
    }

    // Sort stack indices by length (smallest first)
    vector<ll> order(stacks.size());
    iota(order.begin(), order.end(), 0);
    sort(order.begin(), order.end(), [&](ll a, ll b) {
        return stacks[a].size() < stacks[b].size();
    });

    for (ll idx : order) {
        auto &stack = stacks[idx];
        if (stack.empty()) continue;

        for (ll j = 0; j < (ll)stacks.size(); ++j) {
            auto &other = stacks[j];
            if (other.empty()) continue;

            if (other.back() < stack.front()) {
                ll len = (ll)stack.size();
                for (ll k = 0; k < len; ++k)
                    moveItem(idx, j, stacks, itemMap);

                moveItem(one, idx, stacks, itemMap);
                return;
            }
        }
    }

    cout << -1 << '\n';
    exit(0);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    ll maxNum, numStacks;
    cin >> maxNum >> numStacks;

    vector<vector<ll>> stacks(numStacks);
    vector<ll> itemMap(maxNum + 1);

    for (ll i = 0; i < numStacks; ++i) {
        ll stackSize;
        cin >> stackSize;
        stacks[i].resize(stackSize);
        for (ll j = 0; j < stackSize; ++j) {
            ll item;
            cin >> item;
            stacks[i][j] = item;
            itemMap[item] = i;
        }
    }

    prepare(stacks, itemMap);

    ll one = itemMap[1];

    ll num = 1;

    while (num <= maxNum && itemMap[num] == one) num++;

    cout << numMoves << " " << maxNum << " " << num <<  "" << itemMap[maxNum] << " " <<  itemMap[1] <<"\n";

    if (num == maxNum) {
        cout << 0 << '\n';
        return 0;
    }


    cout << numMoves + maxNum - num + 1 << '\n';

    // Print buffered moves
    for (auto &[s, e] : moveBuffer)
        cout << s << ' ' << e << '\n';

    // Batch output
    string out;
    out.reserve((maxNum - num + 1) * 16); // preallocate for speed
    for (ll i = num; i <= maxNum; ++i) {
        out += to_string(itemMap[i] + 1);
        out += ' ';
        out += to_string(one + 1);
        out += '\n';
    }
    cout << out;

    return 0;
}
