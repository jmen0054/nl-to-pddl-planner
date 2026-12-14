import re
from pathlib import Path

import ollama

MODEL = "qwen2.5-coder:3b"

# The rules of the world, which the LLM needs to see to write a matching problem
domain_text = Path("pddl/blocksworld_domain.pddl").read_text()

# The task in plain English (same as problem_01.pddl, so we can compare)
task = (
    "There are three blocks: A, B and C. "
    "Block C is on top of block A. Blocks A and B are on the table. "
    "The robot hand is empty. "
    "Goal: build a tower with A on top of B, and B on top of C."
)

system_prompt = (
    "You are an expert in PDDL. Given a PDDL domain and a task described in "
    "natural language, write the matching PDDL problem file. "
    "Use only predicates and types from the domain. "
    "Output ONLY the PDDL problem, with no explanation."
)

user_prompt = f"""Domain:
{domain_text}

Task:
{task}

Write the PDDL problem file. Use (:domain blocksworld)."""


def extract_pddl(text):
    """Pull the PDDL out of the model's reply, removing ``` code fences if present."""
    match = re.search(r"```(?:pddl|lisp)?\s*(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    start = text.find("(define")
    return text[start:].strip() if start != -1 else text.strip()


response = ollama.chat(
    model=MODEL,
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ],
    options={"temperature": 0},
)

raw_reply = response["message"]["content"]
problem_pddl = extract_pddl(raw_reply)

print("=== Raw model reply ===")
print(raw_reply)
print("\n=== Extracted PDDL ===")
print(problem_pddl)

# Save it so we can feed it to the planner in the next step
out_dir = Path("pddl/generated")
out_dir.mkdir(parents=True, exist_ok=True)
out_path = out_dir / "problem_llm_01.pddl"
out_path.write_text(problem_pddl)
print(f"\nSaved to {out_path}")