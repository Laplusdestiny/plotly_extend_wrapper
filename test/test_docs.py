"""Keep the documentation in sync with the source code.

The API reference pages are generated from docstrings by Sphinx autodoc,
but the overview tables in ``docs/source/introduction.md`` list the public
API explicitly. These tests fail when a public function / class is added,
renamed or removed without updating the overview, or lacks a docstring.

The Python examples in the docstrings are executed when the documentation is
built, so they also have to work on their own.
"""

import inspect
import re
import sys
import textwrap
from pathlib import Path

import pytest

from plotly_extend_wrapper import common, updater, wrapper

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "docs" / "_ext"))

from example_figures import run_example  # noqa: E402

INTRODUCTION = ROOT / "docs" / "source" / "introduction.md"
MODULES = [wrapper, updater, common]


def _public_api(module):
    return {
        f"{module.__name__}.{name}": obj
        for name, obj in vars(module).items()
        if not name.startswith("_")
        and (inspect.isfunction(obj) or inspect.isclass(obj))
        and obj.__module__ == module.__name__
    }


PUBLIC_API = {k: v for m in MODULES for k, v in _public_api(m).items()}


def test_introduction_lists_all_public_api():
    text = INTRODUCTION.read_text(encoding="utf-8")
    listed = set(re.findall(r"~(plotly_extend_wrapper\.\w+\.\w+)", text))
    assert listed == set(PUBLIC_API)


@pytest.mark.parametrize("name", sorted(PUBLIC_API))
def test_public_api_has_docstring(name):
    assert inspect.getdoc(PUBLIC_API[name]), f"{name} has no docstring"


@pytest.mark.parametrize("module", MODULES, ids=lambda m: m.__name__)
def test_api_reference_page_uses_automodule(module):
    page = ROOT / "docs" / "source" / f"{module.__name__.rsplit('.', 1)[1]}.md"
    assert f".. automodule:: {module.__name__}" in page.read_text(encoding="utf-8")


def _examples(obj):
    blocks = re.findall(
        r"^\.\. code-block:: python\n\n((?:(?:    .*)?\n)+)",
        inspect.getdoc(obj) + "\n",
        re.MULTILINE,
    )
    return [textwrap.dedent(block) for block in blocks]


@pytest.mark.parametrize("name", sorted(PUBLIC_API))
def test_docstring_examples_run_on_their_own(name):
    examples = _examples(PUBLIC_API[name])
    assert examples, f"{name} has no Python example"

    figures = [run_example(code) for code in examples]

    # Everything except the helpers in ``common`` makes or updates a figure
    if not name.startswith(common.__name__):
        assert any(fig is not None for fig in figures), f"The example of {name} does not assign `fig`"


def test_run_example_does_not_leave_files(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    assert run_example("open('output.txt', 'w').close()\nprint('done')") is None

    assert Path.cwd() == tmp_path
    assert list(tmp_path.iterdir()) == []
    assert capsys.readouterr().out == ""


def test_run_example_restores_directory_after_error(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    with pytest.raises(NameError):
        run_example("undefined_name")

    assert Path.cwd() == tmp_path
