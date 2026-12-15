# LinkedIn carousel: Caught Clean

A visual system for LinkedIn carousel PDFs, plus the script that renders one.

## Files

What each file does:

- **`styleguide.html`:** the design system. Palette, type, layout, watercolor wash technique, background and color variants, LinkedIn's platform rules, and the content formula for mapping an article's pyramid onto three slides. Open it in a browser. Read this before building a new deck.
- **`slide_template.html`:** the HTML/CSS/canvas template one slide renders from, at a fixed 1080x1350px (LinkedIn's 4:5 page size).
- **`build.py`:** renders each slide in `SLIDES` (inside `build.py`) with a headless browser, screenshots it, and assembles the screenshots into one multi-page PDF.
- **`hero_template.html`:** the HTML/CSS/canvas template a wide README-header banner renders from, at a fixed 3200x1120px, in the same wash technique and type as the carousel slides.
- **`build_hero.py`:** renders `hero_template.html` with a headless browser and screenshots it to a single PNG. Edit the `KICKER`, `HEADLINE`, `CAPTION` and `STRUCK_ITEMS` constants at the top of the file for a new banner.
- **`examples/caught-clean-carousel.pdf`:** the example deck `build.py`'s default `SLIDES` produces, showing the failure, the stake, and the fix.
- **`examples/clear-writing-hero.png`:** a wide banner in the same visual system, built for the "clear-writing" article rather than this repo.
- **`examples/collaterals-creator-hero.png`:** the banner `build_hero.py`'s default constants produce, used as this repo's own README header.

## Requirements

Install the two Python packages:

```
pip install playwright img2pdf
```

You also need a Chromium binary that Playwright can reach. `build.py` tries the default Playwright install first, then falls back to searching `$PLAYWRIGHT_BROWSERS_PATH` for a `chromium*/chrome-linux/chrome` binary. That fallback covers environments where a pre-installed browser's revision doesn't match the installed `playwright` package's expected version.

## Usage

```
python3 build.py
```

This writes `output/carousel.pdf`: 3 pages, 1080x1350px, using the default `sage_blush` palette and the deck defined in `SLIDES`.

Two options change the palette and the output path:

```
python3 build.py --palette slate_ochre --out output/my-deck.pdf
```

- `--palette`: one of `sage_blush` (default), `slate_ochre`, `moss_clay`, `lilac_sand`. See styleguide.html's "Color variants" for which topic each fits.
- `--out`: the output PDF path. `build.py` creates the parent directory if needed.

## Building a new deck

1. Read `styleguide.html`'s "Content formula" section: slide 1 is the hook (the article's opening fact), slide 2 is the reader's stake (who pays and what it costs them), slide 3 is the resolution (the fix, plus one line the reader can act on).
2. Edit the `SLIDES` list in `build.py`. Each entry has a `wash` (`"corner"`, `"horizon"`, `"scatter"`, or `"both"` for a closing slide) and `content` (the kicker, headline, caption and page-number markup for that slide).
3. Keep every slide's wash on the same composition, per styleguide.html's rule against mixing compositions within one deck.
4. Never place text, the page-number marker, or a wash in the bottom-right corner. LinkedIn overlays its own page counter and zoom control there on every page.
5. Run `python3 build.py` and check the PDF before uploading. A 3-slide deck is intentionally short for a tight pyramid, but LinkedIn's own data favors 5-15 pages for a longer deck.

## Building a hero banner

```
python3 build_hero.py
```

This writes `examples/collaterals-creator-hero.png`: a 3200x1120px banner using the default `sage_blush` palette and the copy defined in `build_hero.py`'s `KICKER`/`HEADLINE`/`CAPTION`/`STRUCK_ITEMS` constants. It takes the same `--palette` and `--out` options as `build.py`. Edit those constants, or copy `build_hero.py` for a different banner, rather than hand-editing `hero_template.html`.

## LinkedIn's carousel spec

The fixed 1080x1350px canvas and the bottom-right safe zone in `slide_template.html` enforce the spec. `styleguide.html`'s "Platform rules" section has the full list: PDF format, under 100 MB, 2-300 pages.
