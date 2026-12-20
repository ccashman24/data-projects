# NFL stats assistant

**Status:** in progress. Next is a test on new questions that weren't used to improve the assistant.

**So far:** with a simple check in the code, Claude Haiku 5.5 answered all 20 test questions correctly in three runs, at about 2 cents a run. Claude Opus 5.5 also got all 20, in one run with an earlier version, for 49 cents.

## Question

Can an AI model answer plain-English NFL questions correctly by writing its own SQL, and how do we know when it's wrong?

## Data

[nflverse](https://github.com/nflverse/nflverse-data) play-by-play, 2010 to 2025 seasons including playoffs (4,363 games), licensed CC BY 4.0. It reuses the files downloaded for [NFL safe leads](../nfl-safe-lead/). Betting lines are left out.

## How it works

| File | Job |
| --- | --- |
| `sql/build_db.sql`, `build_db.py` | Build three tables: `games`, `team_games`, `plays` |
| `instructions.md` | Tells the model how to answer |
| `schema.md` | Describes the tables to the model |
| `db.py` | Runs one read-only `SELECT`, with a row and time limit |
| `assistant.py` | Sends a question to Claude and runs the queries it asks for |
| `questions.toml` | 20 test questions, two of which the data can't answer |
| `check.py` | Grades replies, and checks the reference queries |
| `evaluate.py` | Runs every question and saves each reply, query and cost in `results/` |

## Results

| Version | Model | Score by run |
| --- | --- | --- |
| First instructions | Opus 5.5 | 20 |
| First instructions | Haiku 5.5 | 17, 17, 20, 18 |
| Two stricter rules added | Haiku 5.5 | 18, 18, 18 |
| Query check in code, one question reworded | Haiku 5.5 | 20, 20, 20 |

- Telling Haiku to run a query before replying barely helped: it still sometimes gave up without one. Enforcing it in `assistant.py` fixed this. Across the last three runs it was sent back 6 times and then got all 6 right.
- "Most points in a regular season" was unclear, and Haiku often read it as one game. The question was reworded, so that gain isn't an improvement in the assistant.
- The grader first rejected correct names such as "A.Peterson". After the fix, the earlier runs were regraded.

## Limitations

- The assistant was improved on the same 20 questions it is scored on, so these scores may be too high for new questions.
- Opus ran only once, with the first version.
- Replies sometimes include details from the model's memory. The grader doesn't catch these.
- Player totals can differ slightly from official ones on plays with laterals.
- The grader looks for expected names and numbers, so a reply could contain them and still be worded wrongly.
- Team codes are current ones for every season: the Raiders are `LV` even in 2010.

## Reproduce

    sh ../nfl-safe-lead/get_data.sh
    uv run python build_db.py
    uv run python check.py
    uv run python assistant.py "Who ran for the most yards in 2020?"

The last command needs a Claude Console account (`ant auth login`) and costs a few cents.
