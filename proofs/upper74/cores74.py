"""Mass-only enumeration for 57 nonzero core points; 0 is implicit."""
import ends  # Set up imports of the parent checks and partition enumerator.
from cores import partitions, side


def budgets(cap):
    ends.require(type(cap) is int and 0 <= cap <= 23, 'budget')
    for r in range(58):
        b = cap-(r-28)*(r-29)
        if b >= 0:
            ends.require(min(r, 57-r) >= b, 'partition length')
            yield r, b


def cores(cap):
    """Yield (positive magnitudes, negative magnitudes) before any tail tests."""
    for r, budget in budgets(cap):
        for a in range(budget+1):
            for first in partitions(a):
                positive = side(r, first)
                for b in range(budget-a+1):
                    for second in partitions(b):
                        yield positive, side(57-r, second)


def count(cap):
    coeff = [1]+[0]*cap
    for _ in range(2):
        for i in range(1, cap+1):
            for n in range(i, cap+1):
                coeff[n] += coeff[n-i]
    return sum(sum(coeff[:b+1]) for r, b in budgets(cap))


if __name__ == '__main__':
    for cap in (17, 23):
        n = sum(1 for _ in cores(cap))
        ends.require(n == count(cap), 'core count')
        print(f'tau<={cap} ordered_cores={n}')
