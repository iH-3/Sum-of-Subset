// Independent check of the 13-of-24 interval lemma in outer.tex.
// Uses Boolean subset-sum tables and a linear scan, with no bit shifts.
#include <algorithm>
#include <array>
#include <iostream>

namespace {
constexpr int max_sum = (12 + 24) * 13 / 2;
using Support = std::array<bool, max_sum + 1>;
int total = 0;
int shortest = max_sum + 1;

void visit(int first, int left, const Support &old, int mass) {
    if (left > 0) {
        for (int x = first; x <= 25 - left; ++x) {
            auto next = old;
            for (int i = 0; i <= mass; ++i) {
                if (old[i]) next[i + x] = true;
            }
            visit(x + 1, left - 1, next, mass + x);
        }
        return;
    }
    ++total;
    int run = 0, longest = 0;
    for (int i = 0; i <= mass; ++i) {
        run = old[i] ? run + 1 : 0;
        longest = std::max(longest, run);
    }
    shortest = std::min(shortest, longest);
}
}

int main() {
    Support initial{};
    initial[0] = true;
    visit(1, 13, initial, 0);
    std::cout << total << " sets, minimum longest run = " << shortest << '\n';
    // The set 1,...,13 attains 92, counting both endpoints.
    return (total == 2496144 && shortest == 92) ? 0 : 1;
}
