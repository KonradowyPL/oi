#include <iostream>
#include <numeric>
using namespace std;

// function that calcylates if
// basing on a pattern:
// n moves down, 1 move right
// user will eventually stand on all tiles.
bool validSolution(int height, int width, int number) {
    // Main formula
    int x = height % (number * width);
    int vec = x / std::gcd(x, number);
    int minWidth = std::gcd(vec, width);

    if (minWidth == 0) return false;
    if (minWidth == 1) return true;
    if (minWidth == 2) return number == 1;
    if (width % minWidth != 0) return true;

    // calculate where will point be after doing first loop
    int v = (number * minWidth) % height;
    v = std::gcd(v, height);

    if (v == 0) return false;
    if (v <= number + 1) return true;

    // min height on which solution will allways give the same result
    int minHeight = height - (height / v) * v;

    if ((minHeight != height || minWidth != width) && minHeight != 0) {
        // Recrusive, Scarry!
        return validSolution(minHeight, minWidth, number);
    }

    return false;
}

string calculate(int n, int m) {
    if (n == 0 || m == 0) return "";  // wtf
    if (n == 2 || m == 2) return "DP";
    if (n == 1) return "P";
    if (m == 1) return "D";
    if (n == m) return std::string(n - 1, 'D') + "P";
    if (n > m && n % m == 0) return std::string(m - 1, 'P') + "D";
    if (n < m && m % n == 0) return std::string(n - 1, 'D') + "P";

    // Using integer fractions manually
    int gcd_nm = std::gcd(n, m);
    int num = n / gcd_nm;
    int denom = m / gcd_nm;
    int repeatCount = n / num - 1;

    if (repeatCount > 0) {
        if (validSolution(n, m, repeatCount)) return std::string(repeatCount, 'D') + "P";
        if (validSolution(m, n, repeatCount)) return std::string(repeatCount, 'P') + "D";
    }

    for (int d = 1; d < std::min(n, m); ++d) {
        if (validSolution(n, m, d)) return std::string(d, 'D') + "P";
        if (validSolution(m, n, d)) return std::string(d, 'P') + "D";
    }

    if (n < m) return std::string(n - 1, 'D') + "P";
    return std::string(m - 1, 'P') + "D";
}

int main() {
    int n, m;
    cin >> n >> m;

    auto dat = calculate(n,m);
    cout << dat.size() << "\n" << dat;

    return 0;
}