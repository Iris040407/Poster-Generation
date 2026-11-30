"""Render A4 chalkboard HTML posters to high-resolution PNG cards via Playwright.

Usage:
    python scripts/render_png.py html/jack-and-the-beanstalk.html
    python scripts/render_png.py --all
"""

import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
HTML_DIR = ROOT / "html"
PNG_DIR = ROOT / "png"


def render_file(html_path: Path, png_path: Path, scale: int = 3) -> None:
    """Render a single HTML poster's .poster element to PNG."""
    png_path.parent.mkdir(parents=True, exist_ok=True)
    file_uri = html_path.resolve().as_uri()

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(
            viewport={"width": 794, "height": 1123},
            device_scale_factor=scale,
        )
        page.goto(file_uri, wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(300)

        poster = page.locator(".poster")
        if poster.count() > 0:
            poster.first.screenshot(path=str(png_path))
        else:
            page.screenshot(path=str(png_path), full_page=False)

        browser.close()

    print(f"Rendered: {png_path.relative_to(ROOT)} (scale={scale}x -> {794 * scale}x{1123 * scale}px)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render HTML posters to A4 PNGs.")
    parser.add_argument("target", nargs="?", help="Path to a specific HTML file")
    parser.add_argument("--all", action="store_true", help="Render all HTML files in html/")
    parser.add_argument("--scale", type=int, default=3, help="Device scale factor (default: 3)")
    args = parser.parse_args()

    if args.all:
        html_files = sorted(HTML_DIR.glob("*.html"))
        if not html_files:
            print("No HTML files found in html/")
            return
        for html_file in html_files:
            render_file(html_file, PNG_DIR / f"{html_file.stem}.png", scale=args.scale)
    elif args.target:
        html_file = Path(args.target)
        if not html_file.is_absolute():
            html_file = ROOT / html_file
        if not html_file.exists():
            raise FileNotFoundError(f"HTML file not found: {html_file}")
        render_file(html_file, PNG_DIR / f"{html_file.stem}.png", scale=args.scale)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
