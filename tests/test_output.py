"""
Tests for the Thousand Hills Retreat Center static site build output.

Run from the repo root:
    python -m pytest tests/

These tests check the files in website/output/ after a build. If the output
folder is empty or missing, run the build first:
    cd website && .\build.ps1
"""
import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
WEBSITE_DIR = REPO_ROOT / "website"
INPUT_DIR = WEBSITE_DIR / "input"
LAYOUT_DIR = WEBSITE_DIR / "layout"
OUTPUT_DIR = WEBSITE_DIR / "output"

# Every page that must exist in the output.
# Key: source filename (without .md)
# Value: slug from front matter (used for body class, not output filename)
# The output filename is always based on the source filename, not the slug.
EXPECTED_PAGES = {
    "index": "home",
    "about": "about",
    "grounds": "grounds",
    "cabins": "cabins",
    "events": "events",
    "stories": "stories",
    "visit": "visit",
    "faq": "faq",
    "donate": "give",
}


def parse_front_matter(text):
    """Return the YAML front matter as a dict, or None if missing.

    Handles two formats:
    1. Standard: starts with --- on its own line, ends with ---.
    2. This project: no leading ---, key:value lines, then a closing ---.
    """
    # Format 1: standard YAML front matter with leading ---
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, flags=re.DOTALL)
    if match:
        raw = match.group(1)
    else:
        # Format 2: no leading ---, find the closing --- line
        lines = text.splitlines()
        end_idx = None
        for i, line in enumerate(lines):
            if line.strip() == "---":
                end_idx = i
                break
        if end_idx is None:
            return None
        raw = "\n".join(lines[:end_idx])

    data = {}
    for line in raw.splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            data[key.strip()] = value.strip().strip('"').strip("'")
    return data


@pytest.fixture(scope="module")
def output_dir():
    """The generated output folder. Skip all tests if it is missing."""
    if not OUTPUT_DIR.exists():
        pytest.skip(
            f"{OUTPUT_DIR} does not exist. Run .\\build.ps1 in website/ first."
        )
    return OUTPUT_DIR


@pytest.fixture(scope="module")
def built_pages(output_dir):
    """Map of output filename -> file text for every generated HTML page."""
    pages = {}
    for path in sorted(output_dir.glob("*.html")):
        # Read as bytes then decode so a BOM shows up in the text, not hidden.
        raw = path.read_bytes()
        pages[path.name] = raw.decode("utf-8-sig")
    return pages


# ---------------------------------------------------------------------------
# Page presence
# ---------------------------------------------------------------------------

def test_output_folder_exists(output_dir):
    assert output_dir.is_dir(), "website/output/ is missing. Run the build first."


def test_all_expected_pages_exist(built_pages):
    """Output filename is based on source filename, not the slug."""
    names = set(built_pages)
    expected = {f"{src}.html" for src in EXPECTED_PAGES}
    missing = expected - names
    assert not missing, f"Missing pages in output: {sorted(missing)}"


def test_no_unexpected_html_pages(built_pages):
    names = set(built_pages)
    expected = {f"{src}.html" for src in EXPECTED_PAGES}
    extra = names - expected
    assert not extra, f"Unexpected pages in output: {sorted(extra)}"


def test_no_unresolved_placeholders_in_any_page(built_pages):
    """Build stamps [LAST_UPDATED] and [LAST_TIME]. None may remain."""
    for name, text in built_pages.items():
        for placeholder in ("[LAST_UPDATED]", "[LAST_TIME]"):
            assert placeholder not in text, (
                f"{name} still contains unresolved {placeholder}."
            )


# ---------------------------------------------------------------------------
# HTML structure of each page
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def html_pages(built_pages):
    """Same as built_pages but only pages that are valid full documents."""
    return {k: v for k, v in built_pages.items() if "<html" in v.lower()}


def test_every_page_is_a_full_html_document(html_pages):
    for name, text in html_pages.items():
        head = text[:200].lower()
        assert "<!doctype html>" in head, f"{name} lacks a doctype."
        assert "</html>" in text.strip().lower(), f"{name} is not closed properly."


def test_every_page_has_a_title(html_pages):
    for name, text in html_pages.items():
        match = re.search(r"<title>(.*?)</title>", text, flags=re.DOTALL)
        assert match, f"{name} has no <title> tag."
        assert "Thousand Hills Retreat Center" in match.group(1), (
            f"{name} title does not mention the site name."
        )


def test_every_page_has_a_meta_description(html_pages):
    for name, text in html_pages.items():
        assert 'name="description"' in text, f"{name} has no meta description."


def test_every_page_has_skip_link_and_main_content(html_pages):
    """Accessibility: skip-to-content link and a main content region."""
    for name, text in html_pages.items():
        assert 'class="skip"' in text, f"{name} is missing the skip-to-content link."
        assert 'id="content"' in text, f"{name} has no #content anchor target."


def test_every_page_includes_stylesheet(html_pages):
    for name, text in html_pages.items():
        assert "assets/css/style.css" in text, f"{name} does not link style.css."


