"""Symbolic side of the structured approach.

The LLM only describes WHERE each block is, e.g. {"A": "B", "B": "table"}.
This module checks that description and turns it into correct PDDL.
"""
from collections import defaultdict

SPECIAL = ("table", "hand")


def normalise(init, goal):
    """Tidy names: blocks in capitals, 'table' and 'hand' in lowercase."""
    def fix(name):
        name = str(name).strip()
        return name.lower() if name.lower() in SPECIAL else name.upper()

    init = {fix(b): fix(s) for b, s in init.items()}
    goal = [[fix(top), fix(bottom)] for top, bottom in goal]
    return init, goal


def validate_positions(init, goal):
    """Return a list of clear, fixable error messages (empty list = valid)."""
    errors = []
    if not isinstance(init, dict) or not init:
        return ['"init" must map every block to where it is, e.g. {"A": "B", "B": "table"}.']
    if not isinstance(goal, list) or not goal:
        return ['"goal" must be a list of [top, bottom] pairs, e.g. [["B", "A"]].']

    blocks = set(init)

    # Every block must be on the table, in the hand, or on another known block
    for block, support in init.items():
        if support == block:
            errors.append(f"Block {block} cannot be on itself.")
        elif support not in blocks and support not in SPECIAL:
            errors.append(f'Block {block} is on "{support}", which is not a block, "table" or "hand".')

    # The hand holds at most one block
    held = [b for b, s in init.items() if s == "hand"]
    if len(held) > 1:
        errors.append(f"The hand can hold only one block, but holds {', '.join(held)}.")

    # Only one block can sit directly on another
    on_top_of = defaultdict(list)
    for block, support in init.items():
        if support in blocks:
            on_top_of[support].append(block)
    for bottom, tops in on_top_of.items():
        if len(tops) > 1:
            errors.append(f"Blocks {', '.join(tops)} are all directly on {bottom}, "
                          "but only one block can sit directly on another.")

    # No loops such as A on B and B on A
    for start in blocks:
        seen, current = set(), start
        while current in blocks:
            if current in seen:
                errors.append(f"Block {start} is part of a loop of blocks sitting on each other.")
                break
            seen.add(current)
            current = init[current]
        if errors and "loop" in errors[-1]:
            break

    # Goal pairs must use known blocks
    for pair in goal:
        if not isinstance(pair, list) or len(pair) != 2:
            errors.append(f"Goal entry {pair} must be a [top, bottom] pair.")
            continue
        top, bottom = pair
        if top not in blocks:
            errors.append(f'Goal mentions block "{top}", which is not in "init".')
        if bottom not in blocks and bottom != "table":
            errors.append(f'Goal puts {top} on "{bottom}", which is not a block or "table".')

    return errors


def init_facts(init):
    """Positions -> the full set of true start facts (lowercase, like the parser)."""
    init = {b.lower(): s.lower() for b, s in init.items()}
    facts = set()
    for block, support in init.items():
        if support == "table":
            facts.add(("ontable", block))
        elif support == "hand":
            facts.add(("holding", block))
        else:
            facts.add(("on", block, support))

    # A block is clear if it is not held and nothing sits on it
    covered = {s for s in init.values() if s not in SPECIAL}
    for block, support in init.items():
        if support != "hand" and block not in covered:
            facts.add(("clear", block))

    if "hand" not in init.values():
        facts.add(("handempty",))
    return facts


def goal_facts(goal):
    """[top, bottom] pairs -> a set of goal facts (lowercase)."""
    facts = set()
    for top, bottom in goal:
        if bottom.lower() == "table":
            facts.add(("ontable", top.lower()))
        else:
            facts.add(("on", top.lower(), bottom.lower()))
    return facts


def to_pddl(init, goal, name="task"):
    """Write a complete, correct PDDL problem from positions and goal pairs."""
    def fmt(fact):
        return "(" + " ".join(fact) + ")"

    objects = " ".join(sorted(b.lower() for b in init))
    init_lines = "\n    ".join(fmt(f) for f in sorted(init_facts(init)))
    goal_lines = "\n         ".join(fmt(f) for f in sorted(goal_facts(goal)))
    return f"""(define (problem {name})
  (:domain blocksworld)
  (:objects {objects} - block)
  (:init
    {init_lines})
  (:goal
    (and {goal_lines})))"""