# Data projects

Personal portfolio projects, separate from the owner's day job. Only use public or personal data, never employer data.

- Each project lives in `projects/<kebab-case-name>/`, copied from `projects/_template/`.
- One shared uv environment at the root: use `uv add` and `uv run`, not pip.
- Never modify files in `data/raw/`. Write cleaned data to `data/processed/`. Both are gitignored, so record the source, license and download steps in the project README.
- Notebooks must run top to bottom from a fresh kernel. Paths are relative to the project folder.
- Use DuckDB for SQL; keep longer queries in `sql/`.
- A finished project has a complete README (question, data, method, finding, limitations), a key chart in `figures/`, and a row in the root README.
