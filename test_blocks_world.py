"""Sanity checks for blocks_world.py, using the ground truth from the test set."""
import json
from pathlib import Path

from unified_planning.io import PDDLReader
from unified_planning.shortcuts import get_environment

from blocks_world import normalise, to_pddl, validate_positions
from check_state import check_blocksworld_state
from pipeline import DOMAIN_FILE, plan_and_validate

get_environment().credits_stream = None
domain_text = Path(DOMAIN_FILE).read_text()

# 1. Every ground-truth task should turn into PDDL that parses, passes the checker,
#    and has a valid plan.
tasks = json.loads(Path("tasks/blocksworld_tasks.json").read_text())
for task in tasks:
    init, goal = normalise(task["init"], task["goal"])
    assert validate_positions(init, goal) == [], task["id"]
    pddl = to_pddl(init, goal, name=task["id"])
    problem = PDDLReader().parse_problem_string(domain_text, pddl)
    assert check_blocksworld_state(problem) == [], task["id"]
    found, valid = plan_and_validate(problem, verbose=False)
    print(f"{task['id']}: PDDL ok, plan found={found}, valid={valid}")

# 2. Bad descriptions should be caught with clear messages
bad_cases = {
    "two blocks on one": ({"A": "C", "B": "C", "C": "table"}, [["A", "B"]]),
    "loop": ({"A": "B", "B": "A"}, [["A", "B"]]),
    "unknown support": ({"A": "floor"}, [["A", "table"]]),
    "unknown goal block": ({"A": "table"}, [["Z", "A"]]),
}
for name, (init, goal) in bad_cases.items():
    errors = validate_positions(*normalise(init, goal))
    print(f"\n{name}:")
    for e in errors:
        print("  -", e)
        