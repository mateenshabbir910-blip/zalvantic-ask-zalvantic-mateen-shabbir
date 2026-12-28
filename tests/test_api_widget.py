import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WIDGET_DIR = ROOT / "widget"
WIDGET_JS = WIDGET_DIR / "askz-widget.js"
DEMO_HTML = WIDGET_DIR / "demo.html"


def test_widget_is_a_single_javascript_file():
    javascript_files = sorted(WIDGET_DIR.glob("*.js"))

    assert javascript_files == [WIDGET_JS]
    source = WIDGET_JS.read_text(encoding="utf-8")

    assert "data-api-url" in source
    assert "readEventStream" in source
    assert "textContent" in source
    assert "text/event-stream" in source


def test_widget_never_writes_model_text_with_inner_html():
    source = WIDGET_JS.read_text(encoding="utf-8")

    assert "innerHTML = answerText" not in source
    assert "innerHTML = data.text" not in source
    assert "bubble.innerHTML" not in source
    assert "insertAdjacentHTML" not in source
    # The only innerHTML assignment is the static, trusted send icon.
    assert source.count("innerHTML") == 1


def test_demo_loads_the_single_widget_file():
    source = DEMO_HTML.read_text(encoding="utf-8")

    assert 'src="askz-widget.js"' in source
    assert 'data-api-url="http://127.0.0.1:8000"' in source
    assert "Ask Zalvantic" in source
    assert "checkHealth" in source
    assert "AskZalvantic.ask" in source


def test_widget_javascript_syntax_is_valid():
    node = shutil.which("node")

    if not node:
        import pytest

        pytest.skip("node is not installed")

    result = subprocess.run(
        [node, "--check", str(WIDGET_JS)],
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr


def test_widget_is_served_by_the_api(client):
    script = client.get("/widget/askz-widget.js")
    demo = client.get("/widget/demo.html")

    assert script.status_code == 200
    assert "javascript" in script.headers["content-type"]
    assert "readEventStream" in script.text
    assert demo.status_code == 200
    assert "text/html" in demo.headers["content-type"]
    assert "Ask Zalvantic" in demo.text


def test_widget_escapes_untrusted_text_by_construction():
    source = WIDGET_JS.read_text(encoding="utf-8")

    # All variable answer/source content is assigned via textContent.
    assert "pending.bubble.textContent = answerText" in source
    assert "el(\"div\", \"\", ref + heading + file)" in source
    assert "dangerouslySetInnerHTML" not in source
    assert "eval(" not in source
