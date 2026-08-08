# Sports Betting QA Assessment

Submission pack for QA assignment: manual test design  and a Python automation project covering the UI and the API.

## What is included

- `docs/manual-test-plan.md` - prioritized manual scenarios for the feature
- `docs/manual-execution-report.md` - execution notes and defects found
- `docs/strategy-and-recommendations.md` - automation scale recommendations

Start with the execution report if you only read one - two of the defects are
Critical money-integrity bugs on `POST /api/place-bet`.

## Automation stack

- Python 3.10+ (developed and run on 3.14; 3.10 is the floor because the code uses `dataclass(slots=True)`)
- Pytest
- Selenium WebDriver
- requests
- Desktop Chrome, latest stable

## Setup

```bash
in project folder

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```


## Run the tests

```bash
in project folder

pytest -m api      # the API check - no browser needed, ~2s
pytest -m ui       # the browser journey - needs Chrome, ~13s
pytest             # both
```

Expected result against the app as it stands: **2 passed**.

## Why only two tests

One per layer, each earning its place:

- `tests/ui` places a real bet in Chrome, in five steps: select odds, stake it
  and check the slip prices it, submit, check the receipt is for that bet, and
  confirm the server really debited the stake. If this goes red, nobody can bet.
- `tests/api` posts a stake below the €1.00 minimum at `POST /api/place-bet` and
  expects 422 `invalid_stake_min`. The browser hides that rule behind a disabled
  button, so this is the only way to see whether the server enforces it or just
  trusts the client.

