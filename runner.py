"""Runs a solver and records its steps."""

STEP_LIMIT = 4000  # a search is stopped after this many recorded steps

class Stop(Exception): pass

def run(p, solver):
    """Run a solver and return its steps as (state, note, highlighted cell, rejected)."""
    steps = []
    def log(s, note, cell=-1, rejected=False):
        steps.append((s[:], note, cell, rejected))
        if len(steps) >= STEP_LIMIT: raise Stop
    s = [0] * p.n**2
    try:
        log(s, "Start: clue cells are fixed as empty; all others are unassigned.")
        if solver(p, s, log):
            left = len(p.free(s))
            log(s, "SOLVED: exact clues, no 2x2, one connected wall." +
                   (f" Stopped early with {left} tile(s) unexplored." if left else ""))
        else: log(s, "FAILURE: no solution found.")
    except Stop:
        steps.append((s[:], f"Stopped at the {STEP_LIMIT}-step limit.", -1, False))
    return steps
