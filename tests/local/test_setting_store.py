import pytest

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
