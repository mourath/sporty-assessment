"""Stake-minimum validation on POST /api/place-bet.

The browser disables Place Bet for a stake under €1.00, so from the UI alone
you cannot tell whether the server enforces the rule or just trusts the client.
This test posts the bad stake straight at the API and checks it comes back
rejected. Fast, no browser, and it fails loudly if someone ever moves the
validation into the front end only.

Run it with `pytest -m api`.
"""

from __future__ import annotations

import warnings

import pytest

from utils.api_client import BettingApiClient

MATCH_ID = "premier-league-manutd-chelsea"
BELOW_MINIMUM_STAKE = 0.50

pytestmark = pytest.mark.api


def test_place_bet_rejects_a_stake_below_the_minimum(api_client: BettingApiClient) -> None:
    """anything under €1.00 is a 422 with error `invalid_stake_min`."""
    response = api_client.place_bet(
        {"matchId": MATCH_ID, "selection": "HOME", "stake": BELOW_MINIMUM_STAKE}
    )

    assert response.status_code == 422, (
        f"stake {BELOW_MINIMUM_STAKE} expected 422, got "
        f"{response.status_code} - {response.text}"
    )
    payload = response.json()
    assert payload.get("error") == "invalid_stake_min", f"got {payload}"

    # The error code is the contract; the prose gets reworded and localised. So
    # check the copy, but only warn when it drifts.
    message = payload.get("message", "")
    if "at least 1.00" not in message:
        warnings.warn(f"error copy drifted: {message!r}", stacklevel=1)
