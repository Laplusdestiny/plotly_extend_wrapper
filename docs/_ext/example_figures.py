"""Embed the figures made by the docstring examples in the API reference."""

import contextlib
import io
import tempfile

from plotly.graph_objects import Figure


def run_example(code):
    """Run an example on its own and return its ``fig`` variable.

    The example runs in a temporary directory, so the files it writes are
    discarded. Returns None if ``fig`` is not a Plotly figure.
    """
    namespace = {"__name__": "__example__"}
    with (
        tempfile.TemporaryDirectory() as directory,
        contextlib.chdir(directory),
        contextlib.redirect_stdout(io.StringIO()),
    ):
        exec(compile(code, "<docstring example>", "exec"), namespace)
    fig = namespace.get("fig")
    return fig if isinstance(fig, Figure) else None
