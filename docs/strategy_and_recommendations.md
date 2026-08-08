# Strategy and Recommendations

## Why these two automated layers

1. **UI (`tests/ui`)** covers the highest-value business journey end to end in the browser, in five steps: select odds, type a stake and check the slip prices it, submit, check the receipt is for that bet, and confirm the stake was really debited. One assertion per step, so a failure names the step that broke.
2. **API (`tests/api`)** posts a stake below the €1.00 minimum straight at `POST /api/place-bet` and checks it comes back 422 `invalid_stake_min`. The browser greys out Place Bet for that value, so from the UI alone you cannot tell whether the server enforces the rule or just trusts the client .

## What left manual

- Filter edge cases, because they are useful exploratory checks but are less critical than the placement path.
- Cross-browser and responsive checks, since the spec puts mobile UX out of scope and pins the platform to desktop web.

## Recommendations if the project scales

1. Add a CI job that runs the API test on every pull request and the Selenium journey on merge to main.
2. Widen the API layer into the full validation matrix - minimum, maximum, precision, non-numeric and missing stake, unknown match, missing selection, missing `x-user-id`. Each is a couple of lines and runs in milliseconds. They are out of this submission to keep it readable, not because they are low value, and CI is the point at which they start paying for themselves.
3. Introduce contract tests for `/api/matches`, `/api/balance`, and `/api/place-bet` so schema drift is caught before UI failures appear.
4. Seed deterministic test users and balances for the test environment.
