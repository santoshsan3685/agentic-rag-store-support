from pathlib import Path

import pytest
from pydantic import ValidationError

from store_support.config import Settings

ENVIRONMENT = "STORE_SUPPORT_ENVIRONMENT"
ENV_EXAMPLE = Path(__file__).parents[1] / ".env.example"


@pytest.fixture(autouse=True)
def no_developer_settings(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Keep the developer's own environment and .env file out of the tests."""
    monkeypatch.delenv(ENVIRONMENT, raising=False)
    monkeypatch.chdir(tmp_path)


def test_example_file_is_a_valid_local_configuration() -> None:
    Path(".env").write_text(ENV_EXAMPLE.read_text())

    assert Settings().environment == "local"


def test_environment_must_be_stated() -> None:
    with pytest.raises(ValidationError, match="environment"):
        Settings()


def test_unknown_environment_is_refused_without_repeating_its_value(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(ENVIRONMENT, "misplaced-secret")

    with pytest.raises(ValidationError) as error:
        Settings()

    assert "misplaced-secret" not in str(error.value)


def test_misspelled_setting_in_env_file_is_refused() -> None:
    Path(".env").write_text(f"{ENVIRONMENT}=local\nSTORE_SUPPORT_ENVIROMENT=cloud\n")

    with pytest.raises(ValidationError, match="enviroment"):
        Settings()
