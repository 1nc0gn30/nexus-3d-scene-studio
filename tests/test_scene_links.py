"""Tests for Shareable Scene Links (v2.6.0).

Pins the ?shape=&mode=&spin= contract between the copy control, the one-shot
applier, the shape/mode allowlists, the delegated click wiring, the real
control IDs in public/index.html, plus the 2.6.0 release version pins.
"""

from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HTML = (REPO / "public" / "index.html").read_text()


def test_share_button_present_and_delegated():
    assert 'data-action="copy-scene-link"' in HTML
    assert 'aria-label="Copy shareable scene link"' in HTML
    assert 'closest(\'[data-action="copy-scene-link"]\')' in HTML


def test_oneshot_applier():
    assert "function applySceneFromURL()" in HTML
    assert "function copySceneLink(" in HTML
    assert "function buildSceneLink()" in HTML
    assert "__sceneLinkConsumed" in HTML
    assert "applySceneFromURL();" in HTML


def test_values_validated():
    assert "SCENE_SHAPES.includes(shape)" in HTML
    assert "SCENE_MODES.includes(mode)" in HTML
    assert "'tesseract', 'torus_knot', 'superquadric', 'fibonacci', 'buckyball', 'mobius', 'terrain'" in HTML
    assert "spin') !== '0'" in HTML
    assert ".slice(0, 24)" in HTML


def test_serialized_ids_exist_in_html():
    assert 'id="chip-rot-toggle"' in HTML
    for mode in ("solid", "wire", "points", "hybrid"):
        assert f'id="chip-mode-{mode}"' in HTML, f"missing mode chip {mode}"
    for shape in ("tesseract", "torus_knot", "superquadric", "fibonacci",
                  "buckyball", "mobius", "terrain"):
        assert f"selectShape('{shape}')" in HTML, f"missing shape {shape}"


def test_no_new_inline_handlers():
    # Baseline is 38 pre-existing onclick attributes; the replay feature
    # wires via delegation and must add none.
    assert HTML.count("onclick") == 38


def test_version_pinned():
    assert "v2.6 SOVEREIGN" in HTML
    assert "v2.5 SOVEREIGN" not in HTML
    assert '"version": "2.6.0"' in (REPO / "package.json").read_text()
    mcp = (REPO / "src" / "nexus_3d_scene_studio" / "mcp_server.py").read_text()
    assert 'SERVER_VERSION = "2.6.0"' in mcp
    assert 'SERVER_VERSION = "2.5.0"' not in mcp
