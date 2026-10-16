from unittest.mock import patch

import pytest

from mnamer.endpoints import (
    tmdb_search_movies,
    tvdb_search_series,
    tvmaze_show_search,
)
from mnamer.exceptions import MnamerNetworkException, MnamerNotFoundException

pytestmark = pytest.mark.local


@patch("mnamer.endpoints.sleep")
@patch("mnamer.endpoints.request_json")
def test_tvmaze__retries_when_rate_limited(mock_request, _mock_sleep):
    mock_request.side_effect = [(429, {}), (200, [{"show": {}}])]
    assert tvmaze_show_search("archer") == [{"show": {}}]
    assert mock_request.call_count == 2


@patch("mnamer.endpoints.request_json")
def test_tvmaze__network_error(mock_request):
    mock_request.return_value = (500, {})
    with pytest.raises(MnamerNetworkException):
        tvmaze_show_search("archer")


@patch("mnamer.endpoints.request_json")
def test_tvmaze__not_found(mock_request):
    mock_request.return_value = (404, {})
    with pytest.raises(MnamerNotFoundException):
        tvmaze_show_search("archer")


@patch("mnamer.endpoints.request_json")
def test_tvdb__network_error(mock_request):
    mock_request.return_value = (500, {})
    with pytest.raises(MnamerNetworkException):
        tvdb_search_series("token", "archer")


@patch("mnamer.endpoints.request_json")
def test_tvdb__not_found(mock_request):
    mock_request.return_value = (404, {})
    with pytest.raises(MnamerNotFoundException):
        tvdb_search_series("token", "archer")


@pytest.mark.parametrize("status", (404, 422))
@patch("mnamer.endpoints.request_json")
def test_tmdb__not_found(mock_request, status: int):
    mock_request.return_value = (status, {})
    with pytest.raises(MnamerNotFoundException):
        tmdb_search_movies("api_key", "idiocracy")


@patch("mnamer.endpoints.request_json")
def test_tmdb__network_error(mock_request):
    mock_request.return_value = (500, {})
    with pytest.raises(MnamerNetworkException):
        tmdb_search_movies("api_key", "idiocracy")
