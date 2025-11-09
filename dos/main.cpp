#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int size, days;
    cin >> size >> days;
    cin.ignore();  // Ignore newline after the first line

    vector<long> grid(size * size, 0);
    unordered_set<int> forts;

    for (int y = 0; y < size; ++y) {
        string row;
        getline(cin, row);
        for (int x = 0; x < (int)row.size(); ++x) {
            char ch = row[x];
            if (ch == '#') {
                grid[y * size + x] = -1;
            } else if (ch == 'F') {
                forts.insert(y * size + x);
            }
        }
    }


    queue<int> q;
    q.push(0);

    while (!q.empty()) {
        int origIndex = q.front();
        q.pop();

        int distance = grid[origIndex] + 1;
        int div = origIndex / size;
        int mod = origIndex % size;

        // RIGHT
        if (mod != size - 1) {
            int index = origIndex + 1;
            if (grid[index] == 0) {
                grid[index] = distance;
                q.push(index);
            }
        }

        // LEFT
        if (mod != 0) {
            int index = origIndex - 1;
            if (grid[index] == 0) {
                grid[index] = distance;
                q.push(index);
            }
        }

        // DOWN
        if (div != size - 1) {
            int index = origIndex + size;
            if (grid[index] == 0) {
                grid[index] = distance;
                q.push(index);
            }
        }

        // UP
        if (div != 0) {
            int index = origIndex - size;
            if (grid[index] == 0) {
                grid[index] = distance;
                q.push(index);
            }
        }
    }

    grid[0] = 0;
    int maxPossibleDistance = *max_element(grid.begin(), grid.end());
    vector<int> futureForts(days, 0);


    for (int index = 0; index < days; ++index) {
        int y, x;
        cin >> y >> x;
        y -= 1;
        x -= 1;
        futureForts[index] = y * size + x;
    }

    unordered_map<int, int> distances;

    for (int fort : forts) {
        int d = grid[fort];
        distances[d] += 1;
    }

    // maps distance -> (distance + cumulative fort count in reverse order)
    vector<int> diffs(maxPossibleDistance + 1, 0);

    int accumulator = -1;

    // sort keys in descending order
    vector<int> keys;
    keys.reserve(distances.size());
    for (const auto &p : distances) keys.push_back(p.first);
    sort(keys.rbegin(), keys.rend());

    for (int key : keys) {
        int val = distances[key];
        accumulator += val;
        int result = accumulator + key;
        diffs[key] = result;
    }

    // find max value and index
    auto maxIter = max_element(diffs.begin(), diffs.end());
    int maxIndex = distance(diffs.begin(), maxIter);
    int maxVal = *maxIter;


    // main loop
    for (int day = 0; day < days; ++day) {
        cout << max(maxVal, 0) << "\n";

        // next fort
        int fort = futureForts[day];
        int dist = grid[fort];

        if (forts.find(fort) != forts.end()) {
            // removing fort
            forts.erase(fort);
            distances[dist] -= 1;

            // deleting it from lists
            if (distances[dist] == 0) {
                distances.erase(dist);
                diffs[dist] = 0;
            }

            // make all forts behind it 1 closer
            for (int i = 0; i <= dist; ++i)
                diffs[i] -= 1;

            // if index was affected
            if (maxIndex == dist) {
                maxIndex = max_element(diffs.begin(), diffs.end()) - diffs.begin();
                maxVal = max(diffs[maxIndex], 0);
            }

            else if (maxIndex < dist + 1) {
                auto subBegin = diffs.begin() + dist;
                int newMaxIndex = max_element(subBegin, diffs.end()) - diffs.begin();
                int newMaxVal = diffs[newMaxIndex];

                if (newMaxVal > maxVal - 1) {
                    maxIndex = newMaxIndex;
                    maxVal = newMaxVal;
                } else {
                    maxVal -= 1;
                }
            }

            continue;
        }

        // adding fort
        forts.insert(fort);
        if (distances.find(dist) == distances.end()) {
            // first fort of that distance
            distances[dist] = 1;
            diffs[dist] = 0;

            int last = dist - 1;
            vector<int> keys;
            keys.reserve(distances.size());
            for (auto &p : distances) keys.push_back(p.first);
            sort(keys.rbegin(), keys.rend());

            for (int key : keys) {
                if (key > dist)
                    last = diffs[key] - key + dist;
            }

            // add new fort to diffs array
            diffs[dist] = last + 1;

            for (int i = 0; i < dist; ++i)
                diffs[i] += 1;

            // calculate new maximum value
            if (maxIndex < dist + 1) {
                // previous max was inside modified array
                if (last >= maxVal) {
                    // new fort is greater
                    maxIndex = dist;
                    maxVal = last + 1;
                } else {
                    maxVal = diffs[maxIndex];
                }
            } else {
                // previous max was outside modified array
                // find new max inside
                int newMaxIndex = max_element(diffs.begin(), diffs.begin() + dist + 1) - diffs.begin();
                int newMaxVal = diffs[newMaxIndex];

                // if is greater set as new max
                if (newMaxVal > maxVal) {
                    maxIndex = newMaxIndex;
                    maxVal = newMaxVal;
                }
            }
            continue;
        }

        // add fort to forts of the same distance
        distances[dist] += 1;

        // move all forts behind it one tile further
        for (int i = 0; i <= dist; ++i)
            diffs[i] += 1;

        // calculate new maximum value
        if (maxIndex < dist + 1) {
            // was inside modified zone
            maxVal = diffs[maxIndex];
        } else {
            // was outside modified zone
            int newMaxIndex = max_element(diffs.begin(), diffs.begin() + dist + 1) - diffs.begin();
            int newMaxVal = diffs[newMaxIndex];

            // if is greater set as new max
            if (newMaxVal > maxVal) {
                maxIndex = newMaxIndex;
                maxVal = newMaxVal;
            }
        }
    }

    cout << max(maxVal, 0) << "\n";


}