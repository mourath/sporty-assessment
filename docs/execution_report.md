### TP-01 - Place a valid single bet

Failed. The mechanics are fine - the button goes to `Placing...`, the receipt
appears, closing it clears the selection and stake, and the server does debit
the stake. What the user is *shown* is wrong in three places:

- the receipt names the teams in the wrong order (BUG-02)
- the receipt's potential payout is wrong (BUG-09)
- the balance in the header and slip never changes (BUG-10)

Placed €10.00 on Lyon vs Marseille home at 2.50. The slip showed
`Total Stake €10.00` / `Potential Payout €25.00`, which is correct. The receipt
then showed `Marseille vs Lyon`, odds `2.50`, payout `€20.00`. The balance still said €120.00 after I closed the receipt.


### TP-02 - Selection replacement

Passed, nothing to report. Clicked `1` on Manchester Utd vs Chelsea, then `2` on
the same card. The first button lost its selected styling, the second gained it,
and the slip counter stayed at 1 throughout.

### TP-03 - Attempt to place a single bet on a past event

Failed. I was able to manually place a bet on a match that had already finished.
The system accepted the action and created a bet even though the event was no
longer open. This is a defect because the appshould not show past Matchers (BUG-01) past events should be blocked to prevent
invalid bets and incorrect settlement behaviour or not been shown as especificated.

### TP-04 - Filter matches using calendar

Failed. When I selected the date `02/09/2026 - 18/09/206`, the matching games appeared in
the list, but the page counter still showed the previous total, such as `103`
games. The filter changed the visible results but did not update the displayed
count, which makes the page state look inconsistent.

### TP-05 - Place a 150.00 bet

Passed. When I attempted to place a bet for `€150.00`, the system correctly
blocked the action and displayed the validation message `Maximum stake is
€100.00`. No bet was created, which is the expected behaviour for this stake
limit.

### TP-06 - Filter matches using odds range

Passed. The odds range filter worked as expected. When I set the minimum value
to `2` and the maximum value to `6`, the list of matches was filtered correctly
to show only the matches within that range.


## Defects

### BUG-01 - Past matches are visible in the main list

- Severity: High
- Reproduction steps:
  1. Open the app with a valid user id.
  2. Look at the top of the match list.
- Expected result: Only upcoming football matches are shown (spec 3, "Event type: Upcoming matches only").
- Actual result: matcher tures dated well before the current date are listed and fully bettable.
- Business impact: Users can stake money on events that have already been played.
- Evidence:

### BUG-02 - Success receipt reverses the match order

- Severity: High
- Reproduction steps:
  1. Select the home outcome on Manchester Utd vs Chelsea.
  2. Enter €10.00 and place the bet.
  3. Read the Match line on the success receipt.
- Expected result: `Lyon vs Marseille`, matching the market card and the spec's home-away ordering.
- Actual result: `Marseille vs Lyon`.
- Business impact: The confirmation contradicts the market the user picked. 
- Evidence: 

### BUG-03 - Receipt shows the wrong potential payout

- Severity: High
- Reproduction steps:
  1. Select the home outcome on Manchester Utd vs Chelsea (odds 2.50).
  2. Enter €10.00. The slip shows `Potential Payout €24.50`.
  3. Place the bet and read the payout on the receipt.
- Expected result: `€25.00` - stake x odds at placement, per spec 2.4.
- Actual result: `€20.00`. The receipt appears to use stake x 2 regardless of the odds.
