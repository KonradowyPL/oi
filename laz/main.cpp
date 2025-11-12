#include <iostream>
#include <numeric>
using namespace std;

// function that calcylates if
// basing on a pattern:
// n moves down, 1 move right
// user will eventually stand on all tiles.
bool validSolution(long height, long width, long number) {
    // Main formula
    long x = height % (number * width);
    long vec = x / gcd(x, number);
    long minWidth = gcd(vec, width);

    if (minWidth == 0) return false;
    if (minWidth == 1) return true;
    if (minWidth == 2) return number == 1;
    if (width % minWidth != 0) return true;

    // calculate where will polong be after doing first loop
    long v = (number * minWidth) % height;
    v = gcd(v, height);

    if (v == 0) return false;
    if (v <= number + 1) return true;

    // min height on which solution will allways give the same result
    long minHeight = height - (height / v) * v;

    if ((minHeight != height || minWidth != width) && minHeight != 0) {
        // Recrusive, Scarry!
        return validSolution(minHeight, minWidth, number);
    }

    return false;
}

string calculate(long n, long m) {
    if (n == 0 || m == 0) return "";  // wtf
    if (n == 2 || m == 2) return "DP";
    if (n == 1) return "P";
    if (m == 1) return "D";
    if (n == m) return string(n - 1, 'D') + "P";
    if (n > m && n % m == 0) return string(m - 1, 'P') + "D";
    if (n < m && m % n == 0) return string(n - 1, 'D') + "P";

    for (long d = 1; d < min(n, m); ++d) {
        if (validSolution(n, m, d)) return string(d, 'D') + "P";
        if (validSolution(m, n, d)) return string(d, 'P') + "D";
    }

    if (n < m) return string(n - 1, 'D') + "P";
    return string(m - 1, 'P') + "D";
}

int main() {
    long n, m;
    cin >> n >> m;

    auto dat = calculate(n,m);
    cout << dat.size() << "\n" << dat;

    return 0;
}