#include <algorithm>
#include <cassert>
#include <cmath>
#include <iostream>
#include <optional>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <unordered_map>
#include <vector>

using namespace std;

// Globals
unordered_map<int, pair<int,int>> tileMap;
vector<pair<pair<int,int>, pair<int,int>>> moveBuffer;
int negIndex = -1;
int s = 0;

vector<vector<int>> grid;
vector<vector<int>> endGrid;

// findTileNonGrid
pair<int,int> inline findTileNonGrid(const vector<vector<int>>& nonGrid, int tile, bool err = true) {
    int n = static_cast<int>(nonGrid.size());
    for (int y = 0; y < n; ++y) {
        const auto& row = nonGrid[y];
        for (int x = 0; x < static_cast<int>(row.size()); ++x) {
            if (row[x] == tile) {
                return {y, x};
            }
        }
    }
    if (err) {
        throw runtime_error("Tile not found");
    }
    return {-1, -1}; // null-equivalent
}


// findBlank
pair<int,int> inline findBlank(bool err = true) {
    return findTileNonGrid(grid, 0, err);
}


// findTile
pair<int,int> inline findTile(int tile) {
    if (tile == 0) {
        return findBlank();
    }
    // intentionally using operator[] like original code
    return tileMap[tile];
}


// sign
int inline sign(int n) {
    return (n > 0) ? 1 : -1;
}

// flatten(grid)
std::vector<int> flatten(const std::vector<std::vector<int>>& grid) {
    std::vector<int> out;
    if (grid.empty()) return out;
    out.reserve(grid.size() * grid[0].size());
    for (const auto& row : grid)
        for (int x : row)
            out.push_back(x);
    return out;
}

// Fenwick / BIT for O(n log n) inversion counting (ignores zeros)
struct Fenwick {
    int n;
    std::vector<int> bit;
    Fenwick(int n_) : n(n_), bit(n_ + 1, 0) {}
    void add(int i, int delta) {
        for (; i <= n; i += i & -i) bit[i] += delta;
    }
    int sum(int i) const {
        int r = 0;
        for (; i > 0; i -= i & -i) r += bit[i];
        return r;
    }
};

int inversionCount(const std::vector<int>& arr) {
    // count inversions ignoring 0 (blank)
    std::vector<int> nums;
    nums.reserve(arr.size());
    for (int x : arr)
        if (x != 0)
            nums.push_back(x);

    if (nums.empty()) return 0;

    // coordinate compression
    std::vector<int> vals = nums;
    std::sort(vals.begin(), vals.end());
    vals.erase(std::unique(vals.begin(), vals.end()), vals.end());

    Fenwick bit(static_cast<int>(vals.size()));
    int inv = 0;
    // count how many values > current we've already seen
    for (int i = static_cast<int>(nums.size()) - 1; i >= 0; --i) {
        int v = nums[i];
        int idx = static_cast<int>(lower_bound(vals.begin(), vals.end(), v) - vals.begin()) + 1;
        inv += bit.sum(idx - 1);
        bit.add(idx, 1);
    }
    // We constructed inv as count of smaller elements to the right; the usual inversion
    // count is number of elements to right smaller than current. The above returns that.
    return inv;
}


void doMove(
    pair<int,int> start,
    pair<int,int> end,
    bool allowDiagonals = false,
    vector<vector<int>>* _gridPtr = nullptr
) {
    // Use global grid if no override
    vector<vector<int>>& _grid = (_gridPtr == nullptr) ? grid : *_gridPtr;

    int sy = start.first;
    int sx = start.second;
    int ey = end.first;
    int ex = end.second;

    // Assertions ported as runtime errors
    if (_grid[ey][ex] != 0)
        throw runtime_error("Attempt to move to a non-empty tile");

    if (!(abs(sy - ey) == 1 || abs(sx - ex) == 1))
        throw runtime_error("Illegal move");

    int dist = abs(sy - ey) + abs(sx - ex);

    if (!(dist == 1 || (allowDiagonals && dist == 2)))
        throw runtime_error("Illegal diagonal move");

    if (!(sy >= 0 && sy < s && sx >= 0 && sx < s))
        throw runtime_error("Illegal start pos");

    if (!(ey >= 0 && ey < s && ex >= 0 && ex < s))
        throw runtime_error("Illegal end pos");

    // Perform move
    _grid[ey][ex] = _grid[sy][sx];
    _grid[sy][sx] = 0;

    // Update tile map
    tileMap[_grid[ey][ex]] = {ey, ex};

    // Only record move when affecting global grid
    if (_grid[ey][ex] > 0 && (&_grid == &grid))
        moveBuffer.push_back({start, end});
}


