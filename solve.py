from unified_planning.io import PDDLReader
from unified_planning.shortcuts import OneshotPlanner, PlanValidator, get_environment

# Hide the library's credits message so the output stays clean
get_environment().credits_stream = None

# 1. Load the domain (rules) and problem (start + goal) from PDDL
reader = PDDLReader()
problem = reader.parse_problem(
    "pddl/blocksworld_domain.pddl",
    "pddl/problem_01.pddl",
)

print("Problem loaded:", problem.name)

# 2. Ask the planner to find a plan
with OneshotPlanner(name="pyperplan") as planner:
    result = planner.solve(problem)

print("Planner status:", result.status.name)

# 3. Print the plan and validate it
if result.plan is None:
    print("No plan found.")
else:
    print("Plan:")
    for step, action in enumerate(result.plan.actions, start=1):
        print(f"  {step}. {action}")

    with PlanValidator(problem_kind=problem.kind, plan_kind=result.plan.kind) as validator:
        validation = validator.validate(problem, result.plan)

    print("Validation:", validation.status.name)