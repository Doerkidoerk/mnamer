from pathlib import Path
from unittest.mock import patch

import pytest

from mnamer.exceptions import MnamerException
from mnamer.frontends import Cli
from mnamer.setting_store import SettingStore
from mnamer.target import Target

pytestmark = pytest.mark.local


@pytest.fixture
def cli(setup_test_dir, setup_test_files):
    Target.reset_providers()
    setup_test_files("aladdin.1992.avi")
    return Cli(SettingStore(batch=True, targets=[Path(".")]))


@patch.object(Target, "query", return_value=[])
@patch.object(Target, "relocate")
def test_launch__success(_mock_relocate, _mock_query, cli: Cli):
    cli.launch()
    assert cli.success_count == 1
    assert cli.failure_count == 0


@patch.object(Target, "query", return_value=[])
@patch.object(Target, "relocate", side_effect=MnamerException)
def test_launch__failure_exit_code(_mock_relocate, _mock_query, cli: Cli):
    with pytest.raises(SystemExit) as e:
        cli.launch()
    assert e.value.code == 1
    assert cli.failure_count == 1
