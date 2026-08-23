"""Generate a wide README-header banner from the Caught Clean visual system.

Renders `hero_template.html` at 3200x1120px with a headless browser and
screenshots it to a PNG. Same palette and watercolor-wash technique as
`build.py`'s carousel slides (see styleguide.html), just laid out for a
wide banner instead of a 4:5 carousel page. Produces images like
`examples/clear-writing-hero.png`.
"""
import argparse
import glob
import os
import pathlib
import tempfile

from playwright.sync_api import sync_playwright

BASE = pathlib.Path(__file__).parent
TEMPLATE = (BASE / "hero_template.html").read_text()

# Same named palettes as build.py's PALETTES (styleguide.html's "Color variants").
PALETTES = {
    "sage_blush": ("148,178,166", "227,178,166"),
    "slate_ochre": ("159,176,194", "227,196,138"),
    "moss_clay": ("168,181,140", "209,156,124"),
    "lilac_sand": ("183,168,201", "228,207,174"),
}

# Bottom-left sage wash, top-right blush wash: the composition used by the
# existing clear-writing-hero.png example.
def wash_js(a, b):
    return f"""
    wash(ctx, w*0.02, h*1.02, w*0.34, h*0.62, '{a}', 0.5, 1);
    wash(ctx, w*0.0, h*0.86, w*0.22, h*0.4, '{a}', 0.35, 6);
    wash(ctx, w*0.98, h*-0.02, w*0.3, h*0.5, '{b}', 0.45, 2);
    wash(ctx, w*1.0, h*0.14, w*0.2, h*0.32, '{b}', 0.3, 5);
    """


def struck_item_html(text):
    return f"""
        <div class="struck">
          <span class="struck-text">"{text}"</span>
          <svg viewBox="0 0 100 10" preserveAspectRatio="none">
            <path d="M1 6C18 2 34 8.5 50 5C66 1.5 82 7.5 99 4" stroke="#8a5a44" stroke-width="2.4" fill="none" stroke-linecap="round"/>
          </svg>
        </div>
    """


# The default banner: "collaterals-creator" repo header, in the same voice
# as clear-writing-hero.png (a headline claim, a caption that backs it,
# and a right-hand column of things the system replaces, struck through).
KICKER = "Collaterals-creator"
HEADLINE = "Edit the<br>code, not<br>the canvas."
CAPTION = "One style guide. Every collateral matches.<br>Change a palette, not a hundred slides."
STRUCK_ITEMS = [
    "open Figma again",
    "re-explain the brand",
    "eyeball last week's file",
    "redraw it by hand",
    "guess if it still matches",
]


def find_chromium():
    """Locate a Chromium binary Playwright can launch (see build.py)."""
    browsers_path = os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "")
    for root in [browsers_path, os.path.expanduser("~/.cache/ms-playwright")]:
        if not root:
            continue
        for candidate in glob.glob(os.path.join(root, "chromium*", "chrome-linux", "chrome")):
            return candidate
    return None


def build(palette_name, out_path, kicker, headline, caption, struck_items):
    a, b = PALETTES[palette_name]
    out_path = pathlib.Path(out_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    html = (
        TEMPLATE.replace("__KICKER__", kicker)
        .replace("__HEADLINE__", headline)
        .replace("__CAPTION__", caption)
        .replace("__STRUCK_ITEMS__", "".join(struck_item_html(t) for t in struck_items))
        .replace("__WASH__", wash_js(a, b))
    )
    with tempfile.TemporaryDirectory() as tmp_dir:
        html_path = pathlib.Path(tmp_dir) / "hero.html"
        html_path.write_text(html)

        with sync_playwright() as p:
            try:
                browser = p.chromium.launch()
            except Exception:
                chromium = find_chromium()
                if not chromium:
                    raise
                browser = p.chromium.launch(executable_path=chromium)
            page = browser.new_page(viewport={"width": 3200, "height": 1120}, device_scale_factor=1)
            page.goto(html_path.as_uri())
            page.wait_for_timeout(400)  # let the webfont and canvas paint settle
            page.screenshot(path=str(out_path))
            browser.close()

    print(f"wrote {out_path} ({out_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--palette", choices=sorted(PALETTES), default="sage_blush",
        help="color variant from styleguide.html (default: sage_blush)",
    )
    parser.add_argument(
        "--out", default=str(BASE / "examples" / "collaterals-creator-hero.png"),
        help="output PNG path (default: examples/collaterals-creator-hero.png)",
    )
    args = parser.parse_args()
    build(args.palette, args.out, KICKER, HEADLINE, CAPTION, STRUCK_ITEMS)
