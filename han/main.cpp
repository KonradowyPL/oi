#include <bits/stdc++.h>
#include <iostream>
using namespace std;


long numMoves = 0;
vector<pair<long, long>> moveBuffer;

void moveItem(long start, long end, vector<vector<long>> &stacks, vector<long> &itemMap) {
    if (start == end) {
        throw runtime_error("Invalid move: start == end");
    }

    if (!stacks[end].empty() && stacks[end].back() < stacks[end].front()) {
        throw runtime_error("Invalid move: destination stack order check failed");
    }

    // pop(0) equivalent — remove from front
    long item = stacks[start].front();
    stacks[start].erase(stacks[start].begin());

    // append to end
    stacks[end].push_back(item);

    itemMap[item] = end;
    numMoves++;

    moveBuffer.emplace_back(start + 1, end + 1);
}



void prepare(vector<vector<long>> &stacks, vector<long> &itemMap) {
    long one = itemMap[1];

    // check whether any modifications are necessary
    bool needsChange = false;
    for (long index = 0; index < (long)stacks[one].size(); ++index) {
        if (stacks[one][index] != index + 1) {
            needsChange = true;
            break;
        }
    }
    if (!needsChange) {
        return; // no problems
    }

    // check if it is possible to move 1 to an empty slot
    for (long stackIdx = 0; stackIdx < (long)stacks.size(); ++stackIdx) {
        if (stacks[stackIdx].empty()) {
            moveItem(one, stackIdx, stacks, itemMap);
            return;
        }
    }

    // check if it is possible to merge any two stacks
    vector<vector<long>*> shortest;
    shortest.reserve(stacks.size());
    for (auto &s : stacks) shortest.push_back(&s);

    // sort by stack size
    sort(shortest.begin(), shortest.end(), [](const auto *a, const auto *b) {
        return a->size() < b->size();
    });

    for (auto *stack : shortest) {
        if (stack->empty()) continue;

        for (long secondStackIdx = 0; secondStackIdx < (long)stacks.size(); ++secondStackIdx) {
            auto &secondStack = stacks[secondStackIdx];
            if (secondStack.empty()) continue;

            if (secondStack.back() < (*stack)[0]) {
                // find the index of this stack in stacks
                long stackIndex = -1;
                for (long i = 0; i < (long)stacks.size(); ++i) {
                    if (&stacks[i] == stack) {
                        stackIndex = i;
                        break;
                    }
                }

                // move all items from stack to secondStack
                long len = (long)stack->size();
                for (long i = 0; i < len; ++i) {
                    moveItem(stackIndex, secondStackIdx, stacks, itemMap);
                }

                moveItem(one, stackIndex, stacks, itemMap);
                return;
            }
        }
    }

    cout << -1 << "\n";
    exit(0);
}


int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    long maxNum, numStacks;
    cin >> maxNum >> numStacks;

    // Fixed-size arrays (based on input sizes)
    vector<vector<long>> stacks(numStacks);
    vector<long> itemMap(maxNum + 1);

    for (long index = 0; index < numStacks; ++index) {
        long stackSize;
        cin >> stackSize;

        // Allocate space once, fixed-size
        stacks[index] = vector<long>(stackSize);
        for (long i = 0; i < stackSize; ++i) {
            long item;
            cin >> item;
            stacks[index][i] = item;
            itemMap[item] = index;
        }
    }

    prepare(stacks, itemMap);


    long num = 1;
    long one = itemMap[1];

    // first loop: looping until found incorrect piece
    while (itemMap[num] == one && num < maxNum) {
        num++;
    }

    if (num == maxNum) {
        cout << 0 << '\n';
        return 0;
    }

    // prlong number of moves
    cout << numMoves + maxNum - num + 1 << '\n';
    cout << "got here " << numMoves << " "<< num << " " <<  maxNum << "\n";
    // prlong buffered moves
    for (auto &[start, end] : moveBuffer) {
        cout << start << ' ' << end << '\n';
    }

    // second loop: prlong remaining items
    // (equivalent of sys.stdout.write — use '\n' and flush only once at end)
    ostringstream out;
    for (long i = num; i <= maxNum; ++i) {
        out << itemMap[i] + 1 << ' ' << one + 1 << '\n';
    }
    cout << out.str();

    return 0;
}
