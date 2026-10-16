import os
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from mnamer.exceptions import (
    MnamerException,
    MnamerNetworkException,
    MnamerNotFoundException,
)
from mnamer.frontends import Cli
from mnamer.setting_store import SettingStore
from mnamer.target import Target

pytestmark = [pytest.mark.local, pytest.mark.usefixtures("setup_test_dir")]


@pytest.fixture
def make_cli(setup_test_files):
    def fn(*filenames: str, **settings) -> Cli:
        Target.reset_providers()
        setup_test_files(*filenames)
        settings.setdefault("targets", [Path(".")])
        return Cli(SettingStore(batch=True, **settings))

    return fn


@patch.object(Target, "query", return_value=[])
@patch.object(Target, "relocate")
def test_launch__success(mock_relocate: MagicMock, _mock_query, make_cli):
    cli = make_cli("aladdin.1992.avi")
    cli.launch()
    mock_relocate.assert_called_once()
    assert cli.success_count == 1
    assert cli.failure_count == 0


@patch.object(Target, "query", return_value=[])
@patch.object(Target, "relocate", side_effect=MnamerException)
def test_launch__failure_exit_code(_mock_relocate, _mock_query, make_cli):
    cli = make_cli("aladdin.1992.avi")
    with pytest.raises(SystemExit) as e:
        cli.launch()
    assert e.value.code == 1
    assert cli.failure_count == 1


@patch.object(Target, "query", return_value=[])
@patch.object(Target, "relocate")
def test_launch__existing_destination_skipped(
    mock_relocate: MagicMock, _mock_query, make_cli
):
    cli = make_cli("src/aladdin.1992.avi", "Aladdin (1992).avi", targets=[Path("src")])
    cli.settings.movie_directory = Path(".")
    cli.launch()
    mock_relocate.assert_not_called()


@patch.object(Target, "query", return_value=[])
@patch.object(Target, "relocate")
def test_launch__existing_destination_overwrite(
    mock_relocate: MagicMock, _mock_query, make_cli
):
    cli = make_cli(
        "src/aladdin.1992.avi",
        "Aladdin (1992).avi",
        targets=[Path("src")],
        overwrite=True,
    )
    cli.settings.movie_directory = Path(".")
    cli.launch()
    mock_relocate.assert_called_once()


@patch.object(Target, "query", return_value=[])
@patch.object(Target, "relocate")
def test_launch__no_overwrite_beats_overwrite(
    mock_relocate: MagicMock, _mock_query, make_cli
):
    cli = make_cli(
        "src/aladdin.1992.avi",
        "Aladdin (1992).avi",
        targets=[Path("src")],
        overwrite=True,
        no_overwrite=True,
    )
    cli.settings.movie_directory = Path(".")
    cli.launch()
    mock_relocate.assert_not_called()


@patch.object(Target, "query", return_value=[])
@patch.object(Target, "relocate")
def test_launch__existing_destination_same_file(
    mock_relocate: MagicMock, _mock_query, make_cli
):
    cli = make_cli("src/aladdin.1992.avi", targets=[Path("src")])
    os.link("src/aladdin.1992.avi", "Aladdin (1992).avi")
    cli.settings.movie_directory = Path(".")
    cli.launch()
    mock_relocate.assert_called_once()


@patch.object(Target, "query", return_value=[])
@patch.object(Target, "relocate")
def test_launch__destination_collision(mock_relocate: MagicMock, _mock_query, make_cli):
    cli = make_cli("aladdin.1992.avi", "Aladdin-1992.avi")
    cli.launch()
    mock_relocate.assert_called_once()
    assert cli.success_count == 1


@pytest.mark.parametrize(
    "error", (MnamerNetworkException(), MnamerException("invalid API key"))
)
@patch.object(Target, "relocate")
def test_launch__lookup_failed(mock_relocate: MagicMock, make_cli, error):
    cli = make_cli("aladdin.1992.avi")
    with patch.object(Target, "query", side_effect=error):
        with pytest.raises(SystemExit) as e:
            cli.launch()
    assert e.value.code == 1
    mock_relocate.assert_not_called()


@patch.object(Target, "query", side_effect=MnamerNotFoundException)
@patch.object(Target, "relocate")
def test_launch__not_found_guesses(mock_relocate: MagicMock, _mock_query, make_cli):
    cli = make_cli("aladdin.1992.avi")
    cli.launch()
    mock_relocate.assert_called_once()
