"""
Post-deploy verification tests for the Dev site.

Run these after deploying to Dev (`deploy.ps1 1` in website/) from the repo root:
    python -m pytest tests/test_dev_site.py -v

They confirm the live site at https://dev.thousandhillsrc.org is reachable,
serves every expected page, and shows a recent build stamp.
"""
import re
from pathlib import Path

import pytest
import requests

DEV_URL = "https://dev.thousandhillsrc.org"
TIMEOUT = 30  # seconds

EXPECTED_PAGES = [
    "index.html",
    "about.html",
    "grounds.html",
    "cabins.html",
    "events.html",
    "stories.html",
    "visit.html",
    "faq.html",
    "donate.html",
]


def fetch(url):
    """GET a URL and return the response, with a clear failure message."""
    try:
        resp = requests.get(url, timeout=TIMEOUT)
    except requests.RequestException as exc:
        pytest.fail(f"Could not reach {url}: {exc}")
    return resp


@pytest.fixture(scope="module")
def dev_site():
    """Fail fast with a clear message if the site is down."""
    resp = fetch(DEV_URL)
    if resp.status_code != 200:
        pytest.fail(
            f"{DEV_URL} returned HTTP {resp.status_code}. "
            "Is the Dev deploy complete?"
        )
    return resp


def test_dev_site_is_reachable(dev_site):
    """The Dev site returns 200 and has real content."""
    assert dev_site.status_code == 200
    assert len(dev_site.text) > 1000, "Dev site returned an empty or tiny page."


@pytest.mark.parametrize("page", EXPECTED_PAGES)
def test_every_page_is_live(page):
    """Each expected page exists and returns 200 on the Dev site."""
    resp = fetch(f"{DEV_URL}/{page}")
    assert resp.status_code == 200, f"{page} returned HTTP {resp.status_code}."


def test_pages_are_real_html(dev_site):
    """The served pages are full HTML documents, not error pages."""
    text = dev_site.text.lower()
    assert "<!doctype html>" in text, "Dev site root is not an HTML document."
    assert "thousand hills retreat center" in text, (
        "Dev site root does not mention the site name — wrong content?"
    )


def test_no_unresolved_placeholders_on_dev(dev_site):
    """Build stamps should be replaced. Unresolved placeholders mean a bad build."""
    for placeholder in ("[LAST_UPDATED]", "[LAST_TIME]"):
        assert placeholder not in dev_site.text, (
            f"Dev site still contains {placeholder}. Rebuild and redeploy."
        )


def test_dev_build_stamp_matches_local_output():
    """The Dev site's 'Last updated' stamp should match the local build.

    A mismatch means Dev is serving an older build than what is on disk.
    Re-run ./build.ps1 and then ./deploy.ps1 1.
    """
    repo_root = Path(__file__).resolve().parent.parent
    output_index = repo_root / "website" / "output" / "index.html"
    if not output_index.exists():
        pytest.skip("Local website/output/index.html not found; build first.")

    local_text = output_index.read_text(encoding="utf-8-sig")
    stamp_pattern = re.compile(r"Last updated: (\d{4}-\d{2}-\d{2}) at (\d{1,2}:\d{2}:\d{2})")

    local_match = stamp_pattern.search(local_text)
    assert local_match, "Could not find a 'Last updated' stamp in local output."

    dev_match = stamp_pattern.search(fetch(DEV_URL).text)
    if dev_match is None:
        pytest.fail("No 'Last updated' stamp found on the Dev site.")

    assert (local_match.group(1), local_match.group(2)) == (
        dev_match.group(1), dev_match.group(2)
    ), (
        f"Local build stamp ({local_match.group(0)}) does not match Dev "
        f"({dev_match.group(0)}). Dev is serving an older build — redeploy."
    )