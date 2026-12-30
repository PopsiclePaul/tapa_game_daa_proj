"""Branch and bound. Bound: total clue need / most needy clues one cell touches, rounded up."""
from branch_and_bound import needs, search

def shared_bound(p, s):
    total, touch = 0, {}
    for need, cells in needs(p, s):
        total += need
        for j in cells: touch[j] = touch.get(j, 0) + 1
    most = max(touch.values(), default=1)
    return (total + most - 1) // most, f"ceil({total} needed / {most} shared)"

def solve(p, s, log):
    return search(p, s, log, shared_bound)
