import csv
import json
from pathlib import Path

from check_state import get_true_facts
from pipeline import DOMAIN_FILE, MAX_ATTEMPTS, generate_with_repair, plan_and_validate

TASKS_FILE = "tasks/blocksworld_tasks.json"
RESULTS_FILE = "results/results.csv"


# ---------- Ground truth -> sets of facts ----------

def truth_init_facts(task):
    """Turn the ground-truth positions into the full set of true start facts."""
    init = {b.lower(): s.lower() for b, s in task["init"].items()}
    facts = set()
    for block, support in init.items():
        if support == "table":
            facts.add(("ontable", block))
        elif support == "hand":
            facts.add(("holding", block))
        else:
            facts.add(("on", block, support))

    # A block is clear if it is not held and nothing sits on it
    covered = {s for s in init.values() if s not in ("table", "hand")}
    for block, support in init.items():
        if support != "hand" and block not in covered:
            facts.add(("clear", block))

    if "hand" not in init.values():
        facts.add(("handempty",))
    return facts


def truth_goal_facts(task):
    """Turn the ground-truth goal pairs into a set of goal facts."""
    facts = set()
    for top, bottom in task["goal"]:
        if bottom.lower() == "table":
            facts.add(("ontable", top.lower()))
        else:
            facts.add(("on", top.lower(), bottom.lower()))
    return facts


# ---------- LLM problem -> sets of facts ----------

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
        return "parse_error"
    if attempt["errors"]:
        return "inconsistent"
    if get_true_facts(problem) != truth_init_facts(task):
        return "wrong"
    if llm_goal_facts(problem) != truth_goal_facts(task):
        return "wrong"
    return "correct"


# ---------- Run everything ----------

def run(conditions):
    domain_text = Path(DOMAIN_FILE).read_text()
    tasks = json.loads(Path(TASKS_FILE).read_text())
    rows = []

    for use_few_shot in conditions:
        label = "few-shot" if use_few_shot else "zero-shot"
        print(f"\n===== {label} =====")
        out_dir = Path("results/outputs") / label
        out_dir.mkdir(parents=True, exist_ok=True)

        for task in tasks:
            attempts = generate_with_repair(
                domain_text, task["description"],
                use_few_shot=use_few_shot, max_attempts=MAX_ATTEMPTS, verbose=False,
            )

            # Save every attempt, with its errors as PDDL comments at the top
            for i, a in enumerate(attempts, start=1):
                if a["errors"]:
                    header = "".join("; ERROR: " + e.replace("\n", "\n; ") + "\n" for e in a["errors"])
                else:
                    header = "; CHECK OK\n"
                (out_dir / f"{task['id']}_attempt{i}.pddl").write_text(header + a["text"] + "\n")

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
    print(f"{'condition':12s} {'no repair':>10s} {'with repair':>12s} {'valid plan, wrong problem':>27s}")
    for label in sorted({r["condition"] for r in rows}):
        sub = [r for r in rows if r["condition"] == label]
        n = len(sub)
        first = sum(r["first_attempt"] == "correct" for r in sub)
        final = sum(r["after_repair"] == "correct" for r in sub)
        silent = sum(r["after_repair"] == "wrong" and r["plan_valid"] for r in sub)
        print(f"{label:12s} {first:>6d}/{n:<3d} {final:>8d}/{n:<3d} {silent:>23d}/{n:<3d}")


if __name__ == "__main__":
    rows = run(conditions=[False, True])

    Path(RESULTS_FILE).parent.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nSaved detailed results to {RESULTS_FILE}")

    summarise(rows)