void moveBlank(
    vector<vector<int>>& grid,
    pair<int,int> start,
    pair<int,int> end,
    bool yFirst = false,
    bool skip = true,
    vector<vector<int>>* _gridPtr = nullptr
) {
    // Default grid reference
    vector<vector<int>>& _grid = (_gridPtr == nullptr) ? grid : *_gridPtr;

    int startY = start.first;
    int startX = start.second;
    int endY   = end.first;
    int endX   = end.second;

    // Must start on blank tile
    if (grid[startY][startX] != 0) {
        throw runtime_error("Start position must contain the blank (0).");
    }

    // Skip if blank is already at destination
    if (grid[endY][endX] == 0 && skip) {
        return;
    }

    int dx = sign(endX - startX);
    int dy = sign(endY - startY);

    // moveX: slide horizontally
    auto moveX = [&](int y) {
        for (int x = startX; x != endX; x += dx) {
            doMove({y, x + dx}, {y, x}, false, &_grid);
        }
    };

    // moveY: slide vertically
    auto moveY = [&](int x) {
        for (int y = startY; y != endY; y += dy) {
            doMove({y + dy, x}, {y, x}, false, &_grid);
        }
    };

    if (yFirst) {
        moveY(startX);
        moveX(endY);
    } else {
        moveX(startY);
        moveY(endX);
    }
}


void movePiece(
    pair<int,int> start,
    pair<int,int> end,
    pair<int,int> blank,
    bool forceRouter = false
) {
    if (start == end)
        return;

    int startY = start.first;
    int startX = start.second;
    int endY   = end.first;
    int endX   = end.second;
    int blankY = blank.first;
    int blankX = blank.second;

    // blank must actually be blank
    if (grid[blankY][blankX] != 0)
        throw runtime_error("Blank position must contain 0.");

    // if piece is blank and routing not forced, move blank itself
    if (grid[startY][startX] == 0 && !forceRouter) {
        moveBlank(grid, start, end);
        return;
    }

    pair<int,int> piece = start;

    bool doX = (startX != endX);
    int directionX = sign(endX - startX);

    //  X MOVEMENT
    if (doX) {
        pair<int,int> blankGoal = { startY, startX + directionX };

        // Edge case: blank shares same row as piece
        if (blankY == startY) {
            int preGoalRow = (blankY == s - 1) ? blankY - 1 : blankY + 1;
            pair<int,int> preGoal = { preGoalRow, blankX };
            moveBlank(grid, blank, preGoal);
            blank = preGoal;
            blankY = blank.first;
            blankX = blank.second;
        }

        // Move blank in front of the piece
        moveBlank(grid, blank, blankGoal);
        doMove(start, blankGoal);

        // Update piece/blank positions
        piece = blankGoal;
        blank = start;
        blankY = blank.first;
        blankX = blank.second;

        int sideY = piece.first - ((piece.first == s - 1) ? 1 : -1);

        // Sweep across X
        for (int x = piece.second; x != endX; x += directionX) {

            // collapse tunnel
            doMove({ sideY, x - directionX }, { piece.first, x - directionX });

            // reshuffle steps
            doMove({ sideY, x }, { sideY, x - directionX });
            doMove({ sideY, x + directionX }, { sideY, x });
            doMove({ piece.first, x + directionX }, { sideY, x + directionX });

            // move piece into next column
            doMove({ piece.first, x }, { piece.first, x + directionX });
        }

        piece = { startY, endX };
        blank = { startY, endX - directionX };
    }

    //  Y MOVEMENT
    int pieceY = piece.first;
    int pieceX = piece.second;

    if (pieceY != endY) {
        int sideX = pieceX - ((pieceX == s - 1) ? 1 : -1);
        int directionY = sign(endY - pieceY);

        // If X routing did NOT occur, prep blank horizontally
        if (!doX) {
            int stepX;
            if (blankX != pieceX)
                stepX = pieceX + sign(blankX - pieceX);
            else
                stepX = sideX;

            pair<int,int> blankGoal = { pieceY, stepX };
            moveBlank(grid, blank, blankGoal);
            blank = blankGoal;
            blankY = blank.first;
            blankX = blank.second;
        }

        // Move blank in front of piece vertically
        pair<int,int> blankGoal = { pieceY + directionY, pieceX };
        moveBlank(grid, blank, blankGoal, true);
        blank = blankGoal;

        // Move piece into blank
        doMove(piece, blank);
        std::swap(piece, blank);

        // Vertical sweep
        for (int y = piece.first; y != endY; y += directionY) {

            // collapse
            doMove({ y - directionY, sideX }, { y - directionY, piece.second });

            // reshuffle
            doMove({ y, sideX }, { y - directionY, sideX });
            doMove({ y + directionY, sideX }, { y, sideX });
            doMove({ y + directionY, piece.second }, { y + directionY, sideX });

            // move piece into next row
            doMove({ y, piece.second }, { y + directionY, piece.second });
        }
    }
}



