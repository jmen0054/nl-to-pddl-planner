import sys

from unified_planning.io import PDDLReader
from unified_planning.shortcuts import OneshotPlanner, PlanValidator, get_environment

from check_state import check_blocksworld_state

# Hide the library's credits message so the output stays clean
get_environment().credits_stream = None

DOMAIN_FILE = "pddl/blocksworld_domain.pddl"

# Use the problem file given on the command line, or problem_01 by default
problem_file = sys.argv[1] if len(sys.argv) > 1 else "pddl/problem_01.pddl"
print("Problem file:", problem_file)

# 1. Load the domain (rules) and problem (start + goal) from PDDL
reader = PDDLReader()
problem = reader.parse_problem(DOMAIN_FILE, problem_file)
print("Problem loaded:", problem.name)

# 2. Check that the start state describes a possible world
errors = check_blocksworld_state(problem)
if errors:
    print("State check: FAILED")
    for error in errors:
        print("  -", error)
    print("Not planning, because the start state describes an impossible world.")
    sys.exit(1)
print("State check: OK")

# 3. Ask the planner to find a plan
with OneshotPlanner(name="pyperplan") as planner:
    result = planner.solve(problem)

print("Planner status:", result.status.name)

# 4. Print the plan and validate it
if result.plan is None:
    print("No plan found.")
else:
    print("Plan:")
    for step, action in enumerate(result.plan.actions, start=1):
        print(f"  {step}. {action}")

    with PlanValidator(problem_kind=problem.kind, plan_kind=result.plan.kind) as validator:
        validation = validator.validate(problem, result.plan)

    print("Validation:", validation.status.name)