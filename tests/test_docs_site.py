"""Locked: the docs site in `docs/` says what the repository says.

`docs/index.mdx` is the README as the site's front page. Below its own header,
it is the README word for word, with three differences: links to the technical
guide on GitHub become `/guide` links on the site, the author credit is left
out, and the README's HTML header is replaced by frontmatter and the logo.
Its description and facts line are the README's tagline and facts line.
`docs/images/carl-merge-logo.png` is the package's logo, byte for byte, since
the site can only serve images from inside `docs/`.
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
START = "> *Carl Fabergé"
GUIDE_ON_GITHUB = "https://github.com/saalse/carl-merge/blob/main/docs/guide.md"


def _body(relpath: str) -> str:
    text = (ROOT / relpath).read_text(encoding="utf-8")
    assert START in text, f"{relpath} lost its opening quote"
    return text[text.index(START) :]


@pytest.mark.unit
def test_front_page_is_the_readme():
    readme = _body("README.md").replace(GUIDE_ON_GITHUB, "/guide")
    lines = [line for line in readme.splitlines() if not line.startswith("Made by ")]
    expected = "\n".join(lines).rstrip() + "\n"
    assert _body("docs/index.mdx") == expected


def _plain(html: str) -> str:
    return " ".join(re.sub(r"<[^>]+>", " ", html).split())


@pytest.mark.unit
def test_front_page_header_is_the_readme_header():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    site = (ROOT / "docs" / "index.mdx").read_text(encoding="utf-8")
    tagline, facts = re.findall(r'<p align="center">\s*(.*?)\s*</p>', readme, re.S)[1:3]
    description = re.search(r"^description: (.*)$", site, re.M)
    assert description, "docs/index.mdx has no description"
    assert description.group(1) == _plain(tagline)
    assert f"\n{_plain(facts)}\n" in site


@pytest.mark.unit
def test_site_logo_is_the_package_logo():
    package = ROOT / "src" / "carl_merge" / "carl-merge-logo.png"
    site = ROOT / "docs" / "images" / "carl-merge-logo.png"
    assert site.read_bytes() == package.read_bytes()
