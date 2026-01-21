"""
Minimal test harness for Bandcamp HTML tag extraction.

Note: We load the module by file path to avoid importing the full Picard plugin
package (which requires the `picard` module to be present).

Run:
  python test_bandcamp_html_extractor.py
"""

import importlib.util
import os


def _load_extractor():
    here = os.path.dirname(__file__)
    # Go up one level from tests/ to project root
    parent_dir = os.path.dirname(here)
    path = os.path.join(parent_dir, "dj_genre_selector", "bandcamp_html_extractor.py")
    spec = importlib.util.spec_from_file_location("bandcamp_html_extractor", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


extract_bandcamp_tags_from_html = _load_extractor().extract_bandcamp_tags_from_html


def test_sample_fragment():
    html = """
<div class="tralbumData tralbum-tags tralbum-tags-nu">
    <a class="tag">altar records the flying mars</a>
    <a class="tag">electronic</a>
    <a class="tag">the flying mars</a>
    <a class="tag">psy-chill</a>
    <a class="tag">psy-dub</a>
    <a class="tag">psychedelic dub</a>
    <a class="tag">psychill</a>
    <a class="tag">psydub</a>
    <a class="tag">Switzerland</a>
</div>
"""
    expected = [
        "altar records the flying mars",
        "electronic",
        "the flying mars",
        "psy-chill",
        "psy-dub",
        "psychedelic dub",
        "psychill",
        "psydub",
        "Switzerland",
    ]
    got = extract_bandcamp_tags_from_html(html)
    assert got == expected, f"Expected {expected}, got {got}"
    print("[PASS] extracted tags:", got)


def test_saved_bandcamp_page_if_available():
    """
    Optional test: run extractor against the saved Bandcamp page
    'Vibradimensional Experience _ THE FLYING MARS.html' if it exists.
    """
    here = os.path.dirname(__file__)
    # Go up one level from tests/ to project root
    parent_dir = os.path.dirname(here)
    html_path = os.path.join(parent_dir, "dj_genre_selector", "Vibradimensional Experience _ THE FLYING MARS.html")
    if not os.path.exists(html_path):
        print("[SKIP] saved Bandcamp HTML not found at", html_path)
        return

    with open(html_path, "r", encoding="utf-8", errors="ignore") as f:
        html = f.read()

    tags = extract_bandcamp_tags_from_html(html)
    print("[INFO] saved Bandcamp HTML length:", len(html))
    print("[INFO] saved Bandcamp extracted tag count:", len(tags))
    print("[INFO] saved Bandcamp tags:", tags)


if __name__ == "__main__":
    test_sample_fragment()
    test_saved_bandcamp_page_if_available()

