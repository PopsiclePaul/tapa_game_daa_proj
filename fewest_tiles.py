"""Branch and bound. Bound: the larger of separate clue needs and the cells needed to join the wall."""
from collections import deque
from puzzle import BLACK, EMPTY
from branch_and_bound import needs, search

def clue_bound(p, s):
    """Add up the needs of clues whose open neighbours do not overlap."""
    total, used = 0, set()
    for need, cells in sorted(needs(p, s), key=lambda x: -x[0]):
        if not cells & used: total += need; used |= cells
    return total

def wall_bound(p, s):
    """Cells needed to join the shaded cell that is farthest from the first one."""
    wall = [i for i, v in enumerate(s) if v == BLACK]
    if not wall: return 0
    dist, todo = {wall[0]: 0}, deque([wall[0]])
    while todo:
        i = todo.popleft()
        for j in p.sides(i):
            if s[j] == EMPTY or j in p.clues: continue
            step = 0 if s[j] == BLACK else 1
            if dist[i] + step < dist.get(j, len(s) + 1):
                dist[j] = dist[i] + step
                if step: todo.append(j)
                else: todo.appendleft(j)
    return max(dist.get(i, 0) for i in wall)

def solve(p, s, log):
    return search(p, s, log, lambda p, s: (max(clue_bound(p, s), wall_bound(p, s)), None))