void solveRow(int y) {
    auto ensureBlankNotOnRow = [&](int row) -> pair<int,int> {
        auto p = findBlank();
        if (p.first == row) {
            doMove({p.first + 1, p.second}, p);
            return {p.first + 1, p.second};
        }
        return p;
    };

    auto freezeTileAt = [&](int fy, int fx) {
        // direct manipulation of globals
        pair<int,int> pos = {fy, fx};
        endGrid[fy][fx] = negIndex;
        grid[fy][fx] = negIndex;
        tileMap[negIndex] = pos;
        negIndex -= 1;
    };

    // process all columns except last two
    for (int x = 0; x < s - 2; x++) {

        // already correct
        if (grid[y][x] == endGrid[y][x]) {
            if (endGrid[y][x] == 0) {
                freezeTileAt(y, x);
            }
            continue;
        }

        // must be emptied
        if (endGrid[y][x] == 0) {

            // empty tile below if not blank
            if (grid[y + 1][x] != 0) {
                moveBlank(grid, findBlank(), {y + 1, x}, true);
            }

            doMove({y, x}, {y + 1, x});
            freezeTileAt(y, x);
            continue;
        }

        // not empty, place correct tile
        auto p = ensureBlankNotOnRow(y);
        auto t = findTile(endGrid[y][x]);

        // edge case: tile is directly below
        if (t.first == y + 1) {
            movePiece(t, {y + 2, x}, p);
            t = {y + 2, x};
        }

        p = ensureBlankNotOnRow(y);

        // route tile into correct position
        movePiece(t, {y, x}, p);

        // edge case: blank directly to right after placement
        if (grid[y][x + 1] == 0) {
            doMove({y + 1, x + 1}, {y, x + 1});
        }
    }

    // freeze last two tiles if they are blank targets
    if (endGrid[y][s - 2] == 0) {
        auto pos = findBlank();
        endGrid[y][s - 2] = negIndex;
        grid[pos.first][pos.second] = negIndex;
        tileMap[negIndex] = pos;
        negIndex -= 1;
    }

    if (endGrid[y][s - 1] == 0) {
        auto pos = findBlank();
        endGrid[y][s - 1] = negIndex;
        grid[pos.first][pos.second] = negIndex;
        tileMap[negIndex] = pos;
        negIndex -= 1;
    }

    // already correct → done
    if (grid[y][s - 2] == endGrid[y][s - 2] &&
        grid[y][s - 1] == endGrid[y][s - 1]) {
        return;
    }

    // solve last two tiles of the row

    // Step 0: move remaining pieces to safe location
    {
        auto p = ensureBlankNotOnRow(y);
        movePiece(findTile(endGrid[y][s - 2]), {y + 2, s - 1}, p);
    }

    {
        auto p = ensureBlankNotOnRow(y);
        movePiece(findTile(endGrid[y][s - 1]), {y + 2, s - 1}, p);
    }

    // Step 1: move each piece into final spot (force routing)
    {
        auto p = ensureBlankNotOnRow(y);
        movePiece(findTile(endGrid[y][s - 2]), {y, s - 1}, p, true);
    }

    {
        auto p = ensureBlankNotOnRow(y);
        movePiece(findTile(endGrid[y][s - 1]), {y, s - 1}, p, true);
    }
}



