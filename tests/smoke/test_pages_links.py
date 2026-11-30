"""Verify docs/index.html relative assets resolve on disk."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INDEX = ROOT / "docs" / "index.html"


def test_pages_required_files_exist():
    assert (ROOT / "docs" / ".nojekyll").exists()
    assert (ROOT / "docs" / "assets" / "js" / "md-viewer.js").exists()
    assert (ROOT / "docs" / "assets" / "logo.svg").exists()
    assert (ROOT / "docs" / "assets" / "icon.svg").exists()
    assert (ROOT / "docs" / "assets" / "logo.png").exists()


def test_index_html_relative_links_resolve():
    html = INDEX.read_text(encoding="utf-8")
    docs_dir = INDEX.parent
    for attr in re.findall(r'(?:src|href)="([^"#?]+)', html):
        if attr.startswith(("http://", "https://", "mailto:", "javascript:", "?")):
            continue
        if attr.startswith("?"):
            continue
        target = (docs_dir / attr).resolve()
        assert target.exists(), f"Broken link in docs/index.html: {attr} -> {target}"
    assert 'src="assets/js/md-viewer.js"' in html
    assert "og:image" in html
