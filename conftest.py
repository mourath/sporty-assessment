import os
from pathlib import Path
import pytest
from selenium import webdriver


def _load_user_id_from_env_file() -> str:
    env_path = Path(__file__).with_name(".env")
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            stripped_line = line.strip()
            if not stripped_line or stripped_line.startswith("#") or "=" not in stripped_line:
                continue

            key, value = stripped_line.split("=", 1)
            if key.strip() == "USER_ID":
                return value.strip().strip('"').strip("'")

    return os.getenv("USER_ID", "")

@pytest.fixture
def driver():
    driver = webdriver.Chrome()
    user_id = _load_user_id_from_env_file()
    driver.get(f"http://qae-assignment-tau.vercel.app/?user-id={user_id}")
    yield driver
    driver.quit()