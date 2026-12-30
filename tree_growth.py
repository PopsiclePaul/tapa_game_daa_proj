"""Tree growth: single-pattern clues first, then growth from the highest-weight clue.
Once every clue is met, separate pieces are joined along the shortest allowed route."""
from collections import deque
from puzzle import BLACK, EMPTY, word, txt

def singles(p, s, log):
    """Apply every clue that has only one fitting pattern; repeat until a pass finds none."""
    weight = lambda k: sum(map(int, p.clues[k]))
    again = True
    while again and not p.solved(s):
        again = False
        for k in sorted(p.clues, key=lambda k: -weight(k)):
            if not p.open_around(s, k): continue
            m = p.fitting(s, k)
            if len(m) != 1: continue
            new_wall = any(v == BLACK and s[j] != BLACK for j, v in p.cells(k, m[0]))
            for j, v in p.cells(k, m[0]): s[j] = v
            again = True
            if not new_wall: continue   # only rules tiles out: remember it, but it is not a move
            bad = p.fail(s)
            log(s, f"SINGLE: clue {txt(p.clues[k])} at {p.rc(k)} has only one possible pattern, so apply it.", k)
            if bad: return False
            if p.solved(s): return True   # stop at once
    return True

def route(p, s):
    """Unknown cells on a shortest route from the first piece of wall to another piece, nearest first."""
    w = [v == BLACK for v in s]
    if not any(w): return []
    piece = p.reach(w.index(True), w)
    came_from = {i: None for i in sorted(piece)}
    todo = deque(came_from)
    while todo:
        i = todo.popleft()
        for j in p.sides(i):
            if j in came_from or j in p.clues: continue
            if w[j]:  # reached another piece: walk back to the first one
                cells = []
                while i not in piece: cells.append(i); i = came_from[i]
                return cells[::-1]
            if s[j]: continue
            t = s[:]; t[j] = BLACK
            if p.fail(t): continue  # shading this cell alone would already break a rule
            came_from[j] = i; todo.append(j)
    return []

def solve(p, s, log):
    """Excluded tiles are shown as dots: no shaded box can go there."""
    return grow(p, s, log)

def grow(p, s, log):
    singles(p, s, log)
    bad = p.fail(s)
    if bad:
        log(s, f"PRUNE: {bad}.", -1, True); return False
    if p.solved(s): return True
    w = [v == BLACK for v in s]; n = p.n
    wall = [i for i, x in enumerate(w) if x]
    dist = lambda k: min((max(abs(i//n - k//n), abs(i % n - k % n)) for i in wall), default=0)
    open_ = [k for k in p.clues if p.clue_of(w, k) != p.clues[k]]
    weight = lambda k: sum(map(int, p.clues[k]))
    open_.sort(key=lambda k: (-weight(k), len(p.fitting(s, k)), dist(k)))
    k = open_[0] if open_ else None
    if k is not None: choices = p.fitting(s, k)
    else:
        f = p.free(s)
        if not f: return False
        near = route(p, s) or [i for i in f if any(w[x] for x in p.sides(i))] or f
        t = near[0]; choices = [BLACK, EMPTY]
    for c, choice in enumerate(choices, 1):
        u = s[:]
        if k is not None:
            for i, v in p.cells(k, choice): u[i] = v
            log(u, f"GROW: clue {txt(p.clues[k])} at {p.rc(k)} (weight {weight(k)}; highest first, then fewest patterns). Pattern {c} of {len(choices)}.", k)
        else:
            u[t] = choice
            log(u, f"CONNECT: wall is not one piece. Try {p.rc(t)} = {word(choice)}.", t)
        if grow(p, u, log): s[:] = u; return True
        log(s, "TRACE BACK: restore the wall from before that choice.", t if k is None else k)
    return False
