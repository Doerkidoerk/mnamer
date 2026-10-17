from unittest.mock import patch

import pytest

from mnamer.endpoints import (
    MAX_RETRIES,
    omdb_search,
    omdb_title,
    tmdb_search_movies,
    tvdb_search_series,
    tvmaze_show_search,
)
from mnamer.exceptions import (
    MnamerException,
    MnamerNetworkException,
    MnamerNotFoundException,
)

pytestmark = pytest.mark.local


@patch("mnamer.endpoints.sleep")
@patch("mnamer.endpoints.request_json")
def test_tvmaze__retries_when_rate_limited(mock_request, _mock_sleep):
    mock_request.side_effect = [(429, {}), (200, [{"show": {}}])]
    assert tvmaze_show_search("archer") == [{"show": {}}]
    assert mock_request.call_count == 2


@patch("mnamer.endpoints.sleep")
@patch("mnamer.endpoints.request_json")
def test_tvmaze__gives_up_when_rate_limited(mock_request, _mock_sleep):
    mock_request.return_value = (429, {})
    with pytest.raises(MnamerNetworkException):
        tvmaze_show_search("archer")
    assert mock_request.call_count == MAX_RETRIES + 1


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


@pytest.mark.parametrize("fn", (omdb_title, omdb_search))
@patch("mnamer.endpoints.request_json")
def test_omdb__request_limit(mock_request, fn):
    mock_request.return_value = (401, {"Error": "Request limit reached!"})
    with pytest.raises(MnamerException, match="request limit reached"):
        fn("api_key", "tt0387808")


@pytest.mark.parametrize("fn", (omdb_title, omdb_search))
@patch("mnamer.endpoints.request_json")
def test_omdb__invalid_api_key(mock_request, fn):
    mock_request.return_value = (401, {"Error": "Invalid API key!"})
    with pytest.raises(MnamerException, match="invalid API key"):
        fn("api_key", "tt0387808")


@patch("mnamer.endpoints.request_json")
def test_omdb_search__not_found(mock_request):
    mock_request.return_value = (200, {"Response": "False", "Error": "Not found!"})
    with pytest.raises(MnamerNotFoundException):
        omdb_search("api_key", "idiocracy")


@patch("mnamer.endpoints.request_json")
def test_omdb_search__network_error(mock_request):
    mock_request.return_value = (500, {})
    with pytest.raises(MnamerNetworkException):
        omdb_search("api_key", "idiocracy")
