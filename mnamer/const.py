"""Shared constant definitions."""

import datetime as dt
from importlib import metadata
from pathlib import Path
from platform import platform, python_version
from sys import argv, gettrace, version_info

from platformdirs import user_cache_dir


def _package_version(name: str) -> str:
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return "N/A"


VERSION: str

try:
    from mnamer.__version__ import __version__ as VERSION  # type: ignore
except ModuleNotFoundError:
    VERSION = _package_version("mnamer")

CACHE_PATH = Path(
    user_cache_dir(), f"mnamer-py{version_info.major}.{version_info.minor}"
).absolute()

CURRENT_YEAR = dt.datetime.now().year

DEPRECATED = {"no_replace", "replacements"}

IS_DEBUG = gettrace() is not None

SUBTITLE_CONTAINERS = [".srt", ".idx", ".sub"]


SYSTEM = {
    "date": dt.date.today(),
    "platform": platform(),
    "arguments": argv[1:],
    "cache location": f"{CACHE_PATH}.sqlite",
    "python version": python_version(),
    "mnamer version": VERSION,
    "platformdirs version": _package_version("platformdirs"),
    "guessit version": _package_version("guessit"),
    "requests version": _package_version("requests"),
    "requests cache version": _package_version("requests-cache"),
    "teletype version": _package_version("teletype"),
}

USAGE = "USAGE: mnamer [preferences] [directives] target [targets ...]"
