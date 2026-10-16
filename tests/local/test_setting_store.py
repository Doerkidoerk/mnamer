import sys
from pathlib import Path

import pytest

from mnamer.exceptions import MnamerException
from mnamer.setting_store import SettingStore
from mnamer.types import MediaType, ProviderType
from tests import DEFAULT_SETTINGS

pytestmark = pytest.mark.local


@pytest.mark.parametrize(
    "item", DEFAULT_SETTINGS.items(), ids=tuple(DEFAULT_SETTINGS.keys())
)
def test_as_dict(item):
    settings = SettingStore()
    k, v = item
    assert settings.as_dict()[k] == v


@pytest.mark.parametrize(
    "api", (ProviderType.TMDB, ProviderType.OMDB), ids=("TMDB", "OMDB")
)
def test_api_for__movie(api: ProviderType):
    settings = SettingStore(movie_api=api)
    assert settings.api_for(MediaType.MOVIE) is api


@pytest.mark.parametrize("api", ProviderType)
def test_api_key_for(api: ProviderType):
    settings = SettingStore()
    setattr(settings, f"api_key_{api.value}", "xxx")
    assert settings.api_key_for(api) == "xxx"


def test_bulk_apply__falsy_values():
    settings = SettingStore()
    settings.bulk_apply({"ignore": [], "replace_after": {}, "hits": 0})
    assert settings.ignore == []
    assert settings.replace_after == {}
    assert settings.hits == 0


def test_bulk_apply__unset_values():
    settings = SettingStore()
    settings.bulk_apply({"movie_format": "", "movie_directory": None})
    assert settings.movie_format == DEFAULT_SETTINGS["movie_format"]
    assert settings.movie_directory is None


@pytest.fixture
def load_settings(monkeypatch, tmp_path: Path):
    def fn(config: str | None, *args: str) -> SettingStore:
        config_path = tmp_path / ".mnamer-v2.json"
        if config is not None:
            config_path.write_text(config)
        monkeypatch.setattr(
            sys, "argv", ["mnamer", f"--config-path={config_path}", *args]
        )
        settings = SettingStore()
        settings.load()
        return settings

    return fn


def test_load__config(load_settings):
    settings = load_settings('{"batch": true, "ignore": [], "hits": 2}')
    assert settings.batch is True
    assert settings.ignore == []
    assert settings.hits == 2
    assert settings.config_warnings == []


def test_load__config__arguments_take_precedence(load_settings):
    settings = load_settings('{"hits": 2}', "--hits=3")
    assert settings.hits == 3


def test_load__config__unknown_key(load_settings):
    settings = load_settings('{"movie_fromat": "{name}"}')
    assert settings.movie_format == DEFAULT_SETTINGS["movie_format"]
    assert len(settings.config_warnings) == 1
    assert "movie_fromat" in settings.config_warnings[0]


def test_load__config__deprecated_key(load_settings):
    settings = load_settings('{"replacements": {}}')
    assert settings.config_warnings == []


@pytest.mark.parametrize(
    "config",
    (
        '{"hits": "abc"}',
        '{"batch": "yes"}',
        '{"ignore": "sample"}',
        '{"replace_after": {"&": 1}}',
        '{"movie_format": 5}',
        '{"movie_api": "imdb"}',
        '{"language": "klingon"}',
        '{"ignore": ["[unclosed"]}',
    ),
)
def test_load__config__invalid_value(load_settings, config: str):
    key = config.split('"')[1]
    with pytest.raises(MnamerException, match=f"invalid value for '{key}'"):
        load_settings(config)


@pytest.mark.parametrize("config", ("{", "[]"))
def test_load__config__invalid_json(load_settings, config: str):
    with pytest.raises(MnamerException, match="config file"):
        load_settings(config)


def test_load__config__ignore(load_settings):
    settings = load_settings("{", "--config-ignore")
    assert settings.config_ignore is True


def test_load__config__not_found(load_settings):
    with pytest.raises(MnamerException, match="not found"):
        load_settings(None)


def test_load__invalid_ignore_argument(load_settings):
    with pytest.raises(MnamerException, match="invalid ignore pattern"):
        load_settings("{}", "--ignore=[unclosed")
