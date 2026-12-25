"""Embed the figures made by the docstring examples in the API reference.

Every ``.. code-block:: python`` in an entry of the API reference is executed
when the documentation is built. If it assigns a Plotly figure to ``fig``, the
figure is shown right after the code. An example which fails is reported as a
warning, which makes the build fail with ``sphinx-build -W``.
"""

import contextlib
import io
import tempfile

from docutils import nodes
from plotly.graph_objects import Figure
from sphinx import addnodes
from sphinx.util import logging

logger = logging.getLogger(__name__)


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


def _api_name(node):
    """Return the name of the API entry which contains the node, if any."""
    while node is not None:
        if isinstance(node, addnodes.desc):
            signature = node.next_node(addnodes.desc_signature)
            return signature.get("fullname") or signature.astext()
        node = node.parent
    return None


def embed_figures(app, doctree):
    """Insert the figures after the examples of a page."""
    count = 0
    for block in list(doctree.findall(nodes.literal_block)):
        name = _api_name(block)
        if name is None or block.get("language") != "python":
            continue

        try:
            fig = run_example(block.astext())
        except Exception as error:
            logger.warning(
                "example of %s failed: %s: %s", name, type(error).__name__, error, location=block
            )
            continue
        if fig is None:
            continue

        count += 1
        html = fig.to_html(
            full_html=False,
            # Load plotly.js only once per page, in the version plotly.py expects
            include_plotlyjs="cdn" if count == 1 else False,
            div_id=f"example-{name}-{count}",
        )
        # Figures with a fixed width can be wider than the page
        html = f'<div class="example-figure" style="overflow-x: auto">{html}</div>'
        block.parent.insert(block.parent.index(block) + 1, nodes.raw("", html, format="html"))


def setup(app):
    app.connect("doctree-read", embed_figures)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
