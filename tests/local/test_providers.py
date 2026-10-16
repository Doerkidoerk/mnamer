from unittest.mock import patch

import pytest

from mnamer.metadata import MetadataEpisode
from mnamer.providers import Omdb, Provider, Tmdb, Tvdb, TvMaze
from mnamer.setting_store import SettingStore
from mnamer.types import ProviderType

pytestmark = pytest.mark.local


@pytest.mark.parametrize("provider_cls", (Omdb, Tmdb, Tvdb, TvMaze))
@pytest.mark.parametrize("cache", (True, False))
def test_cache(provider_cls: type[Provider], cache: bool):
    provider = provider_cls(cache=cache)
    assert provider.cache is cache


@pytest.mark.parametrize("provider_type", ProviderType)
def test_provider_factory__no_cache(provider_type: ProviderType):
    provider = Provider.provider_factory(provider_type, SettingStore(no_cache=True))
    assert provider.cache is False


@patch("mnamer.providers.tvmaze_show_search")
def test_tvmaze__passes_cache(mock_search):
    mock_search.return_value = []
    query = MetadataEpisode(series="Archer")
    list(TvMaze(cache=False).search(query))
    mock_search.assert_called_once_with("Archer", cache=False)
