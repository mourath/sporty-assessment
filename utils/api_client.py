from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import requests


@dataclass(slots=True)
class BettingApiClient:
    """Thin HTTP client for the betting API.

    Two deliberate conventions:

    * The read helpers (`get_matches`, `get_balance`, `reset_balance`) raise on an
      unexpected status and return parsed JSON. Callers use them for setup and
      only care about the happy path.
    * `place_bet` returns the raw `Response` instead, because the validation test
      asserts on a status code and an error body, not on a receipt.

    TLS verification stays on. Behind a proxy that re-signs certificates, point
    `REQUESTS_CA_BUNDLE` at the corporate root bundle - requests honours that on
    its own. Don't turn verification off.
    """

    base_url: str
    user_id: str
    timeout: float = 15.0
    _session: requests.Session = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self._session = requests.Session()

    def close(self) -> None:
        self._session.close()

    def _request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        headers = kwargs.pop("headers", {})
        merged_headers = {"x-user-id": self.user_id, **headers}
        return self._session.request(
            method=method,
            url=f"{self.base_url.rstrip('/')}{path}",
            headers=merged_headers,
            timeout=self.timeout,
            **kwargs,
        )

    def get_matches(self) -> list[dict[str, Any]]:
        response = self._request("GET", "/api/matches")
        response.raise_for_status()
        return response.json()

    def get_match(self, match_id: str) -> dict[str, Any]:
        for match in self.get_matches():
            if match["id"] == match_id:
                return match
        raise AssertionError(f"No match in the catalog with id {match_id!r}")

    def get_balance(self) -> dict[str, Any]:
        response = self._request("GET", "/api/balance")
        response.raise_for_status()
        return response.json()

    def get_balance_amount(self) -> float:
        """The balance the server will actually honour.

        Read through this rather than the reset response - the two disagree
        (BUG-06).
        """
        return float(self.get_balance()["balance"])

    def reset_balance(self) -> dict[str, Any]:
        response = self._request("POST", "/api/reset-balance", json={})
        response.raise_for_status()
        return response.json()

    def place_bet(self, payload: dict[str, Any]) -> requests.Response:
        """Post a bet and return the raw response.

        Unlike the read helpers this does not raise. The caller is a validation
        test that needs to read a 422 body, and `raise_for_status` would throw
        away the interesting part.
        """
        return self._request("POST", "/api/place-bet", json=payload)