// solves fainal two rows
void solveLastRows() {

    int last = s - 1;
    int second = s - 2;

    auto freezeIfBlank = [&](int row, int col) {
        // if the target tile is blank, "freeze" it by assigning a negative index
        if (endGrid[row][col] == 0) {
            auto pos = findBlank();
            endGrid[row][col] = negIndex;
            grid[pos.first][pos.second] = negIndex;
            tileMap[negIndex] = pos;
            negIndex -= 1;
        }
    };

    auto bothCorrect = [&](int col) -> bool {
        return (
            grid[last][col] == endGrid[last][col] &&
            grid[second][col] == endGrid[second][col]
        );
    };

    // solve columns left to right, except last two
    for (int x = 0; x < s - 2; x++) {

        // freeze blanks if needed
        freezeIfBlank(last, x);
        freezeIfBlank(second, x);

        // already correct
        if (bothCorrect(x))
            continue;

        // step 0: move both target tiles to a safe area
        movePiece(findTile(endGrid[second][x]), {last, x + 2}, findBlank());
        movePiece(findTile(endGrid[last][x]),   {last, x + 2}, findBlank());

        // step 1: place the bottom (second row) tile
        movePiece(
            findTile(endGrid[second][x]),
            {last, x},
            findBlank(),
            true   // forceRouter=True
        );

        // edge case: blank is above
        if (grid[second][x] == 0) {
            doMove({second, x + 1}, {second, x});
        }

        // step 2: place the top (last row) tile
        movePiece(
            findTile(endGrid[last][x]),
            {last, x + 1},
            findBlank(),
            true
        );

        movePiece(
            findTile(endGrid[last][x]),
            {last, x},
            findBlank(),
            true
        );
    }
}


