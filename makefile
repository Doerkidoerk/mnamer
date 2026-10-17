help:
	$(info * development: init, format, lint, test, test-all)
	$(info * deployment:  build, publish, publish-test)
	$(info * setup:       demo)

clean-build:
	$(info * cleaning build files)
	@find . -type f -name '*.py[co]' -delete -o -type d -name __pycache__
	@rm -rf mnamer.egg-info build dist

clean-demo:
	$(info * cleaning demo files)
	@rm -rf build dist *.egg-info demo

clean: clean-build clean-demo


# Development Helpers ----------------------------------------------------------

init:
	$(info * installing dependencies)
	uv sync --dev

format:
	$(info * formatting code)
	uv run ruff check --fix mnamer tests
	uv run ruff format mnamer tests

lint:
	$(info * linting code)
	uv run ruff check mnamer tests
	uv run ruff format --check mnamer tests
	uv run mypy mnamer tests

test:
	$(info * running local tests)
	uv run pytest -m local

test-all:
	$(info * running local, network, and end to end tests)
	uv run pytest


# Deployment Helpers -----------------------------------------------------------

build: clean-build
	$(info * building distributable)
	uv build

publish: build
	$(info * publishing to PyPI repository)
	uv publish

publish-test: build
	$(info * publishing to PyPI test repository)
	uv publish --publish-url https://test.pypi.org/legacy/


# Setup Helpers ----------------------------------------------------------------

demo: clean-demo
	$(info * setting up demo directory)
	@mkdir -p \
	    demo \
	    'demo/Avengers Infinity War' \
	    'demo/Sample' \
	    'demo/Downloads' \
	    'demo/Images/Photos'
	@cd demo && touch \
        "Avengers Infinity War/Avengers.Infinity.War.en.srt" \
        "Avengers Infinity War/Avengers.Infinity.War.wmv" \
        "Downloads/Return of the Jedi 1080p.mkv" \
        "Downloads/archer.2009.s10e07.webrip.x264-lucidtv.mkv" \
        "Downloads/the.goonies.1985.mp4" \
        "Images/Photos/DCM0001.jpg" \
        "Images/Photos/DCM0002.jpg" \
        "Ninja Turtles (1990).mkv" \
        "O.J. - Made in America S01EP03 (2016) (1080p).mp4" \
        "Planet Earth II S01E06 - Cities (2016) (2160p).mp4" \
        "Pride & Prejudice 2005.ts" \
        "Sample/the mandalorian s01x02.mp4" \
        "Skiing Trip.mp4" \
        "aladdin.1992.avi" \
        "aladdin.2019.avi" \
        "archer.2009.s10e07.webrip.x264-lucidtv.mp4" \
        "game.of.thrones.01x05-eztv.mp4" \
        "homework.txt" \
        "kill.bill.2003.ts" \
        "lost s01e01-02.mp4" \
        "made up movie.mp4" \
        "made up show s01e10.mkv" \
        "s.w.a.t.2017.s02e01.mkv" \
        "scan001.tiff" \
        "temp.zip"
