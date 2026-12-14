// Independent array-based check for upper75 pp. 3-5, adapted from upper79/crosscheck.cpp.
// Read the order caps from the printed table. No bit operations or LP solver.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
using namespace std;

// The largest possible mass is at most max(16*35, 28*33).
using Support = array<unsigned char, 1036>;
using Caps = array<int, 28>;

int longest(const Support& a, int mass) {
    int run = 0, best = 0;
    for (int i = 0; i <= mass; ++i) {
        run = a[i] ? run+1 : 0;
        best = max(best, run);
    }
    return best;
}

Support add(const Support& a, int mass, int value) {
    Support b = a;
    for (int i = 0; i <= mass; ++i)
        if (a[i]) b[i+value] = 1;
    return b;
}

int64_t choose(int n, int k) {
    int64_t count = 1;
    for (int i = 1; i <= k; ++i) count = count*(n-i+1)/i;
    return count;
}

// Decide on the largest available value. Count all completions at each leaf.
int64_t dense(bool odd, int target, int x, int left, const Support& a, int mass) {
    if (longest(a, mass) >= target) return choose(x, left);
    if (left == 0) {
        if (odd) throw runtime_error("short run with an odd term");
        return 1;
    }
    int64_t total = x > left ? dense(odd, target, x-1, left, a, mass) : 0;
    return total + dense(odd || x%2, target, x-1, left-1, add(a, mass, x), mass+x);
}

struct Prefixes {
    int d, depth, length, rate;
    Caps caps;
    array<int, 9> best{};
    int hits = 0, skipped = 0;

    void visit(int i, int mass, int last, int copies, const Support& a, bool sparse) {
        if (longest(a, mass) >= length) {
            ++hits;
            int count = 0;
            for (int j = 0; j <= mass; ++j) count += a[j];
            int minimum = count;
            for (int j = i+1; j <= d-9; ++j) {
                if (copies == 2) { copies = 0; ++last; }
                ++copies;
                minimum += last;
            }
            {
                int excess = mass + minimum - count - (d-8)*(d-8)/4;
                if (minimum <= 20*d+93 && rate*(mass+1-count) > excess)
                    throw runtime_error("hole cost");
                if (minimum <= 16*d+93) {
                    int border = 0;
                    for (int j = 0; j <= mass; ++j)
                        if (!a[j]) border = max(border, 1+min(j, mass-j));
                    if (border > 14 || mass+1-2*border < length)
                        throw runtime_error("central interval");
                }
            }
            for (int p = 10; p <= 18; ++p)
                if (minimum <= d*p+85+2*d+8)
                    best[p-10] = max(best[p-10], mass+1-count);
            return;
        }
        if (i == depth) {
            if (!sparse) throw runtime_error("unresolved prefix");
            ++skipped;
            return;
        }
        for (int x = caps[i]; x >= last+(copies == 2); --x)
            visit(i+1, mass+x, x, x == last ? copies+1 : 1,
                  add(a, mass, x), sparse && (i < 10 || x >= i+1));
    }

    void check(int expected, int exceptions, const array<int, 9>& holes) {
        visit(0, 0, 1, 0, Support{1}, true);
        if (hits != expected || skipped != exceptions || best != holes)
            throw runtime_error("prefix table mismatch");
        cout << "n=" << d+8 << " hits=" << hits << " skipped=" << skipped << " holes";
        for (int h : best) cout << " " << h;
        cout << endl;
    }
};


int main() {
    for (int b = 11; b <= 16; ++b) {
        int target = 2*b+3;
        auto count = dense(false, target, target, b, Support{1}, 0);
        if (count != choose(target, b)) throw runtime_error("incomplete enumeration");
        cout << "b=" << b << " sets=" << count << endl;
    }
    Prefixes{68, 26, 40, 16, {13,13,14,14,15,15,16,16,17,17,18,18,19,
                              19,20,21,22,22,23,24,25,26,27,28,29,30}}
        .check(380964, 651, {0,2,4,6,12,16,22,28,32});
    Prefixes{67, 28, 41, 14, {13,14,14,15,15,16,16,17,17,18,18,19,19,20,
                              21,21,22,23,24,25,26,27,28,29,30,31,32,33}}
        .check(535872, 3620, {0,2,4,8,12,18,24,32,40});
}