void smallSolver(bool allowDiagonals, bool secondBlank) {

    // solve final 2x2 grid

    // case: at least two empty cells
    // all positions are easily reachable
    if (secondBlank) {

        for (int _ = 0; _ < 2; _++) {  // repeat twice to put all tiles
            for (int y = s - 2; y < s; y++) {
                for (int x = s - 2; x < s; x++) {

                    int current = grid[y][x];
                    if (current == 0 || current == endGrid[y][x])
                        continue;

                    auto target = findTileNonGrid(endGrid, current);
                    int dy = y - target.first;
                    int dx = x - target.second;
                    int relDy = std::abs(dy);
                    int relDx = std::abs(dx);

                    assert(relDy < 2 && relDx < 2 && "Unsolvable configuration");

                    // diagonal adjustment if needed
                    if (relDy == 1 && relDx == 1) {

                        pair<int,int> a = { y, target.second };
                        pair<int,int> b = { target.first, x };

                        if (grid[a.first][a.second] == 0) {
                            doMove({y, x}, a, allowDiagonals);
                            y = a.first; x = a.second;
                        }
                        else if (grid[b.first][b.second] == 0) {
                            doMove({y, x}, b, allowDiagonals);
                            y = b.first; x = b.second;
                        }
                        else {
                            throw std::runtime_error("Tile blocked; impossible state");
                        }

                        dy = y - target.first;
                        dx = x - target.second;
                        relDy = std::abs(dy);
                        relDx = std::abs(dx);
                    }

                    // move target out of the way if occupied
                    if (grid[target.first][target.second] != 0) {

                        int u;
                        pair<int,int> pos;

                        if (y == target.first) {
                            u = (y == s - 1) ? (s - 2) : (s - 1);
                            pos = { u, target.second };
                        } else {
                            u = (x == s - 1) ? (s - 2) : (s - 1);
                            pos = { target.first, u };
                        }

                        doMove(target, pos);
                    }

                    // move tile into its final position
                    doMove({y, x}, target, allowDiagonals);
                }
            }
        }
    }

    // case: one empty cell, diagonals allowed
    else if (allowDiagonals) {

        for (int y = s - 2; y < s; y++) {
            for (int x = s - 2; x < s; x++) {

                int current = grid[y][x];
                if (current == 0 || current == endGrid[y][x])
                    continue;

                auto target = findTileNonGrid(endGrid, current);

                if (grid[target.first][target.second] == 0) {
                    doMove({y, x}, target, true);
                    continue;
                }

                auto blank = findBlank();
                doMove(target, blank, true);
                doMove({y, x}, target, true);
            }
        }
    }

    // case: rotate without diagonals (possibly unsolvable)
    else {

        auto blank = findBlank();
        pair<int,int> rel = { s - 1 - blank.first, s - 1 - blank.second };

        std::vector<pair<int,int>> sequence = {
            {0,0}, {1,0}, {1,1}, {0,1}
        };

        int i = -1;
        for (int k = 0; k < 4; k++) {
            if (sequence[k] == rel) { i = k; break; }
        }

        for (int k = 2; k < 4 * 5; k++) {
            pair<int,int> pos = sequence[(i + k) % 4];
            pair<int,int> gridPos = { pos.first + s - 2, pos.second + s - 2 };

            if (gridPos == blank)
                continue;  // should be unreachable

            doMove(gridPos, blank);
            blank = gridPos;

            // check if all four tiles are in their final positions
            if (
                grid[s - 1][s - 1] == endGrid[s - 1][s - 1] &&
                grid[s - 2][s - 1] == endGrid[s - 2][s - 1] &&
                grid[s - 1][s - 2] == endGrid[s - 1][s - 2] &&
                grid[s - 2][s - 2] == endGrid[s - 2][s - 2]
            ) {
                return;
            }
        }
    }
}



vector<pair<pair<int,int>, pair<int,int>>> solve(
    const vector<vector<int>>& start,
    const vector<vector<int>>& _end,
    bool allowDiagonals
) {
    // init
    endGrid = _end;
    vector<vector<int>> origEnd = _end;
    grid = start;
    s = static_cast<int>(start.size());

    // presolve
    // find two blanks and move them to the bottom-right edge
    pair<int,int> firstBlank = findTileNonGrid(endGrid, 0);

    moveBlank(endGrid, firstBlank, {s - 1, s - 1}, false, false, &endGrid);
    endGrid[s - 1][s - 1] = -1;

    pair<int,int> secondBlank = findTileNonGrid(endGrid, 0, false);
    if (secondBlank.first != -1) {
        moveBlank(endGrid, secondBlank, {s - 2, s - 1}, false, false, &endGrid);
    }

    pair<int,int> firstBlankPos = findTileNonGrid(endGrid, -1);
    endGrid[firstBlankPos.first][firstBlankPos.second] = 0;

    // map tile -> pos
    tileMap.clear();
    tileMap.reserve(s * s * 2);
    for (int y = 0; y < s; y++) {
        for (int x = 0; x < s; x++) {
            tileMap[grid[y][x]] = {y, x};
        }
    }

    // solve rows except last two
    for (int y = 0; y < s - 2; y++) {
        solveRow(y);
    }

    // solve last two rows
    solveLastRows();

    // solve final 2x2 square
    smallSolver(allowDiagonals, secondBlank.first != -1);

    // integrity check
    assert(grid == endGrid);

    // revert presolve moves
    if (secondBlank.first != -1) {
        moveBlank(grid, {s - 2, s - 1}, secondBlank, true, false);
    }
    moveBlank(grid, {s - 1, s - 1}, firstBlank, true, false);

    // zero out negative tiles
    for (auto& row : grid) {
        for (auto& cell : row) {
            if (cell <= 0) cell = 0;
        }
    }

    // integrity check v2
    assert(grid == origEnd);

    return moveBuffer;
}

