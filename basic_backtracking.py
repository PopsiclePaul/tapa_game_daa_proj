"""Algorithm 1: basic backtracking. Run: python basic_backtracking.py [level]"""
from tapa_game import BLACK, EMPTY, word

def solve(p, s, log, bnb=False):
    if p.solved(s): return True
    f = p.free(s)
    if not f: return False
    i = f[0]
    for v in (BLACK, EMPTY):
        s[i] = v; bad = p.fail(s)
        if bnb: end = f"Lower bound = infinity, PRUNE: {bad}." if bad else "Lower bound = 0. Go deeper."
        else: end = f"Invalid, PRUNE: {bad}." if bad else "Valid so far. Go deeper."
        log(s, f"Try {p.rc(i)} = {word(v)}.\n{p.report(s, i)}\n{end}", i, bool(bad))
        if not bad and solve(p, s, log, bnb): return True
        s[i] = 0
        log(s, f"BACKTRACK: undo {p.rc(i)} = {word(v)}.", i)
    return False

if __name__ == "__main__":
    from tapa_game import cli
    cli("basic_backtracking")
