#!/usr/bin/env python3
"""Generate index.html linking to every saved article page.

The repository stores exported web articles as hash-named HTML files with no
landing page. This script builds a friendly, browsable index using each page's
`og:title`, so the served site is navigable. It is idempotent: rerunning simply
regenerates index.html from the current set of pages.
"""

from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OG_TITLE = re.compile(
    r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']*)["\']',
    re.IGNORECASE,
)


def title_for(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return path.stem
    match = OG_TITLE.search(text)
    if match and match.group(1).strip():
        return match.group(1).strip()
    return path.stem


def main() -> None:
    pages = sorted(p for p in ROOT.glob("*.html") if p.name != "index.html")
    items = [
        f'      <li><a href="{p.name}">{html.escape(title_for(p))}</a></li>'
        for p in pages
    ]
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Saved Articles ({len(pages)})</title>
  <style>
    body {{ font-family: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; margin: 0; background: #f6f7f9; color: #1b1f24; }}
    header {{ background: #24292f; color: #fff; padding: 24px 32px; }}
    header h1 {{ margin: 0; font-size: 20px; }}
    header p {{ margin: 6px 0 0; color: #c9d1d9; font-size: 14px; }}
    ul {{ list-style: none; margin: 0 auto; padding: 16px 32px 48px; max-width: 900px; }}
    li a {{ display: block; padding: 14px 16px; margin: 8px 0; background: #fff; border: 1px solid #d0d7de; border-radius: 8px; text-decoration: none; color: #0969da; }}
    li a:hover {{ border-color: #0969da; background: #f0f6ff; }}
  </style>
</head>
<body>
  <header>
    <h1>Saved Articles</h1>
    <p>{len(pages)} pages served from the desktop-tutorial repository</p>
  </header>
  <ul>
{chr(10).join(items)}
  </ul>
</body>
</html>
"""
    (ROOT / "index.html").write_text(doc, encoding="utf-8")
    print(f"Generated index.html with {len(pages)} article links")


if __name__ == "__main__":
    main()