auto readInput(int size)
{
    int half = static_cast<int>(std::ceil(size / 2.0));

    vector<vector<int>> minGrid(half, vector<int>(half, 0));
    vector<vector<int>> minEndGrid(half, vector<int>(half, 0));

    vector<tuple<int,int,int>> preMoveBfr;
    vector<tuple<int,int,int>> subMoveBfr;
    vector<tuple<int,int,int>> tempBfr;      // temporary buffer for preMoveBfr
    vector<tuple<int,int,int>> tempSubBfr;   // temporary buffer for subMoveBfr

    // Read start grid
    for (int y = 0; y < size; y++) {
        string row;
        std::getline(std::cin, row);
        if (row.empty()) { y--; continue; }  // handle stray newlines

        std::stringstream ss(row);
        string cell;
        int x = 0;

        while (ss >> cell) {
            int val = std::stoi(cell);
            if (val != 0) {
                minGrid[y / 2][x / 2] = val;

                // Add to temp buffer for preMoveBfr
                if (y % 2 != 0 && x % 2 != 0)
                    tempBfr.emplace_back(val, (y / 2) * 2 + 1, (x / 2) * 2 + 1);
                else if (y % 2 != 0)
                    tempBfr.emplace_back(val, (y / 2) * 2 + 1, x + 1);
                else if (x % 2 != 0)
                    tempBfr.emplace_back(val, (y / 2) * 2 + 1, (x / 2) * 2 + 1);
            }
            x++;
        }

        // When y is odd, append sorted temp buffer to preMoveBfr and clear it
        if (y % 2 == 1 && !tempBfr.empty()) {
            std::sort(tempBfr.begin(), tempBfr.end(),
                      [](const tuple<int,int,int>& a, const tuple<int,int,int>& b) {
                          return std::get<2>(a) < std::get<2>(b);  // sort by x value
                      });

            preMoveBfr.insert(preMoveBfr.end(), tempBfr.begin(), tempBfr.end());
            tempBfr.clear();  // clear for next batch
        }
    }

    // Flush any remaining items if size is odd
    if (!tempBfr.empty()) {
        std::sort(tempBfr.begin(), tempBfr.end(),
                  [](const tuple<int,int,int>& a, const tuple<int,int,int>& b) {
                      return std::get<2>(a) < std::get<2>(b);
                  });
        preMoveBfr.insert(preMoveBfr.end(), tempBfr.begin(), tempBfr.end());
        tempBfr.clear();
    }

    // Read end grid
    for (int y = 0; y < size; y++) {
        string row;
        std::getline(std::cin, row);
        if (row.empty()) { y--; continue; }  // handle stray newlines

        std::stringstream ss(row);
        string cell;
        int x = 0;

        while (ss >> cell) {
            int val = std::stoi(cell);
            if (val != 0) {
                minEndGrid[y / 2][x / 2] = val;

                // Add to temporary buffer for subMoveBfr
                if (y % 2 != 0 && x % 2 != 0)
                    tempSubBfr.emplace_back(val, y + 1, x + 1);
                else if (y % 2 != 0)
                    tempSubBfr.emplace_back(val, y + 1, x + 1);
                else if (x % 2 != 0)
                    tempSubBfr.emplace_back(val, (y / 2) * 2 + 1, x + 1);
            }
            x++;
        }

        // When y is odd, append sorted temp buffer to subMoveBfr and clear it
        if (y % 2 == 1 && !tempSubBfr.empty()) {
            std::sort(tempSubBfr.begin(), tempSubBfr.end(),
                      [](const tuple<int,int,int>& a, const tuple<int,int,int>& b) {
                          return std::get<2>(a) < std::get<2>(b);  // sort by x value
                      });

            subMoveBfr.insert(subMoveBfr.end(), tempSubBfr.begin(), tempSubBfr.end());
            tempSubBfr.clear();  // clear for next batch
        }
    }

    // Flush any remaining items for subMoveBfr if size is odd
    if (!tempSubBfr.empty()) {
        std::sort(tempSubBfr.begin(), tempSubBfr.end(),
                  [](const tuple<int,int,int>& a, const tuple<int,int,int>& b) {
                      return std::get<2>(a) < std::get<2>(b);
                  });
        subMoveBfr.insert(subMoveBfr.end(), tempSubBfr.begin(), tempSubBfr.end());
        tempSubBfr.clear();
    }

    return std::make_tuple(minGrid, minEndGrid, preMoveBfr, subMoveBfr);
}


