import re
import sys
from pathlib import Path

import ollama
from unified_planning.io import PDDLReader
from unified_planning.shortcuts import OneshotPlanner, PlanValidator, get_environment

from check_state import check_blocksworld_state

get_environment().credits_stream = None

MODEL = "qwen2.5-coder:3b"
DOMAIN_FILE = "pddl/blocksworld_domain.pddl"
MAX_ATTEMPTS = 3

SYSTEM_PROMPT = (
    "You are an expert in PDDL. Given a PDDL domain and a task described in "
    "natural language, write the matching PDDL problem file. "
    "Use only predicates and types from the domain. "
    "Output ONLY the PDDL problem, with no explanation."
)

# Few-shot example: one worked task + correct answer, shown to the model before the real task.
# Uses different blocks (D, E, F) so the model can't just copy the answer.
USE_FEW_SHOT = True

EXAMPLE_TASK = (
    "There are three blocks: D, E and F. "
    "Block E is on top of block F. Blocks D and F are on the table. "
    "The robot hand is empty. "
    "Goal: build a tower with F on top of D, and D on top of E."
)

EXAMPLE_PDDL = """(define (problem example-def)
  (:domain blocksworld)
  (:objects D E F - block)
  (:init
    (on E F)
    (ontable F)
    (ontable D)
    (clear E)
    (clear D)
    (handempty))
  (:goal
    (and (on F D)
         (on D E))))"""


def ask_llm(messages):
    """Send the conversation so far to the local model and return its reply text."""
    response = ollama.chat(model=MODEL, messages=messages, options={"temperature": 0})
    return response["message"]["content"]


def extract_pddl(text):
    """Pull the PDDL out of the model's reply, removing ``` code fences if present."""
    match = re.search(r"```(?:pddl|lisp)?\s*(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    start = text.find("(define")
    return text[start:].strip() if start != -1 else text.strip()


def load_and_check(domain_text, problem_text):
    """Try to parse the problem and check its start state.

    Returns (problem, errors). If errors is empty, the problem is ready to plan.
    """
    try:
        problem = PDDLReader().parse_problem_string(domain_text, problem_text)
    except Exception as e:
        return None, [f"The PDDL could not be parsed: {e}"]
    return problem, check_blocksworld_state(problem)


def generate_with_repair(domain_text, task, use_few_shot=USE_FEW_SHOT,
                         max_attempts=MAX_ATTEMPTS, verbose=True):
    """Ask the LLM for a problem file, feeding back errors until it passes or we give up.

    Returns a list of attempts. Each attempt is a dict with keys
    'problem' (parsed problem or None), 'text' (the PDDL) and 'errors' (list).
    The last attempt in the list is the final answer.
    """

    def make_request(t):
        return (f"Domain:\n{domain_text}\n\nTask:\n{t}\n\n"
                "Write the PDDL problem file. Use (:domain blocksworld).")

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Show the worked example as if it were an earlier question and a perfect answer
    if use_few_shot:
        messages.append({"role": "user", "content": make_request(EXAMPLE_TASK)})
        messages.append({"role": "assistant", "content": EXAMPLE_PDDL})

    messages.append({"role": "user", "content": make_request(task)})

    attempts = []
    for attempt in range(1, max_attempts + 1):
        reply = ask_llm(messages)
        problem_text = extract_pddl(reply)
        problem, errors = load_and_check(domain_text, problem_text)
        attempts.append({"problem": problem, "text": problem_text, "errors": errors})

        if verbose:
            print(f"\n--- Attempt {attempt} ---")
            print(problem_text)
            print("Check: OK" if not errors else "Check: FAILED")
            for error in errors:
                print("  -", error)

        if not errors:
            break

        # Feed the model its own answer plus the errors, and ask for a fix
        messages.append({"role": "assistant", "content": reply})
        feedback = (
            "Your problem file has these mistakes:\n"
            + "\n".join(f"- {e}" for e in errors)
            + "\n\nRe-read the task and write the corrected PDDL problem file. "
              "Output ONLY the PDDL problem."
        )
        messages.append({"role": "user", "content": feedback})

    return attempts


def plan_and_validate(problem, verbose=True):
    """Solve the problem and independently validate the plan.

    Returns (plan_found, plan_valid).
    """
    with OneshotPlanner(name="pyperplan") as planner:
        result = planner.solve(problem)
    if verbose:
        print("\nPlanner status:", result.status.name)
    if result.plan is None:
        if verbose:
            print("No plan found.")
        return False, False
    with PlanValidator(problem_kind=problem.kind, plan_kind=result.plan.kind) as validator:
        validation = validator.validate(problem, result.plan)
    if verbose:
        print("Plan:")
        for step, action in enumerate(result.plan.actions, start=1):
            print(f"  {step}. {action}")
        print("Validation:", validation.status.name)
    return True, validation.status.name == "VALID"


if __name__ == "__main__":
    domain_text = Path(DOMAIN_FILE).read_text()
    task = (
        "There are three blocks: A, B and C. "
        "Block C is on top of block A. Blocks A and B are on the table. "
        "The robot hand is empty. "
        "Goal: build a tower with A on top of B, and B on top of C."
    )

    attempts = generate_with_repair(domain_text, task)
    final = attempts[-1]
    if final["errors"]:
        print(f"\nGave up after {len(attempts)} attempts.")
        sys.exit(1)

    print(f"\nPassed the check after {len(attempts)} attempt(s).")
    plan_and_validate(final["problem"])