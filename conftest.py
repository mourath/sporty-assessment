from __future__ import annotations

from typing import Iterator

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.webdriver import WebDriver

from utils.api_client import BettingApiClient
from utils.config import AppConfig
from pages.page import SportsBettingPage


@pytest.fixture(scope="session")
def app_config() -> AppConfig:
    return AppConfig.from_env()


@pytest.fixture(scope="session")
def api_client(app_config: AppConfig) -> Iterator[BettingApiClient]:
    client = BettingApiClient(
        base_url=app_config.base_url,
        user_id=app_config.user_id,
        timeout=app_config.api_timeout,
    )
    yield client
    client.close()


@pytest.fixture()
def driver(app_config: AppConfig) -> Iterator[WebDriver]:
    options = Options()
    # Only pin the binary when the caller explicitly asks for one. Left unset,
    # Selenium Manager resolves Chrome and the matching driver on its own, which
    # is what lets this suite run on Linux and CI as well as a local machine.
    if app_config.chrome_binary:
        options.binary_location = app_config.chrome_binary
    if app_config.headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1400")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-gpu")

    browser = webdriver.Chrome(options=options)
    browser.set_page_load_timeout(30)
    # No implicit wait on purpose. The page object waits explicitly everywhere,
    # and mixing the two strategies makes every negative lookup pay the implicit
    # timeout and makes wait behaviour hard to reason about.
    try:
        yield browser
    finally:
        browser.quit()


@pytest.fixture()
def betting_page(driver: WebDriver, app_config: AppConfig) -> SportsBettingPage:
    return SportsBettingPage(driver=driver, config=app_config)


@pytest.fixture(autouse=True)
def reset_balance_state(api_client: BettingApiClient) -> Iterator[None]:
    """Start every test from a known balance and leave a clean one behind.

    Read the actual figure back from GET /api/balance rather than trusting the
    reset response - the two disagree (BUG-06).
    """
    api_client.reset_balance()
    yield
    api_client.reset_balance()
