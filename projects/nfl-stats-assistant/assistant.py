"""Ask an NFL question in plain English.

Run: uv run python assistant.py "Who ran for the most yards in 2020?"
Each run costs money. Add --model claude-haiku-5-5 for the cheapest model.
"""

import argparse
import json
from dataclasses import dataclass, field
from pathlib import Path

import anthropic

from db import QueryError, run_query

HERE = Path(__file__).parent
MAX_STEPS = 10  # most times we'll call Claude for one question

NO_QUERY = ("You replied without running a query. Use query_database now, then answer the question. "
            "If you think the data can't answer it, run a query that confirms that.")

UNFINISHED = "Your last reply was cut off partway through. Send the complete answer."

# Dollars per million tokens (input, output), from Anthropic's price list
PRICES = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}

# 1. What Claude is told: your instructions, then the description of the tables
SYSTEM = (HERE / "instructions.md").read_text() + "\n\n" + (HERE / "schema.md").read_text()

# 2. What Claude can do: ask us to run a query
TOOLS = [{
    "name": "query_database",
    "description": "Run one read-only DuckDB SELECT on the NFL database. Returns up to 50 rows.",
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {"sql": {"type": "string", "description": "A single SELECT statement"}},
        "required": ["sql"],
        "additionalProperties": False,
    },
}]

# 3. The shape of the final reply, so the grader can tell an answer from "not in the data"
REPLY_FORMAT = {
    "type": "json_schema",
    "schema": {
        "type": "object",
        "properties": {
            "answered": {"type": "boolean", "description": "False if the database can't answer the question"},
            "answer": {"type": "string", "description": "The reply to show the user"},
        },
        "required": ["answered", "answer"],
        "additionalProperties": False,
    },
}


@dataclass
class Reply:
    answer: str = ""
    answered: bool = False
    error: str = ""  # set when the run failed, so a failure never looks like "not in the data"
    queries: list = field(default_factory=list)
    sent_back: int = 0  # times its final reply was rejected: no query run, or cut off
    cost: float = 0.0


def run_tool(sql):
    """Run Claude's query. Returns (text for Claude to read, whether it failed)."""
    try:
        columns, rows, cut_off = run_query(sql)
    except QueryError as e:
        return f"Query failed: {e}", True
    lines = [" | ".join(columns)] + [" | ".join(str(v) for v in row) for row in rows]
    if cut_off:
        lines.append(f"(only the first {len(rows)} rows are shown)")
    return "\n".join(lines), False


def is_complete(answer):
    """A finished reply ends with sentence punctuation, perhaps inside a quote or bracket."""
    return answer.rstrip().rstrip("\"')]”’*").endswith((".", "!", "?"))


def ask(question, model="claude-opus-5-5", client=None, show=lambda text: None):
    """Send a question to Claude, running the queries it asks for until it answers."""
    client = client or anthropic.Anthropic()
    price_in, price_out = PRICES[model]
    reply = Reply()
    messages = [{"role": "user", "content": question}]

    for _ in range(MAX_STEPS):
        # A. Send the whole conversation so far. Claude remembers nothing between calls.
        response = client.messages.create(
            model=model,
            max_tokens=16000,
            system=SYSTEM,
            tools=TOOLS,
            messages=messages,
            output_config={"effort": "medium", "format": REPLY_FORMAT},
        )
        reply.cost += (response.usage.input_tokens * price_in + response.usage.output_tokens * price_out) / 1e6

        # B. Finished? Read the answer and stop, unless it never looked at the data.
        if response.stop_reason == "end_turn" and not reply.queries:
            reply.sent_back += 1
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": NO_QUERY})
            continue
        if response.stop_reason == "end_turn":
            final = json.loads(next(b.text for b in response.content if b.type == "text"))
            if not is_complete(final["answer"]) and reply.sent_back < 3:
                reply.sent_back += 1
                messages.append({"role": "assistant", "content": response.content})
                messages.append({"role": "user", "content": UNFINISHED})
                continue
            reply.answer, reply.answered = final["answer"], final["answered"]
            return reply

        # C. Anything else that isn't a query request is a failure, such as a reply cut short.
        if response.stop_reason != "tool_use":
            reply.error = f"stopped early: {response.stop_reason}"
            return reply

        # D. Run each query Claude asked for, and add its request and our results to the conversation.
        results = []
        for block in response.content:
            if block.type == "tool_use":
                sql = block.input["sql"]
                reply.queries.append(sql)
                text, failed = run_tool(sql)
                show(f"\n--- query {len(reply.queries)} ---\n{sql}\n\n{text}")
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": text, "is_error": failed})
        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": results})

    reply.error = f"no answer after {MAX_STEPS} steps"
    return reply


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--model", choices=PRICES, default="claude-opus-5-5")
    args = parser.parse_args()
    try:
        r = ask(args.question, args.model, show=print)
    except anthropic.AuthenticationError:
        raise SystemExit("Not signed in. Run: ant auth login")
    except anthropic.RateLimitError:
        raise SystemExit("Too many requests right now. Try again in a minute.")
    except anthropic.APIStatusError as e:
        raise SystemExit(f"Claude returned an error: {e.message}")
    except anthropic.APIConnectionError:
        raise SystemExit("Couldn't reach Claude. Check your internet connection.")
    print(f"\n=== answer ===\n{r.error or r.answer}")
    print(f"\n{len(r.queries)} queries, about ${r.cost:.3f}")
