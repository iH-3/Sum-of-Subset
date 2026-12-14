"""Enumerate normalized candidate cores by mass, without imposing the tail constraints."""
from functools import lru_cache


@lru_cache(None)
def partitions(n, least=1):
    """Nondecreasing lists of the positive deviations from 1, ..., r."""
    if not n:
        return ((),)
    return tuple((i, *tail) for i in range(least, n+1) for tail in partitions(n-i, i))


def side(r, offsets):
    return (*range(1, r-len(offsets)+1),
            *(i+x for i, x in enumerate(offsets, r-len(offsets)+1)))


def cores(cap):
    """Yield ordered (positive magnitudes, negative magnitudes), with 0 implicit."""
    if type(cap) is not int or not 0 <= cap <= 22:
        raise ValueError('mass budget must be between 0 and 22')
    for r in range(25, 34):
        budget = cap-(r-29)**2
        for a in range(budget+1):
            for x in partitions(a):
                pos = side(r, x)
                for b in range(budget-a+1):
                    for y in partitions(b):
                        yield pos, side(58-r, y)


def core_count(cap):
    # Coefficients of the square of the partition generating function.
    coeff = [1]+[0]*cap
    for _ in range(2):
        for i in range(1, cap+1):
            for n in range(i, cap+1):
                coeff[n] += coeff[n-i]
    return sum(sum(coeff[:cap-h*h+1]) for h in range(-29, 30) if h*h <= cap)


if __name__ == '__main__':
    for cap in (11, 22, 16):
        count = sum(1 for _ in cores(cap))
        if count != core_count(cap):
            raise ValueError('partition count')
        print(f'tau<={cap} ordered_cores={count}')
