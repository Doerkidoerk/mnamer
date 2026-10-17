from __future__ import annotations

import dataclasses
from typing import Any

from babelfish import (  # type: ignore
    Error as BabelfishError,
    Language as BabelfishLanguage,
)

from mnamer.exceptions import MnamerException

# common languages offered when prompting and recognized in subtitle filenames;
# any other language with an ISO 639-1 code can still be parsed via babelfish
KNOWN_LANGUAGES = (
    ("arabic", "ar", "ara"),
    ("chinese", "zh", "zho"),
    ("croatian", "hr", "hrv"),
    ("czech", "cs", "ces"),
    ("danish", "da", "dan"),
    ("dutch", "nl", "nld"),
    ("english", "en", "eng"),
    ("finnish", "fi", "fin"),
    ("french", "fr", "fra"),
    ("german", "de", "deu"),
    ("greek", "el", "ell"),
    ("hebrew", "he", "heb"),
    ("hindi", "hi", "hin"),
    ("hungarian", "hu", "hun"),
    ("italian", "it", "ita"),
    ("japanese", "ja", "jpn"),
    ("korean", "ko", "kor"),
    ("latin", "la", "lat"),
    ("persian", "fa", "fas"),
    ("polish", "pl", "pol"),
    ("portuguese", "pt", "por"),
    ("russian", "ru", "rus"),
    ("slovenian", "sl", "slv"),
    ("spanish", "es", "spa"),
    ("swedish", "sv", "swe"),
    ("turkish", "tr", "tur"),
    ("ukrainian", "uk", "ukr"),
)


@dataclasses.dataclass
class Language:
    """dataclass including the name, ISO 639-2, and ISO 639-1 language codes"""

    name: str
    a2: str
    a3: str

    @classmethod
    def parse(cls, value: Any, known_only: bool = False) -> Language | None:
        """
        Parses a language from a name, ISO 639-1 or ISO 639-2 code, or babelfish
        language. If known_only is set, only KNOWN_LANGUAGES are accepted.
        """
        if not value:
            return None
        if isinstance(value, cls):
            return value
        if isinstance(value, dict):
            return cls(*value.values())
        if isinstance(value, tuple):
            return cls(*value)
        if isinstance(value, BabelfishLanguage):
            language = cls._from_babelfish(value)
        elif isinstance(value, str):
            language = cls._from_str(value)
        else:
            raise MnamerException("Could not determine language")
        if known_only and not any(language.a2 == row[1] for row in KNOWN_LANGUAGES):
            raise MnamerException("Could not determine language")
        return language

    @classmethod
    def _from_str(cls, value: str) -> Language:
        value = value.lower()
        for row in KNOWN_LANGUAGES:
            if value in row:
                return cls(row[0].capitalize(), row[1], row[2])
        try:
            if len(value) == 2:
                babelfish_language = BabelfishLanguage.fromalpha2(value)
            elif len(value) == 3:
                try:
                    babelfish_language = BabelfishLanguage(value)
                except ValueError:  # e.g. 'ger', the ISO 639-2/B code for german
                    babelfish_language = BabelfishLanguage.fromcode(value, "alpha3b")
            else:
                babelfish_language = BabelfishLanguage.fromname(value)
        except (BabelfishError, ValueError):
            raise MnamerException("Could not determine language") from None
        return cls._from_babelfish(babelfish_language)

    @classmethod
    def _from_babelfish(cls, value: BabelfishLanguage) -> Language:
        try:
            a2 = value.alpha2
        except BabelfishError:  # only languages with an ISO 639-1 code are usable
            raise MnamerException("Could not determine language") from None
        for row in KNOWN_LANGUAGES:
            if a2 == row[1]:
                return cls(row[0].capitalize(), row[1], row[2])
        return cls(value.name, a2, value.alpha3)

    @classmethod
    def all(cls) -> tuple[Language, ...]:
        return tuple(
            cls(row[0].capitalize(), row[1], row[2]) for row in KNOWN_LANGUAGES
        )

    def __str__(self) -> str:
        return self.a2

    @staticmethod
    def ensure_valid_for_tvdb(language: Language | None):
        valid = {
            "cs",
            "da",
            "de",
            "el",
            "en",
            "es",
            "fi",
            "fr",
            "he",
            "hr",
            "hu",
            "it",
            "ja",
            "ko",
            "nl",
            "no",
            "pl",
            "pt",
            "ru",
            "sl",
            "sv",
            "tr",
            "zh",
        }
        if language is not None and language.a2 not in valid:
            raise MnamerException(f"'lang' must be one of {','.join(valid)}")
