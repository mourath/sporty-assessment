from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, TypeVar

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait

from utils.config import AppConfig

T = TypeVar("T")

SELECTION_TO_SUFFIX = {"HOME": "home", "DRAW": "draw", "AWAY": "away"}
LABEL_TO_SELECTION = {"1": "HOME", "X": "DRAW", "2": "AWAY"}

SELECTED_ODDS_CLASS = "oddsButtonSelected"


@dataclass(frozen=True, slots=True)
class Receipt:
    """The success-modal fields the journey test reads."""

    bet_id: str
    match: str
    stake: str
    odds: str


def _normalise_selection(selection: str) -> str:
    """Accept either an API selection (HOME/DRAW/AWAY) or a UI label (1/X/2)."""
    key = selection.strip().upper()
    key = LABEL_TO_SELECTION.get(key, key)
    if key not in SELECTION_TO_SUFFIX:
        raise ValueError(
            f"Unsupported selection {selection!r}; expected one of "
            f"{sorted(SELECTION_TO_SUFFIX)} or {sorted(LABEL_TO_SELECTION)}"
        )
    return key


def has_css_class(element: WebElement, expected: str) -> bool:
    class_attr = element.get_attribute("class") or ""
    return expected in class_attr.split()


@dataclass(slots=True)
class SportsBettingPage:
    driver: WebDriver
    config: AppConfig

    # ---- plumbing -------------------------------------------------------

    def _wait(self, timeout: float | None = None) -> WebDriverWait:
        return WebDriverWait(self.driver, timeout or self.config.ui_timeout)

    def _until(self, condition: Callable[[WebDriver], T], timeout: float | None = None) -> T:
        return self._wait(timeout).until(condition)

    def _visible(self, element_id: str, timeout: float | None = None) -> WebElement:
        return self._until(ec.visibility_of_element_located((By.ID, element_id)), timeout)

    def _clickable(self, element_id: str, timeout: float | None = None) -> WebElement:
        return self._until(ec.element_to_be_clickable((By.ID, element_id)), timeout)

    def _text_of(self, element_id: str) -> str:
        return self._visible(element_id).text.strip()

    # ---- navigation -----------------------------------------------------

    def open(self) -> None:
        self.driver.get(self.config.app_url)

    def wait_until_loaded(self) -> None:
        """Wait for the match list and slip to render, not just the app shell."""
        self._until(ec.presence_of_element_located((By.ID, "match-list")))
        self._until(ec.presence_of_element_located((By.ID, "bet-slip")))

    # ---- match list -----------------------------------------------------

    def odds_button(self, match_id: str, selection: str) -> WebElement:
        suffix = SELECTION_TO_SUFFIX[_normalise_selection(selection)]
        return self._clickable(f"odds-{match_id}-{suffix}")

    def select_outcome(self, match_id: str, selection: str = "HOME") -> None:
        self.odds_button(match_id, selection).click()

    def is_outcome_selected(self, match_id: str, selection: str = "HOME") -> bool:
        suffix = SELECTION_TO_SUFFIX[_normalise_selection(selection)]
        element = self._visible(f"odds-{match_id}-{suffix}")
        return has_css_class(element, SELECTED_ODDS_CLASS)

    def wait_until_outcome_selected(self, match_id: str, selection: str = "HOME") -> None:
        self._until(lambda _: self.is_outcome_selected(match_id, selection))

    # ---- bet slip -------------------------------------------------------

    def selection_count(self) -> int:
        return int(self._text_of("bet-slip-count"))

    def enter_stake(self, value: str) -> None:

        stake_input = self._clickable("bet-slip-stake-input")
        stake_input.click()
        existing = stake_input.get_attribute("value") or ""
        for _ in range(len(existing)):
            stake_input.send_keys(Keys.BACKSPACE)
        if value:
            stake_input.send_keys(value)

    def potential_payout(self) -> str:
        return self._text_of("bet-slip-potential-payout")

    # ---- placement ------------------------------------------------------

    def place_bet(self) -> None:
        self._clickable("bet-slip-place-bet").click()

    def wait_for_receipt(self) -> Receipt:
        self._visible("modal-success")
        return Receipt(
            bet_id=self._text_of("modal-success-bet-id"),
            match=self._text_of("modal-success-match"),
            stake=self._text_of("modal-success-stake"),
            odds=self._text_of("modal-success-odds"),
        )
