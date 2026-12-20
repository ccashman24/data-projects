"""Run every test question, grade the replies and save the details. This costs money.

Run: uv run python evaluate.py [--model claude-haiku-5-5] [--budget 2.00]
"""

import argparse
import json
import time
from datetime import datetime
from pathlib import Path

import anthropic

from assistant import HERE, PRICES, Reply, ask
from check import grade, load

parser = argparse.ArgumentParser()
parser.add_argument("--model", choices=PRICES, default="claude-opus-5-5")
parser.add_argument("--budget", type=float, default=2.00, help="start no new question after spending this many dollars")
parser.add_argument("--questions", default="questions.toml", help="which question file to run")
parser.add_argument("--only", help="run just the question with this id")
args = parser.parse_args()

started = datetime.now()
out = HERE / "results" / f"{started:%Y-%m-%d_%H%M%S}_{args.model}.json"
out.parent.mkdir(exist_ok=True)
run = {"model": args.model, "question_file": args.questions, "started": started.isoformat(timespec="seconds"),
       "instructions": (HERE / "instructions.md").read_text(), "schema": (HERE / "schema.md").read_text(),
       "questions": []}
spent = 0.0

for q in [q for q in load(args.questions) if args.only in (None, q["id"])]:
    if spent >= args.budget:
        print(f"Stopped: reached the ${args.budget:.2f} budget.")
        break
    clock = time.time()
    try:
        r = ask(q["ask"], args.model)
    except anthropic.APIError as e:
        r = Reply(error=f"API error: {e}")
    spent += r.cost
    review = "review" in q and not r.error  # a person grades these, so `passed` stays null
    problems = [r.error] if r.error else [] if review else grade(q, r.answer, r.answered)
    run["questions"].append({
        "id": q["id"], "level": q["level"], "ask": q["ask"], "passed": None if review else not problems, "problems": problems,
        "answered": r.answered, "answer": r.answer, "queries": r.queries, "sent_back": r.sent_back,
        "cost": round(r.cost, 5), "seconds": round(time.time() - clock, 1)})
    out.write_text(json.dumps(run, indent=2))  # saved after every question, so a crash loses nothing
    print(f"{'FAIL' if problems else 'read' if review else 'pass'}  {q['level']:12}{q['id']:27}{len(r.queries)} queries  ${r.cost:.3f}  {'; '.join(problems)}", flush=True)

done = run["questions"]
print(f"\n{sum(d['passed'] is True for d in done)} of {sum(d['passed'] is not None for d in done)} passed, {sum(d['passed'] is None for d in done)} to grade by hand, about ${spent:.2f}, {sum(d['seconds'] for d in done):.0f} seconds")
print(f"Details: {out.relative_to(HERE)}")
