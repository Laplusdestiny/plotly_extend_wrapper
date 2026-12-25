"""Tests of the Sphinx extension which embeds the example figures."""

import io
import re
import sys
from pathlib import Path

import pytest
from sphinx.application import Sphinx
from sphinx.util.docutils import docutils_namespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "docs" / "_ext"))

PAGE = """
Demo
====

.. code-block:: python

   raise RuntimeError("outside of the API reference")

.. py:function:: first()

   .. code-block:: python

      from plotly import graph_objects as go

      fig = go.Figure(go.Bar(y=[1, 2]))

   Text after the first example.

.. py:function:: without_figure()

   .. code-block:: python

      value = 1

.. py:function:: not_python()

   .. code-block:: bash

      exit 1

.. py:class:: Outer()

   .. py:method:: inner()

      .. code-block:: python

         from plotly import graph_objects as go

         fig = go.Figure(go.Bar(y=[3, 4]))

.. py:function:: broken()

   .. code-block:: python

      undefined_name
"""


@pytest.fixture(scope="module")
def build(tmp_path_factory):
    """Build a small project and return its HTML and warnings."""
    source = tmp_path_factory.mktemp("source")
    output = tmp_path_factory.mktemp("output")
    (source / "conf.py").write_text("extensions = ['example_figures']\n", encoding="utf-8")
    (source / "index.rst").write_text(PAGE, encoding="utf-8")
    warning = io.StringIO()
    with docutils_namespace():
        app = Sphinx(
            source, source, output, output / "doctrees", "html", status=None, warning=warning
        )
        app.build()
    return (output / "index.html").read_text(encoding="utf-8"), warning.getvalue()


def test_figures_are_embedded_once_per_example(build):
    html, _ = build
    ids = re.findall(r'<div id="(example-[^"]+)" class="plotly-graph-div"', html)
    assert ids == ["example-first-1", "example-Outer.inner-2"]


def test_figure_is_placed_right_after_the_example(build):
    html, _ = build
    code = html.index("Bar")
    figure = html.index('id="example-first-1"')
    text = html.index("Text after the first example.")
    assert code < figure < text


def test_plotly_js_is_loaded_once_per_page(build):
    html, _ = build
    assert len(re.findall(r'<script[^>]+src="https://cdn\.plot\.ly/plotly-', html)) == 1


def test_only_the_broken_example_is_reported(build):
    _, warnings = build
    lines = warnings.strip().splitlines()
    assert len(lines) == 1
    assert "index.rst" in lines[0]
    assert "example of broken failed" in lines[0]
    assert "NameError: name 'undefined_name' is not defined" in lines[0]


def test_wide_figures_can_be_scrolled_on_narrow_screens(build):
    html, _ = build
    wrappers = re.findall(r'<div class="example-figure" style="overflow-x: auto">', html)
    assert len(wrappers) == 2
