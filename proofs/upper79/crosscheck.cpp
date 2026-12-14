// Optional independent check of the enumerations on pp. 3-4.
// Read the order caps from the printed table. No bit operations or LP solver.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
using namespace std;

// The largest possible mass is at most max(21*41, 23*25).
using Support = array<unsigned char, 862>;
using Caps = array<int, 23>;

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
int64_t dense(int target, int x, int left, const Support& a, int mass) {
    if (longest(a, mass) >= target) return choose(x, left);
    if (left == 0) throw runtime_error("short run");
    int64_t total = x > left ? dense(target, x-1, left, a, mass) : 0;
    return total + dense(target, x-1, left-1, add(a, mass, x), mass+x);
}

struct Prefixes {
    int d;
    Caps caps;
    array<int, 8> best{};
    int hits = 0, skipped = 0;

    void visit(int i, int mass, int last, int copies, const Support& a, bool sparse) {
        if (longest(a, mass) >= 40) {
            ++hits;
            int count = 0;
            for (int j = 0; j <= mass; ++j) count += a[j];
            int minimum = count;
            for (int j = i+1; j <= d-9; ++j) {
                if (copies == 2) { copies = 0; ++last; }
                ++copies;
                minimum += last;
            }
            for (int p = 11; p <= 18; ++p)
                if (minimum <= d*p+85+2*d+8)
                    best[p-11] = max(best[p-11], mass+1-count);
            return;
        }
        if (i == 23) {
            if (!sparse) throw runtime_error("unresolved prefix");
            ++skipped;
            return;
        }
        for (int x = caps[i]; x >= last+(copies == 2); --x)
            visit(i+1, mass+x, x, x == last ? copies+1 : 1,
                  add(a, mass, x), sparse && (i < 10 || x >= i+1));
    }

    void check(int expected, int exceptions, const array<int, 8>& holes) {
        visit(0, 0, 1, 0, Support{1}, true);
        if (hits != expected || skipped != exceptions || best != holes)
            throw runtime_error("prefix table mismatch");
        cout << "n=" << d+8 << " hits=" << hits << " skipped=" << skipped << " holes";
        for (int h : best) cout << " " << h;
        cout << endl;
    }
};

int main() {
    for (int b = 8; b <= 21; ++b) {
        int target = 2*b-1;
        auto count = dense(target, target, b, Support{1}, 0);
        if (count != choose(target, b)) throw runtime_error("incomplete enumeration");
        cout << "b=" << b << " sets=" << count << endl;
    }
    Prefixes{72, {10,11,11,12,12,13,13,14,14,15,15,16,17,17,18,19,20,20,21,22,23,23,24}}
        .check(117575, 1, {0,2,4,6,10,16,20,28});
    Prefixes{71, {11,11,12,12,13,13,14,14,15,15,16,16,17,18,19,19,20,21,22,22,23,24,25}}
        .check(148891, 12, {0,2,4,8,12,16,24,30});
}