def test_every_page_uses_body_class_with_slug(html_pages):
    """The layout sets body class to page-<slug> for per-page styling.

    The slug comes from front matter, not the filename. For example:
    - donate.md has slug: give -> body class is page-give
    - index.md has slug: home -> body class is page-home
    """
    # Build a map of output filename -> expected slug
    slug_map = {}
    for src, slug in EXPECTED_PAGES.items():
        slug_map[f"{src}.html"] = slug

    for name, text in html_pages.items():
        expected_slug = slug_map.get(name)
        if expected_slug is None:
            continue  # unexpected page, already caught by other tests
        expected_class = f"page-{expected_slug}"
        assert f'body class="{expected_class}"' in text, (
            f"{name} body tag does not have class {expected_class}."
        )


# ---------------------------------------------------------------------------
# Images referenced in pages must exist in the output
# ---------------------------------------------------------------------------

def test_referenced_images_exist_in_output(html_pages, output_dir):
    """Every src="assets/..." in a page must resolve to a real file."""
    missing = set()
    for name, text in html_pages.items():
        for match in re.finditer(r'src="(assets/[^"]+)"', text):
            rel_path = match.group(1)
            target = output_dir / rel_path
            if not target.exists():
                missing.add(f"{name} -> {rel_path}")
    assert not missing, f"Broken image references: {sorted(missing)}"


def test_css_file_is_copied_to_output(output_dir):
    assert (output_dir / "assets" / "css" / "style.css").exists(), (
        "style.css was not copied into output/assets/css/."
    )


# ---------------------------------------------------------------------------
# Navigation consistency
# ---------------------------------------------------------------------------

def test_nav_links_match_output_pages(built_pages, html_pages):
    """Every link in the nav must point to a page that exists."""
    nav_text = (LAYOUT_DIR / "partials" / "nav.html").read_text(encoding="utf-8")
    nav_hrefs = set(re.findall(r'href="([^"]+\.html)"', nav_text))
    assert nav_hrefs, "No .html links found in nav.html."

    page_names = set(built_pages)
    broken = nav_hrefs - page_names
    assert not broken, f"Nav links to pages that do not exist: {sorted(broken)}"


def test_nav_links_appear_in_every_page(html_pages):
    """Each page should render the same nav with all its links."""
    nav_text = (LAYOUT_DIR / "partials" / "nav.html").read_text(encoding="utf-8")
    nav_hrefs = sorted(set(re.findall(r'href="([^"]+\.html)"', nav_text)))
    for name, text in html_pages.items():
        for href in nav_hrefs:
            assert f'href="{href}"' in text, (
                f"{name} is missing nav link to {href}."
            )


# ---------------------------------------------------------------------------
# Build stamping
# ---------------------------------------------------------------------------

def test_last_updated_stamp_is_present(html_pages):
    """Footer should show a stamped date, not the raw placeholder."""
    for name, text in html_pages.items():
        assert re.search(r"Last updated: \d{4}-\d{2}-\d{2}", text), (
            f"{name} has no 'Last updated' stamp."
        )


def test_no_utf8_bom_in_output(output_dir):
    """AGENTS.md says files must be UTF-8 without BOM.

    NOTE: the current build.ps1 writes a BOM. If this test fails, fix the
    script to use [System.Text.UTF8Encoding]($false) when writing.
    """
    for path in sorted(output_dir.glob("*.html")):
        raw = path.read_bytes()
        assert not raw.startswith(b"\xef\xbb\xbf"), (
            f"{path.name} starts with a UTF-8 BOM. Write files without BOM."
        )


# ---------------------------------------------------------------------------
# Source front matter sanity (checks inputs, not output)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("filename", sorted(EXPECTED_PAGES))
def test_source_file_has_required_front_matter(filename):
    path = INPUT_DIR / f"{filename}.md"
    assert path.exists(), f"Source file missing: {path}"
    fm = parse_front_matter(path.read_text(encoding="utf-8-sig"))
    assert fm is not None, f"{path.name} has no YAML front matter block."
    for key in ("title", "slug", "description"):
        assert fm.get(key), f"{path.name} is missing front matter key: {key}"


@pytest.mark.parametrize("filename", sorted(EXPECTED_PAGES))
def test_source_slug_matches_expected_value(filename):
    """Check that the slug in front matter matches what we expect."""
    path = INPUT_DIR / f"{filename}.md"
    if not path.exists():
        pytest.skip(f"Source file missing: {path}")
    fm = parse_front_matter(path.read_text(encoding="utf-8-sig"))
    expected_slug = EXPECTED_PAGES[filename]
    assert fm and fm.get("slug") == expected_slug, (
        f"{path.name} slug is '{fm.get('slug') if fm else None}', "
        f"expected '{expected_slug}'."
    )


def test_descriptions_are_one_sentence_for_seo():
    """AGENTS.md: keep page descriptions short (one sentence)."""
    long = []
    for filename in EXPECTED_PAGES:
        path = INPUT_DIR / f"{filename}.md"
        if not path.exists():
            continue
        fm = parse_front_matter(path.read_text(encoding="utf-8-sig")) or {}
        desc = fm.get("description", "")
        sentences = [s for s in re.split(r"[.!?]\s+", desc.strip()) if s]
        if len(sentences) > 1:
            long.append(f"{path.name}: {len(sentences)} sentences")
    assert not long, f"Descriptions with more than one sentence: {long}"
