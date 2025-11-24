# Copilot / AI Agent Instructions — GHIN app

This repository is a small, single-file Python utility that calls the GHIN API. The goal of these instructions is to help an AI coding agent become productive quickly by describing the runtime flow, existing patterns, discovered pitfalls, and exact commands to run or validate changes.

1) Repo big-picture
- **Single script:** The entire project is implemented in `ghin.py` (top-level). There is no package structure, tests, or CI present.
- **Primary flow:** `login(username,password)` -> obtain token -> `get_golfer(ghin, token)` and `get_scores(ghin, token)` -> various print helpers format output. See functions at the top of `ghin.py` for the flow.

2) How to run locally
- **Python + requests:** Script imports `requests`, so ensure the runtime has it installed. Minimal run steps:
  - Create a venv and install `requests`:
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    pip install requests
    python3 ghin.py
    ```
  - There is no `requirements.txt` or tests directory in the repo.

3) Discoverable conventions & patterns (in-repo specifics)
- **Flexible key lookups:** `print_scores` uses tuples of candidate keys (e.g. `date_keys = ('date_played','played_on',...)`) to account for varying API responses. When adding parsing logic, follow this same tolerant pattern (search `date_keys` / `score_keys` in `ghin.py`).
- **Scorecard formatting:** `print_scorecard(hole_details)` prints a fixed column layout and computes totals; prefer reusing this function when rendering hole-by-hole data.

4) Important integration points & external dependencies
- **GHIN API endpoints:** Hardcoded endpoints used in the script:
  - `https://api.ghin.com/api/v1/golfer_login.json` (POST)
  - `https://api.ghin.com/api/v1/golfers/search.json` (GET)
  - `https://api.ghin.com/api/v1/scores/search.json` (GET)
- **Auth flow:** `login()` returns `golfer_user_token` which is passed as a Bearer token in requests. Token retrieval and header building happens in `login()` and the `get_*` helpers.

5) Security / secrets (explicit, discoverable)
- **Credentials present in repo:** `ghin.py` currently contains `username` and `password` top-level variables (plain text). Treat this as a discovered secret. Do NOT commit new secrets. If you need to change credentials, prefer environment variables (e.g. `os.environ['GHIN_USER']`) and note this is a repo-level improvement request, not implemented here.

6) Known issues & gotchas (what I found by reading `ghin.py`)
- **Inconsistent field names:** API responses vary — code already checks several candidate keys. When extracting fields, prefer the same `next((s.get(k) ...), None)` pattern.
- **Likely runtime errors:** There are places where variables are used but not defined consistently:
  - The code prints `score_str2`, assigns `first_hole = score_str2[0]`, then iterates `for h in hole_details:` — but `hole_details` isn't defined in that scope. Expect `NameError` unless `hole_details` is corrected to the right variable (likely the parsed `score_str2` list). Search for `hole_details` usage in `ghin.py`.
- **Indexing assumptions:** The script prints `scores[0]` and then proceeds to assume a shape; if API returns an empty list this will raise an IndexError.

7) Editing and testing guidance for agents
- **Small, iterative changes:** Run `python3 ghin.py` after edits. Since there are no unit tests, rely on manual runs and observe stdout/errors.
- **Add requirements if you add deps:** If new packages are introduced, add a `requirements.txt` (single-line per package) so humans can reproduce the environment.
- **Avoid committing secrets:** If you remove the hard-coded credentials and replace them with env vars, update `ghin.py` and mention that in your commit message; do not add real credentials to commits.

8) Files to inspect when working here
- `ghin.py` — main and only source of truth. Inspect this to understand data shapes, keys used, and output formatting.

9) Suggested next small improvements (for a human to approve)
- Replace plaintext credentials with `os.environ` usage and document `.env.example` (do not commit secrets).
- Add a minimal `requirements.txt` with `requests`.
- Add a small smoke test or `--dry-run` flag to avoid accidental API calls during development.

If anything in these notes is unclear or you'd like the agent to also implement one of the suggested improvements (eg. move credentials to env, add `requirements.txt`, or fix the `hole_details` bug), tell me which change to make and I'll update the repo accordingly.
