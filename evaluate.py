import csv
import json
from pathlib import Path

from blocks_world import goal_facts, init_facts
from check_state import get_true_facts
from pipeline import DOMAIN_FILE, MAX_ATTEMPTS, generate_with_repair, plan_and_validate
from structured_pipeline import generate_structured_with_repair

TASKS_FILE = "tasks/blocksworld_tasks.json"
RESULTS_FILE = "results/results.csv"

# Each condition: (label, generator function, use_few_shot)
CONDITIONS = [
    ("pddl zero-shot", generate_with_repair, False),
    ("pddl few-shot", generate_with_repair, True),
    ("json zero-shot", generate_structured_with_repair, False),
    ("json few-shot", generate_structured_with_repair, True),
]


# ---------- LLM problem -> goal facts ----------

def llm_goal_facts(problem):
    """Collect the goal facts from a parsed problem, unpacking any (and ...)."""
    facts = set()
    to_visit = list(problem.goals)
    while to_visit:
        g = to_visit.pop()
        if g.is_and():
            to_visit.extend(g.args)
        elif g.is_fluent_exp():
            facts.add((g.fluent().name, *(a.object().name for a in g.args)))
        else:
            facts.add(("unsupported", str(g)))  # e.g. (not ...) or (or ...)
    return facts


# ---------- Mark one attempt ----------

def grade(attempt, task):
    """Return a status for one attempt: parse_error, inconsistent, wrong or correct."""
    problem = attempt["problem"]
    if problem is None:
        # The JSON pipeline reports invalid descriptions before any PDDL exists
        return "inconsistent" if attempt.get("raw") is not None else "parse_error"
    if attempt["errors"]:
        return "inconsistent"
    if get_true_facts(problem) != init_facts(task["init"]):
        return "wrong"
    if llm_goal_facts(problem) != goal_facts(task["goal"]):
        return "wrong"
    return "correct"


# ---------- Run everything ----------

def save_attempts(attempts, out_dir, task_id):
    """Save every attempt, with its errors (and the raw JSON, if any) as comments."""
    for i, a in enumerate(attempts, start=1):
        if a["errors"]:
            header = "".join("; ERROR: " + e.replace("\n", "\n; ") + "\n" for e in a["errors"])
        else:
            header = "; CHECK OK\n"
        if a.get("raw") is not None:
            header += "; LLM JSON: " + a["raw"].strip().replace("\n", " ") + "\n"
        (out_dir / f"{task_id}_attempt{i}.txt").write_text(header + a["text"] + "\n")


def run(conditions):
    domain_text = Path(DOMAIN_FILE).read_text()
    tasks = json.loads(Path(TASKS_FILE).read_text())
    rows = []

    for label, generate, use_few_shot in conditions:
        print(f"\n===== {label} =====")
        out_dir = Path("results/outputs") / label.replace(" ", "_")
        out_dir.mkdir(parents=True, exist_ok=True)

        for task in tasks:
            attempts = generate(
                domain_text, task["description"],
                use_few_shot=use_few_shot, max_attempts=MAX_ATTEMPTS, verbose=False,
            )
            save_attempts(attempts, out_dir, task["id"])

            first_status = grade(attempts[0], task)
            final_status = grade(attempts[-1], task)

            plan_found = plan_valid = False
            if final_status in ("wrong", "correct"):
                plan_found, plan_valid = plan_and_validate(attempts[-1]["problem"], verbose=False)

            print(f"{task['id']} ({task['difficulty']}): first={first_status:12s} "
                  f"final={final_status:12s} attempts={len(attempts)} plan_valid={plan_valid}")

            rows.append({
                "condition": label,
                "task": task["id"],
                "difficulty": task["difficulty"],
                "first_attempt": first_status,
                "after_repair": final_status,
                "attempts": len(attempts),
                "plan_found": plan_found,
                "plan_valid": plan_valid,
            })
    return rows


def summarise(rows):
    print("\n===== Summary: tasks correct (out of each condition) =====")
    print(f"{'condition':16s} {'no repair':>10s} {'with repair':>12s} {'valid plan, wrong problem':>27s}")
    for label, _, _ in CONDITIONS:
        sub = [r for r in rows if r["condition"] == label]
        if not sub:
            continue
        n = len(sub)
        first = sum(r["first_attempt"] == "correct" for r in sub)
        final = sum(r["after_repair"] == "correct" for r in sub)
        silent = sum(r["after_repair"] == "wrong" and r["plan_valid"] for r in sub)
        print(f"{label:16s} {first:>6d}/{n:<3d} {final:>8d}/{n:<3d} {silent:>23d}/{n:<3d}")


if __name__ == "__main__":
    rows = run(CONDITIONS)

    Path(RESULTS_FILE).parent.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nSaved detailed results to {RESULTS_FILE}")

    summarise(rows)