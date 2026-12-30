"""The search shared by the two branch and bound solvers: find the fewest shaded cells."""
from puzzle import BLACK, EMPTY, word

ROUTINE_LIMIT = 3500  # stop recording routine steps here, but keep searching

def needs(p, s):
    """(extra cells needed, open neighbours) for every clue that still needs shading."""
    for k in p.clues:
        ring, cells = p.around(k), set(p.open_around(s, k))
        need = min((sum(m >> b & 1 for b, j in enumerate(ring) if j in cells) for m in p.fitting(s, k)), default=0)
        if need: yield need, cells

def pick(p, s):
    """An open cell next to the clue with the fewest fitting patterns, else any open cell."""
    choices = [(len(p.fitting(s, k)), p.open_around(s, k)[0]) for k in p.clues if p.open_around(s, k)]
    if choices: return min(choices)[1]
    free = p.free(s)
    return next((i for i in free if any(s[j] == BLACK for j in p.sides(i))), free[0])

def search(p, s, log, extra_cells):
    """extra_cells(p, s) returns (a lower bound on the cells still to shade, its explanation or None)."""
    best, cost, nodes, routine = None, len(s) + 1, 0, 0

    def note(text, cell, rejected=False):
        nonlocal routine
        if routine < ROUTINE_LIMIT: routine += 1; log(s, text, cell, rejected)

    def branch(cell):
        nonlocal best, cost, nodes
        nodes += 1
        bad = p.fail(s)
        if bad: note(f"PRUNE: {bad}.", cell, True); return
        done = s.count(BLACK)
        extra, reason = extra_cells(p, s)
        bound = done + extra
        why = f"Bound = {done} shaded + {reason} = {bound}."
        if bound >= cost:
            text = f"{why}\nPRUNE: cannot beat best {cost}." if reason else f"PRUNE: bound {bound} cannot beat best {cost}."
            note(text, cell, True); return
        if reason: note(why, cell)
        if p.solved(s):  # shading anything more would only raise the cost
            best, cost = [v or (0 if i in p.clues else EMPTY) for i, v in enumerate(s)], done
            log(best, f"NEW BEST: a solution with {cost} shaded tiles.")
            return
        if not p.free(s): return
        i = pick(p, s)
        for v in (EMPTY, BLACK):  # empty first: cheaper solutions are found sooner
            s[i] = v
            note(f"Try {p.rc(i)} = {word(v)}. Shaded so far: {s.count(BLACK)}.", i)
            branch(i)
            s[i] = 0

    branch(-1)
    if best is None: return False
    s[:] = best
    log(s, f"OPTIMAL: {cost} shaded tiles is the minimum ({nodes} nodes searched).")
    return True
