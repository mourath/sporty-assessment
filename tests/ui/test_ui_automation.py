"""End-to-end single bet placement through the browser.

Placement happens through Selenium - clicking odds, typing a stake, submitting
the slip and reading the receipt - because that is the point of a UI test. The
API client is used only for setup and for checking server-side truth
afterwards (what balance the server actually holds).

Needs Chrome: `pytest -m ui`.
"""

from __future__ import annotations

import re

import pytest

from utils.api_client import BettingApiClient
from pages.page import SportsBettingPage

MATCH_ID = "premier-league-manutd-chelsea"
STAKE = 10.00

pytestmark = pytest.mark.ui

BET_ID_PATTERN = re.compile(r"^#B-\d+$")


@pytest.fixture()
def match(api_client: BettingApiClient) -> dict:
    return api_client.get_match(MATCH_ID)


def test_place_single_bet_through_the_ui(
    api_client: BettingApiClient, betting_page: SportsBettingPage, match: dict
) -> None:
    """The money journey: select odds, stake, submit, check the receipt and the balance.

    Deliberately the only UI test here - if this one goes red, users cannot
    place a bet. The defects found along the way are written up with evidence in
    docs/manual-execution-report.md rather than pinned in code.
    """
    opening_balance = api_client.get_balance_amount()
    home_odds = match["odds"]["home"]

    betting_page.open()
    betting_page.wait_until_loaded()

    # 1. Select the home outcome.
    betting_page.select_outcome(MATCH_ID, "HOME")
    betting_page.wait_until_outcome_selected(MATCH_ID, "HOME")
    assert betting_page.selection_count() == 1

    # 2. Stake it, and the slip should price it before we submit anything.
    betting_page.enter_stake(f"{STAKE:.2f}")
    assert betting_page.potential_payout() == f"€{STAKE * home_odds:.2f}"

    # 3. Submit. The app holds a "Placing..." state for 1-4s before resolving.
    betting_page.place_bet()
    receipt = betting_page.wait_for_receipt()

    # 4. The receipt is for the bet we actually placed.
    assert BET_ID_PATTERN.match(receipt.bet_id), f"unexpected bet id {receipt.bet_id!r}"
    # The receipt prints the away team first (BUG-02), so assert both names are
    # there rather than an exact string this build cannot satisfy.
    assert match["homeTeam"] in receipt.match and match["awayTeam"] in receipt.match
    assert (receipt.stake, receipt.odds) == (f"€{STAKE:.2f}", f"{home_odds:.2f}")

    # 5. Server-side truth: the stake really was debited.
    assert api_client.get_balance_amount() == pytest.approx(opening_balance - STAKE)
