import pytest
from babelfish import Language as BabelLang  # type: ignore

from mnamer.exceptions import MnamerException
from mnamer.language import Language

pytestmark = pytest.mark.local


@pytest.mark.parametrize("value", ("english", "en", "eng"))
def test_language_parse__str(value):
    expected = Language("English", "en", "eng")
    actual = Language.parse(value)
    assert actual == expected


def test_language_parse__bl():
    expected = Language("English", "en", "eng")
    actual = Language.parse(BabelLang("eng"))
    assert actual == expected


def test_language_all():
    expected = (
        Language("Arabic", "ar", "ara"),
        Language("Chinese", "zh", "zho"),
        Language("Croatian", "hr", "hrv"),
        Language("Czech", "cs", "ces"),
        Language("Danish", "da", "dan"),
        Language("Dutch", "nl", "nld"),
        Language("English", "en", "eng"),
        Language("Finnish", "fi", "fin"),
        Language("French", "fr", "fra"),
        Language("German", "de", "deu"),
        Language("Greek", "el", "ell"),
        Language("Hebrew", "he", "heb"),
        Language("Hindi", "hi", "hin"),
        Language("Hungarian", "hu", "hun"),
        Language("Italian", "it", "ita"),
        Language("Japanese", "ja", "jpn"),
        Language("Korean", "ko", "kor"),
        Language("Latin", "la", "lat"),
        Language("Persian", "fa", "fas"),
        Language("Polish", "pl", "pol"),
        Language("Portuguese", "pt", "por"),
        Language("Russian", "ru", "rus"),
        Language("Slovenian", "sl", "slv"),
        Language("Spanish", "es", "spa"),
        Language("Swedish", "sv", "swe"),
        Language("Turkish", "tr", "tur"),
        Language("Ukrainian", "uk", "ukr"),
    )
    actual = Language.all()
    assert actual == expected


@pytest.mark.parametrize("value", ("german", "German", "de", "deu", "ger"))
def test_language_parse__known(value):
    expected = Language("German", "de", "deu")
    actual = Language.parse(value)
    assert actual == expected


@pytest.mark.parametrize("value", ("norwegian", "no", "nor"))
def test_language_parse__babelfish(value):
    expected = Language("Norwegian", "no", "nor")
    actual = Language.parse(value)
    assert actual == expected


def test_language_parse__babelfish__known_name():
    expected = Language("Greek", "el", "ell")  # babelfish: 'Modern Greek (1453-)'
    actual = Language.parse(BabelLang("ell"))
    assert actual == expected


@pytest.mark.parametrize("value", ("xx", "xyz", "klingon", "tlh", 5))
def test_language_parse__invalid(value):
    with pytest.raises(MnamerException):
        Language.parse(value)


@pytest.mark.parametrize("value", ("en", "eng", "english", "ger"))
def test_language_parse__known_only(value):
    assert Language.parse(value, known_only=True) is not None


@pytest.mark.parametrize("value", ("no", "ii", "man", "war"))
def test_language_parse__known_only__unknown(value):
    with pytest.raises(MnamerException):
        Language.parse(value, known_only=True)


def test_language_parse__undetermined():
    assert Language.parse(BabelLang("und")) is None
