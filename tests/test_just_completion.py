# /// script
# requires-python = ">=3.12"
# dependencies = ["pytest"]
# ///
"""Test what Tab offers in a `just` command, with no console and no picker.

Run: uv run tests/test_just_completion.py

Each test states one thing that our code does: completions/just.fish or
commandline-words. We do not test what just or fish do on their own, because
they may change that. The tests run in a temporary folder that holds:

    justfile     variable `project`, recipe `run`
    alpha/

`complete -C LINE` gives the list that Tab offers for LINE, and fzf-tab sends
the same list to fzf.
"""

import sys
from pathlib import Path

import pytest
from fish_session import FishSession, convert_to_msys2_path, quote

JUSTFILE = """\
project := "alpha"

run target="x":
    echo {{project}} {{target}}
"""

SETUP = r"""
cd {folder}
set -l line {line}
"""

# `string replace` returns 1 when it changes no line, and FishSession.run treats
# that as a failure, so the script ends with `true`.
PRINT_CANDIDATES = r"""
complete -C -- $line | string replace -r '\t.*' ''
true
"""

PRINT_WORDS = r"""
commandline-words --input=$line | string replace -r '^(.*)$' '[$1]'
"""


@pytest.fixture
def folder(tmp_path: Path) -> str:
    """Build the test folder, and return its path in the form fish reads."""
    (tmp_path / "justfile").write_text(JUSTFILE, encoding="utf-8")
    (tmp_path / "alpha").mkdir()
    return convert_to_msys2_path(tmp_path)


def run(fish: FishSession, folder: str, line: str, body: str) -> list[str]:
    return fish.run(SETUP.format(folder=quote(folder), line=quote(line)) + body)


def offered(fish: FishSession, folder: str, line: str) -> list[str]:
    """Return the candidates for the line, without options and descriptions."""
    candidates = run(fish, folder, line, PRINT_CANDIDATES)
    return [name for name in candidates if not name.startswith("-")]


def test_just_is_called(fish, folder):
    """`just <TAB>` offers the recipe `run`, so our call to just runs."""
    assert "run" in offered(fish, folder, "just ")


def test_folders_end_with_a_slash(fish, folder):
    """just prints a folder as `alpha\\`. We offer `alpha/`, and no `\\` at all."""
    names = offered(fish, folder, "just ")
    assert "alpha/" in names
    assert [name for name in names if "\\" in name] == []


def test_variable_override_offers_paths(fish, folder):
    """`just project=<TAB>` offers paths, after the `project=`."""
    assert "project=alpha/" in offered(fish, folder, "just project=")


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        # The last word is the word being typed.
        ("just ru", ["[just]", "[ru]"]),
        # It is an empty line when the cursor follows a space.
        ("just run ", ["[just]", "[run]", "[]"]),
    ],
)
def test_commandline_words(fish, folder, line, expected):
    """commandline-words prints the words up to the cursor, one per line."""
    assert run(fish, folder, line, PRINT_WORDS) == expected


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
