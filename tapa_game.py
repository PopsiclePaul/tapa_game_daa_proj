"""Tapa puzzle desktop game. Run: python tapa_game.py"""
import random
import tkinter as tk
from tkinter import ttk
from puzzle import BLACK, EMPTY, NAMES, make_puzzle, word, txt
from runner import run
import basic_backtracking, tree_growth, fewest_tiles, shared_tile

SOLVERS = {"Basic backtracking": basic_backtracking.solve, "Tree-growth search": tree_growth.solve,
           "Fewest tiles branch and bound": fewest_tiles.solve, "Shared-tile branch and bound": shared_tile.solve}

SIZE = 440  # board width in pixels
# Clue layout per count of numbers: divider lines, then (x, y, font size) per number, in % of a cell.
SPLIT = {1: ([], [(50,50,45)]),
         2: ([(0,100,100,0)], [(29,30,34), (71,72,34)]),
         3: ([(0,100,100,0), (50,50,100,100)], [(29,30,34), (80,53,25), (52,81,25)]),
         4: ([(0,0,100,100), (0,100,100,0)], [(50,21,26), (79,51,26), (50,80,26), (21,51,26)])}
HELP = ("Click once to shade, twice to mark empty, three times to reset.\n\n"
        "Numbers give the lengths of the shaded runs around a clue. All shaded cells form one wall, "
        "with no 2x2 block. Clue cells are never shaded.")

