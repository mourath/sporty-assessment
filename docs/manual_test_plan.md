ID and Title
Priority: Critical / High / Medium / Low
Risk Rationale: Use it to show you understand which risks drive your test selection.
Steps
Expected Result


## TP-01 - Place a valid single bet end to end
- Priority: Critical
- Risk rationale: This is the revenue and critical flow. It covers the selected market, stake entry, loading state, receipt, balance deduction and return to a clean slip.
- Preconditions: Shared setup.
- Steps:
  1. Select `Lyon vs Marseille` game and select home (2.50) on the reference market.
  2. Enter a stake of `10.00`. Check the slip shows `Total Stake €10.00` and `Potential Payout €25.00`.
  3. Click Place Bet and watch the button.
  4. On the receipt, check all six fields the spec requires: bet ID, match details, selection, stake, odds at placement, potential payout, plus the placement timestamp.
  5. Close the receipt.
- Expected result: The button shows `Placing...` while in flight, the receipt appears on success and reads `Lyon vs Marseille` / stake €10.00 / odds 2.45 / potential payout €25.00, closing it clears the selection and stake.


## TP-02 - Select odds and replace the active selection

- Priority: High
- Risk rationale: The bet slip supports one active selection only. A broken replacement rule creates inconsistent bets and wrong payouts.
- Preconditions: In Shared setup.
- Steps:
  1. On the reference market, click `1` (home, 2.45) and confirm the button is highlighted and the slip counter reads 1.
  2. Click `2` (away, 2.80) on the same card.
  3. Click `X` on a *different* match card.
- Expected result: Each click replaces the previous selection. The slip counter stays at 1, and the slip's odds and potential payout follow the latest choice.

## TP-03 - Attempt to place a single bet on a past event
- Priority: Critical
- Risk rationale: Betting on an event that has already finished should be blocked. Allowing this creates invalid bets, incorrect settlement behaviour, and potential financial and audit issues.
- Preconditions: Shared setup.
- Steps:
  1. Open a match that has already finished and select a market/selection that is still visible.
  2. Enter a stake of `10.00`.
  3. Click Place Bet.
- Expected result: The system should prevent the bet from being placed. It should display a clear validation message such as `This event has already finished` or an equivalent error, and no bet should be created or the balance debited.


## TP-04 - Filter matches using calendar
- Priority: High
- Risk rationale: The calendar filter is a core navigation feature. If the visible results and the page counter become inconsistent, users may believe they are seeing the wrong set of matches and may miss or misinterpret the available events.
- Preconditions: Shared setup.
- Steps:
  1. Open the calendar filter.
  2. Select the date `02/09/2026 - 18/09/206`.
  3. Confirm the matches shown in the list for that selected date.
  4. Verify the page counter/total matches indicator.
- Expected result: The list of displayed matches should match the selected date, and the page counter should update to reflect the actual number of matches shown after filtering.

### TP-05 - Place a 150.00 bet
- Priority: High
- Risk rationale: Stake limits are a business rule that protects both the platform and the customer. A broken limit check can allow invalid bets above the permitted maximum.
- Preconditions: Shared setup.
- Steps:
  1. Select a valid match and market.
  2. Enter a stake of `150.00`.
  3. Click Place Bet.
- Expected result: The system should reject the bet and display a clear validation message such as `Maximum stake is €100.00`. No bet should be created and the balance should remain unchanged.


### TP-06 - Filter matches using odds range
- Priority: Medium
- Risk rationale: Odds-range filtering is an important usability and discoverability feature. If it behaves incorrectly, users may miss relevant matches or see the wrong market set.
- Preconditions: Shared setup.
- Steps:
  1. Open the odds range filter.
  2. Set the minimum odds value to `2` and the maximum odds value to `6`.
  3. Apply the filter.
  4. Review the resulting list of matches.
- Expected result: Only matches whose odds fall within the selected range of `2` to `6` should be displayed. The filtered results should be consistent with the selected range and the page should reflect the updated set of matches.