std::optional<bool> checkTrivialCases(
    const vector<int>& flattenedStart,
    const vector<int>& flattenedEnd,
    const vector<vector<int>>& minGrid,
    const vector<vector<int>>& minEndGrid,
    bool allowDiagonals
) {
    int numBlanks = 0;
    for (int v : flattenedStart)
        if (v == 0) numBlanks++;

    if (numBlanks == 0) {
        return (minGrid == minEndGrid);
    }

    // case 2: one blank and diagonals not allowed → parity checks
    if (numBlanks == 1 && !allowDiagonals) {
        int size = static_cast<int>(minGrid.size());

        if (size % 2 == 1) {
            // inversion parity
            if (inversionCount(flattenedStart) % 2 !=
                inversionCount(flattenedEnd) % 2) {
                return false;
            }
        } else {
            int blankStartIndex = -1, blankEndIndex = -1;

            for (int i = 0; i < (int)flattenedStart.size(); i++)
                if (flattenedStart[i] == 0) blankStartIndex = i;

            for (int i = 0; i < (int)flattenedEnd.size(); i++)
                if (flattenedEnd[i] == 0) blankEndIndex = i;

            int blankStartRow = blankStartIndex / size;
            int blankEndRow   = blankEndIndex / size;

            int lhs = (inversionCount(flattenedStart) + blankStartRow) % 2;
            int rhs = (inversionCount(flattenedEnd) + blankEndRow) % 2;

            if (lhs != rhs) {
                return false;
            }
        }
    }

    // solver needed
    return std::nullopt;
}