class Game:
    def __init__(self, root):
        self.root, self.timer = root, None
        root.title("Tapa puzzle")
        top = tk.Frame(root); top.pack(padx=10, pady=8, anchor="w")
        self.mode = ttk.Combobox(top, values=["You solve", *SOLVERS], state="readonly", width=28)
        self.level = ttk.Combobox(top, values=NAMES, state="readonly", width=20)
        self.mode.current(0); self.level.current(0)
        self.mode.pack(side="left"); self.level.pack(side="left", padx=6)
        self.mode.bind("<<ComboboxSelected>>", lambda e: self.reset())
        self.level.bind("<<ComboboxSelected>>", lambda e: self.new())
        self.buttons(top, [("New/restart", self.new), ("Check", self.check), ("Hint", self.hint), ("Clear", self.reset)])

        body = tk.Frame(root); body.pack(padx=10, pady=4)
        self.canvas = tk.Canvas(body, width=SIZE, height=SIZE, highlightthickness=0)
        self.canvas.pack(side="left", anchor="n")
        self.canvas.bind("<Button-1>", self.click)
        side = tk.Frame(body); side.pack(side="left", fill="y", padx=(12, 0))
        bar = tk.Frame(side); bar.pack(anchor="w")
        self.buttons(bar, [("Back", lambda: self.jump(self.at - 1)), ("Play/Pause", self.play),
                           ("Next", lambda: self.jump(self.at + 1)), ("End", lambda: self.jump(len(self.steps) - 1))])
        self.count = tk.Label(side, font=("", 12, "bold")); self.count.pack(anchor="w", pady=4)
        self.slider = tk.Scale(side, orient="horizontal", showvalue=False, length=380,
                               command=lambda v: int(v) != self.at and self.jump(int(v)))
        self.slider.pack(anchor="w")
        self.note = tk.Text(side, width=48, height=18, wrap="word"); self.note.pack()
        self.new()

    def buttons(self, parent, items):
        for label, command in items:
            tk.Button(parent, text=label, command=command).pack(side="left", padx=2)

    def manual(self): return self.mode.get() == "You solve"

    def say(self, text):
        self.note.delete("1.0", "end"); self.note.insert("1.0", text)

    def new(self):
        self.p, self.found = make_puzzle(self.level.current()), set()
        self.reset()

    def reset(self):
        self.stop()
        self.s, self.steps, self.at = [0] * self.p.n**2, [], 0
        self.count.config(text="")
        if self.manual():
            self.slider.config(to=0); self.draw()
            extra = len(self.p.answers)
            self.say(HELP + ("\n\nThis board has a great many answers. Find any one." if self.p.partial else
                             f"\n\nThis board has {extra} answers. Find them all." if extra > 1 else ""))
        else:
            self.steps = run(self.p, SOLVERS[self.mode.get()])
            self.slider.config(to=len(self.steps) - 1); self.show(0)

    def draw(self, current=-1, bad=()):
        p, c, z = self.p, self.canvas, SIZE / self.p.n
        wall = [v == BLACK for v in self.s]
        c.delete("all")
        for i, v in enumerate(self.s):
            y, x = divmod(i, p.n)
            left, top, size = x*z + 2, y*z + 2, z - 4
            marked = i in bad or i == current
            c.create_rectangle(left, top, left+size, top+size, fill="#1f4e79" if v == BLACK else "white",
                               outline="#d6453d" if i in bad else "#e8a317" if i == current else "#b8c6d6",
                               width=4 if marked else 1)
            if i in p.clues:
                clue = p.clues[i]
                color = "#1b7f4b" if p.clue_of(wall, i) == clue else "#14213d"
                lines, spots = SPLIT[len(clue)]
                for x1, y1, x2, y2 in lines:
                    c.create_line(left+x1*size/100, top+y1*size/100, left+x2*size/100, top+y2*size/100, fill=color)
                for digit, (tx, ty, font) in zip(clue, spots):
                    c.create_text(left+tx*size/100, top+ty*size/100, text=digit, fill=color,
                                  font=("", -int(font*size/100), "bold"))
            elif v == EMPTY:
                cx, cy = left + size/2, top + size/2
                c.create_oval(cx-4, cy-4, cx+4, cy+4, fill="#888", outline="")

    # Watching a solver

    def stop(self):
        if self.timer: self.root.after_cancel(self.timer); self.timer = None

    def show(self, k):
        self.at = max(0, min(k, len(self.steps) - 1))
        state, text, cell, rejected = self.steps[self.at]
        self.s = state[:]
        self.draw(cell, [cell] if rejected else []); self.say(text)
        self.count.config(text=f"Step {self.at+1} of {len(self.steps)}"); self.slider.set(self.at)

    def jump(self, k):
        if self.steps: self.stop(); self.show(k)

    def play(self):
        if self.timer: self.stop(); return
        if not self.steps: return
        if self.at >= len(self.steps) - 1: self.show(0)
        def tick():
            self.show(self.at + 1)
            self.timer = self.root.after(900, tick) if self.at < len(self.steps) - 1 else None
        self.timer = self.root.after(300, tick)

    # Solving it yourself

    def click(self, event):
        p, z = self.p, SIZE / self.p.n
        x, y = int(event.x // z), int(event.y // z)
        i = y*p.n + x
        if not self.manual() or not (0 <= x < p.n and 0 <= y < p.n) or i in p.clues: return
        self.s[i] = (self.s[i] + 1) % 3
        self.draw()
        if p.solved(self.s):
            self.found.add(tuple(v == BLACK for v in self.s))
            more = f" Found {len(self.found)} of {len(p.answers)} answers. Press Clear to find another."
            self.say("Solved!" + (more if len(p.answers) > 1 and not p.partial else ""))

    def check(self):
        if not self.manual(): return
        p, wall = self.p, [v == BLACK for v in self.s]
        out, bad = [], set()
        for k, clue in p.clues.items():
            now = p.clue_of(wall, k)
            if now != clue: bad.add(k); out.append(f"Clue at {p.rc(k)} needs {txt(clue)} but has {txt(now)}.")
        for block in p.blocks(wall): bad.update(block); out.append(f"2x2 block at {p.rc(block[0])}.")
        if any(wall) and not p.connected(wall): out.append("The wall is in separate pieces.")
        if not p.solved(self.s):  # a valid wall is never a mistake
            for i, v in enumerate(wall):
                if v and not any(a[i] for a in p.answers): bad.add(i); out.append(f"{p.rc(i)} is shaded in no known answer.")
        self.draw(bad=bad); self.say("\n".join(out) or "No mistakes.")

    def hint(self):
        p, s = self.p, self.s
        if not self.manual() or p.solved(s): return
        def wrong(answer):
            return [i for i in range(len(s)) if i not in p.clues
                    and (s[i] != BLACK if answer[i] else s[i] == BLACK)]
        answer = min(p.answers, key=lambda a: len(wrong(a)))
        i = random.choice(wrong(answer))
        s[i] = BLACK if answer[i] else EMPTY
        self.draw(); self.say(f"Hint: {p.rc(i)} is {word(s[i])}.")

if __name__ == "__main__":
    root = tk.Tk()
    Game(root)
    root.mainloop()
