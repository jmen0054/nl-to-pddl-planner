"""Structured (neurosymbolic) pipeline.

The LLM only outputs JSON describing block positions and the goal.
Our code (blocks_world.py) checks it and writes the PDDL.
"""
import json
import sys
from pathlib import Path

import ollama
from unified_planning.io import PDDLReader
from unified_planning.shortcuts import get_environment

from blocks_world import normalise, to_pddl, validate_positions
from check_state import check_blocksworld_state
from pipeline import DOMAIN_FILE, MAX_ATTEMPTS, MODEL, plan_and_validate

get_environment().credits_stream = None

SYSTEM_PROMPT = (
    "You read descriptions of blocks on a table and output JSON only. "
    "Use exactly this format:\n"
    '{"init": {"<block>": "<what it is directly on>", ...}, '
    '"goal": [["<top>", "<bottom>"], ...]}\n'
    'In "init", list EVERY block once. Its value is the block it sits directly on, '
    'or "table", or "hand" if the robot is holding it.\n'
    'In "goal", each pair ["X", "Y"] means block X must end up directly on top of Y. '
    'Use "table" as Y if X must end up on the table. '
    "Only include what the goal asks for."
)

USE_FEW_SHOT = True

EXAMPLE_TASK = (
    "There are three blocks: D, E and F. "
    "Block E is on top of block F. Blocks D and F are on the table. "
    "The robot hand is empty. "
    "Goal: build a tower with F on top of D, and D on top of E."
)

EXAMPLE_JSON = '{"init": {"D": "table", "E": "F", "F": "table"}, "goal": [["F", "D"], ["D", "E"]]}'


def ask_llm_json(messages):
    """Ask the local model for a reply, forcing it to be valid JSON."""
    response = ollama.chat(model=MODEL, messages=messages, format="json",
                           options={"temperature": 0})
    return response["message"]["content"]


def json_to_problem(domain_text, reply):
    """Turn the model's JSON reply into a parsed PDDL problem.

    Returns (problem, pddl_text, errors). If errors is empty, the problem is ready to plan.
    """
    try:
        data = json.loads(reply)
    except json.JSONDecodeError as e:
        return None, reply, [f"Your reply was not valid JSON ({e})."]

    if not isinstance(data, dict) or "init" not in data or "goal" not in data:
        return None, reply, ['Your JSON must have exactly two keys: "init" and "goal".']

    try:
        init, goal = normalise(data["init"], data["goal"])
    except (AttributeError, TypeError, ValueError):
        return None, reply, ['"init" must be an object and "goal" a list of [top, bottom] pairs.']

    errors = validate_positions(init, goal)
    if errors:
        return None, reply, errors

    pddl = to_pddl(init, goal)
    problem = PDDLReader().parse_problem_string(domain_text, pddl)
    return problem, pddl, check_blocksworld_state(problem)  # extra safety check


def generate_structured_with_repair(domain_text, task, use_few_shot=USE_FEW_SHOT,
                                    max_attempts=MAX_ATTEMPTS, verbose=True):
    """Ask for JSON, check it, feed back errors. Returns a list of attempts
    (same format as pipeline.generate_with_repair, so evaluate.py can grade both)."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if use_few_shot:
        messages.append({"role": "user", "content": EXAMPLE_TASK})
        messages.append({"role": "assistant", "content": EXAMPLE_JSON})
    messages.append({"role": "user", "content": task})

    attempts = []
    for attempt in range(1, max_attempts + 1):
        reply = ask_llm_json(messages)
        problem, text, errors = json_to_problem(domain_text, reply)
        attempts.append({"problem": problem, "text": text, "errors": errors, "raw": reply})

        if verbose:
            print(f"\n--- Attempt {attempt} ---")
            print("LLM JSON:", reply.strip())
            print("Check: OK" if not errors else "Check: FAILED")
            for error in errors:
                print("  -", error)

        if not errors:
            break

        messages.append({"role": "assistant", "content": reply})
        messages.append({
            "role": "user",
            "content": "Your JSON has these mistakes:\n"
                       + "\n".join(f"- {e}" for e in errors)
                       + "\n\nRe-read the description and output the corrected JSON only.",
        })

    return attempts


if __name__ == "__main__":
    domain_text = Path(DOMAIN_FILE).read_text()
    task = (
        "There are three blocks: A, B and C. "
        "Block C is on top of block A. Blocks A and B are on the table. "
        "The robot hand is empty. "
        "Goal: build a tower with A on top of B, and B on top of C."
    )

    attempts = generate_structured_with_repair(domain_text, task)
    final = attempts[-1]
    if final["errors"]:
        print(f"\nGave up after {len(attempts)} attempts.")
        sys.exit(1)

    print(f"\nPassed after {len(attempts)} attempt(s). Generated PDDL:\n")
    print(final["text"])
    plan_and_validate(final["problem"])