vector<tuple<int,int,int>> generateMoveBuffers(
    vector<pair<pair<int,int>, pair<int,int>>> sol,
    vector<vector<int>>& checkerGrid
) {
    vector<tuple<int,int,int>> moveBfr;
    int size = static_cast<int>(checkerGrid.size());

    for (auto [start, end] : sol) {
        int piece = checkerGrid[start.first][start.second];
        pair<int,int> middle = { start.first + end.first, start.second + end.second };

        if (start.first != end.first && start.second != end.second) {

            int toAffectY = middle.first / 2;
            int toAffectX = middle.second / 2;

            // Moves affecting Y
            for (int y = size - 1; y > toAffectY; y--) {
                int curr = checkerGrid[y][toAffectX];
                if (curr && curr != piece)
                    moveBfr.emplace_back(curr, y * 2 + 2, toAffectX * 2 + 1);
            }

            // Moves affecting X
            for (int x = size - 1; x > toAffectX; x--) {
                int curr = checkerGrid[toAffectY][x];
                if (curr && curr != piece)
                    moveBfr.emplace_back(curr, toAffectY * 2 + 1, x * 2 + 2);
            }

            // Moves affecting both
            for (int y = size - 1; y > toAffectY; y--) {
                for (int x = size - 1; x > toAffectX; x--) {
                    int curr = checkerGrid[y][x];
                    if (curr && curr != piece)
                        moveBfr.emplace_back(curr, y * 2 + 2, x * 2 + 2);
                }
            }

            pair<int,int> delta;
            pair<int,int> diff = { end.first - start.first, end.second - start.second };
            if (diff.first == diff.second) delta = {0,0};
            else if (diff.first == -1) delta = {0,1};
            else delta = {1,0};

            moveBfr.emplace_back(piece, start.first * 2 + 1 + delta.first, start.second * 2 + 1 + delta.second);
            moveBfr.emplace_back(piece, middle.first + 1 + delta.first, middle.second + 1 + delta.second);
            moveBfr.emplace_back(piece, end.first * 2 + 1, end.second * 2 + 1);

            for (int y = size - 1; y > toAffectY; y--) {
                for (int x = size - 1; x > toAffectX; x--) {
                    int curr = checkerGrid[y][x];
                    if (curr && curr != piece)
                        moveBfr.emplace_back(curr, y * 2 + 1, x * 2 + 1);
                }
            }

            for (int x = size - 1; x > toAffectX; x--) {
                int curr = checkerGrid[toAffectY][x];
                if (curr && curr != piece)
                    moveBfr.emplace_back(curr, toAffectY * 2 + 1, x * 2 + 1);
            }

            for (int y = size - 1; y > toAffectY; y--) {
                int curr = checkerGrid[y][toAffectX];
                if (curr && curr != piece)
                    moveBfr.emplace_back(curr, y * 2 + 1, toAffectX * 2 + 1);
            }

        } else {
            moveBfr.emplace_back(piece, middle.first + 1, middle.second + 1);
            moveBfr.emplace_back(piece, end.first * 2 + 1, end.second * 2 + 1);
        }

        // Update checker grid
        checkerGrid[end.first][end.second] = piece;
        checkerGrid[start.first][start.second] = 0;
    }

    return moveBfr;
}

int main() {
    int size, kings;
    cin >> size >> kings;
    bool allowDiagonals = size % 2 == 0;

    // consume the remainder of the line after reading integers to prepare for getline
    string _rest_of_line;
    std::getline(cin, _rest_of_line);

    auto [minGrid, minEndGrid, preMoveBfr, subMoveBfr] = readInput(size);

    vector<int> flattenedStart = flatten(minGrid);
    vector<int> flattenedEnd   = flatten(minEndGrid);

    auto trivial = checkTrivialCases(flattenedStart, flattenedEnd, minGrid, minEndGrid, allowDiagonals);

    vector<vector<int>> checkerGrid = minGrid;  // deep copy

    if (trivial.has_value() && trivial.value() == false) {
        cout << "NIE" << endl;
        return 0;
    }

    vector<pair<pair<int,int>, pair<int,int>>> sol;
    try {
        if (!trivial.has_value()) {
            sol = solve(minGrid, minEndGrid, allowDiagonals);
        }
    } catch (...) {
        cout << "NIE" << endl;
        return 0;
    }

    cout << "TAK" << endl;

    vector<tuple<int,int,int>> moveBfr = generateMoveBuffers(sol, checkerGrid);

    // output total number of moves
    cout << preMoveBfr.size() + moveBfr.size() + subMoveBfr.size() << endl;

    // print preMoveBfr
    for (auto& move : preMoveBfr) {
        int a,b,c;
        std::tie(a,b,c) = move;
        cout << a << " " << b << " " << c << endl;
    }

    // print moveBfr
    for (auto& move : moveBfr) {
        int a,b,c;
        std::tie(a,b,c) = move;
        cout << a << " " << b << " " << c << endl;
    }

    // print subMoveBfr in reverse
    for (auto it = subMoveBfr.rbegin(); it != subMoveBfr.rend(); ++it) {
        int a,b,c;
        std::tie(a,b,c) = *it;
        cout << a << " " << b << " " << c << endl;
    }

    return 0;
}
