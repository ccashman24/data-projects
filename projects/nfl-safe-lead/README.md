# When is an NFL lead safe?

**Finding:** With 5 minutes left, an NFL team needs a 9-point lead to be 95% safe if it has the ball, and 12 points if it doesn't.

![The lead you need to be 95% safe](figures/safe_lead.png)

## Question

For a given lead and time left, how often does the leading team win, and when does that reach 95%?

## Data

[nflverse](https://github.com/nflverse/nflverse-data) play-by-play, 2010 to 2025 seasons including playoffs (4,363 games). One row per play. Downloaded 2026-12-19 with `sh get_data.sh` (about 334 MB, not in git). Licensed CC BY 4.0, so credit nflverse when sharing results.

Betting lines in the source files are not used.

## Method

`sql/snapshots.sql` records the score and possession at each minute of regulation, using the first scrimmage play at or after that point. The notebook then measures how often the leading team won. Ties count as half a win.

The win probability model is a logistic regression on the margin, time left, possession, field position, down, distance and timeouts. It was trained on 2010-2021 and chosen over boosted trees on 2022-2023. After refitting on 2010-2023, it was tested once on 2024-2025. Tied games are left out of the model.

## Results

On the 2024-2025 test seasons (569 games), the model beat a simple lookup table of lead and time. Lower Brier scores are better.

| Method | Brier score | Model's improvement (95% interval) |
| --- | --- | --- |
| Win probability model | 0.1685 | |
| Table with possession | 0.1711 | 0.0026 (0.0002 to 0.0050) |
| Simple table | 0.1730 | 0.0045 (0.0020 to 0.0069) |

Its probabilities held up: when it gave a team about 85%, that team won 87% of the time.

![Model calibration](figures/calibration.png)

How often leads of each size have held since 2010:

![How often the leading team won](figures/lead_heatmap.png)

## Limitations

- Neither the table nor the model knows how good the teams are.
- The 95% curve describes one standard situation: 1st-and-10 at the offense's own 30, with three timeouts each.
- The model is too confident in one late spot: up 4 to 7 without the ball with 2 minutes left, it says 78%, but teams won 72%.
- Snapshots from the same game are related, so the number of games matters more than the number of rows.

## Reproduce

Run `sh get_data.sh`, then run `analysis.ipynb` top to bottom.
