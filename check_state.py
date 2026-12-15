from collections import defaultdict


def get_true_facts(problem):
    """Return the facts that are true in the initial state, e.g. ('on', 'c', 'a')."""
    facts = set()
    for fluent_exp, value in problem.initial_values.items():
        if value.is_true():
            name = fluent_exp.fluent().name
            args = tuple(arg.object().name for arg in fluent_exp.args)
            facts.add((name, *args))
    return facts


def check_blocksworld_state(problem):
    """Return a list of problems with a Blocksworld start state (empty list = consistent)."""
    facts = get_true_facts(problem)
    blocks = [obj.name for obj in problem.all_objects]
    errors = []

    held = [f[1] for f in facts if f[0] == "holding"]
    hand_empty = ("handempty",) in facts

    # Rule 1: every block is in exactly one place (table, on another block, or in the hand)
    supports = defaultdict(list)
    for f in sorted(facts):
        if f[0] == "ontable":
            supports[f[1]].append("the table")
        elif f[0] == "on":
            supports[f[1]].append(f[2])
    for b in held:
        supports[b].append("the hand")

    for b in blocks:
        if len(supports[b]) == 0:
            errors.append(f"Block {b} is not anywhere (not on the table, a block, or in the hand).")
        elif len(supports[b]) > 1:
            places = ", ".join(supports[b])
            errors.append(f"Block {b} is in more than one place at once: {places}.")

    # Rule 2: a block with something on top of it cannot be clear
    for f in sorted(facts):
        if f[0] == "on":
            top, bottom = f[1], f[2]
            if ("clear", bottom) in facts:
                errors.append(f"Block {bottom} is marked clear, but {top} is on top of it.")

    # Rule 3: the hand is either empty or holding exactly one block
    if hand_empty and held:
        errors.append(f"The hand is marked empty but is also holding {', '.join(held)}.")
    if not hand_empty and not held:
        errors.append("The hand is neither empty nor holding anything.")
    if len(held) > 1:
        errors.append(f"The hand is holding more than one block: {', '.join(held)}.")

    return errors