# NFL stats assistant

**Finding:** On 10 new questions it was never tuned on, the assistant got 9 right with Claude Opus 5.5 (36 cents) and 8 with Claude Haiku 5.5 (1 cent). Both gave confident but wrong totals for a player whose name is spelled two ways in the data. Better table descriptions and a `players` table fixed that.

![Score and cost by model](figures/score_and_cost.png)

## Question

Can an AI model answer plain-English NFL questions correctly by writing its own SQL, and how do we know when it's wrong?

## Data

[nflverse](https://github.com/nflverse/nflverse-data) play-by-play, 2010 to 2025 seasons including playoffs (4,363 games), licensed CC BY 4.0. The player list supplies full names. It reuses the play-by-play files downloaded for [NFL safe leads](../nfl-safe-lead/). Betting lines are left out.

## How it works

| File | Job |
| --- | --- |
| `get_data.sh` | Downloads the play-by-play files and player list |
| `sql/build_db.sql`, `build_db.py` | Build four tables: `games`, `team_games`, `plays`, `players` |
| `instructions.md` | Tells the model how to answer |
| `schema.md` | Describes the tables to the model |
| `db.py` | Runs one read-only `SELECT`, with a row and time limit |
| `assistant.py` | Sends a question to Claude and runs the queries it asks for |
| `questions.toml` | 20 questions used while improving the assistant |
| `questions_fresh.toml` | 10 new questions, first run once per model |
| `check.py` | Grades replies, and checks the reference queries |
| `make_chart.py` | Draws the chart above from the saved results |
| `evaluate.py` | Runs every question and saves each reply, query and cost in `results/` |

## Results

### New questions, before any fixes

Each model ran once, with the assistant unchanged since the last tuning run. A person graded the five questions marked `review` in `questions_fresh.toml`.

| Question type | Opus 5.5 | Haiku 5.5 |
| --- | --- | --- |
| Multi-step stats | 4 of 4 | 4 of 4 |
| Vague | 2 of 3 | 1 of 3 |
| Trick | 3 of 3 | 3 of 3 |
| **Total** | **9 of 10** | **8 of 10** |

- Both models counted only "J.Allen" and missed the passes listed under "Jos.Allen", giving Josh Allen 212 regular-season passing touchdowns instead of 220.
- One Haiku reply was cut off after two words.
- Haiku's answer about Patrick Mahomes in 2015 was a close call. It said "0 interceptions", then explained that the data has no plays for him that year.

### After the fixes

The new questions exposed two problems. A `players` table and a rule to match on player ID fixed the name problem: 99 players appear under more than one spelling. `assistant.py` now also sends back replies that are cut off. Haiku then ran all 30 questions three times:

| Questions | Haiku 5.5, by run |
| --- | --- |
| First 20 | 20, 20, 20 |
| New 10 | 9, 9, 9 |

- Josh Allen's total was right in all three runs, and no final answer was cut off.
- These aren't fresh scores, because the fixes came from these questions.
- "Who's the most clutch kicker?" failed every time. The queries counted only the last two minutes of the overtime clock, missing 182 of 235 overtime field goal tries, and the replies didn't make that clear. After a note in `schema.md` explained the clock, Haiku was asked that question three more times and counted overtime correctly each time, and all three replies passed. Two replies named Matt Prater and one named Matt Gay, because each chose its own definition of clutch.

### Questions used for tuning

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

- The assistant was improved on the same 20 questions it is scored on, so those scores are too high for new questions.
- The new test is 10 questions, run once per model, which is too few to say which model is better.
- The new questions were drafted by an AI that had seen the assistant's earlier replies.
- Replies sometimes include details from the model's memory. The grader doesn't catch these.
- Player totals can differ slightly from official ones on plays with laterals.
- The grader looks for expected names and numbers, so a reply could contain them and still be worded wrongly.
- Team codes are current ones for every season: the Raiders are `LV` even in 2010.

## Reproduce

    sh get_data.sh
    uv run python build_db.py
    uv run python check.py
    uv run python assistant.py "Who ran for the most yards in 2020?"

The last command needs a Claude Console account (`ant auth login`) and costs a few cents.
