"""Grade replies. To check the questions themselves, run: uv run python check.py [questions_fresh.toml]"""

import re
import sys
import tomllib
from pathlib import Path

from db import run_query


def load(name="questions.toml"):
    return tomllib.loads((Path(__file__).parent / name).read_text())["question"]


def contains(text, options):
    """True if any "|"-separated option appears as a whole word or number."""
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text)  # 5,477 -> 5477
    # A number can't follow a decimal point, but a name can follow an initial, as in A.Peterson
    return any(re.search(rf"(?<!\w)(?<!\d\.){re.escape(o)}(?!\w|\.\d)", text, re.IGNORECASE)
               for o in options.split("|"))


def grade(question, reply, answered):
    """Return the problems with a reply; an empty list means it passed.

    `answered` is False when the assistant says the data can't answer the question.
    """
    if not question.get("answerable", True):
        return ["answered a question the data can't answer"] if answered else []
    if not answered:
        return ["said it couldn't answer"]
    return [f"missing {e}" for e in question["expect"] if not contains(reply, e)]


if __name__ == "__main__":
    bad, questions = 0, load(*sys.argv[1:2])
    for q in questions:
        if "review" in q:
            print(f"  --  {q['id']} (graded by a person)")
            continue
        if not q.get("answerable", True):
            print(f"  --  {q['id']} (should be declined)")
            continue
        _, rows, _ = run_query(q["sql"])
        reply = " ".join(str(v).split(".")[-1] if re.match(r"[A-Z]\.", str(v)) else str(v) for r in rows for v in r)
        problems = grade(q, reply, True)
        bad += bool(problems)
        print(f"{'FAIL' if problems else '  ok'}  {q['id']}: {reply} {problems or ''}")
    print(f"\n{len(questions)} questions, {bad} with a wrong expected answer")
    raise SystemExit(bool(bad))
