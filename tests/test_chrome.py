"""The standard Bifro chrome is part of the product, not decoration.

AppTest boots the real page, so this fails if the header/footer calls disappear
or the theme module stops importing.
"""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parent.parent / "app.py"


def test_masthead_and_footer_render():
    app = AppTest.from_file(str(APP), default_timeout=30).run()

    html = "\n".join(block.value or "" for block in app.markdown)

    assert "bifro-masthead" in html
    assert "bifro-footer" in html
    assert "Local Lead Generator" in html
    assert "Open source · MIT" in html
    assert "MIT licensed" in html
    assert not app.exception
